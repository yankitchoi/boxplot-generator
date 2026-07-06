import pandas as pd

# Let's create two sheets with different numeric values and categories
engineering_data = {
    'Employee_ID': ['ENG01', 'ENG02', 'ENG03', 'ENG04'],
    'Name': ['Alice', 'Bob', 'Charlie', 'David'],
    'Department': ['Engineering', 'Engineering', 'Engineering', 'Engineering'],
    'Salary': [90000, 110000, 85000, 130000],
    'Performance_Score': [4.5, 4.8, 3.9, 4.2],
    'Years_At_Company': [3, 5, 2, 8]
}

sales_data = {
    'Employee_ID': ['SAL01', 'SAL02', 'SAL03', 'SAL04'],
    'Name': ['Emma', 'Frank', 'Grace', 'Henry'],
    'Department': ['Sales', 'Sales', 'Sales', 'Sales'],
    'Salary': [60000, 75000, 52000, 80000],
    'Performance_Score': [3.8, 4.1, 3.2, 4.6],
    'Years_At_Company': [2, 4, 1, 6]
}

df_eng = pd.DataFrame(engineering_data)
df_sal = pd.DataFrame(sales_data)

excel_path = 'multi_sheet_test.xlsx'
print(f"Creating multi-sheet Excel workbook: {excel_path}...")
with pd.ExcelWriter(excel_path) as writer:
    df_eng.to_excel(writer, sheet_name='Engineering_Dept', index=False)
    df_sal.to_excel(writer, sheet_name='Sales_Dept', index=False)
print("Done! Sheets created: 'Engineering_Dept' and 'Sales_Dept'.")
