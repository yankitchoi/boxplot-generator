import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple, Optional

def get_excel_sheets(file_path: str) -> List[str]:
    """Returns a list of sheet names in an Excel file."""
    try:
        xls = pd.ExcelFile(file_path)
        return xls.sheet_names
    except Exception:
        return []

def load_data(file_path: str, sheet_name: Optional[str] = None) -> pd.DataFrame:
    """Loads CSV or Excel data into a pandas DataFrame with robust encoding and delimiter detection."""
    if file_path.endswith(('.xls', '.xlsx')):
        actual_sheet = 0 if sheet_name is None else sheet_name
        return pd.read_excel(file_path, sheet_name=actual_sheet)
    
    # Common encodings to try
    encodings = ['utf-8', 'latin1', 'utf-16', 'cp1252']
    # Common separators to try
    separators = [',', ';', '\t', '|']
    
    for encoding in encodings:
        for sep in separators:
            try:
                # Read a few rows to verify if it has multiple columns and doesn't fail
                df = pd.read_csv(file_path, encoding=encoding, sep=sep, nrows=5)
                if df.shape[1] > 1 or sep == ',':
                    return pd.read_csv(file_path, encoding=encoding, sep=sep)
            except Exception:
                continue
                
    # Fallback to default pandas csv loader
    try:
        return pd.read_csv(file_path)
    except UnicodeDecodeError:
        return pd.read_csv(file_path, encoding='latin1')

def get_column_types(df: pd.DataFrame) -> Tuple[List[str], List[str]]:
    """
    Identifies numerical and categorical columns from the DataFrame.
    Returns:
        (numerical_columns, categorical_columns)
    """
    # Numerical columns are numeric types
    numerical_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    # Categorical columns are everything else
    categorical_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()
    
    # Also add numeric columns that have few unique values as potential grouping variables
    for col in df.columns:
        if col not in categorical_cols:
            # If a numeric column has less than 15 unique values, it can be a grouping column
            if df[col].nunique() < 15:
                categorical_cols.append(col)
                
    return numerical_cols, categorical_cols

def _compute_stats_for_values(values: np.ndarray, group_name: str) -> Optional[Dict[str, Any]]:
    """Helper to compute comprehensive box plot and summary statistics for a 1D array of values."""
    n = len(values)
    if n == 0:
        return None
        
    mean_val = float(np.mean(values))
    median_val = float(np.median(values))
    q1 = float(np.percentile(values, 25))
    q3 = float(np.percentile(values, 75))
    iqr = q3 - q1
    
    # Tukey's box plot whisker calculation:
    whisker_low_limit = q1 - 1.5 * iqr
    whisker_high_limit = q3 + 1.5 * iqr
    
    valid_whisker_vals = values[(values >= whisker_low_limit) & (values <= whisker_high_limit)]
    
    if len(valid_whisker_vals) > 0:
        whisker_low = float(np.min(valid_whisker_vals))
        whisker_high = float(np.max(valid_whisker_vals))
    else:
        whisker_low = q1
        whisker_high = q3
        
    outliers = values[(values < whisker_low_limit) | (values > whisker_high_limit)]
    outliers_list = [float(x) for x in outliers]
    
    # Additional robust statistics
    std_val = float(np.std(values, ddof=1)) if n > 1 else 0.0
    sem_val = float(std_val / np.sqrt(n)) if n > 0 else 0.0
    ci_lower = mean_val - 1.96 * sem_val
    ci_upper = mean_val + 1.96 * sem_val
    
    return {
        "group": group_name,
        "n": n,
        "mean": mean_val,
        "median": median_val,
        "q1": q1,
        "q3": q3,
        "iqr": iqr,
        "min": float(np.min(values)),
        "max": float(np.max(values)),
        "whisker_low": whisker_low,
        "whisker_high": whisker_high,
        "outliers": outliers_list,
        "std": std_val,
        "sem": sem_val,
        "ci_lower": ci_lower,
        "ci_upper": ci_upper
    }

def calculate_summary_stats(
    df: pd.DataFrame, 
    num_cols: Any, 
    group_col1: Optional[str] = None, 
    group_col2: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Calculates summary statistics for box plot for the specified column(s),
    optionally grouped by group_col1 and/or group_col2.
    """
    if isinstance(num_cols, str):
        num_cols = [num_cols]
        
    stats_list = []
    if not num_cols:
        return stats_list
        
    if group_col1 and group_col1 in df.columns:
        num_col = num_cols[0]
        df_clean = df[df[num_col].notna() & ~np.isinf(df[num_col])].copy()
        df_clean = df_clean[df_clean[group_col1].notna()]
        
        if group_col2 and group_col2 in df.columns:
            # Grouped by two columns
            df_clean = df_clean[df_clean[group_col2].notna()]
            groups = df_clean.groupby([group_col1, group_col2], observed=True)
            
            for (g1, g2), group_df in groups:
                values = group_df[num_col].to_numpy()
                composite_name = f"{g1} - {g2}"
                stats = _compute_stats_for_values(values, composite_name)
                if stats:
                    stats["factor1"] = str(g1)
                    stats["factor2"] = str(g2)
                    stats_list.append(stats)
        else:
            # Grouped by one column
            groups = df_clean.groupby(group_col1, observed=True)
            for name, group_df in groups:
                values = group_df[num_col].to_numpy()
                stats = _compute_stats_for_values(values, str(name))
                if stats:
                    stats["factor1"] = str(name)
                    stats["factor2"] = None
                    stats_list.append(stats)
    else:
        # Multi-variable mode (or ungrouped)
        for col in num_cols:
            if col in df.columns:
                df_clean = df[df[col].notna() & ~np.isinf(df[col])]
                values = df_clean[col].to_numpy()
                stats = _compute_stats_for_values(values, col)
                if stats:
                    stats["factor1"] = col
                    stats["factor2"] = None
                    stats_list.append(stats)
                    
    return stats_list

