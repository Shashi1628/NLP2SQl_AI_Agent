"""
Tool registry and Pydantic schemas for agent tools
"""
from typing import Dict, List, Any, Optional, Union
from pydantic import BaseModel, Field
from abc import ABC, abstractmethod
import asyncio

from .data_engine import DataEngine
from .validate import ValidationEngine
from .charts import ChartEngine
from .pii import PIIEngine

class ToolOutput(BaseModel):
    """Base class for tool outputs"""
    success: bool = True
    error: Optional[str] = None

class LoadCSVOutput(ToolOutput):
    table: str
    row_count: int
    table_schema: Dict[str, Any]  # renamed from `schema`

class ToolInput(BaseModel):
    """Base class for tool inputs"""
    pass


class ToolOutput(BaseModel):
    """Base class for tool outputs"""
    success: bool = True
    error: Optional[str] = None


class LoadCSVInput(ToolInput):
    content: bytes = Field(..., description="CSV file content")
    filename: str = Field(..., description="Original filename")
    dataset_name: Optional[str] = Field(None, description="Optional dataset name")


class LoadCSVOutput(ToolOutput):
    table: str = Field(..., description="Table name created")
    row_count: int = Field(..., description="Number of rows loaded")
    schema: Dict[str, Any] = Field(..., description="Table schema information")


class InferSchemaInput(ToolInput):
    dataset_name: str = Field(..., description="Name of the dataset")


class InferSchemaOutput(ToolOutput):
    columns: List[str] = Field(..., description="Column names")
    types: Dict[str, str] = Field(..., description="Column types")
    date_cols: List[str] = Field(..., description="Detected date columns")
    money_cols: List[str] = Field(..., description="Detected money columns")


class BuildSQLInput(ToolInput):
    intent: str = Field(..., description="Natural language intent")
    entities: List[str] = Field(..., description="Key entities mentioned")
    constraints: Dict[str, Any] = Field(default_factory=dict, description="Additional constraints")


class BuildSQLOutput(ToolOutput):
    sql: str = Field(..., description="Generated SQL query")


class RunSQLInput(ToolInput):
    sql: str = Field(..., description="SQL query to execute")
    dataset: str = Field(..., description="Dataset name")
    limit: Optional[int] = Field(None, description="Row limit")


class RunSQLOutput(ToolOutput):
    preview_rows: List[Dict[str, Any]] = Field(..., description="Sample result rows")
    row_count: int = Field(..., description="Total row count")
    metrics: Dict[str, Any] = Field(default_factory=dict, description="Query metrics")


class ValidateAggregatesInput(ToolInput):
    sql: str = Field(..., description="SQL query to validate")
    dataset: str = Field(..., description="Dataset name")
    checks: List[str] = Field(..., description="Validation checks to run")


class ValidateAggregatesOutput(ToolOutput):
    passes: List[str] = Field(..., description="Passed checks")
    violations: List[Dict[str, Any]] = Field(..., description="Failed checks with details")


class ExplainSourcesInput(ToolInput):
    sql: str = Field(..., description="SQL query to analyze")


class ExplainSourcesOutput(ToolOutput):
    tables: List[str] = Field(..., description="Tables referenced")
    columns: List[str] = Field(..., description="Columns referenced")


class MakeChartInput(ToolInput):
    kind: str = Field(..., description="Chart type: line, bar, area, scatter")
    dataframe: List[Dict[str, Any]] = Field(..., description="Data for charting")
    x: str = Field(..., description="X-axis column")
    y: str = Field(..., description="Y-axis column")
    groupby: Optional[str] = Field(None, description="Grouping column")


class MakeChartOutput(ToolOutput):
    png_path: str = Field(..., description="Path to generated chart PNG")


class MaskPIIInput(ToolInput):
    dataframe: List[Dict[str, Any]] = Field(..., description="Data to mask")
    policy: str = Field(..., description="Masking policy: none, last4, hash")


class MaskPIIOutput(ToolOutput):
    dataframe: List[Dict[str, Any]] = Field(..., description="Masked data")


class Tool(ABC):
    """Abstract base class for tools"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Tool name"""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """Tool description"""
        pass
    
    @property
    @abstractmethod
    def input_schema(self) -> type[ToolInput]:
        """Input schema class"""
        pass
    
    @property
    @abstractmethod
    def output_schema(self) -> type[ToolOutput]:
        """Output schema class"""
        pass
    
    @abstractmethod
    async def execute(self, input_data: ToolInput) -> ToolOutput:
        """Execute the tool"""
        pass


class LoadCSVTool(Tool):
    """Tool for loading CSV data"""
    
    def __init__(self, data_engine: DataEngine):
        self.data_engine = data_engine
    
    @property
    def name(self) -> str:
        return "load_csv"
    
    @property
    def description(self) -> str:
        return "Load CSV file content into a dataset"
    
    @property
    def input_schema(self) -> type[ToolInput]:
        return LoadCSVInput
    
    @property
    def output_schema(self) -> type[ToolOutput]:
        return LoadCSVOutput
    
    async def execute(self, input_data: LoadCSVInput) -> LoadCSVOutput:
        try:
            result = await self.data_engine.ingest_csv(
                content=input_data.content,
                filename=input_data.filename,
                dataset_name=input_data.dataset_name
            )
            
            return LoadCSVOutput(
                table=result["dataset"],
                row_count=result["row_count"],
                table_schema=result["profile"]
            )
        except Exception as e:
            return LoadCSVOutput(
                success=False,
                error=str(e),
                table="",
                row_count=0,
                table_schema={}
            )


class InferSchemaTool(Tool):
    """Tool for inferring dataset schema"""
    
    def __init__(self, data_engine: DataEngine):
        self.data_engine = data_engine
    
    @property
    def name(self) -> str:
        return "infer_schema"
    
    @property
    def description(self) -> str:
        return "Infer schema and column types from dataset"
    
    @property
    def input_schema(self) -> type[ToolInput]:
        return InferSchemaInput
    
    @property
    def output_schema(self) -> type[ToolOutput]:
        return InferSchemaOutput
    
    async def execute(self, input_data: InferSchemaInput) -> InferSchemaOutput:
        try:
            schema = await self.data_engine.get_schema(input_data.dataset_name)
            
            columns = [col["name"] for col in schema["columns"]]
            types = {col["name"]: col["type"] for col in schema["columns"]}
            
            # Detect date and money columns
            date_cols = [col for col in columns if 'date' in col.lower()]
            money_cols = [col for col in columns if any(kw in col.lower() for kw in ['amount', 'value', 'price', 'cost', 'balance'])]
            
            return InferSchemaOutput(
                columns=columns,
                types=types,
                date_cols=date_cols,
                money_cols=money_cols
            )
        except Exception as e:
            return InferSchemaOutput(
                success=False,
                error=str(e),
                columns=[],
                types={},
                date_cols=[],
                money_cols=[]
            )


class BuildSQLTool(Tool):
    """Tool for building SQL queries"""
    
    def __init__(self, data_engine: DataEngine):
        self.data_engine = data_engine
    
    @property
    def name(self) -> str:
        return "build_sql"
    
    @property
    def description(self) -> str:
        return "Build SQL query from natural language intent"
    
    @property
    def input_schema(self) -> type[ToolInput]:
        return BuildSQLInput
    
    @property
    def output_schema(self) -> type[ToolOutput]:
        return BuildSQLOutput
    
    async def execute(self, input_data: BuildSQLInput) -> BuildSQLOutput:
        try:
            # This is a simplified implementation
            # In a real system, this would use the LLM to generate SQL
            sql = self._generate_sql_from_intent(
                input_data.intent,
                input_data.entities,
                input_data.constraints
            )
            
            return BuildSQLOutput(sql=sql)
        except Exception as e:
            return BuildSQLOutput(
                success=False,
                error=str(e),
                sql=""
            )
    
    def _generate_sql_from_intent(self, intent: str, entities: List[str], constraints: Dict[str, Any]) -> str:
        """Generate SQL from intent (simplified implementation)"""
        # This is a placeholder - in reality, this would use the LLM
        # For now, return a basic query structure
        return f"SELECT * FROM main_table WHERE 1=1"


class RunSQLTool(Tool):
    """Tool for executing SQL queries"""
    
    def __init__(self, data_engine: DataEngine):
        self.data_engine = data_engine
    
    @property
    def name(self) -> str:
        return "run_sql"
    
    @property
    def description(self) -> str:
        return "Execute SQL query on dataset"
    
    @property
    def input_schema(self) -> type[ToolInput]:
        return RunSQLInput
    
    @property
    def output_schema(self) -> type[ToolOutput]:
        return RunSQLOutput
    
    async def execute(self, input_data: RunSQLInput) -> RunSQLOutput:
        try:
            result = await self.data_engine.execute_sql(
                sql=input_data.sql,
                dataset_name=input_data.dataset,
                limit=input_data.limit
            )
            
            return RunSQLOutput(
                preview_rows=result["preview_rows"],
                row_count=result["row_count"],
                metrics={"execution_time_ms": 0}  # Placeholder
            )
        except Exception as e:
            return RunSQLOutput(
                success=False,
                error=str(e),
                preview_rows=[],
                row_count=0,
                metrics={}
            )


class ValidateAggregatesTool(Tool):
    """Tool for validating SQL aggregates"""
    
    def __init__(self, validation_engine: ValidationEngine):
        self.validation_engine = validation_engine
    
    @property
    def name(self) -> str:
        return "validate_aggregates"
    
    @property
    def description(self) -> str:
        return "Validate SQL query results with financial checks"
    
    @property
    def input_schema(self) -> type[ToolInput]:
        return ValidateAggregatesInput
    
    @property
    def output_schema(self) -> type[ToolOutput]:
        return ValidateAggregatesOutput
    
    async def execute(self, input_data: ValidateAggregatesInput) -> ValidateAggregatesOutput:
        try:
            results = await self.validation_engine.validate_query(
                sql=input_data.sql,
                dataset=input_data.dataset,
                checks=input_data.checks
            )
            
            passes = [check for check, result in results.items() if result["pass"]]
            violations = [{"check": check, "detail": result["detail"]} 
                         for check, result in results.items() if not result["pass"]]
            
            return ValidateAggregatesOutput(
                passes=passes,
                violations=violations
            )
        except Exception as e:
            return ValidateAggregatesOutput(
                success=False,
                error=str(e),
                passes=[],
                violations=[]
            )


class ExplainSourcesTool(Tool):
    """Tool for explaining SQL sources"""
    
    def __init__(self, data_engine: DataEngine):
        self.data_engine = data_engine
    
    @property
    def name(self) -> str:
        return "explain_sources"
    
    @property
    def description(self) -> str:
        return "Explain tables and columns referenced in SQL"
    
    @property
    def input_schema(self) -> type[ToolInput]:
        return ExplainSourcesInput
    
    @property
    def output_schema(self) -> type[ToolOutput]:
        return ExplainSourcesOutput
    
    async def execute(self, input_data: ExplainSourcesInput) -> ExplainSourcesOutput:
        try:
            # Parse SQL to extract tables and columns
            tables, columns = self._parse_sql_sources(input_data.sql)
            
            return ExplainSourcesOutput(
                tables=tables,
                columns=columns
            )
        except Exception as e:
            return ExplainSourcesOutput(
                success=False,
                error=str(e),
                tables=[],
                columns=[]
            )
    
    def _parse_sql_sources(self, sql: str) -> tuple[List[str], List[str]]:
        """Parse SQL to extract table and column references"""
        # Simplified implementation - in reality would use SQL parser
        sql_upper = sql.upper()
        
        # Extract tables (basic FROM clause parsing)
        tables = []
        if "FROM" in sql_upper:
            from_part = sql_upper.split("FROM")[1].split()[0]
            tables.append(from_part.lower())
        
        # Extract columns (basic SELECT parsing)
        columns = []
        if "SELECT" in sql_upper:
            select_part = sql_upper.split("SELECT")[1].split("FROM")[0]
            # This is very simplified - real implementation would be more robust
            if "*" not in select_part:
                # Extract column names (basic implementation)
                pass
        
        return tables, columns


class MakeChartTool(Tool):
    """Tool for creating charts"""
    
    def __init__(self, chart_engine: ChartEngine):
        self.chart_engine = chart_engine
    
    @property
    def name(self) -> str:
        return "make_chart"
    
    @property
    def description(self) -> str:
        return "Create chart from data"
    
    @property
    def input_schema(self) -> type[ToolInput]:
        return MakeChartInput
    
    @property
    def output_schema(self) -> type[ToolOutput]:
        return MakeChartOutput
    
    async def execute(self, input_data: MakeChartInput) -> MakeChartOutput:
        try:
            chart_path = await self.chart_engine.create_chart(
                kind=input_data.kind,
                data=input_data.dataframe,
                x=input_data.x,
                y=input_data.y,
                groupby=input_data.groupby
            )
            
            return MakeChartOutput(png_path=chart_path)
        except Exception as e:
            return MakeChartOutput(
                success=False,
                error=str(e),
                png_path=""
            )


class MaskPIITool(Tool):
    """Tool for masking PII data"""
    
    def __init__(self, pii_engine: PIIEngine):
        self.pii_engine = pii_engine
    
    @property
    def name(self) -> str:
        return "mask_pii"
    
    @property
    def description(self) -> str:
        return "Mask PII data according to policy"
    
    @property
    def input_schema(self) -> type[ToolInput]:
        return MaskPIIInput
    
    @property
    def output_schema(self) -> type[ToolOutput]:
        return MaskPIIOutput
    
    async def execute(self, input_data: MaskPIIInput) -> MaskPIIOutput:
        try:
            masked_data = await self.pii_engine.mask_data(
                data=input_data.dataframe,
                policy=input_data.policy
            )
            
            return MaskPIIOutput(dataframe=masked_data)
        except Exception as e:
            return MaskPIIOutput(
                success=False,
                error=str(e),
                dataframe=[]
            )


class ToolRegistry:
    """Registry for managing tools"""
    
    def __init__(self, data_engine: DataEngine, validation_engine: ValidationEngine, 
                 chart_engine: ChartEngine, pii_engine: PIIEngine):
        self.tools: Dict[str, Tool] = {}
        self._register_tools(data_engine, validation_engine, chart_engine, pii_engine)
    
    def _register_tools(self, data_engine: DataEngine, validation_engine: ValidationEngine,
                       chart_engine: ChartEngine, pii_engine: PIIEngine):
        """Register all available tools"""
        self.tools["load_csv"] = LoadCSVTool(data_engine)
        self.tools["infer_schema"] = InferSchemaTool(data_engine)
        self.tools["build_sql"] = BuildSQLTool(data_engine)
        self.tools["run_sql"] = RunSQLTool(data_engine)
        self.tools["validate_aggregates"] = ValidateAggregatesTool(validation_engine)
        self.tools["explain_sources"] = ExplainSourcesTool(data_engine)
        self.tools["make_chart"] = MakeChartTool(chart_engine)
        self.tools["mask_pii"] = MaskPIITool(pii_engine)
    
    def get_tool(self, name: str) -> Optional[Tool]:
        """Get tool by name"""
        return self.tools.get(name)
    
    def list_tools(self) -> List[Dict[str, str]]:
        """List all available tools"""
        return [
            {
                "name": tool.name,
                "description": tool.description
            }
            for tool in self.tools.values()
        ]
    
    async def execute_tool(self, name: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool with input data"""
        tool = self.get_tool(name)
        if not tool:
            raise ValueError(f"Tool {name} not found")
        
        # Validate input data
        input_obj = tool.input_schema(**input_data)
        
        # Execute tool
        output = await tool.execute(input_obj)
        
        return output.dict()


