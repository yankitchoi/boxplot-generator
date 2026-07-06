# Box Plot Generator Pro

A premium, modern desktop application built in Python using **CustomTkinter**, **Matplotlib**, and **Pandas** to load, analyze, customize, and generate high-fidelity box plots.

## Features

- **Robust Data Loading**: Import CSV or Excel (`.xlsx`, `.xls`) files.
- **Categorical Grouping**: Effortlessly plot numerical columns grouped by any categorical variable in your dataset (e.g. Salary by Department).
- **Interactive Visualization Canvas**: Powered by Matplotlib, enabling direct pan, zoom, and crop using the interactive toolbar.
- **Advanced Customizations**:
  - Toggles for Notch display, outlier visibility, and grid lines.
  - **Data Point Jitter Overlay**: Scatter actual data points over box plots to visualize the underlying data distribution.
  - Segmented buttons to flip instantly between **Vertical** and **Horizontal** orientations.
  - Six curated premium color palettes (Slate, Emerald, Ocean, Warm, Sunset, Grape).
  - Fully editable titles and axis labels.
- **Data & Stats Export**:
  - Export plots as high-resolution print-quality raster/vector formats (`PNG`, `SVG`, `PDF`, `JPEG`).
  - Compute and export detailed summary statistics (N, Mean, Q1, Median, Q3, Whiskers, IQR, and Outliers list) to text or CSV files.
- **Seamless Theme Integration**: Toggle dynamically between Light and Dark mode to match your desktop aesthetic.

## How to Run

### Windows (One-Click Launch)
Double-click `run.bat` in the project root directory. It will automatically check for Python, set up a virtual environment, install dependencies, and launch the application.

### Manual Launch (All Platforms)
1. Open terminal and navigate to the project directory:
   ```bash
   cd boxplot_generator
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the application:
   ```bash
   python src/main.py
   ```

## Folder Structure
```
boxplot_generator/
├── requirements.txt         # Project dependency definitions
├── run.bat                  # Automated setup/runner for Windows
├── README.md                # This manual
└── src/
    ├── main.py              # App entry point & initialization
    ├── gui.py               # Modern UI layout using CustomTkinter
    ├── data_handler.py      # Pandas file reading and statistics math
    └── plotter.py           # Matplotlib boxplot rendering & themes
```

## Statistical Definitions

Box Plot Generator Pro uses standard Tukey's box plot rules:
- **Median ($Q_2$)**: The middle value of the data.
- **First Quartile ($Q_1$)**: The 25th percentile of the data.
- **Third Quartile ($Q_3$)**: The 75th percentile of the data.
- **Interquartile Range ($IQR$)**: $IQR = Q_3 - Q_1$.
- **Lower Whisker**: Lowest data point within $Q_1 - 1.5 \times IQR$.
- **Upper Whisker**: Highest data point within $Q_3 + 1.5 \times IQR$.
- **Outliers**: Data points falling outside the whiskers (outside $[Q_1 - 1.5 \times IQR, Q_3 + 1.5 \times IQR]$).
