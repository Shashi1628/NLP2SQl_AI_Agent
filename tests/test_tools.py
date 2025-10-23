"""
Unit tests for tool registry and individual tools
"""
import pytest
import pandas as pd
from unittest.mock import Mock, AsyncMock
from services.tools import ToolRegistry, LoadCSVTool, RunSQLTool
from services.data_engine import DataEngine
from services.validate import ValidationEngine
from services.charts import ChartEngine
from services.pii import PIIEngine
from services.models.config import Config


@pytest.fixture
def mock_services():
    """Create mock services for testing"""
    data_engine = Mock(spec=DataEngine)
    validation_engine = Mock(spec=ValidationEngine)
    chart_engine = Mock(spec=ChartEngine)
    pii_engine = Mock(spec=PIIEngine)
    
    return data_engine, validation_engine, chart_engine, pii_engine


@pytest.fixture
def tool_registry(mock_services):
    """Create tool registry with mock services"""
    data_engine, validation_engine, chart_engine, pii_engine = mock_services
    return ToolRegistry(data_engine, validation_engine, chart_engine, pii_engine)


class TestLoadCSVTool:
    """Test LoadCSVTool functionality"""
    
    @pytest.mark.asyncio
    async def test_load_csv_success(self, mock_services):
        """Test successful CSV loading"""
        data_engine, _, _, _ = mock_services
        
        # Mock successful ingestion
        data_engine.ingest_csv = AsyncMock(return_value={
            "dataset": "test_dataset",
            "row_count": 100,
            "profile": {"columns": ["date", "amount", "merchant"]}
        })
        
        tool = LoadCSVTool(data_engine)
        result = await tool.execute({
            "content": b"date,amount,merchant\n2024-01-01,100,Store A",
            "filename": "test.csv",
            "dataset_name": "test_dataset"
        })
        
        assert result.success is True
        assert result.table == "test_dataset"
        assert result.row_count == 100
        assert "columns" in result.schema
    
    @pytest.mark.asyncio
    async def test_load_csv_failure(self, mock_services):
        """Test CSV loading failure"""
        data_engine, _, _, _ = mock_services
        
        # Mock failed ingestion
        data_engine.ingest_csv = AsyncMock(side_effect=Exception("Invalid CSV"))
        
        tool = LoadCSVTool(data_engine)
        result = await tool.execute({
            "content": b"invalid csv content",
            "filename": "test.csv"
        })
        
        assert result.success is False
        assert "Invalid CSV" in result.error


class TestRunSQLTool:
    """Test RunSQLTool functionality"""
    
    @pytest.mark.asyncio
    async def test_run_sql_success(self, mock_services):
        """Test successful SQL execution"""
        data_engine, _, _, _ = mock_services
        
        # Mock successful SQL execution
        data_engine.execute_sql = AsyncMock(return_value={
            "preview_rows": [{"amount": 100, "merchant": "Store A"}],
            "row_count": 1,
            "columns": ["amount", "merchant"]
        })
        
        tool = RunSQLTool(data_engine)
        result = await tool.execute({
            "sql": "SELECT amount, merchant FROM transactions LIMIT 1",
            "dataset": "test_dataset"
        })
        
        assert result.success is True
        assert len(result.preview_rows) == 1
        assert result.row_count == 1
        assert result.preview_rows[0]["amount"] == 100
    
    @pytest.mark.asyncio
    async def test_run_sql_failure(self, mock_services):
        """Test SQL execution failure"""
        data_engine, _, _, _ = mock_services
        
        # Mock failed SQL execution
        data_engine.execute_sql = AsyncMock(side_effect=Exception("Invalid SQL"))
        
        tool = RunSQLTool(data_engine)
        result = await tool.execute({
            "sql": "INVALID SQL",
            "dataset": "test_dataset"
        })
        
        assert result.success is False
        assert "Invalid SQL" in result.error


class TestToolRegistry:
    """Test ToolRegistry functionality"""
    
    def test_tool_registration(self, tool_registry):
        """Test that tools are properly registered"""
        assert "load_csv" in tool_registry.tools
        assert "run_sql" in tool_registry.tools
        assert "build_sql" in tool_registry.tools
        assert "validate_aggregates" in tool_registry.tools
    
    def test_get_tool(self, tool_registry):
        """Test getting tools by name"""
        tool = tool_registry.get_tool("load_csv")
        assert tool is not None
        assert tool.name == "load_csv"
        
        # Test non-existent tool
        tool = tool_registry.get_tool("non_existent")
        assert tool is None
    
    def test_list_tools(self, tool_registry):
        """Test listing all tools"""
        tools = tool_registry.list_tools()
        assert len(tools) > 0
        assert all("name" in tool for tool in tools)
        assert all("description" in tool for tool in tools)
    
    @pytest.mark.asyncio
    async def test_execute_tool(self, tool_registry, mock_services):
        """Test tool execution through registry"""
        data_engine, _, _, _ = mock_services
        
        # Mock successful execution
        data_engine.ingest_csv = AsyncMock(return_value={
            "dataset": "test",
            "row_count": 1,
            "profile": {}
        })
        
        result = await tool_registry.execute_tool("load_csv", {
            "content": b"test",
            "filename": "test.csv"
        })
        
        assert result["success"] is True
        assert result["table"] == "test"
    
    @pytest.mark.asyncio
    async def test_execute_nonexistent_tool(self, tool_registry):
        """Test executing non-existent tool"""
        with pytest.raises(ValueError, match="Tool non_existent not found"):
            await tool_registry.execute_tool("non_existent", {})


