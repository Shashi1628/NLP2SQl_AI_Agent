"""
Unit tests for agent loop (Planner→Executor→Verifier)
"""
import pytest
import json
from unittest.mock import Mock, AsyncMock
from services.agent import FinancialAgent, QueryPlan
from services.models.runtime import ModelRuntime
from services.tools import ToolRegistry
from services.validate import ValidationEngine
from services.charts import ChartEngine
from services.pii import PIIEngine
from services.data_engine import DataEngine
from services.models.config import Config


@pytest.fixture
def mock_services():
    """Create mock services for testing"""
    model_runtime = Mock(spec=ModelRuntime)
    tool_registry = Mock(spec=ToolRegistry)
    validation_engine = Mock(spec=ValidationEngine)
    chart_engine = Mock(spec=ChartEngine)
    pii_engine = Mock(spec=PIIEngine)
    data_engine = Mock(spec=DataEngine)
    config = Mock(spec=Config)
    
    return (model_runtime, tool_registry, validation_engine, 
            chart_engine, pii_engine, data_engine, config)


@pytest.fixture
def financial_agent(mock_services):
    """Create financial agent with mock services"""
    (model_runtime, tool_registry, validation_engine, 
     chart_engine, pii_engine, data_engine, config) = mock_services
    
    return FinancialAgent(
        model_runtime, tool_registry, validation_engine,
        chart_engine, pii_engine, data_engine, config
    )


class TestQueryPlan:
    """Test QueryPlan functionality"""
    
    def test_query_plan_initialization(self):
        """Test QueryPlan initialization"""
        plan = QueryPlan()
        assert plan.intent == ""
        assert plan.entities == []
        assert plan.constraints == {}
        assert plan.tool_calls == []
        assert plan.expected_output == ""


class TestFinancialAgent:
    """Test FinancialAgent functionality"""
    
    @pytest.mark.asyncio
    async def test_planner_success(self, financial_agent, mock_services):
        """Test successful planning"""
        model_runtime, _, _, _, _, data_engine, _ = mock_services
        
        # Mock schema retrieval
        data_engine.get_schema = AsyncMock(return_value={
            "columns": [
                {"name": "date", "type": "DATE"},
                {"name": "amount", "type": "DECIMAL"},
                {"name": "merchant", "type": "VARCHAR"}
            ]
        })
        
        # Mock LLM response
        model_runtime.generate_tools = AsyncMock(return_value=json.dumps({
            "intent": "Find total spend by merchant",
            "entities": ["merchant", "amount"],
            "constraints": {"time_range": "Q2 2024"},
            "tool_calls": [
                {
                    "tool": "build_sql",
                    "input": {
                        "intent": "Find total spend by merchant",
                        "entities": ["merchant", "amount"],
                        "constraints": {}
                    }
                }
            ],
            "expected_output": "List of merchants with total spend"
        }))
        
        plan = await financial_agent._planner(
            question="What is the total spend per merchant in Q2 2024?",
            dataset="test_dataset",
            role_mode="analyst"
        )
        
        assert plan.intent == "Find total spend by merchant"
        assert "merchant" in plan.entities
        assert len(plan.tool_calls) > 0
    
    @pytest.mark.asyncio
    async def test_planner_fallback(self, financial_agent, mock_services):
        """Test planning fallback on error"""
        _, _, _, _, _, data_engine, _ = mock_services
        
        # Mock schema retrieval failure
        data_engine.get_schema = AsyncMock(side_effect=Exception("Schema error"))
        
        plan = await financial_agent._planner(
            question="Test question",
            dataset="test_dataset",
            role_mode="analyst"
        )
        
        # Should create fallback plan
        assert plan.intent == "Test question"
        assert len(plan.tool_calls) > 0
    
    @pytest.mark.asyncio
    async def test_executor_success(self, financial_agent, mock_services):
        """Test successful execution"""
        _, tool_registry, _, chart_engine, pii_engine, _, _ = mock_services
        
        # Create test plan
        plan = QueryPlan()
        plan.tool_calls = [
            {
                "tool": "build_sql",
                "input": {"intent": "test", "entities": [], "constraints": {}}
            },
            {
                "tool": "run_sql",
                "input": {"sql": "SELECT * FROM test", "dataset": "test"}
            }
        ]
        
        # Mock tool executions
        tool_registry.execute_tool = AsyncMock(side_effect=[
            {"success": True, "sql": "SELECT * FROM test"},
            {"success": True, "preview_rows": [{"amount": 100}], "row_count": 1}
        ])
        
        # Mock chart and PII engines
        chart_engine.create_chart = AsyncMock(return_value="/path/to/chart.png")
        chart_engine.chart_to_base64 = Mock(return_value="base64data")
        pii_engine.mask_data = AsyncMock(return_value=[{"amount": 100}])
        
        result = await financial_agent._executor(
            plan=plan,
            dataset="test_dataset",
            max_rows=1000,
            chart_config=None,
            settings={"pii_masking": "none"}
        )
        
        assert result["sql"] == "SELECT * FROM test"
        assert len(result["preview_rows"]) == 1
        assert result["row_count"] == 1
    
    @pytest.mark.asyncio
    async def test_verifier_success(self, financial_agent, mock_services):
        """Test successful verification"""
        _, _, validation_engine, _, _, _, _ = mock_services
        
        # Mock execution result
        execution_result = {
            "sql": "SELECT * FROM test",
            "preview_rows": [{"amount": 100}],
            "row_count": 1
        }
        
        # Mock plan
        plan = QueryPlan()
        plan.intent = "Test question"
        
        # Mock validation
        validation_engine.validate_financial_correctness = AsyncMock(return_value={
            "confidence": 0.9,
            "checks": {
                "non_null_amount": {"pass": True, "detail": "No nulls found"}
            },
            "passed": 1,
            "total": 1
        })
        
        # Mock answer generation
        financial_agent._generate_answer_text = AsyncMock(return_value="Test answer")
        
        result = await financial_agent._verifier(
            execution_result=execution_result,
            plan=plan,
            dataset="test_dataset"
        )
        
        assert result["confidence"] == 0.9
        assert len(result["validations"]) == 1
        assert result["validations"][0]["pass"] is True
    
    @pytest.mark.asyncio
    async def test_process_query_success(self, financial_agent, mock_services):
        """Test complete query processing"""
        # Mock all the individual methods
        financial_agent._planner = AsyncMock(return_value=QueryPlan())
        financial_agent._executor = AsyncMock(return_value={
            "sql": "SELECT * FROM test",
            "preview_rows": [{"amount": 100}],
            "row_count": 1,
            "assets": {},
            "explain": {"tables": ["test"], "columns": ["amount"]}
        })
        financial_agent._verifier = AsyncMock(return_value={
            "answer_text": "Test answer",
            "validations": [],
            "confidence": 0.9
        })
        
        result = await financial_agent.process_query(
            dataset="test_dataset",
            question="Test question"
        )
        
        assert result["answer_text"] == "Test answer"
        assert result["sql"] == "SELECT * FROM test"
        assert result["confidence"] == 0.9
        assert "timing_ms" in result
    
    @pytest.mark.asyncio
    async def test_process_query_error(self, financial_agent, mock_services):
        """Test query processing with error"""
        # Mock planner to raise exception
        financial_agent._planner = AsyncMock(side_effect=Exception("Planning failed"))
        
        result = await financial_agent.process_query(
            dataset="test_dataset",
            question="Test question"
        )
        
        assert "error" in result["answer_text"].lower()
        assert result["confidence"] == 0.0
        assert result["sql"] == ""


