"""
Unit tests for SQL validation and financial checks
"""
import pytest
from unittest.mock import Mock, AsyncMock
from services.validate import ValidationEngine
from services.data_engine import DataEngine


@pytest.fixture
def mock_data_engine():
    """Create mock data engine"""
    return Mock(spec=DataEngine)


@pytest.fixture
def validation_engine(mock_data_engine):
    """Create validation engine with mock data engine"""
    return ValidationEngine(mock_data_engine)


class TestValidationEngine:
    """Test ValidationEngine functionality"""
    
    @pytest.mark.asyncio
    async def test_validate_query_success(self, validation_engine, mock_data_engine):
        """Test successful query validation"""
        # Mock successful validation checks
        mock_data_engine.execute_sql = AsyncMock(return_value={
            "preview_rows": [{"null_count": 0}],
            "row_count": 1
        })
        
        result = await validation_engine.validate_query(
            sql="SELECT * FROM transactions",
            dataset="test_dataset",
            checks=["non_null_amount"]
        )
        
        assert "non_null_amount" in result
        assert result["non_null_amount"]["passed"] is True
    
    @pytest.mark.asyncio
    async def test_check_non_null_amounts(self, validation_engine, mock_data_engine):
        """Test null amount checking"""
        # Mock no null amounts
        mock_data_engine.execute_sql = AsyncMock(return_value={
            "preview_rows": [{"null_count": 0}],
            "row_count": 1
        })
        
        result = await validation_engine._check_non_null_amounts(
            "SELECT * FROM transactions",
            "test_dataset"
        )
        
        assert result["passed"] is True
        assert "No null amounts found" in result["detail"]
    
    @pytest.mark.asyncio
    async def test_check_non_null_amounts_with_nulls(self, validation_engine, mock_data_engine):
        """Test null amount checking with nulls found"""
        # Mock null amounts found
        mock_data_engine.execute_sql = AsyncMock(return_value={
            "preview_rows": [{"null_count": 5}],
            "row_count": 1
        })
        
        result = await validation_engine._check_non_null_amounts(
            "SELECT * FROM transactions",
            "test_dataset"
        )
        
        assert result["passed"] is False
        assert "Found 5 null amounts" in result["detail"]
    
    @pytest.mark.asyncio
    async def test_check_sign_sanity(self, validation_engine, mock_data_engine):
        """Test sign sanity checking"""
        # Mock sign sanity check
        mock_data_engine.execute_sql = AsyncMock(return_value={
            "preview_rows": [{"negative_credits": 0, "positive_debits": 0}],
            "row_count": 1
        })
        
        result = await validation_engine._check_sign_sanity(
            "SELECT * FROM transactions",
            "test_dataset"
        )
        
        assert result["passed"] is True
        assert "Sign sanity check passed" in result["detail"]
    
    @pytest.mark.asyncio
    async def test_check_sign_sanity_with_issues(self, validation_engine, mock_data_engine):
        """Test sign sanity checking with issues"""
        # Mock sign sanity issues
        mock_data_engine.execute_sql = AsyncMock(return_value={
            "preview_rows": [{"negative_credits": 2, "positive_debits": 1}],
            "row_count": 1
        })
        
        result = await validation_engine._check_sign_sanity(
            "SELECT * FROM transactions",
            "test_dataset"
        )
        
        assert result["passed"] is False
        assert "2 negative credits" in result["detail"]
        assert "1 positive debits" in result["detail"]
    
    @pytest.mark.asyncio
    async def test_check_date_range(self, validation_engine, mock_data_engine):
        """Test date range checking"""
        # Mock date range check
        mock_data_engine.execute_sql = AsyncMock(return_value={
            "preview_rows": [{
                "min_date": "2024-01-01",
                "max_date": "2024-12-31",
                "unique_dates": 365
            }],
            "row_count": 1
        })
        
        result = await validation_engine._check_date_range(
            "SELECT * FROM transactions",
            "test_dataset"
        )
        
        assert result["passed"] is True
        assert "2024-01-01" in result["detail"]
        assert "2024-12-31" in result["detail"]
        assert "365 unique dates" in result["detail"]
    
    @pytest.mark.asyncio
    async def test_check_outliers(self, validation_engine, mock_data_engine):
        """Test outlier detection"""
        # Mock outlier check
        mock_data_engine.execute_sql = AsyncMock(return_value={
            "preview_rows": [{"outlier_count": 5}],
            "row_count": 1
        })
        
        result = await validation_engine._check_outliers(
            "SELECT * FROM transactions",
            "test_dataset"
        )
        
        assert result["passed"] is True  # 5 outliers < 100 threshold
        assert "Found 5 outliers" in result["detail"]
    
    @pytest.mark.asyncio
    async def test_validate_financial_correctness(self, validation_engine, mock_data_engine):
        """Test comprehensive financial validation"""
        # Mock all checks passing
        mock_data_engine.execute_sql = AsyncMock(return_value={
            "preview_rows": [
                {"null_count": 0},
                {"negative_credits": 0, "positive_debits": 0},
                {"min_date": "2024-01-01", "max_date": "2024-12-31", "unique_dates": 365},
                {"outlier_count": 5}
            ],
            "row_count": 1
        })
        
        result = await validation_engine.validate_financial_correctness(
            sql="SELECT * FROM transactions",
            dataset="test_dataset"
        )
        
        assert result["confidence"] == 1.0  # All checks passed
        assert result["passed"] == 4
        assert result["total"] == 4
        assert len(result["checks"]) == 4

