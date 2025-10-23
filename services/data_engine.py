"""
Data engine for CSV ingestion and SQL execution
"""
import os
import json
import asyncio
from datetime import datetime
from typing import Dict, List, Any, Optional, Union
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import duckdb
from io import StringIO, BytesIO

from .models.config import Config


class DataEngine:
    """Data engine for CSV processing and SQL execution"""
    
    def __init__(self, config: Config):
        self.config = config
        self.data_dir = "data"
        self.connections: Dict[str, duckdb.DuckDBPyConnection] = {}
        os.makedirs(self.data_dir, exist_ok=True)
    
    async def ingest_csv(
        self, 
        content: bytes, 
        filename: str, 
        dataset_name: str
    ) -> Dict[str, Any]:
        """Ingest CSV content and create dataset"""
        try:
            # Read CSV into pandas
            df = pd.read_csv(BytesIO(content))
            
            # Detect and normalize columns
            detected_info = self._detect_columns(df)
            
            # Create DuckDB connection for this dataset
            db_path = os.path.join(self.data_dir, f"{dataset_name}.duckdb")
            conn = duckdb.connect(db_path)
            self.connections[dataset_name] = conn
            
            # Convert to Arrow and load into DuckDB
            arrow_table = pa.Table.from_pandas(df)
            conn.register("main_table", arrow_table)
            
            # Create persistent table
            conn.execute(f"CREATE TABLE IF NOT EXISTS {dataset_name} AS SELECT * FROM main_table")
            
            # Generate profile
            profile = await self._generate_profile(conn, dataset_name, df)
            
            # Save profile
            profile_path = os.path.join(self.data_dir, f"{dataset_name}.profile.json")
            with open(profile_path, 'w') as f:
                json.dump(profile, f, indent=2, default=str)
            
            return {
                "dataset": dataset_name,
                "row_count": len(df),
                "columns": list(df.columns),
                "detected_money_cols": detected_info["money_cols"],
                "date_cols": detected_info["date_cols"],
                "profile": profile
            }
            
        except Exception as e:
            raise RuntimeError(f"CSV ingestion failed: {e}")
    
    def _detect_columns(self, df: pd.DataFrame) -> Dict[str, List[str]]:
        """Detect money and date columns"""
        money_cols = []
        date_cols = []
        
        for col in df.columns:
            col_lower = col.lower()
            
            # Detect money columns
            if any(keyword in col_lower for keyword in ['amount', 'value', 'price', 'cost', 'balance']):
                money_cols.append(col)
            
            # Detect date columns
            if any(keyword in col_lower for keyword in ['date', 'time', 'created', 'posted', 'value_date']):
                date_cols.append(col)
        
        return {
            "money_cols": money_cols,
            "date_cols": date_cols
        }
    
    async def _generate_profile(self, conn: duckdb.DuckDBPyConnection, dataset_name: str, df: pd.DataFrame) -> Dict[str, Any]:
        """Generate dataset profile"""
        profile = {
            "dataset": dataset_name,
            "row_count": len(df),
            "columns": {},
            "generated_at": datetime.now().isoformat()
        }
        
        for col in df.columns:
            col_info = {
                "dtype": str(df[col].dtype),
                "null_count": int(df[col].isnull().sum()),
                "unique_count": int(df[col].nunique())
            }
            
            # Add statistics for numeric columns
            if pd.api.types.is_numeric_dtype(df[col]):
                col_info.update({
                    "min": float(df[col].min()) if not df[col].isnull().all() else None,
                    "max": float(df[col].max()) if not df[col].isnull().all() else None,
                    "mean": float(df[col].mean()) if not df[col].isnull().all() else None,
                    "std": float(df[col].std()) if not df[col].isnull().all() else None
                })
            
            # Add date range for date columns
            if pd.api.types.is_datetime64_any_dtype(df[col]) or 'date' in col.lower():
                try:
                    date_series = pd.to_datetime(df[col], errors='coerce')
                    if not date_series.isnull().all():
                        col_info.update({
                            "min_date": date_series.min().isoformat(),
                            "max_date": date_series.max().isoformat()
                        })
                except:
                    pass
            
            profile["columns"][col] = col_info
        
        return profile
    
    async def list_datasets(self) -> List[Dict[str, Any]]:
        """List all available datasets"""
        datasets = []
        
        for filename in os.listdir(self.data_dir):
            if filename.endswith('.duckdb'):
                dataset_name = filename[:-7]  # Remove .duckdb extension
                profile_path = os.path.join(self.data_dir, f"{dataset_name}.profile.json")
                
                # Get basic info
                db_path = os.path.join(self.data_dir, filename)
                conn = duckdb.connect(db_path)
                
                try:
                    result = conn.execute(f"SELECT COUNT(*) as count FROM {dataset_name}").fetchone()
                    row_count = result[0] if result else 0
                    
                    # Get column info
                    columns = conn.execute(f"DESCRIBE {dataset_name}").fetchall()
                    column_names = [col[0] for col in columns]
                    
                    # Get last modified time
                    stat = os.stat(db_path)
                    last_modified = datetime.fromtimestamp(stat.st_mtime).isoformat()
                    
                    datasets.append({
                        "name": dataset_name,
                        "row_count": row_count,
                        "last_modified": last_modified,
                        "columns": column_names
                    })
                    
                finally:
                    conn.close()
        
        return datasets
    
    async def execute_sql(
        self, 
        sql: str, 
        dataset_name: str, 
        limit: Optional[int] = None
    ) -> Dict[str, Any]:
        """Execute SQL query on dataset"""
        try:
            # Validate SQL (basic security check)
            self._validate_sql(sql)
            
            # Get or create connection
            if dataset_name not in self.connections:
                db_path = os.path.join(self.data_dir, f"{dataset_name}.duckdb")
                if not os.path.exists(db_path):
                    raise ValueError(f"Dataset {dataset_name} not found")
                self.connections[dataset_name] = duckdb.connect(db_path)
            
            conn = self.connections[dataset_name]
            
            # Add limit if specified
            if limit and "LIMIT" not in sql.upper():
                sql = f"{sql} LIMIT {limit}"
            
            # Execute query
            result = conn.execute(sql).fetchall()
            columns = [desc[0] for desc in conn.description]
            
            # Convert to list of dicts
            preview_rows = [dict(zip(columns, row)) for row in result]
            
            # Get total count (approximate for performance)
            count_sql = f"SELECT COUNT(*) FROM ({sql.replace('LIMIT', 'LIMIT 1000000')})"
            try:
                count_result = conn.execute(count_sql).fetchone()
                row_count = count_result[0] if count_result else len(result)
            except:
                row_count = len(result)
            
            return {
                "preview_rows": preview_rows,
                "row_count": row_count,
                "columns": columns,
                "sql": sql
            }
            
        except Exception as e:
            raise RuntimeError(f"SQL execution failed: {e}")
    
    def _validate_sql(self, sql: str):
        """Validate SQL for security"""
        sql_upper = sql.upper().strip()
        
        # Check for allowed operations only
        allowed_keywords = [
            'SELECT', 'FROM', 'WHERE', 'GROUP BY', 'HAVING', 
            'ORDER BY', 'LIMIT', 'WITH', 'JOIN', 'ON', 'AND', 
            'OR', 'CASE', 'WHEN', 'THEN', 'ELSE', 'END'
        ]
        
        # Check for forbidden operations
        forbidden_keywords = [
            'DROP', 'DELETE', 'INSERT', 'UPDATE', 'ALTER', 
            'CREATE', 'TRUNCATE', 'EXEC', 'EXECUTE'
        ]
        
        for keyword in forbidden_keywords:
            if keyword in sql_upper:
                raise ValueError(f"Forbidden SQL operation: {keyword}")
        
        # Must start with SELECT
        if not sql_upper.startswith('SELECT'):
            raise ValueError("SQL must start with SELECT")
    
    async def get_schema(self, dataset_name: str) -> Dict[str, Any]:
        """Get dataset schema information"""
        if dataset_name not in self.connections:
            db_path = os.path.join(self.data_dir, f"{dataset_name}.duckdb")
            if not os.path.exists(db_path):
                raise ValueError(f"Dataset {dataset_name} not found")
            self.connections[dataset_name] = duckdb.connect(db_path)
        
        conn = self.connections[dataset_name]
        
        # Get table schema
        schema_info = conn.execute(f"DESCRIBE {dataset_name}").fetchall()
        
        columns = []
        for col_info in schema_info:
            columns.append({
                "name": col_info[0],
                "type": col_info[1],
                "null": col_info[2] == "YES",
                "key": col_info[3] if len(col_info) > 3 else "",
                "default": col_info[4] if len(col_info) > 4 else None
            })
        
        return {
            "dataset": dataset_name,
            "columns": columns
        }
    
    async def close(self):
        """Close all database connections"""
        for conn in self.connections.values():
            conn.close()
        self.connections.clear()


