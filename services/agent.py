"""
Financial AI Agent with Planner→Executor→Verifier pattern
"""
import json
import time
from typing import Dict, List, Any, Optional
from datetime import datetime

from .models.runtime import ModelRuntime
from .models.config import Config
from .tools import ToolRegistry
from .validate import ValidationEngine
from .charts import ChartEngine
from .pii import PIIEngine
from .data_engine import DataEngine
from .nlp import PromptTemplates

from pydantic import BaseModel

def _as_dict(maybe):
    if maybe is None:
        return {}
    if isinstance(maybe, BaseModel):
        return maybe.model_dump(exclude_none=True)
    if isinstance(maybe, dict):
        return maybe
    # last resort: pull common attrs
    out = {}
    for k in ("currency","timezone","pii_masking","max_rows","sql_timeout_s","kind","x","y","groupby"):
        if hasattr(maybe, k):
            out[k] = getattr(maybe, k)
    return out

class QueryPlan:
    """Query execution plan"""
    
    def __init__(self):
        self.intent: str = ""
        self.entities: List[str] = []
        self.constraints: Dict[str, Any] = {}
        self.tool_calls: List[Dict[str, Any]] = []
        self.expected_output: str = ""


class FinancialAgent:
    """Financial AI Agent with agentic planning-execution-verification"""
    
    def __init__(
        self, 
        model_runtime: ModelRuntime,
        tool_registry: ToolRegistry,
        validation_engine: ValidationEngine,
        chart_engine: ChartEngine,
        pii_engine: PIIEngine,
        data_engine: DataEngine,
        config: Config
    ):
        self.model_runtime = model_runtime
        self.tool_registry = tool_registry
        self.validation_engine = validation_engine
        self.chart_engine = chart_engine
        self.pii_engine = pii_engine
        self.data_engine = data_engine
        self.config = config
        self.prompts = PromptTemplates()
    
    async def process_query(
        self,
        dataset: str,
        question: str,
        role_mode: str = "analyst",
        max_rows: int = 5000,
        chart_config: Optional[Dict[str, Any]] = None,
        settings: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        settings = _as_dict(settings)
        chart_config = _as_dict(chart_config) if chart_config else None
        """Process a natural language financial question"""
        start_time = time.time()
        
        try:
            # Step 1: Planning
            plan = await self._planner(question, dataset, role_mode)
            
            # Step 2: Execution
            execution_result = await self._executor(plan, dataset, max_rows, chart_config, settings)
            
            # Step 3: Verification
            verification_result = await self._verifier(execution_result, plan, dataset)
            
            # Calculate timing
            timing_ms = int((time.time() - start_time) * 1000)
            
            # Build final response
            response = {
                "answer_text": verification_result["answer_text"],
                "sql": execution_result.get("sql", ""),
                "preview": execution_result.get("preview_rows", []),
                "row_count": execution_result.get("row_count", 0),
                "validations": verification_result["validations"],
                "confidence": verification_result["confidence"],
                "timing_ms": timing_ms,
                "assets": execution_result.get("assets", {}),
                "explain": execution_result.get("explain", {"tables": [], "columns": []})
            }
            
            return response
            
        except Exception as e:
            return {
                "answer_text": f"I encountered an error processing your query: {str(e)}",
                "sql": "",
                "preview": [],
                "row_count": 0,
                "validations": [],
                "confidence": 0.0,
                "timing_ms": int((time.time() - start_time) * 1000),
                "assets": {},
                "explain": {"tables": [], "columns": []}
            }
    
    async def _planner(self, question: str, dataset: str, role_mode: str) -> QueryPlan:
        """Plan the query execution"""
        try:
            # Get dataset schema for context
            schema = await self.data_engine.get_schema(dataset)
            
            # Create planning prompt
            planning_prompt = self.prompts.get_planning_prompt(
                question=question,
                dataset=dataset,
                schema=schema,
                role_mode=role_mode
            )
            
            # Generate plan using LLM
            plan_json = await self.model_runtime.generate_tools(
                prompt=planning_prompt,
                json_schema=self.prompts.get_plan_schema()
            )
            
            # Parse plan
            plan_data = json.loads(plan_json)
            plan = QueryPlan()
            plan.intent = plan_data.get("intent", question)
            plan.entities = plan_data.get("entities", [])
            plan.constraints = plan_data.get("constraints", {})
            plan.tool_calls = plan_data.get("tool_calls", [])
            plan.expected_output = plan_data.get("expected_output", "")
            
            return plan
            
        except Exception as e:
            # Fallback to simple plan
            plan = QueryPlan()
            plan.intent = question
            plan.entities = []
            plan.constraints = {}
            plan.tool_calls = [
                {
                    "tool": "build_sql",
                    "input": {
                        "intent": question,
                        "entities": [],
                        "constraints": {}
                    }
                },
                {
                    "tool": "run_sql",
                    "input": {
                        "sql": "",  # Will be filled by build_sql
                        "dataset": dataset
                    }
                }
            ]
            plan.expected_output = "Financial analysis results"
            return plan
    
    async def _executor(self, plan: QueryPlan, dataset: str, max_rows: int, 
                       chart_config: Optional[Dict[str, Any]], settings: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the planned tool calls"""
        execution_result = {
            "sql": "",
            "preview_rows": [],
            "row_count": 0,
            "assets": {},
            "explain": {"tables": [], "columns": []}
        }
        
        try:
            # Execute tool calls in sequence
            for tool_call in plan.tool_calls:
                tool_name = tool_call["tool"]
                tool_input = tool_call["input"]
                
                # Execute tool
                tool_output = await self.tool_registry.execute_tool(tool_name, tool_input)
                
                # Update execution result based on tool output
                if tool_name == "build_sql" and tool_output.get("success"):
                    execution_result["sql"] = tool_output.get("sql", "")
                
                elif tool_name == "run_sql" and tool_output.get("success"):
                    execution_result["preview_rows"] = tool_output.get("preview_rows", [])
                    execution_result["row_count"] = tool_output.get("row_count", 0)
                
                elif tool_name == "explain_sources" and tool_output.get("success"):
                    execution_result["explain"] = {
                        "tables": tool_output.get("tables", []),
                        "columns": tool_output.get("columns", [])
                    }
                
                elif tool_name == "make_chart" and tool_output.get("success"):
                    chart_path = tool_output.get("png_path", "")
                    if chart_path:
                        # Convert chart to base64
                        chart_b64 = self.chart_engine.chart_to_base64(chart_path)
                        execution_result["assets"]["chart_png"] = chart_b64
            
            # Apply PII masking if configured
            if settings and settings.get("pii_masking", "none") != "none":
                masked_preview = await self.pii_engine.mask_data(
                    data=execution_result["preview_rows"],
                    policy=settings["pii_masking"]
                )
                execution_result["preview_rows"] = masked_preview
            
            # Create chart if requested
            if chart_config and execution_result["preview_rows"]:
                try:
                    chart_path = await self.chart_engine.create_chart(
                        kind=chart_config["kind"],
                        data=execution_result["preview_rows"],
                        x=chart_config["x"],
                        y=chart_config["y"],
                        groupby=chart_config.get("groupby")
                    )
                    chart_b64 = self.chart_engine.chart_to_base64(chart_path)
                    execution_result["assets"]["chart_png"] = chart_b64
                except Exception as e:
                    # Chart creation failed, continue without chart
                    pass
            
            return execution_result
            
        except Exception as e:
            raise RuntimeError(f"Execution failed: {e}")
    
    async def _verifier(self, execution_result: Dict[str, Any], plan: QueryPlan, dataset: str) -> Dict[str, Any]:
        """Verify the execution results"""
        try:
            # Run financial validation
            if execution_result.get("sql"):
                validation_result = await self.validation_engine.validate_financial_correctness(
                    sql=execution_result["sql"],
                    dataset=dataset
                )
            else:
                validation_result = {
                    "confidence": 0.5,
                    "checks": {},
                    "passed": 0,
                    "total": 0
                }
            
            # Generate answer text
            answer_text = await self._generate_answer_text(
                plan=plan,
                execution_result=execution_result,
                validation_result=validation_result
            )
            
            # Format validations
            validations = []
            for check_name, check_result in validation_result.get("checks", {}).items():
                validations.append({
                    "name": check_name,
                    "passed": check_result["passed"],
                    "detail": check_result["detail"]
                })
            
            return {
                "answer_text": answer_text,
                "validations": validations,
                "confidence": validation_result.get("confidence", 0.5)
            }
            
        except Exception as e:
            return {
                "answer_text": f"Verification failed: {str(e)}",
                "validations": [],
                "confidence": 0.0
            }
    
    async def _generate_answer_text(
        self, 
        plan: QueryPlan, 
        execution_result: Dict[str, Any], 
        validation_result: Dict[str, Any]
    ) -> str:
        """Generate natural language answer text"""
        try:
            # Create answer generation prompt
            answer_prompt = self.prompts.get_answer_prompt(
                question=plan.intent,
                sql=execution_result.get("sql", ""),
                preview_rows=execution_result.get("preview_rows", []),
                row_count=execution_result.get("row_count", 0),
                validations=validation_result.get("checks", {})
            )
            
            # Generate answer using LLM
            answer_text = await self.model_runtime.generate_text(
                prompt=answer_prompt,
                stop=["\n\n", "---", "```"]
            )
            
            return answer_text.strip()
            
        except Exception as e:
            # Fallback to simple answer
            row_count = execution_result.get("row_count", 0)
            return f"Query executed successfully. Found {row_count} rows matching your criteria."

