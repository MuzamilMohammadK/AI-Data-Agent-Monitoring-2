import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import base64
from io import BytesIO
from openai import OpenAI
from database import get_db_engine, get_all_tables, get_table_schema
from dotenv import load_dotenv
import httpx

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    client = None
else:
    try:
        client = OpenAI(api_key=api_key)
    except Exception as e:
        print(f"Error initializing OpenAI client: {e}")
        client = None

def get_db_schema(engine):
    """Get full DB schema as string."""
    tables = get_all_tables(engine)
    schema = ""
    for table in tables:
        schema += f"Table: {table}\n"
        cols = get_table_schema(engine, table)
        for col, typ in cols.items():
            schema += f"  {col}: {typ}\n"
        schema += "\n"
    return schema

def generate_sql_query(question: str, engine) -> str:
    """Generate SQL using OpenAI or fallback logic."""
    schema_str = get_db_schema(engine)
    if not schema_str:
        return "SELECT 'No data available' AS message;"

    if client:
        prompt = f"""
You are an expert SQL query generator. Given the database schema below and a user's question, generate a valid SQLite SQL query that answers the question.

Schema:
{schema_str}

Question: {question}

Instructions:
- Use only tables and columns from the schema.
- If the question is vague, make reasonable assumptions.
- Return only the SQL query, no explanations.
- If no relevant data, return a simple SELECT message.
- Handle multiple tables if needed with JOINs.
- Use appropriate aggregations (SUM, COUNT, AVG, etc.) when asked.
"""

        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=200,
                temperature=0
            )
            sql = response.choices[0].message.content.strip()
            # Ensure it ends with semicolon
            if not sql.endswith(';'):
                sql += ';'
            return sql
        except Exception as e:
            pass  # Fall through to fallback

    import string

    # Fallback: Simple keyword-based SQL generation
    tables = get_all_tables(engine)
    if not tables:
        return "SELECT 'No data available' AS message;"
    table = tables[0]
    schema = get_table_schema(engine, table)
    columns = list(schema.keys())

    question_lower = question.lower()
    operations = {'total': 'SUM', 'sum': 'SUM', 'count': 'COUNT', 'average': 'AVG', 'avg': 'AVG', 'max': 'MAX', 'min': 'MIN'}

    op = None
    for key, val in operations.items():
        if key in question_lower:
            op = val
            break

    col = None
    for word in question_lower.split():
        clean_word = word.strip(string.punctuation).strip()
        if clean_word:
            for c in columns:
                if clean_word in c.lower():
                    col = c
                    break
        if col:
            break

    if not col and op in ['SUM', 'AVG', 'MAX', 'MIN']:
        numeric_cols = [c for c, t in schema.items() if 'int' in t.lower() or 'float' in t.lower()]
        col = numeric_cols[0] if numeric_cols else None

    if op == 'COUNT':
        sql = f"SELECT COUNT(*) AS count FROM {table};"
    elif op and col:
        sql = f"SELECT {op}({col}) AS {op.lower()}_{col.lower()} FROM {table};"
    else:
        sql = f"SELECT * FROM {table} LIMIT 10;"

    return sql

def execute_query(sql: str, engine):
    """Execute SQL and return results as DF."""
    return pd.read_sql(sql, engine)

def generate_chart(df: pd.DataFrame, question: str) -> str:
    """Generate interactive Plotly chart as base64 HTML."""
    if df.empty:
        return None

    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object', 'string']).columns.tolist()

    try:
        fig = None
        question_lower = question.lower()

        # Check for monthly columns (JAN, FEB, etc.)
        month_cols = [col for col in df.columns if col.upper() in ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']]
        if len(month_cols) >= 3 and len(df) <= 20:  # Assume time series if many months and few rows
            # Melt to long format for line chart
            id_vars = [col for col in df.columns if col not in month_cols]
            if id_vars:
                df_long = df.melt(id_vars=id_vars, value_vars=month_cols, var_name='Month', value_name='Value')
                fig = px.line(df_long, x='Month', y='Value', color=id_vars[0] if len(id_vars) == 1 else None, title=f"Trend: {question}")
            else:
                # If no id, sum across months
                monthly_totals = df[month_cols].sum()
                fig = px.line(x=month_cols, y=monthly_totals, title=f"Trend: {question}")

        elif len(numeric_cols) >= 2 and ('compare' in question_lower or 'vs' in question_lower):
            # Bar chart for comparison
            x_col = categorical_cols[0] if categorical_cols else df.columns[0]
            y_col = numeric_cols[0]
            fig = px.bar(df, x=x_col, y=y_col, title=f"Comparison: {question}")
        elif len(numeric_cols) >= 1 and ('trend' in question_lower or 'over time' in question_lower):
            # Line chart for trends
            date_cols = [col for col in df.columns if pd.api.types.is_datetime64_any_dtype(df[col])]
            x_col = date_cols[0] if date_cols else df.index.name or df.columns[0]
            y_col = numeric_cols[0]
            fig = px.line(df, x=x_col, y=y_col, title=f"Trend: {question}")
        elif len(numeric_cols) >= 1 and len(df) <= 10 and ('distribution' in question_lower or 'pie' in question_lower):
            # Pie chart for small datasets
            labels = categorical_cols[0] if categorical_cols else df.index.astype(str)
            values = numeric_cols[0]
            fig = px.pie(df, names=labels, values=values, title=f"Distribution: {question}")
        elif len(numeric_cols) >= 2 and 'correlation' in question_lower:
            # Scatter plot for correlations
            x_col = numeric_cols[0]
            y_col = numeric_cols[1]
            fig = px.scatter(df, x=x_col, y=y_col, title=f"Correlation: {question}")
        elif len(numeric_cols) == 1 and 'distribution' in question_lower:
            # Histogram for single numeric
            fig = px.histogram(df, x=numeric_cols[0], title=f"Distribution: {question}")
        elif len(numeric_cols) >= 1 and len(df) <= 20:
            # Default bar chart for small datasets
            x_col = categorical_cols[0] if categorical_cols else df.columns[0]
            y_col = numeric_cols[0]
            fig = px.bar(df, x=x_col, y=y_col, title=f"Data Visualization: {question}")
        else:
            # For larger datasets, try to aggregate
            if len(df) > 20 and numeric_cols:
                agg_df = df[numeric_cols].describe().T.reset_index()
                fig = px.bar(agg_df, x='index', y='mean', title=f"Summary Statistics: {question}")

        if fig:
            # Convert to HTML and encode
            html_str = fig.to_html(include_plotlyjs='cdn', full_html=False)
            html_base64 = base64.b64encode(html_str.encode('utf-8')).decode('utf-8')
            return f"data:text/html;base64,{html_base64}"
    except Exception as e:
        pass
    return None

def generate_answer(question: str, df: pd.DataFrame, sql: str) -> str:
    """Generate natural language answer using OpenAI or fallback."""
    if df.empty:
        return "No data found for your question."

    if client:
        data_summary = df.describe(include='all').to_string() if len(df) > 0 else "No data"
        prompt = f"""
Based on the SQL query: {sql}
And the results (summary): {data_summary}

User question: {question}

Provide a concise, natural language answer to the user's question based on the data. Be helpful and explain key insights.
"""

        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=150,
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            pass  # Fall through to fallback

    # Fallback: Simple answer generation
    sql_upper = sql.upper()
    if 'SUM(' in sql_upper and len(df) == 1 and len(df.columns) == 1:
        val = df.iloc[0, 0]
        col = sql.split('SUM(')[1].split(')')[0]
        return f"The total {col} is {val}."
    elif 'COUNT(' in sql_upper and len(df) == 1 and len(df.columns) == 1:
        val = df.iloc[0, 0]
        return f"There are {val} records."
    elif 'AVG(' in sql_upper and len(df) == 1 and len(df.columns) == 1:
        val = df.iloc[0, 0]
        col = sql.split('AVG(')[1].split(')')[0]
        return f"The average {col} is {val}."
    elif 'MAX(' in sql_upper and len(df) == 1 and len(df.columns) == 1:
        val = df.iloc[0, 0]
        col = sql.split('MAX(')[1].split(')')[0]
        return f"The maximum {col} is {val}."
    elif 'MIN(' in sql_upper and len(df) == 1 and len(df.columns) == 1:
        val = df.iloc[0, 0]
        col = sql.split('MIN(')[1].split(')')[0]
        return f"The minimum {col} is {val}."
    else:
        return f"Here is the data: {len(df)} rows returned. Key columns: {', '.join(df.columns.tolist())}"

def process_query(question: str, session_id: str):
    """Full query processing."""
    engine = get_db_engine(session_id)
    sql = generate_sql_query(question, engine)
    df = execute_query(sql, engine)
    chart = generate_chart(df, question)
    answer = generate_answer(question, df, sql)
    return {
        "sql": sql,
        "data": df.to_dict(orient='records'),
        "chart": chart,
        "answer": answer
    }
