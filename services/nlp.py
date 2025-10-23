"""
NLP prompt templates and tool calling logic
"""
from typing import Dict, List, Any, Optional


class PromptTemplates:
    """Prompt templates for the financial AI agent"""
    
    def get_planning_prompt(
        self, 
        question: str, 
        dataset: str, 
        schema: Dict[str, Any], 
        role_mode: str
    ) -> str:
        """Generate planning prompt"""
        columns_info = "\n".join([
            f"- {col['name']}: {col['type']}" 
            for col in schema.get("columns", [])
        ])
        
        return f"""You are a financial data analyst agent. You must create a structured plan to answer the user's question.

Dataset: {dataset}
Available columns:
{columns_info}

User Question: {question}
Role Mode: {role_mode}

Create a JSON plan with the following structure:
{{
    "intent": "Clear description of what the user wants to know",
    "entities": ["key entities mentioned in the question"],
    "constraints": {{"time_range": "...", "filters": "...", "grouping": "..."}},
    "tool_calls": [
        {{
            "tool": "build_sql",
            "input": {{
                "intent": "SQL intent based on question",
                "entities": ["relevant entities"],
                "constraints": {{"additional constraints"}}
            }}
        }},
        {{
            "tool": "run_sql", 
            "input": {{
                "sql": "",
                "dataset": "{dataset}"
            }}
        }}
    ],
    "expected_output": "Description of expected results"
}}

Focus on:
- Financial metrics (amounts, dates, categories)
- Proper SQL generation for DuckDB
- Only use SELECT statements (no DDL/DML)
- Consider time ranges and aggregations
- Think about data validation needs

Respond with valid JSON only."""

    def get_plan_schema(self) -> Dict[str, Any]:
        """Get JSON schema for plan generation"""
        return {
            "type": "object",
            "properties": {
                "intent": {"type": "string"},
                "entities": {"type": "array", "items": {"type": "string"}},
                "constraints": {"type": "object"},
                "tool_calls": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "tool": {"type": "string"},
                            "input": {"type": "object"}
                        }
                    }
                },
                "expected_output": {"type": "string"}
            },
            "required": ["intent", "entities", "constraints", "tool_calls", "expected_output"]
        }
    
    def get_answer_prompt(
        self,
        question: str,
        sql: str,
        preview_rows: List[Dict[str, Any]],
        row_count: int,
        validations: Dict[str, Any]
    ) -> str:
        """Generate answer text prompt"""
        preview_text = ""
        if preview_rows:
            preview_text = "\nSample results:\n"
            for i, row in enumerate(preview_rows[:5]):  # Show first 5 rows
                preview_text += f"Row {i+1}: {row}\n"
        
        validation_text = ""
        if validations:
            validation_text = "\nValidation results:\n"
            for check, result in validations.items():
                status = "✓" if result["pass"] else "✗"
                validation_text += f"{status} {check}: {result['detail']}\n"
        
        return f"""You are a financial analyst. Provide a clear, professional answer to the user's question.

User Question: {question}

SQL Executed:
{sql}

Total Rows: {row_count}
{preview_text}
{validation_text}

Provide a comprehensive answer that:
1. Directly addresses the user's question
2. Highlights key findings and insights
3. Mentions any data quality issues found
4. Suggests follow-up questions if relevant
5. Uses professional financial terminology

Keep the response concise but informative. Focus on actionable insights."""

    def get_sql_generation_prompt(
        self,
        intent: str,
        entities: List[str],
        constraints: Dict[str, Any],
        schema: Dict[str, Any]
    ) -> str:
        """Generate SQL from natural language intent"""
        columns_info = "\n".join([
            f"- {col['name']}: {col['type']}" 
            for col in schema.get("columns", [])
        ])
        
        return f"""Generate a SQL query for DuckDB based on the financial analysis intent.

Intent: {intent}
Entities: {entities}
Constraints: {constraints}

Available columns:
{columns_info}

Requirements:
- Use only SELECT statements (no DDL/DML)
- Use proper DuckDB syntax
- Handle date filtering appropriately
- Use appropriate aggregations for financial data
- Include proper WHERE clauses for filtering
- Use LIMIT for large result sets
- Consider time-based grouping (monthly, quarterly, yearly)

Generate clean, efficient SQL that answers the intent."""

    def get_tool_calling_prompt(
        self,
        question: str,
        available_tools: List[Dict[str, str]],
        context: Dict[str, Any]
    ) -> str:
        """Generate tool calling prompt"""
        tools_info = "\n".join([
            f"- {tool['name']}: {tool['description']}"
            for tool in available_tools
        ])
        
        return f"""You are a financial data analyst agent. You must respond with valid JSON tool calls to answer the user's question.

Available tools:
{tools_info}

User Question: {question}
Context: {context}

You must:
1. Use the appropriate tools in sequence
2. Start with schema inference if needed
3. Build SQL based on the question
4. Execute the SQL
5. Validate results
6. Create charts if requested

Respond with a JSON array of tool calls:
[
    {{
        "tool": "tool_name",
        "input": {{"param": "value"}}
    }}
]

Only respond with valid JSON. Do not include any other text."""

    def get_validation_prompt(
        self,
        sql: str,
        results: Dict[str, Any],
        checks: List[str]
    ) -> str:
        """Generate validation prompt"""
        return f"""Validate the following SQL query results for financial correctness.

SQL: {sql}
Results: {results}
Checks to perform: {checks}

Validate:
1. No null amounts in financial data
2. Sign sanity (credits positive, debits negative)
3. Date range continuity
4. Outlier detection
5. Cross-query consistency

Provide validation results in JSON format:
{{
    "checks": {{
        "check_name": {{
            "pass": true/false,
            "detail": "explanation"
        }}
    }},
    "confidence": 0.0-1.0
}}"""

    def get_stop_sequences(self) -> List[str]:
        """Get stop sequences for text generation"""
        return [
            "\n\n",
            "---",
            "```",
            "User:",
            "Assistant:",
            "Human:",
            "AI:"
        ]


