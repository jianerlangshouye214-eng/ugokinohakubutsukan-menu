import pandas as pd
import sys

file_path = '/Users/kanokenjirou/Desktop/アンチグラビティ/メニュー表　呼吸.xlsx'

try:
    # Read the Excel file
    # Trying to read the first sheet by default
    df = pd.read_excel(file_path)
    
    print("--- First 5 rows ---")
    print(df.head().to_markdown(index=False))
    
    print("\n--- Columns ---")
    print(df.columns.tolist())
    
    print("\n--- Basic Info ---")
    print(f"Rows: {df.shape[0]}, Columns: {df.shape[1]}")
    
    # Check for empty columns or potential data issues
    print("\n--- Missing Values ---")
    print(df.isnull().sum())

except Exception as e:
    print(f"Error reading Excel file: {e}")
