import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
import pandas as pd
import numpy as np
import os
import tkinter.ttk as ttk

# Matplotlib integration
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

# Import core logic modules
from data_handler import load_data, get_column_types, calculate_summary_stats
from plotter import generate_boxplot, PALETTES

class BoxPlotApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window settings
        self.title("Antigravity Box Plot Generator Pro")
        self.geometry("1100x750")
        self.minsize(950, 650)

        # Appearance configuration
        ctk.set_appearance_mode("Dark")  # Dark, Light, System
        ctk.set_default_color_theme("blue")

        # Data states
        self.df: Optional[pd.DataFrame] = None
        self.num_cols: List[str] = []
        self.cat_cols: List[str] = []
        self.summary_stats: List[dict] = []
        self.group_buttons: List[ctk.CTkButton] = []
        self.current_file_path: Optional[str] = None

        # Create GUI Layout
        self._setup_layout()

    def _setup_layout(self):
        # Configure grid grid spacing: 2 columns (Sidebar and Workspace)
        self.grid_columnconfigure(0, weight=0)  # Sidebar fixed width
        self.grid_columnconfigure(1, weight=1)  # Workspace expands
        self.grid_rowconfigure(0, weight=1)

        # -------------------------------------------------------------
        # SIDEBAR CONTROL PANEL
        # -------------------------------------------------------------
        self.sidebar = ctk.CTkFrame(self, width=320, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        self.sidebar.grid_rowconfigure(0, weight=0)  # Title
        self.sidebar.grid_rowconfigure(1, weight=1)  # Content (Scrollable)
        self.sidebar.grid_rowconfigure(2, weight=0)  # Theme toggles

        # Title / Brand
        self.brand_label = ctk.CTkLabel(
            self.sidebar, 
            text="BOX PLOT PRO", 
            font=ctk.CTkFont(size=20, weight="bold", family="Helvetica"),
            text_color=["#1E293B", "#38BDF8"]
        )
        self.brand_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")

        # Scrollable panel for settings
        self.scroll_panel = ctk.CTkScrollableFrame(self.sidebar, fg_color="transparent")
        self.scroll_panel.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        self.scroll_panel.grid_columnconfigure(0, weight=1)

        # -- File Upload Section --
        self.file_frame = self._create_section("1. Input Dataset")
        
        self.upload_btn = ctk.CTkButton(
            self.file_frame, 
            text="Load CSV / Excel File", 
            command=self._load_file_action,
            font=ctk.CTkFont(weight="bold")
        )
        self.upload_btn.grid(row=0, column=0, padx=10, pady=10, columnspan=2, sticky="ew")

        self.file_lbl = ctk.CTkLabel(
            self.file_frame, 
            text="No dataset loaded", 
            font=ctk.CTkFont(size=11, slant="italic"),
            text_color="gray"
        )
        self.file_lbl.grid(row=1, column=0, padx=10, pady=(0, 10), columnspan=2, sticky="ew")

        # Hidden Sheet Selector Widgets (for multi-sheet Excel workbooks)
        self.sheet_lbl = ctk.CTkLabel(self.file_frame, text="Select Sheet:", font=ctk.CTkFont(size=11, weight="bold"))
        self.sheet_combo = ctk.CTkComboBox(self.file_frame, values=[], state="readonly", command=self._on_sheet_changed)

        # -- Variable Selector Section --
        self.vars_frame = self._create_section("2. Variables")
        
        # Numeric Variables scrollable checklist
        ctk.CTkLabel(self.vars_frame, text="Numerical Variable(s):").grid(row=0, column=0, padx=10, pady=(5, 2), sticky="w")
        
        self.num_vars_frame = ctk.CTkScrollableFrame(self.vars_frame, height=110)
        self.num_vars_frame.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="ew")
        
        # Placeholder inside scrollable frame
        self.num_placeholder_lbl = ctk.CTkLabel(self.num_vars_frame, text="Load data first", font=ctk.CTkFont(size=11, slant="italic"), text_color="gray")
        self.num_placeholder_lbl.pack(padx=10, pady=10)
        
        self.num_checkboxes = {}

        # Categorical Variable Select 1 (Grouping 1)
        self.group1_lbl = ctk.CTkLabel(self.vars_frame, text="Grouping Variable 1 (Optional):")
        self.group1_lbl.grid(row=2, column=0, padx=10, pady=(5, 2), sticky="w")
        self.group1_combobox = ctk.CTkComboBox(self.vars_frame, values=["Load data first"], state="disabled", command=self._on_group1_changed)
        self.group1_combobox.grid(row=3, column=0, padx=10, pady=(0, 5), sticky="ew")

        # Categorical Variable Select 2 (Grouping 2)
        self.group2_lbl = ctk.CTkLabel(self.vars_frame, text="Grouping Variable 2 (Optional):")
        self.group2_lbl.grid(row=4, column=0, padx=10, pady=(5, 2), sticky="w")
        self.group2_combobox = ctk.CTkComboBox(self.vars_frame, values=["Load data first"], state="disabled", command=self._on_customization_changed)
        self.group2_combobox.grid(row=5, column=0, padx=10, pady=(0, 10), sticky="ew")

        # -- Visual Controls Section --
        self.vis_frame = self._create_section("3. Style & Layout")

        # Plot Type (Box Plot, Violin Plot, Violin + Box)
        ctk.CTkLabel(self.vis_frame, text="Plot Type:").grid(row=0, column=0, padx=10, pady=(5, 2), sticky="w")
        self.plot_type_combo = ctk.CTkComboBox(
            self.vis_frame, 
            values=["Box Plot", "Violin Plot", "Violin + Box"],
            command=self._on_plot_type_changed
        )
        self.plot_type_combo.set("Box Plot")
        self.plot_type_combo.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="ew")

        # Palette
        ctk.CTkLabel(self.vis_frame, text="Color Palette:").grid(row=2, column=0, padx=10, pady=(5, 2), sticky="w")
        self.palette_combo = ctk.CTkComboBox(self.vis_frame, values=list(PALETTES.keys()), command=self._on_customization_changed)
        self.palette_combo.set("Ocean")
        self.palette_combo.grid(row=3, column=0, padx=10, pady=(0, 10), sticky="ew")

        # Orientation
        ctk.CTkLabel(self.vis_frame, text="Orientation:").grid(row=4, column=0, padx=10, pady=(5, 2), sticky="w")
        self.orient_switch = ctk.CTkSegmentedButton(self.vis_frame, values=["Vertical", "Horizontal"], command=self._on_customization_changed)
        self.orient_switch.set("Vertical")
        self.orient_switch.grid(row=5, column=0, padx=10, pady=(0, 10), sticky="ew")

        # Checkboxes grid (2 columns inside vis_frame to save space!)
        chk_container = ctk.CTkFrame(self.vis_frame, fg_color="transparent")
        chk_container.grid(row=6, column=0, padx=5, pady=5, sticky="ew")
        chk_container.grid_columnconfigure(0, weight=1)
        chk_container.grid_columnconfigure(1, weight=1)

        self.notch_var = tk.BooleanVar(value=False)
        self.notch_chk = ctk.CTkCheckBox(chk_container, text="Notch", variable=self.notch_var, command=self._on_customization_changed)
        self.notch_chk.grid(row=0, column=0, padx=5, pady=5, sticky="w")

        self.outlier_var = tk.BooleanVar(value=True)
        self.outlier_chk = ctk.CTkCheckBox(chk_container, text="Outliers", variable=self.outlier_var, command=self._on_customization_changed)
        self.outlier_chk.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        self.jitter_var = tk.BooleanVar(value=False)
        self.jitter_chk = ctk.CTkCheckBox(chk_container, text="Jitter", variable=self.jitter_var, command=self._on_jitter_toggle)
        self.jitter_chk.grid(row=1, column=0, padx=5, pady=5, sticky="w")

        self.grid_var = tk.BooleanVar(value=True)
        self.grid_chk = ctk.CTkCheckBox(chk_container, text="Grid", variable=self.grid_var, command=self._on_customization_changed)
        self.grid_chk.grid(row=1, column=1, padx=5, pady=5, sticky="w")

        self.mean_marker_var = tk.BooleanVar(value=True)
        self.mean_marker_chk = ctk.CTkCheckBox(chk_container, text="Mean Marker", variable=self.mean_marker_var, command=self._on_mean_marker_toggle)
        self.mean_marker_chk.grid(row=2, column=0, padx=5, pady=5, sticky="w")

        self.mean_line_var = tk.BooleanVar(value=False)
        self.mean_line_chk = ctk.CTkCheckBox(chk_container, text="Mean Line", variable=self.mean_line_var, command=self._on_mean_line_toggle)
        self.mean_line_chk.grid(row=2, column=1, padx=5, pady=5, sticky="w")

        # Sliders container
        self.sliders_container = ctk.CTkFrame(self.vis_frame, fg_color="transparent")
        self.sliders_container.grid(row=7, column=0, padx=5, pady=5, sticky="ew")
        self.sliders_container.grid_columnconfigure(0, weight=1)

        # 1. Box Width Slider
        self.width_lbl = ctk.CTkLabel(self.sliders_container, text="Box Width: 0.50", font=ctk.CTkFont(size=11))
        self.width_lbl.grid(row=0, column=0, padx=5, pady=(2, 0), sticky="w")
        self.width_slider = ctk.CTkSlider(self.sliders_container, from_=0.1, to=0.9, command=self._on_width_slider_change)
        self.width_slider.set(0.5)
        self.width_slider.grid(row=1, column=0, padx=5, pady=(0, 5), sticky="ew")

        # 2. Jitter size slider
        self.jitter_size_lbl = ctk.CTkLabel(self.sliders_container, text="Jitter Dot Size: 12.0", font=ctk.CTkFont(size=11), text_color="gray")
        self.jitter_size_lbl.grid(row=2, column=0, padx=5, pady=(2, 0), sticky="w")
        self.jitter_size_slider = ctk.CTkSlider(self.sliders_container, from_=2.0, to=30.0, state="disabled", command=self._on_jitter_size_change)
        self.jitter_size_slider.set(12.0)
        self.jitter_size_slider.grid(row=3, column=0, padx=5, pady=(0, 5), sticky="ew")

        # 3. Jitter alpha slider
        self.jitter_alpha_lbl = ctk.CTkLabel(self.sliders_container, text="Jitter Alpha: 0.45", font=ctk.CTkFont(size=11), text_color="gray")
        self.jitter_alpha_lbl.grid(row=4, column=0, padx=5, pady=(2, 0), sticky="w")
        self.jitter_alpha_slider = ctk.CTkSlider(self.sliders_container, from_=0.1, to=1.0, state="disabled", command=self._on_jitter_alpha_change)
        self.jitter_alpha_slider.set(0.45)
        self.jitter_alpha_slider.grid(row=5, column=0, padx=5, pady=(0, 10), sticky="ew")

        # -- Text Labels Section --
        self.labels_frame = self._create_section("4. Labels & Titles")
        
        ctk.CTkLabel(self.labels_frame, text="Main Title:").grid(row=0, column=0, padx=10, pady=(5, 2), sticky="w")
        self.title_entry = ctk.CTkEntry(self.labels_frame, placeholder_text="Auto-generated title")
        self.title_entry.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="ew")
        self.title_entry.bind("<FocusOut>", lambda e: self._on_customization_changed())
        self.title_entry.bind("<Return>", lambda e: self._on_customization_changed())

        ctk.CTkLabel(self.labels_frame, text="X-Axis Label:").grid(row=2, column=0, padx=10, pady=(5, 2), sticky="w")
        self.xlabel_entry = ctk.CTkEntry(self.labels_frame, placeholder_text="Default label")
        self.xlabel_entry.grid(row=3, column=0, padx=10, pady=(0, 10), sticky="ew")
        self.xlabel_entry.bind("<FocusOut>", lambda e: self._on_customization_changed())
        self.xlabel_entry.bind("<Return>", lambda e: self._on_customization_changed())

        ctk.CTkLabel(self.labels_frame, text="Y-Axis Label:").grid(row=4, column=0, padx=10, pady=(5, 2), sticky="w")
        self.ylabel_entry = ctk.CTkEntry(self.labels_frame, placeholder_text="Default label")
        self.ylabel_entry.grid(row=5, column=0, padx=10, pady=(0, 10), sticky="ew")
        self.ylabel_entry.bind("<FocusOut>", lambda e: self._on_customization_changed())
        self.ylabel_entry.bind("<Return>", lambda e: self._on_customization_changed())

        # -- Trigger Button --
        self.plot_btn = ctk.CTkButton(
            self.scroll_panel, 
            text="Generate Plot / Refresh", 
            command=self._render_plot_action,
            height=40,
            fg_color="#059669",
            hover_color="#047857",
            font=ctk.CTkFont(weight="bold", size=14)
        )
        self.plot_btn.grid(row=10, column=0, padx=5, pady=(15, 20), sticky="ew")

        # -- Theme switch at the bottom of the sidebar --
        self.theme_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.theme_frame.grid(row=2, column=0, padx=20, pady=15, sticky="ew")
        self.theme_frame.grid_columnconfigure(0, weight=1)
        
        self.theme_switch = ctk.CTkSegmentedButton(
            self.theme_frame, 
            values=["Light", "Dark"], 
            command=self._theme_change_action
        )
        self.theme_switch.set("Dark")
        self.theme_switch.grid(row=0, column=0, sticky="ew")

        # -------------------------------------------------------------
        # MAIN WORKSPACE
        # -------------------------------------------------------------
        self.workspace = ctk.CTkFrame(self, fg_color="transparent")
        self.workspace.grid(row=0, column=1, sticky="nsew", padx=15, pady=15)
        self.workspace.grid_columnconfigure(0, weight=1)
        self.workspace.grid_rowconfigure(0, weight=1)

        self.tabview = ctk.CTkTabview(self.workspace)
        self.tabview.grid(row=0, column=0, sticky="nsew")

        # Define tabs
        self.tab_plot = self.tabview.add("Interactive Box Plot")
        self.tab_stats = self.tabview.add("Detailed Statistics")
        self.tab_preview = self.tabview.add("Data Preview")

        # Configure tab frames grid
        for tab in [self.tab_plot, self.tab_stats, self.tab_preview]:
            tab.grid_columnconfigure(0, weight=1)
            tab.grid_rowconfigure(0, weight=1)

        self._setup_plot_tab()
        self._setup_stats_tab()
        self._setup_preview_tab()

    def _create_section(self, title: str) -> ctk.CTkFrame:
        """Helper to create section frames in the sidebar scrollable layout"""
        row = len(self.scroll_panel.grid_slaves())
        frame = ctk.CTkFrame(self.scroll_panel)
        frame.grid(row=row, column=0, padx=5, pady=8, sticky="ew")
        frame.grid_columnconfigure(0, weight=1)

        lbl = ctk.CTkLabel(frame, text=title, font=ctk.CTkFont(size=12, weight="bold"))
        lbl.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="w")
        
        # Subgrid frame inside section
        sub_frame = ctk.CTkFrame(frame, fg_color="transparent")
        sub_frame.grid(row=1, column=0, sticky="ew", padx=0, pady=0)
        sub_frame.grid_columnconfigure(0, weight=1)
        return sub_frame

    # -------------------------------------------------------------
    # TAB 1: PLOT AREA SETUP
    # -------------------------------------------------------------
    def _setup_plot_tab(self):
        # Configure grid for plot tab
        self.tab_plot.grid_rowconfigure(0, weight=1)   # Plot Area
        self.tab_plot.grid_rowconfigure(1, weight=0)   # Toolbar
        self.tab_plot.grid_rowconfigure(2, weight=0)   # Export Options
        
        # Matplotlib figure setup
        self.figure = Figure(figsize=(7, 5), dpi=100)
        
        # Create empty placeholder text inside figure
        ax = self.figure.add_subplot(111)
        ax.text(0.5, 0.5, "Load data and click 'Generate Plot'\nto view visualization", 
                ha="center", va="center", color="gray", fontsize=12)
        ax.axis('off')
        
        # Embed Figure inside Tkinter Canvas
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.tab_plot)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        # Toolbar Frame
        self.toolbar_frame = ctk.CTkFrame(self.tab_plot, height=40, fg_color="transparent")
        self.toolbar_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=2)
        
        # Custom Matplotlib navigation toolbar
        self.toolbar = NavigationToolbar2Tk(self.canvas, self.toolbar_frame, pack_toolbar=False)
        self.toolbar.update()
        self.toolbar.grid(row=0, column=0, sticky="w", padx=5)

        # Action Buttons frame at bottom
        self.action_frame = ctk.CTkFrame(self.tab_plot, fg_color="transparent")
        self.action_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=(10, 5))
        self.action_frame.grid_columnconfigure(0, weight=1)
        self.action_frame.grid_columnconfigure(1, weight=1)

        self.export_img_btn = ctk.CTkButton(
            self.action_frame,
            text="Save Box Plot Image",
            command=self._export_image_action,
            state="disabled",
            height=35,
            fg_color="#0284C7",
            hover_color="#0369A1"
        )
        self.export_img_btn.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

        self.export_stats_btn = ctk.CTkButton(
            self.action_frame,
            text="Export Summary Statistics",
            command=self._export_stats_action,
            state="disabled",
            height=35,
            fg_color="#475569",
            hover_color="#334155"
        )
        self.export_stats_btn.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

    # -------------------------------------------------------------
    # TAB 2: DETAILED STATISTICS SETUP
    # -------------------------------------------------------------
    def _setup_stats_tab(self):
        # Configure layout: 2 columns
        # Column 0: Left Sidebar for Group Selection (width=180, fixed)
        # Column 1: Right Dashboard containing KPI cards & details (expands)
        self.tab_stats.grid_columnconfigure(0, weight=0)
        self.tab_stats.grid_columnconfigure(1, weight=1)
        self.tab_stats.grid_rowconfigure(0, weight=1)
        
        # Left sidebar for group list
        self.group_list_frame = ctk.CTkFrame(self.tab_stats, width=180)
        self.group_list_frame.grid(row=0, column=0, sticky="nsew", padx=(5, 10), pady=10)
        self.group_list_frame.grid_rowconfigure(1, weight=1)
        self.group_list_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            self.group_list_frame, 
            text="Groups", 
            font=ctk.CTkFont(size=13, weight="bold")
        ).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        
        self.group_buttons_container = ctk.CTkScrollableFrame(self.group_list_frame, fg_color="transparent")
        self.group_buttons_container.grid(row=1, column=0, sticky="nsew", padx=5, pady=(0, 5))
        self.group_buttons_container.grid_columnconfigure(0, weight=1)
        
        # Right Dashboard Frame (scrollable)
        self.stats_dashboard = ctk.CTkScrollableFrame(self.tab_stats)
        self.stats_dashboard.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.stats_dashboard.grid_columnconfigure(0, weight=1)
        self.stats_dashboard.grid_columnconfigure(1, weight=1)
        self.stats_dashboard.grid_columnconfigure(2, weight=1)
        self.stats_dashboard.grid_columnconfigure(3, weight=1)
        
        # Placeholder
        self.placeholder_stats_lbl = ctk.CTkLabel(
            self.stats_dashboard, 
            text="Please load data and generate a plot to view statistics.",
            font=ctk.CTkFont(size=12, slant="italic"),
            text_color="gray"
        )
        self.placeholder_stats_lbl.grid(row=0, column=0, columnspan=4, pady=100)

    # -------------------------------------------------------------
    # TAB 3: DATA PREVIEW SETUP
    # -------------------------------------------------------------
    def _setup_preview_tab(self):
        # Configure grid for preview tab:
        # Row 0: Search bar & clear button
        # Row 1: Treeview table
        self.tab_preview.grid_columnconfigure(0, weight=1)
        self.tab_preview.grid_rowconfigure(0, weight=0)
        self.tab_preview.grid_rowconfigure(1, weight=1)
        
        # Search Frame
        search_frame = ctk.CTkFrame(self.tab_preview, fg_color="transparent")
        search_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
        search_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(search_frame, text="Search Data:").grid(row=0, column=0, padx=(0, 10), pady=0)
        
        self.search_entry = ctk.CTkEntry(search_frame, placeholder_text="Type to search/filter rows...")
        self.search_entry.grid(row=0, column=1, sticky="ew")
        self.search_entry.bind("<KeyRelease>", self._on_search_key)
        
        # Clear button
        clear_btn = ctk.CTkButton(search_frame, text="Clear", width=60, command=self._clear_search)
        clear_btn.grid(row=0, column=2, padx=(10, 0))
        
        # Table Frame for treeview and scrollbars
        table_frame = ctk.CTkFrame(self.tab_preview)
        table_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(5, 10))
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)
        
        self.tree = ttk.Treeview(table_frame, style="Treeview")
        self.tree.grid(row=0, column=0, sticky="nsew")
        
        # Scrollbars
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        vsb.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=vsb.set)
        
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        hsb.grid(row=1, column=0, sticky="ew")
        self.tree.configure(xscrollcommand=hsb.set)
        
        # Setup styles
        self._setup_treeview_styles()

    def _setup_treeview_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        
        # Configure common treeview styles
        style.configure("Treeview",
                        font=("Segoe UI", 10),
                        rowheight=28,
                        borderwidth=0)
        style.configure("Treeview.Heading",
                        font=("Segoe UI", 10, "bold"),
                        borderwidth=1)
        
        self._update_treeview_colors()

    def _update_treeview_colors(self):
        appearance = ctk.get_appearance_mode()
        style = ttk.Style()
        
        if appearance == "Dark":
            bg_color = "#1E1E1E"
            fg_color = "#E2E8F0"
            field_bg = "#1E1E1E"
            heading_bg = "#2D3748"
            heading_fg = "#FFFFFF"
            selected_bg = "#0284C7"
            selected_fg = "#FFFFFF"
        else:
            bg_color = "#F8FAFC"
            fg_color = "#1E293B"
            field_bg = "#F8FAFC"
            heading_bg = "#E2E8F0"
            heading_fg = "#1E293B"
            selected_bg = "#38BDF8"
            selected_fg = "#0F172A"
            
        style.configure("Treeview",
                        background=bg_color,
                        foreground=fg_color,
                        fieldbackground=field_bg)
        
        style.configure("Treeview.Heading",
                        background=heading_bg,
                        foreground=heading_fg)
                        
        style.map("Treeview",
                  background=[("selected", selected_bg)],
                  foreground=[("selected", selected_fg)])

    # -------------------------------------------------------------
    # EVENT HANDLERS / USER INTERACTIONS
    # -------------------------------------------------------------
    def _load_data_into_app(self, file_path: str, sheet_name: Optional[str] = None) -> bool:
        try:
            self.df = load_data(file_path, sheet_name=sheet_name)
            
            # Inspect column types
            self.num_cols, self.cat_cols = get_column_types(self.df)
            
            if not self.num_cols:
                messagebox.showerror("No Numerical Data", "The selected sheet does not contain any numerical columns.")
                return False

            # Rebuild numeric checkboxes checklist
            for widget in self.num_vars_frame.winfo_children():
                widget.destroy()
            self.num_checkboxes = {}
            
            for col in self.num_cols:
                var = tk.BooleanVar(value=(col == self.num_cols[0]))
                chk = ctk.CTkCheckBox(
                    self.num_vars_frame,
                    text=col,
                    variable=var,
                    command=self._on_num_vars_changed,
                    font=ctk.CTkFont(size=12)
                )
                chk.pack(anchor="w", padx=5, pady=3)
                self.num_checkboxes[col] = var

            # Group column list includes "None" option first
            grouping_values = ["None"] + self.cat_cols
            self.group1_combobox.configure(values=grouping_values, state="readonly")
            self.group1_combobox.set("None")
            self.group1_lbl.configure(text_color=["#1E293B", "#E2E8F0"])
            
            self.group2_combobox.configure(values=grouping_values, state="disabled")
            self.group2_combobox.set("None")
            self.group2_lbl.configure(text_color="gray")

            # Pop open variable selector
            self.tabview.set("Interactive Box Plot")
            
            # Update Preview table
            self._populate_treeview()
            
            # Automatically plot the first column
            self._render_plot_action()
            return True
            
        except Exception as e:
            messagebox.showerror("Error Reading File", f"An error occurred while opening the file:\n{str(e)}")
            return False

    def _load_file_action(self):
        file_path = filedialog.askopenfilename(
            title="Open Data File",
            filetypes=[
                ("Data files (*.csv;*.xlsx;*.xls)", "*.csv;*.xlsx;*.xls"),
                ("CSV files (*.csv)", "*.csv"),
                ("Excel files (*.xlsx;*.xls)", "*.xlsx;*.xls"),
                ("All files (*.*)", "*.*")
            ]
        )
        
        if not file_path:
            return

        self.current_file_path = file_path
        
        # Check sheet names if Excel
        sheets = []
        if file_path.endswith(('.xls', '.xlsx')):
            from data_handler import get_excel_sheets
            sheets = get_excel_sheets(file_path)
            if len(sheets) > 1:
                # Place sheet widgets in grid
                self.sheet_lbl.grid(row=2, column=0, padx=10, pady=(5, 0), sticky="w")
                self.sheet_combo.grid(row=3, column=0, padx=10, pady=(0, 10), columnspan=2, sticky="ew")
                self.sheet_combo.configure(values=sheets)
                self.sheet_combo.set(sheets[0])
            else:
                self.sheet_lbl.grid_forget()
                self.sheet_combo.grid_forget()
        else:
            self.sheet_lbl.grid_forget()
            self.sheet_combo.grid_forget()

        # Load first sheet or CSV data
        sheet_name = self.sheet_combo.get() if file_path.endswith(('.xls', '.xlsx')) and len(sheets) > 1 else None
        
        if self._load_data_into_app(file_path, sheet_name=sheet_name):
            file_name = os.path.basename(file_path)
            sheet_suffix = f" [{sheet_name}]" if sheet_name else ""
            self.file_lbl.configure(text=f"Loaded: {file_name}{sheet_suffix} ({len(self.df)} rows)", text_color=["#10B981", "#34D399"])

    def _on_sheet_changed(self, sheet_name: str):
        if self.current_file_path:
            if self._load_data_into_app(self.current_file_path, sheet_name=sheet_name):
                file_name = os.path.basename(self.current_file_path)
                self.file_lbl.configure(text=f"Loaded: {file_name} [{sheet_name}] ({len(self.df)} rows)", text_color=["#10B981", "#34D399"])

    def _on_num_vars_changed(self):
        # Count selected numerical variables
        selected_cols = [col for col, var in self.num_checkboxes.items() if var.get()]
        
        if len(selected_cols) > 1:
            self.group1_combobox.set("None")
            self.group1_combobox.configure(state="disabled")
            self.group1_lbl.configure(text_color="gray")
            
            self.group2_combobox.set("None")
            self.group2_combobox.configure(state="disabled")
            self.group2_lbl.configure(text_color="gray")
        elif len(selected_cols) == 1:
            self.group1_combobox.configure(state="readonly")
            self.group1_lbl.configure(text_color=["#1E293B", "#E2E8F0"])
            
            g1_val = self.group1_combobox.get()
            if g1_val != "None":
                self.group2_combobox.configure(state="readonly")
                self.group2_lbl.configure(text_color=["#1E293B", "#E2E8F0"])
            else:
                self.group2_combobox.set("None")
                self.group2_combobox.configure(state="disabled")
                self.group2_lbl.configure(text_color="gray")
                
        self._on_customization_changed()

    def _on_group1_changed(self, val):
        selected_cols = [col for col, var in self.num_checkboxes.items() if var.get()]
        
        if val == "None" or len(selected_cols) > 1:
            self.group2_combobox.set("None")
            self.group2_combobox.configure(state="disabled")
            self.group2_lbl.configure(text_color="gray")
        else:
            self.group2_combobox.configure(state="readonly")
            self.group2_lbl.configure(text_color=["#1E293B", "#E2E8F0"])
            
        self._on_customization_changed()

    def _populate_treeview(self, query=""):
        # Clear existing items
        self.tree.delete(*self.tree.get_children())
        if self.df is None:
            return
            
        columns = list(self.df.columns)
        
        # Configure columns in Treeview
        self.tree["columns"] = columns
        self.tree["show"] = "headings" # hide the first blank column
        
        # Setup headings and sorting
        for col in columns:
            self.tree.heading(col, text=col, command=lambda c=col: self._sort_column(c, False))
            # Auto-size columns to fit header
            self.tree.column(col, anchor="w", width=120, minwidth=80)
            
        # Add matching rows (max 150 to avoid locking the UI)
        query = query.lower().strip()
        count = 0
        for idx, row in self.df.iterrows():
            row_vals = [str(val) for val in row]
            if not query or any(query in val.lower() for val in row_vals):
                self.tree.insert("", "end", iid=idx, values=row_vals)
                count += 1
                if count >= 150:
                    break

    def _sort_column(self, col, reverse):
        if self.df is not None:
            # Sort the dataframe in-place
            self.df = self.df.sort_values(by=col, ascending=not reverse)
            # Re-populate Treeview
            self._populate_treeview(self.search_entry.get())
            # Re-render plot
            self._render_plot_action()
            # Toggle sorting for next click
            self.tree.heading(col, command=lambda c=col: self._sort_column(c, not reverse))

    def _on_search_key(self, event=None):
        query = self.search_entry.get()
        self._populate_treeview(query)
        
    def _clear_search(self):
        self.search_entry.delete(0, "end")
        self._populate_treeview()

    def _theme_change_action(self, val: str):
        ctk.set_appearance_mode(val)
        self._update_treeview_colors()
        # Re-render plot to adapt background matching
        if self.df is not None:
            self._render_plot_action()

    def _on_customization_changed(self, *args):
        # We render the plot dynamically if data is loaded!
        if self.df is not None:
            self._render_plot_action()

    def _on_jitter_toggle(self):
        is_jitter = self.jitter_var.get()
        if is_jitter:
            self.jitter_size_slider.configure(state="normal")
            self.jitter_alpha_slider.configure(state="normal")
            self.jitter_size_lbl.configure(text_color=["#1E293B", "#E2E8F0"])
            self.jitter_alpha_lbl.configure(text_color=["#1E293B", "#E2E8F0"])
        else:
            self.jitter_size_slider.configure(state="disabled")
            self.jitter_alpha_slider.configure(state="disabled")
            self.jitter_size_lbl.configure(text_color="gray")
            self.jitter_alpha_lbl.configure(text_color="gray")
        self._on_customization_changed()
        
    def _on_plot_type_changed(self, val):
        # Disable/enable notch and outliers for violin plots
        if "Violin" in val:
            self.notch_chk.configure(state="disabled")
            self.outlier_chk.configure(state="disabled")
        else:
            self.notch_chk.configure(state="normal")
            self.outlier_chk.configure(state="normal")
        self._on_customization_changed()

    def _on_mean_marker_toggle(self):
        # If mean marker is on, mean line should be off
        if self.mean_marker_var.get():
            self.mean_line_var.set(False)
        self._on_customization_changed()
        
    def _on_mean_line_toggle(self):
        # If mean line is on, mean marker should be off
        if self.mean_line_var.get():
            self.mean_marker_var.set(False)
        self._on_customization_changed()

    def _on_width_slider_change(self, val):
        self.width_lbl.configure(text=f"Box Width: {val:.2f}")
        self._on_customization_changed()
        
    def _on_jitter_size_change(self, val):
        self.jitter_size_lbl.configure(text=f"Jitter Dot Size: {val:.1f}")
        self._on_customization_changed()
        
    def _on_jitter_alpha_change(self, val):
        self.jitter_alpha_lbl.configure(text=f"Jitter Alpha: {val:.2f}")
        self._on_customization_changed()

    def _render_plot_action(self):
        if self.df is None:
            messagebox.showwarning("No Data", "Please load a data file before generating a plot.")
            return

        # Get list of selected numerical columns
        num_cols = [col for col, var in self.num_checkboxes.items() if var.get()]
        if not num_cols:
            messagebox.showwarning("No Selection", "Please select at least one numerical variable.")
            return
            
        g1_val = self.group1_combobox.get()
        g2_val = self.group2_combobox.get()
        
        group_col1 = None if g1_val == "None" else g1_val
        group_col2 = None if g2_val == "None" else g2_val
        
        # Calculate stats
        self.summary_stats = calculate_summary_stats(self.df, num_cols, group_col1, group_col2)
        self._update_stats_display(num_cols, group_col1, group_col2)

        # Plot customization values
        plot_type = self.plot_type_combo.get()
        palette = self.palette_combo.get()
        orientation = self.orient_switch.get().lower()
        show_notch = self.notch_var.get()
        show_outliers = self.outlier_var.get()
        show_jitter = self.jitter_var.get()
        show_grid = self.grid_var.get()
        
        show_mean_marker = self.mean_marker_var.get()
        show_mean_line = self.mean_line_var.get()
        
        box_width = self.width_slider.get()
        jitter_size = self.jitter_size_slider.get()
        jitter_alpha = self.jitter_alpha_slider.get()

        # Labels
        title = self.title_entry.get().strip()
        xlabel = self.xlabel_entry.get().strip()
        ylabel = self.ylabel_entry.get().strip()

        # Theme matching color
        appearance = ctk.get_appearance_mode()
        is_dark = (appearance == "Dark")
        bg_hex = "#242424" if is_dark else "#EBEBEB"
        
        # Call matplotlib render function
        generate_boxplot(
            fig=self.figure,
            df=self.df,
            num_cols=num_cols,
            group_col1=group_col1,
            group_col2=group_col2,
            plot_type=plot_type,
            palette_name=palette,
            orientation=orientation,
            show_notch=show_notch,
            show_outliers=show_outliers,
            show_jitter=show_jitter,
            show_grid=show_grid,
            show_mean_marker=show_mean_marker,
            show_mean_line=show_mean_line,
            box_width=box_width,
            jitter_size=jitter_size,
            jitter_alpha=jitter_alpha,
            title=title if title else None,
            xlabel=xlabel if xlabel else None,
            ylabel=ylabel if ylabel else None,
            dark_mode=is_dark,
            bg_color=bg_hex
        )

        # Redraw matplotlib canvas
        self.canvas.draw()
        
        # Enable saving
        self.export_img_btn.configure(state="normal")
        self.export_stats_btn.configure(state="normal")

    def _update_stats_display(self, num_cols: List[str], group_col1: Optional[str], group_col2: Optional[str] = None):
        """Populates the visual statistics dashboard."""
        # Re-build left sidebar group buttons
        for widget in self.group_buttons_container.winfo_children():
            widget.destroy()
            
        self.group_buttons = []
        if not self.summary_stats:
            # Show placeholder
            self._display_group_stats(-1)
            return
            
        for i, stat in enumerate(self.summary_stats):
            btn = ctk.CTkButton(
                self.group_buttons_container, 
                text=stat["group"],
                command=lambda idx=i: self._display_group_stats(idx),
                anchor="w",
                fg_color="transparent",
                text_color=["#1E293B", "#E2E8F0"],
                hover_color=["#E2E8F0", "#334155"],
                corner_radius=6,
                height=30
            )
            btn.pack(fill="x", padx=5, pady=2)
            self.group_buttons.append(btn)
            
        # Display the first group by default
        self._display_group_stats(0)

    def _display_group_stats(self, idx: int):
        # Clear dashboard content
        for widget in self.stats_dashboard.winfo_children():
            widget.destroy()
            
        if not self.summary_stats or idx < 0 or idx >= len(self.summary_stats):
            lbl = ctk.CTkLabel(self.stats_dashboard, text="Please load data and generate a plot to view statistics.", font=ctk.CTkFont(size=12, slant="italic"))
            lbl.grid(row=0, column=0, columnspan=4, pady=100)
            return
            
        stat = self.summary_stats[idx]
        
        # Highlight active group button in the sidebar list
        for i, btn in enumerate(self.group_buttons):
            if i == idx:
                btn.configure(fg_color="#0284C7", hover_color="#0369A1", text_color="#FFFFFF")
            else:
                btn.configure(fg_color="transparent", hover_color=["#E2E8F0", "#334155"], text_color=["#1E293B", "#E2E8F0"])
                
        # 1. Title Label
        title_lbl = ctk.CTkLabel(
            self.stats_dashboard, 
            text=f"Statistics for Group: {stat['group']}", 
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=["#1E293B", "#38BDF8"]
        )
        title_lbl.grid(row=0, column=0, columnspan=4, padx=10, pady=(10, 15), sticky="w")
        
        # 2. KPI Cards Grid (4 cards in Row 1)
        n_card = self._create_kpi_card(self.stats_dashboard, "Sample Size (n)", f"{stat['n']}")
        n_card.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
        
        mean_card = self._create_kpi_card(self.stats_dashboard, "Arithmetic Mean", f"{stat['mean']:.4f}")
        mean_card.grid(row=1, column=1, padx=5, pady=5, sticky="nsew")
        
        median_card = self._create_kpi_card(self.stats_dashboard, "Median (Q2)", f"{stat['median']:.4f}")
        median_card.grid(row=1, column=2, padx=5, pady=5, sticky="nsew")
        
        std_card = self._create_kpi_card(self.stats_dashboard, "Std Deviation", f"{stat['std']:.4f}")
        std_card.grid(row=1, column=3, padx=5, pady=5, sticky="nsew")
        
        # 3. Details Frame (Row 2, spans 4 columns)
        details_frame = ctk.CTkFrame(self.stats_dashboard)
        details_frame.grid(row=2, column=0, columnspan=4, padx=5, pady=15, sticky="ew")
        
        # Grid layout inside details frame
        details_frame.grid_columnconfigure(0, weight=1)
        details_frame.grid_columnconfigure(1, weight=1)
        
        col0_frame = ctk.CTkFrame(details_frame, fg_color="transparent")
        col0_frame.grid(row=0, column=0, padx=15, pady=10, sticky="ew")
        
        self._add_stat_row(col0_frame, "Minimum Value", f"{stat['min']:.4f}")
        self._add_stat_row(col0_frame, "Lower Whisker", f"{stat['whisker_low']:.4f}")
        self._add_stat_row(col0_frame, "1st Quartile (Q1)", f"{stat['q1']:.4f}")
        self._add_stat_row(col0_frame, "Interquartile Range (IQR)", f"{stat['iqr']:.4f}")
        
        col1_frame = ctk.CTkFrame(details_frame, fg_color="transparent")
        col1_frame.grid(row=0, column=1, padx=15, pady=10, sticky="ew")
        
        self._add_stat_row(col1_frame, "3rd Quartile (Q3)", f"{stat['q3']:.4f}")
        self._add_stat_row(col1_frame, "Upper Whisker", f"{stat['whisker_high']:.4f}")
        self._add_stat_row(col1_frame, "Maximum Value", f"{stat['max']:.4f}")
        self._add_stat_row(col1_frame, "Standard Error (SEM)", f"{stat['sem']:.4f}")
        
        # 4. Confidence Interval Card (Row 3, spans 4 columns)
        ci_frame = ctk.CTkFrame(self.stats_dashboard)
        ci_frame.grid(row=3, column=0, columnspan=4, padx=5, pady=5, sticky="ew")
        
        ci_lbl_title = ctk.CTkLabel(ci_frame, text="95% CONFIDENCE INTERVAL FOR MEAN", font=ctk.CTkFont(size=9, weight="bold"), text_color="gray")
        ci_lbl_title.pack(anchor="w", padx=12, pady=(8, 2))
        
        ci_lbl_val = ctk.CTkLabel(ci_frame, text=f"[{stat['ci_lower']:.4f}  to  {stat['ci_upper']:.4f}]", font=ctk.CTkFont(size=14, weight="bold"))
        ci_lbl_val.pack(anchor="w", padx=12, pady=(0, 8))
        
        # 5. Outliers Card (Row 4, spans 4 columns)
        outlier_frame = ctk.CTkFrame(self.stats_dashboard)
        outlier_frame.grid(row=4, column=0, columnspan=4, padx=5, pady=10, sticky="ew")
        
        outliers_count = len(stat['outliers'])
        outlier_lbl_title = ctk.CTkLabel(outlier_frame, text=f"DETECTED OUTLIERS ({outliers_count})", font=ctk.CTkFont(size=9, weight="bold"), text_color="gray")
        outlier_lbl_title.pack(anchor="w", padx=12, pady=(8, 2))
        
        if outliers_count > 0:
            outliers_str = ", ".join(f"{x:.4f}" for x in sorted(stat['outliers']))
            outlier_val_lbl = ctk.CTkLabel(outlier_frame, text=outliers_str, font=ctk.CTkFont(size=12), justify="left", wraplength=700)
            outlier_val_lbl.pack(anchor="w", padx=12, pady=(0, 8))
        else:
            outlier_val_lbl = ctk.CTkLabel(outlier_frame, text="No outliers detected within 1.5 * IQR thresholds.", font=ctk.CTkFont(size=12, slant="italic"), text_color="gray")
            outlier_val_lbl.pack(anchor="w", padx=12, pady=(0, 8))
            
        # 6. Raw text copy box (Row 5)
        raw_text_frame = ctk.CTkFrame(self.stats_dashboard)
        raw_text_frame.grid(row=5, column=0, columnspan=4, padx=5, pady=(15, 10), sticky="ew")
        raw_text_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(raw_text_frame, text="RAW TEXT REPORT", font=ctk.CTkFont(size=9, weight="bold"), text_color="gray").grid(row=0, column=0, padx=12, pady=(8, 2), sticky="w")
        
        report_str = self._generate_single_raw_report(stat)
        
        raw_textbox = ctk.CTkTextbox(raw_text_frame, height=120, font=ctk.CTkFont(family="Consolas", size=11))
        raw_textbox.grid(row=1, column=0, padx=12, pady=(0, 8), sticky="ew")
        raw_textbox.insert("1.0", report_str)
        raw_textbox.configure(state="disabled")

    def _create_kpi_card(self, parent, title, value):
        card = ctk.CTkFrame(parent, corner_radius=8, border_width=1, border_color=["#E2E8F0", "#334155"])
        card.grid_columnconfigure(0, weight=1)
        
        lbl_title = ctk.CTkLabel(card, text=title.upper(), font=ctk.CTkFont(size=9, weight="bold"), text_color="gray")
        lbl_title.pack(anchor="w", padx=12, pady=(8, 2))
        
        lbl_val = ctk.CTkLabel(card, text=value, font=ctk.CTkFont(size=18, weight="bold"))
        lbl_val.pack(anchor="w", padx=12, pady=(0, 8))
        
        return card
        
    def _add_stat_row(self, parent, label, value):
        row_frame = ctk.CTkFrame(parent, fg_color="transparent")
        row_frame.pack(fill="x", pady=2)
        
        lbl_label = ctk.CTkLabel(row_frame, text=label, font=ctk.CTkFont(size=11), text_color=["#475569", "#94A3B8"])
        lbl_label.pack(side="left", padx=5)
        
        lbl_val = ctk.CTkLabel(row_frame, text=value, font=ctk.CTkFont(size=12, weight="bold"))
        lbl_val.pack(side="right", padx=5)

    def _generate_single_raw_report(self, stat):
        output = [
            f"Group: {stat['group']}",
            "-" * (len(stat['group']) + 7),
            f"  Sample Size (n)     : {stat['n']}",
            f"  Arithmetic Mean    : {stat['mean']:.4f}",
            f"  Minimum            : {stat['min']:.4f}",
            f"  Lower Whisker      : {stat['whisker_low']:.4f}",
            f"  1st Quartile (Q1)   : {stat['q1']:.4f}",
            f"  Median (Q2)        : {stat['median']:.4f}",
            f"  3rd Quartile (Q3)   : {stat['q3']:.4f}",
            f"  Upper Whisker      : {stat['whisker_high']:.4f}",
            f"  Maximum            : {stat['max']:.4f}",
            f"  Interquartile Range: {stat['iqr']:.4f}",
            f"  Standard Deviation : {stat['std']:.4f}",
            f"  Standard Error     : {stat['sem']:.4f}",
            f"  95% CI bounds      : [{stat['ci_lower']:.4f}, {stat['ci_upper']:.4f}]",
            f"  Outliers count     : {len(stat['outliers'])}"
        ]
        return "\n".join(output)

    def _export_image_action(self):
        if self.df is None:
            return
            
        file_path = filedialog.asksaveasfilename(
            title="Save Box Plot Image",
            defaultextension=".png",
            filetypes=[
                ("PNG Image (*.png)", "*.png"),
                ("SVG Vector (*.svg)", "*.svg"),
                ("PDF Document (*.pdf)", "*.pdf"),
                ("JPEG Image (*.jpg;*.jpeg)", "*.jpg;*.jpeg")
            ]
        )
        
        if not file_path:
            return
            
        try:
            self.figure.savefig(file_path, dpi=300, facecolor=self.figure.get_facecolor(), edgecolor='none')
            messagebox.showinfo("Export Successful", f"Plot successfully saved to:\n{os.path.basename(file_path)}")
        except Exception as e:
            messagebox.showerror("Export Failed", f"Could not save image:\n{str(e)}")

    def _export_stats_action(self):
        if not self.summary_stats:
            return
            
        file_path = filedialog.asksaveasfilename(
            title="Export Statistics File",
            defaultextension=".txt",
            filetypes=[
                ("Text File (*.txt)", "*.txt"),
                ("CSV File (*.csv)", "*.csv")
            ]
        )
        
        if not file_path:
            return
            
        try:
            if file_path.endswith('.csv'):
                export_df = pd.DataFrame(self.summary_stats)
                # Convert outliers list to string for CSV compatibility
                export_df['outliers'] = export_df['outliers'].apply(lambda x: str(x))
                export_df.to_csv(file_path, index=False)
            else:
                # Aggregate raw text report for all groups
                output = []
                for stat in self.summary_stats:
                    output.append(self._generate_single_raw_report(stat))
                    output.append("\n" + "="*50 + "\n")
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("\n".join(output))
                    
            messagebox.showinfo("Export Successful", f"Statistics successfully saved to:\n{os.path.basename(file_path)}")
        except Exception as e:
            messagebox.showerror("Export Failed", f"Could not save statistics:\n{str(e)}")

if __name__ == "__main__":
    app = BoxPlotApp()
    app.mainloop()

