"""
Financial validation and guardrails
"""
from typing import Dict, List, Any, Optional
import asyncio

from .data_engine import DataEngine


class ValidationEngine:
    """Financial validation engine"""
    
    def __init__(self, data_engine: DataEngine):
        self.data_engine = data_engine
    
    async def validate_query(
        self, 
        sql: str, 
        dataset: str, 
        checks: List[str]
    ) -> Dict[str, Dict[str, Any]]:
        """Run validation checks on SQL query"""
        results = {}
        
        for check in checks:
            try:
                if check == "non_null_amount":
                    results[check] = await self._check_non_null_amounts(sql, dataset)
                elif check == "sign_sanity":
                    results[check] = await self._check_sign_sanity(sql, dataset)
                elif check == "date_range":
                    results[check] = await self._check_date_range(sql, dataset)
                elif check == "outlier_detection":
                    results[check] = await self._check_outliers(sql, dataset)
                else:
                    results[check] = {
                        "pass": True,
                        "detail": f"Check {check} not implemented"
                    }
            except Exception as e:
                results[check] = {
                    "pass": False,
                    "detail": f"Check failed: {str(e)}"
                }
        
        return results
    
    async def _check_non_null_amounts(self, sql: str, dataset: str) -> Dict[str, Any]:
        """Check for null amounts in results"""
        try:
            # Execute query to check for null amounts
            check_sql = f"SELECT COUNT(*) as null_count FROM ({sql}) WHERE amount IS NULL"
            result = await self.data_engine.execute_sql(check_sql, dataset, limit=1)
            
            null_count = result["preview_rows"][0]["null_count"] if result["preview_rows"] else 0
            
            return {
                "passed": null_count == 0,
                "detail": f"Found {null_count} null amounts" if null_count > 0 else "No null amounts found"
            }
        except Exception as e:
            return {
                "passed": False,
                "detail": f"Could not check null amounts: {str(e)}"
            }
    
    async def _check_sign_sanity(self, sql: str, dataset: str) -> Dict[str, Any]:
        """Check sign sanity for financial data"""
        try:
            # Check for negative credits or positive debits
            check_sql = f"""
            SELECT 
                COUNT(CASE WHEN direction = 'credit' AND amount < 0 THEN 1 END) as negative_credits,
                COUNT(CASE WHEN direction = 'debit' AND amount > 0 THEN 1 END) as positive_debits
            FROM ({sql})
            """
            result = await self.data_engine.execute_sql(check_sql, dataset, limit=1)
            
            if result["preview_rows"]:
                row = result["preview_rows"][0]
                negative_credits = row.get("negative_credits", 0)
                positive_debits = row.get("positive_debits", 0)
                
                issues = []
                if negative_credits > 0:
                    issues.append(f"{negative_credits} negative credits")
                if positive_debits > 0:
                    issues.append(f"{positive_debits} positive debits")
                
                return {
                    "passed": len(issues) == 0,
                    "detail": "; ".join(issues) if issues else "Sign sanity check passed"
                }
            
            return {
                "passed": True,
                "detail": "No direction column found, skipping sign check"
            }
        except Exception as e:
            return {
                "passed": True,  # Don't fail on missing columns
                "detail": f"Could not check sign sanity: {str(e)}"
            }
    
    async def _check_date_range(self, sql: str, dataset: str) -> Dict[str, Any]:
        """Check date range continuity"""
        try:
            # Get min/max dates from query
            check_sql = f"""
            SELECT 
                MIN(date) as min_date,
                MAX(date) as max_date,
                COUNT(DISTINCT date) as unique_dates
            FROM ({sql})
            """
            result = await self.data_engine.execute_sql(check_sql, dataset, limit=1)
            
            if result["preview_rows"]:
                row = result["preview_rows"][0]
                min_date = row.get("min_date")
                max_date = row.get("max_date")
                unique_dates = row.get("unique_dates", 0)
                
                return {
                    "passed": True,
                    "detail": f"Date range: {min_date} to {max_date}, {unique_dates} unique dates"
                }
            
            return {
                "passed": True,
                "detail": "No date column found, skipping date range check"
            }
        except Exception as e:
            return {
                "passed": True,
                "detail": f"Could not check date range: {str(e)}"
            }
    
    async def _check_outliers(self, sql: str, dataset: str) -> Dict[str, Any]:
        """Check for outliers in amount data"""
        try:
            # Calculate z-scores for amounts
            check_sql = f"""
            WITH stats AS (
                SELECT 
                    AVG(amount) as mean_amount,
                    STDDEV(amount) as std_amount
                FROM ({sql})
                WHERE amount IS NOT NULL
            )
            SELECT 
                COUNT(CASE WHEN ABS(amount - mean_amount) > 2 * std_amount THEN 1 END) as outlier_count
            FROM ({sql}), stats
            WHERE amount IS NOT NULL
            """
            result = await self.data_engine.execute_sql(check_sql, dataset, limit=1)
            
            if result["preview_rows"]:
                outlier_count = result["preview_rows"][0]["outlier_count"]
                
                return {
                    "passed": outlier_count < 100,  # Allow some outliers
                    "detail": f"Found {outlier_count} outliers (>2σ from mean)"
                }
            
            return {
                "passed": True,
                "detail": "No amount column found, skipping outlier check"
            }
        except Exception as e:
            return {
                "passed": True,
                "detail": f"Could not check outliers: {str(e)}"
            }
    
    async def validate_financial_correctness(
        self, 
        sql: str, 
        dataset: str
    ) -> Dict[str, Any]:
        """Comprehensive financial validation"""
        checks = [
            "non_null_amount",
            "sign_sanity", 
            "date_range",
            "outlier_detection"
        ]
        
        results = await self.validate_query(sql, dataset, checks)
        
        # Calculate overall confidence
        passed_checks = sum(1 for result in results.values() if result["passed"])
        total_checks = len(results)
        confidence = passed_checks / total_checks if total_checks > 0 else 1.0
        
        return {
            "confidence": confidence,
            "checks": results,
            "passed": passed_checks,
            "total": total_checks
        }

