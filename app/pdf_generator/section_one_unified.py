import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from pprint import pprint
from app.utils.i18n_utils import get_string

pd.set_option('future.no_silent_downcasting', True)

# EXPERTISE_MAPPING is removed and will be fetched using get_string

# def visualise_percent_correct_by_topic_and_subtopic(data): # Original commented out
#     """
#     Visualizes Percent Correct by topic and subtopic as a grouped bar chart,
#     with each group individually sorted in descending order.
#     """
#     # ... (original commented code remains commented)


def visualise_percent_correct_by_topic(input_data, language_code: str, translations: dict):
    """
    Visualizes Percent Correct by topic as a bar chart.
    """
    if not input_data or "by_topic" not in input_data or not input_data.get("by_topic"):
        df = pd.DataFrame(columns=["Topic", "Percent Correct", "Total", "Obtained"])
    else:
        combined_data = []
        by_topic_values_data = input_data.get("by_topic_values", {})
        for topic, percent_correct_raw in input_data["by_topic"].items():
            percent_correct_scaled = (percent_correct_raw * 100) if pd.notna(percent_correct_raw) else np.nan
            topic_values = by_topic_values_data.get(topic, {})
            total_score = topic_values.get('total', np.nan)
            obtained_score = topic_values.get('obtained', np.nan)
            combined_data.append({
                "Topic": topic,
                "Percent Correct": percent_correct_scaled,
                "Total": total_score,
                "Obtained": obtained_score
            })
        df = pd.DataFrame(combined_data)

    if df.empty:
        fig, ax = plt.subplots(figsize=(12, 4))
        ax.text(0.5, 0.5, get_string('section_one.no_data_topic_performance', language_code, translations),
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(get_string('section_one.performance_analysis_title', language_code, translations), fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig

    df_sorted = df.sort_values('Topic', ascending=False)
    fig, ax = plt.subplots(figsize=(12, 4))
    bars = []
    for i, (_, row) in enumerate(df_sorted.iterrows()):
        plot_height = row['Percent Correct'] if pd.notna(row['Percent Correct']) else 0
        bar_container = ax.barh(row['Topic'], plot_height, alpha=0.8, edgecolor='black', label=row['Topic'])
        bars.extend(bar_container)

    for i, (bar_patch, (_, row)) in enumerate(zip(bars, df_sorted.iterrows())):
        pc_val = row['Percent Correct']
        obt_val = row['Obtained']
        tot_val = row['Total']
        if pd.isna(pc_val):
            label_text = get_string('common.not_applicable_abbreviated', language_code, translations)
        else:
            obt_display = obt_val if pd.notna(obt_val) else 0
            tot_display = tot_val if pd.notna(tot_val) else 0
            label_text = f"{pc_val:.1f}% ({obt_display:.0f}/{tot_display:.0f})"
        
        width = bar_patch.get_width()
        y_val = bar_patch.get_y() + bar_patch.get_height() / 2
        if pd.notna(pc_val) and width > 80:
            ax.text(width - 2, y_val, label_text, va='center', ha='right', fontweight='bold', fontsize=9)
        else:
            ax.text(width + 1, y_val, label_text, va='center', fontweight='bold', fontsize=9)

    ax.set_ylabel(get_string('common.topic', language_code, translations), fontsize=12)
    ax.set_xlabel(get_string('common.score_percentage', language_code, translations), fontsize=12)
    ax.set_title(get_string('section_one.performance_analysis_title', language_code, translations), fontsize=16)
    ax.set_xlim(0, 100)
    ax.grid(axis='x', linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.close(fig)
    return fig


def format_best_and_worst_topic_to_string(input_data, language_code: str, translations: dict):
    """
    Format best and worst topic by Percent Correct into string.
    """
    if not input_data or "by_topic" not in input_data or not input_data.get("by_topic"):
        na_string = get_string('common.not_applicable_abbreviated', language_code, translations)
        return {"best_subject": na_string, "worst_subject": na_string}

    combined_data = []
    by_topic_values_data = input_data.get("by_topic_values", {})
    for topic, percent_correct_raw in input_data["by_topic"].items():
        percent_correct_scaled = (percent_correct_raw * 100) if pd.notna(percent_correct_raw) else np.nan
        topic_values = by_topic_values_data.get(topic, {})
        total_score = topic_values.get('total', np.nan)
        obtained_score = topic_values.get('obtained', np.nan)
        combined_data.append({
            "Topic": topic,
            "Percent Correct": percent_correct_scaled,
            "Total": total_score,
            "Obtained": obtained_score
        })
    df = pd.DataFrame(combined_data)

    if df.empty or df['Percent Correct'].isna().all():
        na_string = get_string('common.not_applicable_abbreviated', language_code, translations)
        return {"best_subject": na_string, "worst_subject": na_string}

    result = {}
    best_idx = df['Percent Correct'].idxmax()
    best_row = df.loc[best_idx]
    score_str = get_string('common.score', language_code, translations)
    best_subject = f"{best_row['Topic']} - {score_str} {best_row['Percent Correct']:.1f}% ({best_row['Obtained']:.1f}/{best_row['Total']:.1f})"
    result['best_subject'] = best_subject

    worst_idx = df['Percent Correct'].idxmin()
    worst_row = df.loc[worst_idx]
    worst_subject = f"{worst_row['Topic']} - {score_str} {worst_row['Percent Correct']:.1f}% ({worst_row['Obtained']:.1f}/{worst_row['Total']:.1f})"
    result['worst_subject'] = worst_subject
    return result


def visualise_percent_correct_by_topic_and_subtopic(input_data, language_code: str, translations: dict):
    """
    Visualizes Percent Correct by topic and subtopic as a grouped bar chart,
    with each group individually sorted in descending order.
    """
    if (not input_data
        or "by_topic_and_subtopic" not in input_data
        or not input_data.get("by_topic_and_subtopic")):
        df = pd.DataFrame(columns=["Topic", "Subtopic", "Percent Correct", "Total", "Obtained"])
    else:
        combined_data = []
        by_topic_subtopic_values_data = input_data.get("by_topic_and_subtopic_values", {})
        for topic, subtopics_pc in input_data["by_topic_and_subtopic"].items():
            topic_values_data = by_topic_subtopic_values_data.get(topic, {})
            for subtopic, percent_correct_raw in subtopics_pc.items():
                percent_correct_scaled = (percent_correct_raw * 100) if pd.notna(percent_correct_raw) else np.nan
                subtopic_values = topic_values_data.get(subtopic, {})
                total_score = subtopic_values.get('total', np.nan)
                obtained_score = subtopic_values.get('obtained', np.nan)
                combined_data.append({
                    "Topic": topic,
                    "Subtopic": subtopic,
                    "Percent Correct": percent_correct_scaled,
                    "Total": total_score,
                    "Obtained": obtained_score
                })
        df = pd.DataFrame(combined_data)

    if df.empty:
        fig, ax = plt.subplots(figsize=(12, 8))
        ax.text(0.5, 0.5, get_string('section_one.no_data_topic_subtopic_performance', language_code, translations),
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(get_string('section_one.performance_analysis_topic_subtopic_title', language_code, translations), fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig

    df_sorted = df.sort_values(by=["Topic", "Subtopic"], ascending=[False, False])
    fig, ax = plt.subplots(figsize=(12, 8))
    topics = df_sorted["Topic"].unique()
    y_positions = []
    labels = []
    bar_containers = []
    current_y = 0

    for topic in topics:
        sub_df = df_sorted[df_sorted["Topic"] == topic]
        y_vals = list(range(current_y, current_y + len(sub_df)))
        y_positions.extend(y_vals)
        labels.extend([sub for sub in sub_df["Subtopic"]])
        plot_heights = sub_df['Percent Correct'].apply(lambda x: x if pd.notna(x) else 0)
        bar_collection = ax.barh(y_vals, plot_heights, label=topic, alpha=0.8, edgecolor="black")
        bar_containers.append((topic, bar_collection))

        for i, (bar_patch, y_val) in enumerate(zip(bar_collection, y_vals)):
            row = sub_df.iloc[i]
            pc_val = row['Percent Correct']
            obt_val = row['Obtained']
            tot_val = row['Total']
            if pd.isna(pc_val):
                label_text = get_string('common.not_applicable_abbreviated', language_code, translations)
            else:
                obt_display = obt_val if pd.notna(obt_val) else 0
                tot_display = tot_val if pd.notna(tot_val) else 0
                label_text = f"{pc_val:.1f}% ({obt_display:.0f}/{tot_display:.0f})"
            
            width = bar_patch.get_width()
            if pd.notna(pc_val) and width > 80:
                ax.text(width - 2, y_val, label_text, va='center', ha='right', fontweight='bold', fontsize=9)
            else:
                ax.text(width + 1, y_val, label_text, va='center', fontweight='bold', fontsize=9)
        current_y += len(sub_df) + 1

    ax.set_yticks(y_positions)
    ax.set_yticklabels(labels)
    ax.set_ylabel(get_string('common.subtopic', language_code, translations), fontsize=12)
    ax.set_xlabel(get_string('common.score_percentage', language_code, translations), fontsize=12)
    ax.set_xlim(0, 100)
    ax.set_title(get_string('section_one.performance_analysis_topic_subtopic_title', language_code, translations), fontsize=16)
    
    legend_topics = [item[0] for item in bar_containers[::-1]]
    legend_bars = [item[1] for item in bar_containers[::-1]]
    ax.legend(legend_bars, legend_topics, title=get_string('common.topic', language_code, translations))
    
    plt.grid(axis='x', linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.close(fig)
    return fig


def visualise_percent_correct_by_complexity_and_type(data, language_code: str, translations: dict):
    structured_data = {}
    # Original keys for EXPERTISE_MAPPING
    expertise_keys = ["low_rem", "low_apply", "low_eval", "med_rem", "med_apply", "med_eval", "hi_rem", "hi_apply", "hi_eval"]

    for topic, subtopic_data in data.items():
        for subtopic_name, complexities in subtopic_data.items():
            key = f"[{topic}]\n{subtopic_name}"
            structured_data[key] = {
                get_string(f'section_one.expertise_mapping.{k}', language_code, translations): v 
                for k, v in complexities.items() if k in expertise_keys
            }

    df = pd.DataFrame.from_dict(structured_data, orient="index")
    df = df.replace([None, 'None', 'NaN', 'nan'], np.nan).infer_objects(copy=False)
    
    # Ensure correct column order based on translated expertise_keys
    ordered_columns = [get_string(f'section_one.expertise_mapping.{k}', language_code, translations) for k in expertise_keys]
    df = df.reindex(columns=[col for col in ordered_columns if col in df.columns]).sort_index()


    plt.figure(figsize=(12, 8))
    sns.heatmap(df, annot=True, cmap='coolwarm_r', cbar_kws={'label': get_string('common.percent_correct', language_code, translations)})
    plt.title(get_string('section_one.performance_analysis_complexity_title', language_code, translations), fontsize=16)
    plt.ylabel(get_string('section_one.topic_subtopic_axis_label', language_code, translations), fontsize=12)
    plt.yticks(rotation=0)
    plt.xlabel(get_string('section_one.complexity_type_axis_label', language_code, translations), fontsize=12)
    plt.xticks(rotation=0)
    plt.tight_layout()
    fig = plt.gcf()
    plt.close(fig)
    return fig


def visualise_time_spent_by_topic(input_data, language_code: str, translations: dict):
    """
    Visualizes Time Spent by topic as a bar chart.
    """
    if not input_data or "by_topic" not in input_data or not input_data.get("by_topic"):
        fig, ax = plt.subplots(figsize=(12, 4))
        ax.text(0.5, 0.5, get_string('section_one.no_data_time_spent_topic', language_code, translations),
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(get_string('section_one.time_spent_topic_title', language_code, translations), fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig

    time_data = []
    for topic, time_spent_raw in input_data["by_topic"].items():
        time_data.append({
            "Topic": topic,
            "Time Spent": time_spent_raw if pd.notna(time_spent_raw) else np.nan
        })
    df = pd.DataFrame(time_data)

    if df.empty:
        fig, ax = plt.subplots(figsize=(12, 4))
        ax.text(0.5, 0.5, get_string('section_one.no_data_time_spent_topic', language_code, translations),
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(get_string('section_one.time_spent_topic_title', language_code, translations), fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig

    df_sorted = df.sort_values('Topic', ascending=False)
    if df_sorted["Time Spent"].notna().any():
        x_max = df_sorted[df_sorted["Time Spent"].notna()]["Time Spent"].max()
    else:
        x_max = 1

    fig, ax = plt.subplots(figsize=(12, 4))
    bars = []
    for i, (_, row) in enumerate(df_sorted.iterrows()):
        plot_height = row['Time Spent'] if pd.notna(row['Time Spent']) else 0
        bar_container = ax.barh(row['Topic'], plot_height, alpha=0.8, edgecolor='black', label=row['Topic'])
        bars.extend(bar_container)

    for i, (bar_patch, (_, row)) in enumerate(zip(bars, df_sorted.iterrows())):
        ts_val = row['Time Spent']
        if pd.isna(ts_val):
            label_text = get_string('common.not_applicable_abbreviated', language_code, translations)
        else:
            label_text = f"{ts_val:.1f}"
        
        width = bar_patch.get_width()
        if pd.notna(ts_val) and x_max > 0 and width > 0.8 * x_max :
            x_pos = width - (0.07 * x_max)
            color = 'black'
        else:
            x_pos = width + (0.03 * x_max)
            color = 'black'

        ax.text(x_pos, bar_patch.get_y() + bar_patch.get_height()/2, label_text, 
                va='center', fontweight='bold', fontsize=9, color=color)

    ax.set_ylabel(get_string('common.topic', language_code, translations), fontsize=12)
    ax.set_xlabel(get_string('common.time_spent_minutes', language_code, translations), fontsize=12)
    ax.set_title(get_string('section_one.time_spent_topic_title', language_code, translations), fontsize=16)
    ax.grid(axis='x', linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.close(fig)
    return fig


def visualise_time_spent_by_topic_and_subtopic(input_data, language_code: str, translations: dict):
    """
    Visualizes time spent by topic and subtopic as a grouped bar chart.
    """
    if not input_data or not isinstance(input_data, dict):
        fig, ax = plt.subplots(figsize=(12, 8))
        ax.text(0.5, 0.5, get_string('section_one.no_data_time_spent_topic_subtopic', language_code, translations),
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(get_string('section_one.time_spent_topic_subtopic_title', language_code, translations), fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig

    structured_data = []
    for topic, subtopics in input_data.items():
        if isinstance(subtopics, dict):
            for subtopic, time_spent_raw in subtopics.items():
                structured_data.append([
                    topic, subtopic,
                    time_spent_raw if pd.notna(time_spent_raw) else np.nan
                ])
    df = pd.DataFrame(structured_data, columns=["Topic", "Subtopic", "Time Spent"])

    if df.empty:
        fig, ax = plt.subplots(figsize=(12, 8))
        ax.text(0.5, 0.5, get_string('section_one.no_data_time_spent_topic_subtopic', language_code, translations),
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(get_string('section_one.time_spent_topic_subtopic_title', language_code, translations), fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig

    df_sorted = df.sort_values(by=["Topic", "Subtopic"], ascending=[False, False])
    if df_sorted["Time Spent"].notna().any():
        x_max = df_sorted[df_sorted["Time Spent"].notna()]["Time Spent"].max()
    else:
        x_max = 1
    
    fig, ax = plt.subplots(figsize=(12, 8))
    topics = df_sorted["Topic"].unique()
    y_positions = []
    labels = []
    bar_containers = []
    current_y = 0

    for topic in topics:
        sub_df = df_sorted[df_sorted["Topic"] == topic]
        y_vals = list(range(current_y, current_y + len(sub_df)))
        y_positions.extend(y_vals)
        labels.extend([sub for sub in sub_df["Subtopic"]])
        plot_heights = sub_df['Time Spent'].apply(lambda x: x if pd.notna(x) else 0)
        bar_collection = ax.barh(y_vals, plot_heights, label=topic, alpha=0.8, edgecolor="black")
        bar_containers.append((topic, bar_collection))

        for i, (bar_patch, y_val) in enumerate(zip(bar_collection, y_vals)):
            row_data = sub_df.iloc[i]
            ts_val = row_data["Time Spent"]
            if pd.isna(ts_val):
                label_text = get_string('common.not_applicable_abbreviated', language_code, translations)
            else:
                label_text = f"{ts_val:.0f}"
            
            width = bar_patch.get_width()
            if pd.notna(ts_val) and x_max > 0 and width > 0.8 * x_max:
                x_pos = width - (0.07 * x_max)
                color = 'black'
            else:
                x_pos = width + (0.03 * x_max)
                color = 'black'
            ax.text(x_pos, y_val, label_text, va='center', fontweight='bold', fontsize=9, color=color)
        current_y += len(sub_df) + 1

    ax.set_yticks(y_positions)
    ax.set_yticklabels(labels)
    ax.set_ylabel(get_string('common.subtopic', language_code, translations), fontsize=12)
    ax.set_xlabel(get_string('common.time_spent_minutes', language_code, translations), fontsize=12)
    ax.set_title(get_string('section_one.time_spent_topic_subtopic_title', language_code, translations), fontsize=16)
    
    if df_sorted["Time Spent"].notna().any(): # Check if x_max is based on actual data
        ax.set_xlim(0, x_max * 1.07 if x_max > 0 else 1.07) # Ensure x_max is positive for multiplication
    else:
        ax.set_xlim(0, 1.07) # Default if no data

    legend_topics = [item[0] for item in bar_containers[::-1]]
    legend_bars = [item[1] for item in bar_containers[::-1]]
    ax.legend(legend_bars, legend_topics, title=get_string('common.topic', language_code, translations))
    
    plt.grid(axis='x', linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.close(fig)
    return fig


def visualise_time_spent_by_complexity_and_type(data, language_code: str, translations: dict):
    """
    Visualizes time spent by complexity and type as a heatmap.
    """
    structured_data = {}
    expertise_keys = ["low_rem", "low_apply", "low_eval", "med_rem", "med_apply", "med_eval", "hi_rem", "hi_apply", "hi_eval"]

    for topic, subtopics in data.items():
        for subtopic, complexities in subtopics.items():
            key = f"{topic}/{subtopic}"
            structured_data[key] = {
                get_string(f'section_one.expertise_mapping.{k}', language_code, translations): v 
                for k, v in complexities.items() if k in expertise_keys
            }

    df = pd.DataFrame.from_dict(structured_data, orient="index")
    df = df.replace([None, 'None', 'NaN', 'nan'], np.nan).infer_objects(copy=False)
    
    ordered_columns = [get_string(f'section_one.expertise_mapping.{k}', language_code, translations) for k in expertise_keys]
    # Filter ordered_columns to only include those present in df to avoid KeyErrors if some complexities are missing
    df = df.reindex(columns=[col for col in ordered_columns if col in df.columns])

    fig, ax = plt.subplots(figsize=(12, 6))
    # Using section_one.time_spent_cbar_label, assuming it's 'Time Spent (minutes)'
    sns.heatmap(df, annot=True, cmap='OrRd', cbar_kws={'label': get_string('section_one.time_spent_cbar_label', language_code, translations)}, fmt=".0f", ax=ax)
    plt.title(get_string('section_one.time_spent_complexity_title', language_code, translations))
    plt.ylabel(get_string('section_one.topic_subtopic_axis_label', language_code, translations)) # Reused: "[Topic] & Subtopic"
    plt.xlabel(get_string('section_one.complexity_type_axis_label', language_code, translations)) # Reused: "Complexity & Type"
    plt.tight_layout()
    plt.close(fig)
    return fig


def visualise_awareness_bands(awareness_bands_data, language_code: str, translations: dict):
    """
    Visualizes awareness bands as a scatter plot.
    """
    expertise_keys_awareness = ["low_rem", "low_apply", "low_eval", "med_rem", "med_apply", "med_eval", "hi_rem", "hi_apply", "hi_eval"]
    expertise_order = [get_string(f'section_one.expertise_mapping_awareness.{k}', language_code, translations) for k in expertise_keys_awareness]

    structured_data = []
    for topic, subtopics in awareness_bands_data.items():
        for subtopic, expertise_key_from_data in subtopics.items():
            if expertise_key_from_data in expertise_keys_awareness: # ensure the key from data is valid
                translated_expertise_label = get_string(f'section_one.expertise_mapping_awareness.{expertise_key_from_data}', language_code, translations)
                structured_data.append([topic, subtopic, translated_expertise_label])

    df = pd.DataFrame(structured_data, columns=["Topic", "Subtopic", "Expertise Label"])

    if df.empty: # Handle case with no valid awareness data
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.text(0.5, 0.5, get_string('section_one.no_data_awareness_bands', language_code, translations), 
                ha='center', va='center', fontsize=12, color='gray')
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(get_string('section_one.awareness_bands_title', language_code, translations), fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig


    df["Expertise Level"] = df["Expertise Label"].apply(lambda x: expertise_order.index(x) if x in expertise_order else -1) # Handle if a label isn't in order
    df = df[df["Expertise Level"] != -1] # Filter out invalid ones

    df["Topic-Subtopic"] = df["Topic"] + "/" + df["Subtopic"]
    df["Y-Position"] = range(len(df))

    dummy_data = pd.DataFrame({
        "Expertise Level": range(len(expertise_order)),
        "Y-Position": [-1] * len(expertise_order),
    })

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.set_xticks(range(len(expertise_order)))
    ax.set_xticklabels(expertise_order, rotation=45, ha="right")

    if not df.empty: # Only plot if there's data
        ax.scatter(df["Expertise Level"], df["Y-Position"], color="red", s=150, label=get_string('section_one.student_level_legend', language_code, translations), marker="o")
        ax.set_yticks(df["Y-Position"]) # Set y-ticks based on actual data points
        ax.set_yticklabels(df["Topic-Subtopic"]) # Labels for these points
    else: # No data to plot, keep y-axis clear or minimal
        ax.set_yticks([])
        ax.set_yticklabels([])


    ax.scatter(dummy_data["Expertise Level"], dummy_data["Y-Position"], alpha=0)
    
    ax.set_title(get_string('section_one.awareness_bands_title', language_code, translations))
    ax.set_xlabel(get_string('section_one.expertise_band_axis_label', language_code, translations))
    ax.set_ylabel(get_string('section_one.topic_subtopic_slash_axis_label', language_code, translations))
    
    if not df.empty: # Only show legend if there's data
      ax.legend()
    plt.grid(axis='x', linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.close(fig)
    return fig


def visualise_topic_bands_table(topic_bands_data, language_code: str, translations: dict):
    """
    Organizes topic bands into a Matplotlib table figure.
    """
    structured_data = []
    band_keys = ["band_one", "band_two", "band_three", "band_four", "band_five"] # Assuming these are the keys

    for band_key_from_data, topics_in_band in topic_bands_data.items():
        # band_key_from_data could be 'band_one', 'band_two' etc.
        if topics_in_band: # Ensure there are topics in the band
            # Translate the band key itself for display, e.g., "band_one" -> "Band One"
            display_band_name = get_string(f'section_one.topic_bands.{band_key_from_data}', language_code, translations)
            topic_list_str = ", ".join([f"{topic}/{subtopic}" for topic, subtopic in topics_in_band])
            structured_data.append([display_band_name, topic_list_str])

    if not structured_data: # Handle case with no topic band data
        fig, ax = plt.subplots(figsize=(10, 2)) # Smaller figure for no data message
        ax.text(0.5, 0.5, get_string('section_one.no_data_topic_bands', language_code, translations), 
                ha='center', va='center', fontsize=12, color='gray')
        ax.axis("off")
        ax.set_title(get_string('section_one.topic_bands_table_title', language_code, translations), fontsize=14, fontweight="bold", pad=12)
        plt.tight_layout()
        plt.close(fig)
        return fig

    df = pd.DataFrame(structured_data, columns=[
        get_string('section_one.band_level_column', language_code, translations), 
        get_string('common.topics_column', language_code, translations)
    ])

    fig, ax = plt.subplots(figsize=(10, len(df) * 0.6 + 1))
    ax.axis("tight")
    ax.axis("off")
    table = ax.table(cellText=df.values, colLabels=df.columns, cellLoc="center", loc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.auto_set_column_width([0, 1])
    for (i, key) in enumerate(df.columns):
        table[0, i].set_text_props(weight="bold")
    plt.title(get_string('section_one.topic_bands_table_title', language_code, translations), fontsize=14, fontweight="bold", pad=12)
    plt.close(fig)
    return fig


def format_topic_bands_data_to_string(topic_bands_data, language_code: str, translations: dict):
    """
    Organizes topic bands into a formatted strings for display.
    (This function primarily structures data; direct string literals for user display are minimal)
    """
    formatted_bands = {}
    for band_key, pairs in topic_bands_data.items():
        formatted_pairs = []
        for topic_name, subtopic_name in pairs:
            formatted_pairs.append(f"{topic_name} - {subtopic_name}")
        # The band_key itself (e.g., "band_one") is used as a key in the returned dict.
        # If these keys also need to be translatable for some downstream process,
        # that would require a different approach. For now, assuming keys are programmatic.
        formatted_bands[band_key] = ", ".join(formatted_pairs)
    return formatted_bands


def get_section1_figures(data, language_code: str, translations: dict):
    figures = {
        "percent_correct_by_topic": visualise_percent_correct_by_topic(data["percent_correct"], language_code, translations),
        "percent_correct_by_topic_and_subtopic": visualise_percent_correct_by_topic_and_subtopic(data["percent_correct"], language_code, translations),
        "percent_correct_by_complexity_and_type": visualise_percent_correct_by_complexity_and_type(data["percent_correct"]["by_complexity_and_type"], language_code, translations),
        "time_spent_by_topic": visualise_time_spent_by_topic(data["time_spent"], language_code, translations),
        "time_spent_by_topic_and_subtopic": visualise_time_spent_by_topic_and_subtopic(data["time_spent"]["by_topic_and_subtopic"], language_code, translations),
        "time_spent_by_complexity_and_type": visualise_time_spent_by_complexity_and_type(data["time_spent"]["by_complexity_and_type"], language_code, translations),
        "awareness_bands": visualise_awareness_bands(data["sw_analysis"]["awareness_bands"]["percent_correct"], language_code, translations),
        "topic_strength_bands": visualise_topic_bands_table(data["sw_analysis"]["topic_bands"]["percent_correct"], language_code, translations)
    }

    dicts = {
        "best_worst_topics": format_best_and_worst_topic_to_string(data["percent_correct"], language_code, translations),
        "topic_strength_bands": format_topic_bands_data_to_string(data["sw_analysis"]["topic_bands"]["percent_correct"], language_code, translations)
    }

    return figures, dicts