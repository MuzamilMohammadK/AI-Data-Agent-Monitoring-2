from sqlalchemy import create_engine, MetaData, Table, Column, String, Float, Integer, DateTime, inspect
from sqlalchemy.orm import sessionmaker
import os

def get_db_engine(session_id: str):
    """Create SQLite engine for a session."""
    db_path = f"data/data_{session_id}.db"
    os.makedirs("data", exist_ok=True)
    return create_engine(f"sqlite:///{db_path}")

def create_table_from_df(engine, df, table_name):
    """Create SQL table from pandas DataFrame."""
    df.to_sql(table_name, engine, if_exists='replace', index=False)

def get_table_schema(engine, table_name):
    """Get schema info for a table."""
    inspector = inspect(engine)
    columns = inspector.get_columns(table_name)
    return {col['name']: str(col['type']) for col in columns}

def get_all_tables(engine):
    """Get list of all tables in DB."""
    inspector = inspect(engine)
    return inspector.get_table_names()
