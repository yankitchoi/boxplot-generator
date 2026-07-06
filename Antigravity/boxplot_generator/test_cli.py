import sys
import os
import matplotlib.pyplot as plt

# Dynamic path resolution to support importing from src
src_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

from data_handler import load_data, get_column_types, calculate_summary_stats
from plotter import generate_boxplot

def run_test():
    print("Testing Box Plot Generator Pro Backend...")
    
    # 1. Load data
    csv_path = "sample_data.csv"
    if not os.path.exists(csv_path):
        print(f"[ERROR] Sample file {csv_path} not found.")
        return False
        
    print(f"Loading {csv_path}...")
    df = load_data(csv_path)
    print(f"Loaded DataFrame with shape: {df.shape}")

    # 2. Get columns
    num_cols, cat_cols = get_column_types(df)
    print(f"Detected numerical columns: {num_cols}")
    print(f"Detected categorical columns: {cat_cols}")

    # 3. Calculate statistics
    num_var = "Salary"
    group_var = "Department"
    print(f"\nCalculating statistics for '{num_var}' grouped by '{group_var}':")
    stats = calculate_summary_stats(df, num_var, group_var)
    
    for s in stats:
        print(f"Group: {s['group']}")
        print(f"  n = {s['n']}, Mean = {s['mean']:.2f}, Median = {s['median']:.2f}")
        print(f"  Q1 = {s['q1']:.2f}, Q3 = {s['q3']:.2f}, IQR = {s['iqr']:.2f}")
        print(f"  Whiskers = [{s['whisker_low']:.2f}, {s['whisker_high']:.2f}]")
        print(f"  Outliers count = {len(s['outliers'])}")
        if s['outliers']:
            print(f"  Outlier values = {s['outliers']}")

    # 4. Generate & Save plot
    print("\nGenerating box plot...")
    fig = plt.Figure(figsize=(8, 6), dpi=150)
    generate_boxplot(
        fig=fig,
        df=df,
        num_col=num_var,
        group_col=group_var,
        palette_name="Emerald",
        orientation="vertical",
        show_notch=True,
        show_outliers=True,
        show_jitter=True,
        show_grid=True,
        title="Departmental Salary Analysis",
        dark_mode=False
    )
    
    output_png = "test_plot.png"
    print(f"Saving test plot to {output_png}...")
    fig.savefig(output_png, dpi=150)
    print("Test completed successfully!")
    return True

if __name__ == "__main__":
    success = run_test()
    sys.exit(0 if success else 1)
