"""
Chart generation service
"""
import os
import base64
from typing import Dict, List, Any, Optional
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime
import io


class ChartEngine:
    """Chart generation engine"""
    
    def __init__(self):
        self.output_dir = "data/charts"
        os.makedirs(self.output_dir, exist_ok=True)
    
    async def create_chart(
        self,
        kind: str,
        data: List[Dict[str, Any]],
        x: str,
        y: str,
        groupby: Optional[str] = None
    ) -> str:
        """Create chart from data"""
        try:
            # Convert data to DataFrame
            df = pd.DataFrame(data)
            
            if df.empty:
                raise ValueError("No data to chart")
            
            # Generate unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"chart_{timestamp}.png"
            filepath = os.path.join(self.output_dir, filename)
            
            # Create chart based on type
            if kind == "line":
                await self._create_line_chart(df, x, y, groupby, filepath)
            elif kind == "bar":
                await self._create_bar_chart(df, x, y, groupby, filepath)
            elif kind == "area":
                await self._create_area_chart(df, x, y, groupby, filepath)
            elif kind == "scatter":
                await self._create_scatter_chart(df, x, y, groupby, filepath)
            else:
                raise ValueError(f"Unsupported chart type: {kind}")
            
            return filepath
            
        except Exception as e:
            raise RuntimeError(f"Chart creation failed: {e}")
    
    async def _create_line_chart(
        self, 
        df: pd.DataFrame, 
        x: str, 
        y: str, 
        groupby: Optional[str], 
        filepath: str
    ):
        """Create line chart"""
        plt.figure(figsize=(12, 6))
        
        if groupby and groupby in df.columns:
            # Grouped line chart
            for group in df[groupby].unique():
                group_data = df[df[groupby] == group]
                plt.plot(group_data[x], group_data[y], label=group, marker='o')
            plt.legend()
        else:
            # Simple line chart
            plt.plot(df[x], df[y], marker='o')
        
        plt.xlabel(x)
        plt.ylabel(y)
        plt.title(f"{y} by {x}")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
    
    async def _create_bar_chart(
        self, 
        df: pd.DataFrame, 
        x: str, 
        y: str, 
        groupby: Optional[str], 
        filepath: str
    ):
        """Create bar chart"""
        plt.figure(figsize=(12, 6))
        
        if groupby and groupby in df.columns:
            # Grouped bar chart
            pivot_df = df.pivot_table(index=x, columns=groupby, values=y, aggfunc='sum')
            pivot_df.plot(kind='bar', ax=plt.gca())
            plt.legend(title=groupby)
        else:
            # Simple bar chart
            plt.bar(df[x], df[y])
        
        plt.xlabel(x)
        plt.ylabel(y)
        plt.title(f"{y} by {x}")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
    
    async def _create_area_chart(
        self, 
        df: pd.DataFrame, 
        x: str, 
        y: str, 
        groupby: Optional[str], 
        filepath: str
    ):
        """Create area chart"""
        plt.figure(figsize=(12, 6))
        
        if groupby and groupby in df.columns:
            # Stacked area chart
            pivot_df = df.pivot_table(index=x, columns=groupby, values=y, aggfunc='sum')
            pivot_df.plot(kind='area', stacked=True, ax=plt.gca())
            plt.legend(title=groupby)
        else:
            # Simple area chart
            plt.fill_between(df[x], df[y], alpha=0.7)
        
        plt.xlabel(x)
        plt.ylabel(y)
        plt.title(f"{y} by {x}")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
    
    async def _create_scatter_chart(
        self, 
        df: pd.DataFrame, 
        x: str, 
        y: str, 
        groupby: Optional[str], 
        filepath: str
    ):
        """Create scatter chart"""
        plt.figure(figsize=(12, 6))
        
        if groupby and groupby in df.columns:
            # Grouped scatter chart
            for group in df[groupby].unique():
                group_data = df[df[groupby] == group]
                plt.scatter(group_data[x], group_data[y], label=group, alpha=0.7)
            plt.legend()
        else:
            # Simple scatter chart
            plt.scatter(df[x], df[y], alpha=0.7)
        
        plt.xlabel(x)
        plt.ylabel(y)
        plt.title(f"{y} vs {x}")
        plt.tight_layout()
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
    
    def chart_to_base64(self, filepath: str) -> str:
        """Convert chart file to base64 string"""
        try:
            with open(filepath, 'rb') as f:
                image_data = f.read()
            return base64.b64encode(image_data).decode('utf-8')
        except Exception as e:
            raise RuntimeError(f"Failed to convert chart to base64: {e}")
    
    def cleanup_old_charts(self, max_age_hours: int = 24):
        """Clean up old chart files"""
        try:
            current_time = datetime.now()
            for filename in os.listdir(self.output_dir):
                if filename.startswith('chart_') and filename.endswith('.png'):
                    filepath = os.path.join(self.output_dir, filename)
                    file_time = datetime.fromtimestamp(os.path.getmtime(filepath))
                    
                    if (current_time - file_time).total_seconds() > max_age_hours * 3600:
                        os.remove(filepath)
        except Exception as e:
            # Don't raise on cleanup failures
            pass
