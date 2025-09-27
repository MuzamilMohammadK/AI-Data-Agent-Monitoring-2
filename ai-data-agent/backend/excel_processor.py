import pandas as pd
import uuid
import numpy as np
from datetime import datetime
from database import get_db_engine, create_table_from_df

def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Advanced data cleaning for dirty/inconsistent data."""
    # Drop completely empty rows and columns
    df = df.dropna(how='all').dropna(axis=1, how='all')

    # Handle unnamed columns
    df.columns = [col if not str(col).startswith('Unnamed:') else f'Column_{i}' for i, col in enumerate(df.columns)]

    # Remove duplicate rows
    df = df.drop_duplicates()

    # Fill NaNs intelligently
    for col in df.columns:
        if df[col].dtype == 'object':
            # For strings, fill with empty or mode if mostly consistent
            mode_val = df[col].mode()
            if not mode_val.empty and df[col].isna().sum() < len(df) * 0.5:
                df[col] = df[col].fillna(mode_val[0])
            else:
                df[col] = df[col].fillna('')
        elif pd.api.types.is_numeric_dtype(df[col]):
            # For numbers, fill with median if not too many NaNs
            if df[col].isna().sum() < len(df) * 0.5:
                df[col] = df[col].fillna(df[col].median())
            else:
                df[col] = df[col].fillna(0)
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            # For dates, fill with earliest or leave as NaT
            df[col] = df[col].fillna(pd.Timestamp.min)

    # Convert date-like strings to datetime
    for col in df.columns:
        if df[col].dtype == 'object':
            try:
                # Try to parse dates
                parsed_dates = pd.to_datetime(df[col], errors='coerce')
                if parsed_dates.notna().sum() > len(df) * 0.8:  # If most can be parsed
                    df[col] = parsed_dates
            except:
                pass

    # Infer and convert types
    df = df.convert_dtypes()

    # Handle mixed types by converting to string if inconsistent
    for col in df.columns:
        if df[col].dtype == 'object':
            # Check if column has mixed types
            types = df[col].apply(type).unique()
            if len(types) > 2:  # More than str and nan
                df[col] = df[col].astype(str)

    return df

def process_excel(file_path: str) -> str:
    """Process Excel file with advanced cleaning, create DB tables, return session_id."""
    session_id = str(uuid.uuid4())
    engine = get_db_engine(session_id)

    # Read all sheets
    xls = pd.ExcelFile(file_path)
    for sheet_name in xls.sheet_names:
        df = pd.read_excel(xls, sheet_name=sheet_name, header=0)  # Assume first row is header

        # Advanced cleaning
        df = clean_dataframe(df)

        # Create table
        table_name = sheet_name.replace(' ', '_').replace('-', '_').lower()
        if not table_name:
            table_name = f'sheet_{xls.sheet_names.index(sheet_name)}'
        create_table_from_df(engine, df, table_name)

    return session_id
