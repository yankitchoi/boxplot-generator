import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from typing import Optional, List, Dict, Any

# Curated premium color palettes
PALETTES = {
    "Slate": ["#475569", "#64748B", "#94A3B8", "#CBD5E1", "#E2E8F0"],
    "Emerald": ["#047857", "#10B981", "#34D399", "#6EE7B7", "#A7F3D0"],
    "Ocean": ["#0369A1", "#0EA5E9", "#38BDF8", "#7DD3FC", "#BAE6FD"],
    "Warm/Amber": ["#B45309", "#F59E0B", "#FBBF24", "#FDE68A", "#FEF3C7"],
    "Sunset/Rose": ["#BE185D", "#F43F5E", "#FB7185", "#FDA4AF", "#FFE4E6"],
    "Grape": ["#6D28D9", "#8B5CF6", "#A78BFA", "#C4B5FD", "#EDE9FE"],
    "Nordic": ["#2E3440", "#3B4252", "#434C5E", "#4C566A", "#D8DEE9"],
    "Cyberpunk": ["#FF007F", "#7B2CBF", "#3A0CA3", "#4CC9F0", "#F72585"],
    "Forest": ["#1E3F20", "#3E5C38", "#6B8E23", "#8FBC8F", "#BC8F8F"],
}

def generate_boxplot(
    fig: plt.Figure,
    df: pd.DataFrame,
    num_cols: Optional[Any] = None,
    group_col1: Optional[str] = None,
    plot_type: str = "Box Plot",  # "Box Plot", "Violin Plot", "Violin + Box"
    palette_name: str = "Ocean",
    orientation: str = "vertical",
    show_notch: bool = False,
    show_outliers: bool = True,
    show_jitter: bool = False,
    show_grid: bool = True,
    show_mean_marker: bool = True,
    show_mean_line: bool = False,
    box_width: float = 0.5,
    jitter_size: float = 12.0,
    jitter_alpha: float = 0.45,
    title: Optional[str] = None,
    xlabel: Optional[str] = None,
    ylabel: Optional[str] = None,
    dark_mode: bool = False,
    bg_color: Optional[str] = None,
    num_col: Optional[str] = None,  # Added for backward compatibility
    group_col: Optional[str] = None, # Added for backward compatibility
    group_col2: Optional[str] = None
) -> None:
    """
    Renders a custom styled Box Plot, Violin Plot, or Hybrid Box-Violin Plot
    on the provided Matplotlib Figure. Supports single, multiple, or double grouping categories.
    """
    fig.clear()
    
    # Resolve backward compatible parameters
    if num_cols is None:
        if num_col is not None:
            num_cols = [num_col]
        else:
            num_cols = []
    elif isinstance(num_cols, str):
        num_cols = [num_cols]
        
    if group_col1 is None and group_col is not None:
        group_col1 = group_col
        
    if not num_cols:
        ax = fig.add_subplot(111)
        ax.text(0.5, 0.5, "No numerical columns selected", ha="center", va="center", color="gray")
        return

    # Determine background colors
    if dark_mode:
        fig_face = bg_color if bg_color else "#242424"
        ax_face = bg_color if bg_color else "#242424"
        text_color = "#E0E0E0"
        grid_color = "#333333"
        spine_color = "#444444"
    else:
        fig_face = bg_color if bg_color else "#FFFFFF"
        ax_face = bg_color if bg_color else "#FFFFFF"
        text_color = "#1E293B"
        grid_color = "#E2E8F0"
        spine_color = "#CBD5E1"

    fig.patch.set_facecolor(fig_face)
    ax = fig.add_subplot(111)
    ax.set_facecolor(ax_face)

    # Clean data & prepare groups
    is_grouped = False
    is_double_grouped = False
    group_names = []
    data_groups = []
    box_colors = []
    positions = []
    box_width_val = box_width
    
    # Get colors from palette
    colors = PALETTES.get(palette_name, PALETTES["Ocean"])
    vert = (orientation == "vertical")

    if group_col1 and group_col1 in df.columns:
        is_grouped = True
        num_col = num_cols[0]
        # Clean NaNs and Infinities
        df_clean = df[df[num_col].notna() & ~np.isinf(df[num_col])].copy()
        df_clean = df_clean[df_clean[group_col1].notna()]
        
        if len(df_clean) == 0:
            ax.text(0.5, 0.5, "No valid data to plot", ha="center", va="center", color="gray")
            return
            
        if group_col2 and group_col2 in df.columns:
            # Two-group (double grouping) mode
            is_double_grouped = True
            df_clean = df_clean[df_clean[group_col2].notna()]
            
            g1_cats = sorted(df_clean[group_col1].unique(), key=str)
            g2_cats = sorted(df_clean[group_col2].unique(), key=str)
            
            if not g1_cats or not g2_cats:
                ax.text(0.5, 0.5, "No valid data to plot", ha="center", va="center", color="gray")
                return
                
            group_names = [str(x) for x in g1_cats]
            
            M = len(g2_cats)
            single_width = box_width / M
            box_width_val = single_width
            
            for i, g1 in enumerate(g1_cats):
                g1_df = df_clean[df_clean[group_col1] == g1]
                for j, g2 in enumerate(g2_cats):
                    g2_df = g1_df[g1_df[group_col2] == g2]
                    values = g2_df[num_col].to_numpy()
                    
                    data_groups.append(values if len(values) > 0 else np.array([]))
                    
                    # Offset calculation to draw boxes side-by-side within cluster
                    offset = (j - (M - 1) / 2) * (single_width * 1.15)
                    pos = (i + 1) + offset
                    positions.append(pos)
                    
                    # Map box color to Category index j of the second variable
                    box_colors.append(colors[j % len(colors)])
            
            # Render custom legend
            import matplotlib.patches as mpatches
            legend_patches = []
            for j, g2 in enumerate(g2_cats):
                color = colors[j % len(colors)]
                legend_patches.append(mpatches.Patch(color=color, label=str(g2)))
            ax.legend(handles=legend_patches, title=group_col2, loc="upper right")
            
        else:
            # One-group mode
            grouped = df_clean.groupby(group_col1, observed=True)
            for name, group_df in sorted(grouped, key=lambda x: str(x[0])):
                group_names.append(str(name))
                data_groups.append(group_df[num_col].to_numpy())
                positions.append(len(positions) + 1)
                box_colors.append(colors[(len(positions) - 1) % len(colors)])
    else:
        # Multi-variable mode (each column is a group)
        for col in num_cols:
            if col in df.columns:
                df_clean = df[df[col].notna() & ~np.isinf(df[col])]
                if len(df_clean) > 0:
                    group_names.append(col)
                    data_groups.append(df_clean[col].to_numpy())
                    positions.append(len(positions) + 1)
                    box_colors.append(colors[(len(positions) - 1) % len(colors)])
                    
        if not data_groups:
            ax.text(0.5, 0.5, "No valid numerical data to plot", ha="center", va="center", color="gray")
            return

    # Render Violins first if selected (so the box plot renders on top)
    if "Violin" in plot_type:
        nonempty_idx = [idx for idx, data in enumerate(data_groups) if len(data) > 0]
        if nonempty_idx:
            v_data = [data_groups[idx] for idx in nonempty_idx]
            v_pos = [positions[idx] for idx in nonempty_idx]
            
            vp = ax.violinplot(
                v_data,
                positions=v_pos,
                vert=vert,
                widths=box_width_val * 1.3 if plot_type == "Violin + Box" else box_width_val,
                showmeans=show_mean_marker and plot_type == "Violin Plot",
                showmedians=plot_type == "Violin Plot",
                showextrema=plot_type == "Violin Plot"
            )
            
            # Style violin bodies
            for i, body in enumerate(vp['bodies']):
                orig_idx = nonempty_idx[i]
                color = box_colors[orig_idx]
                body.set_facecolor(color)
                body.set_alpha(0.4 if plot_type == "Violin + Box" else 0.75)
                body.set_edgecolor("#F8FAFC" if dark_mode else "#1E293B")
                body.set_linewidth(1.0)
                
            # Style violin structural lines
            line_color = "#555555" if dark_mode else "#94A3B8"
            for part_name in ['cmeans', 'cmedians', 'cmins', 'cmaxes', 'cbars']:
                if part_name in vp:
                    vp[part_name].set_color(line_color)
                    vp[part_name].set_linewidth(1.0)

    # Render Boxplot if selected
    if plot_type == "Box Plot" or plot_type == "Violin + Box":
        is_hybrid = (plot_type == "Violin + Box")
        width = box_width_val * 0.2 if is_hybrid else box_width_val
        
        boxprops = dict(
            linewidth=1.2,
            color="#FFFFFF" if (is_hybrid and dark_mode) else ("#1E293B" if is_hybrid else spine_color)
        )
        whiskerprops = dict(
            linewidth=1.0,
            color="#FFFFFF" if (is_hybrid and dark_mode) else ("#1E293B" if is_hybrid else spine_color),
            linestyle="--"
        )
        capprops = dict(
            linewidth=1.0,
            color="#FFFFFF" if (is_hybrid and dark_mode) else ("#1E293B" if is_hybrid else spine_color)
        )
        
        # Custom median styling
        if is_hybrid:
            median_color = "#10B981" if dark_mode else "#059669" # Emerald accent
        else:
            median_color = "#EF4444" if dark_mode else "#B91C1C"
            
        medianprops = dict(linewidth=1.8 if is_hybrid else 2.0, color=median_color)
        
        # Mean line or marker
        meanprops = {}
        if show_mean_marker:
            meanprops = dict(marker="D", markeredgecolor=text_color, markerfacecolor=text_color, markersize=4)
        elif show_mean_line:
            meanprops = dict(linestyle="-", linewidth=1.2, color="#3B82F6" if dark_mode else "#2563EB")
            
        flierprops = dict(
            marker="o",
            markerfacecolor="none",
            markeredgecolor="#EF4444" if dark_mode else "#DC2626",
            markersize=5,
            linestyle="none",
            alpha=0.0 if is_hybrid else (0.7 if show_outliers else 0.0) # Hide outliers in hybrid mode
        )

        bp = ax.boxplot(
            data_groups,
            positions=positions,
            vert=vert,
            notch=show_notch and not is_hybrid,
            patch_artist=True,
            showmeans=show_mean_marker or show_mean_line,
            meanline=show_mean_line,
            showfliers=show_outliers and not is_hybrid,
            boxprops=boxprops,
            whiskerprops=whiskerprops,
            capprops=capprops,
            medianprops=medianprops,
            meanprops=meanprops,
            flierprops=flierprops,
            widths=width
        )

        # Style box fills
        for i, box in enumerate(bp['boxes']):
            if is_hybrid:
                box.set_facecolor("#1E293B" if dark_mode else "#F8FAFC")
                box.set_alpha(0.85)
                box.set_edgecolor("#FFFFFF" if dark_mode else "#1E293B")
            else:
                color = box_colors[i]
                box.set_facecolor(color)
                box.set_alpha(0.85)
                box.set_edgecolor("#F8FAFC" if dark_mode else "#1E293B")

    # Render Jitter data points overlay
    if show_jitter:
        for i, group_data in enumerate(data_groups):
            if len(group_data) == 0:
                continue
            pos = positions[i]
            # Normal distribution jitter
            jitter = np.random.normal(0, box_width_val * 0.08, size=len(group_data))
            
            jitter_color = "#FFFFFF" if dark_mode else "#0F172A"
            if vert:
                ax.scatter(
                    np.full_like(group_data, pos) + jitter,
                    group_data,
                    color=jitter_color,
                    alpha=jitter_alpha,
                    s=jitter_size,
                    zorder=3
                )
            else:
                ax.scatter(
                    group_data,
                    np.full_like(group_data, pos) + jitter,
                    color=jitter_color,
                    alpha=jitter_alpha,
                    s=jitter_size,
                    zorder=3
                )

    # Configure axes labels & limits
    if vert:
        ax.set_xticks(range(1, len(group_names) + 1))
        ax.set_xticklabels(group_names, color=text_color, fontsize=10)
        ax.tick_params(axis='y', colors=text_color, labelsize=10)
    else:
        ax.set_yticks(range(1, len(group_names) + 1))
        ax.set_yticklabels(group_names, color=text_color, fontsize=10)
        ax.tick_params(axis='x', colors=text_color, labelsize=10)

    # Generate labels and title dynamically if not overridden by the user
    primary_num = num_cols[0]
    num_suffix = f" & {len(num_cols) - 1} more" if len(num_cols) > 1 else ""
    
    if not title:
        if is_double_grouped:
            title_text = f"{plot_type} of {primary_num} by {group_col1} & {group_col2}"
        elif is_grouped:
            title_text = f"{plot_type} of {primary_num} by {group_col1}"
        else:
            title_text = f"{plot_type} of {primary_num}{num_suffix}"
    else:
        title_text = title
        
    ax.set_title(title_text, color=text_color, fontsize=12, fontweight="bold", pad=15, family="sans-serif")

    # Determine default labels
    default_x = group_col1 if is_grouped else ("Variables" if len(num_cols) > 1 else "")
    default_y = primary_num if len(num_cols) == 1 else "Values"
    
    if not vert:
        # Swap defaults for horizontal orientation
        default_x, default_y = default_y, default_x

    ax.set_xlabel(xlabel if xlabel is not None else default_x, color=text_color, fontsize=11, labelpad=10, family="sans-serif")
    ax.set_ylabel(ylabel if ylabel is not None else default_y, color=text_color, fontsize=11, labelpad=10, family="sans-serif")

    # Grid style config
    if show_grid:
        grid_axis = 'both' if show_jitter else ('y' if vert else 'x')
        ax.grid(True, which='both', axis=grid_axis, color=grid_color, linestyle=':', linewidth=0.8, zorder=0)
        ax.set_axisbelow(True)

    # Spine styling
    for spine_name, spine in ax.spines.items():
        if spine_name in ['top', 'right']:
            spine.set_visible(False)
        else:
            spine.set_color(spine_color)
            spine.set_linewidth(1.0)
            
    fig.tight_layout()
