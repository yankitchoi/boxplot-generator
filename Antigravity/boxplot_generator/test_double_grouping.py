import pandas as pd
import matplotlib.pyplot as plt
from src.data_handler import load_data, calculate_summary_stats
from src.plotter import generate_boxplot

print("Loading data...")
df = load_data("sample_data.csv")

print("Calculating double grouping statistics (Salary by Department & Years_At_Company)...")
stats = calculate_summary_stats(df, "Salary", "Department", "Years_At_Company")
print(f"Calculated statistics for {len(stats)} groups:")
for s in stats[:5]:
    print(f"Group: {s['group']}, n = {s['n']}, median = {s['median']}")

print("Generating double grouped box plot...")
fig = plt.figure(figsize=(10, 6))
generate_boxplot(
    fig=fig,
    df=df,
    num_cols=["Salary"],
    group_col1="Department",
    group_col2="Years_At_Company",
    plot_type="Box Plot",
    palette_name="Ocean"
)

output_path = "test_double_grouped_plot.png"
print(f"Saving test plot to {output_path}...")
fig.savefig(output_path)
print("Success!")
