import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
from pprint import pprint

pd.set_option('future.no_silent_downcasting', True)

EXPERTISE_MAPPING = {
      "low_rem": "Thấp\nGhi nhớ", "low_apply": "Thấp\nVận dụng", "low_eval": "Thấp\nĐánh giá",
      "med_rem": "Trung bình\nGhi nhớ", "med_apply": "Trung bình\nVận dụng", "med_eval": "Trung bình\nĐánh giá",
      "hi_rem": "Cao\nGhi nhớ", "hi_apply": "Cao\nVận dụng", "hi_eval": "Cao\nĐánh giá"
  }

# def visualise_percent_correct_by_topic_and_subtopic(data):
#     """
#     Visualizes Percent Correct by topic and subtopic as a grouped bar chart,
#     with each group individually sorted in descending order.
#     """
#     # Convert nested dictionary to DataFrame
#     structured_data = []
#     for topic, subtopics in data.items():
#         for subtopic, percent_correct in subtopics.items():
#             structured_data.append([topic, subtopic, percent_correct])

#     # Convert to DataFrame
#     df = pd.DataFrame(structured_data, columns=["Topic", "Subtopic", "Percent Correct"])

#     # Sort each group (topic) individually by percent correct
#     df_sorted = df.sort_values(by=["Topic", "Percent Correct"], ascending=[True, False])

#     # Create figure
#     fig, ax = plt.subplots(figsize=(12, 6))

#     # Unique topics for grouped bars
#     topics = df_sorted["Topic"].unique()
#     x_positions = []
#     labels = []
#     current_x = 0

#     # Assign each topic a group
#     for topic in topics:
#         sub_df = df_sorted[df_sorted["Topic"] == topic]
#         x_vals = list(range(current_x, current_x + len(sub_df)))  # Generate x positions
#         x_positions.extend(x_vals)
#         labels.extend([f"{topic}/{sub}" for sub in sub_df["Subtopic"]])

#         ax.bar(x_vals, sub_df["Percent Correct"], label=topic, alpha=0.8, edgecolor="black")

#         current_x += len(sub_df) + 1  # Add spacing between groups

#     # Formatting
#     ax.set_xticks(x_positions)
#     ax.set_xticklabels(labels, rotation=45, ha="right")
#     ax.set_ylabel("Percent Correct")
#     ax.set_title("Percent Correct by Topic and Subtopic (Sorted Within Each Group)")
#     ax.legend(title="Topic")

#     # Display values on bars
#     for container in ax.containers:
#         ax.bar_label(container, fmt="%.2f", label_type="edge", fontsize=10)

#     plt.grid(axis='y', linestyle='--', alpha=0.7)
#     plt.tight_layout()

#     return plt.gcf()


def visualise_percent_correct_by_topic(input_data):
    """
    Visualizes Percent Correct by topic as a bar chart.
    """
    # Process both data sources at once and create a single DataFrame
    # Create a unified DataFrame from input_data
    if not input_data or "by_topic" not in input_data or not input_data.get("by_topic"):
        # If by_topic is missing or empty, df will be empty.
        df = pd.DataFrame(columns=["Topic", "Percent Correct", "Total", "Obtained"])
    else:
        combined_data = []
        # Ensure by_topic_values exists for .get(), default to empty dict if not present
        by_topic_values_data = input_data.get("by_topic_values", {})

        for topic, percent_correct_raw in input_data["by_topic"].items():
            # Scale to 0-100, keep as NaN if raw is NaN
            percent_correct_scaled = (percent_correct_raw * 100) if pd.notna(percent_correct_raw) else np.nan
            
            topic_values = by_topic_values_data.get(topic, {}) # Get values for current topic, or empty dict
            total_score = topic_values.get('total', np.nan) # Default to NaN if 'total' is missing
            obtained_score = topic_values.get('obtained', np.nan) # Default to NaN if 'obtained' is missing
            
            combined_data.append({
                "Topic": topic,
                "Percent Correct": percent_correct_scaled,
                "Total": total_score,
                "Obtained": obtained_score
            })
        df = pd.DataFrame(combined_data)
    # df is now prepared or empty

    # Handle empty DataFrame case before sorting and plotting
    if df.empty:
        fig, ax = plt.subplots(figsize=(12, 4))
        ax.text(0.5, 0.5, "Không có dữ liệu cho Phân tích hiệu suất theo chủ đề.", # Vietnamese translation
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title('Phân tích hiệu suất theo chủ đề', fontsize=16) # Keep title consistent
        plt.tight_layout()
        fig = plt.gcf()
        plt.close(fig)
        return fig

    # Sort by Topic for consistent display
    df_sorted = df.sort_values('Topic', ascending=False)

    # Create figure and axis for horizontal orientation
    fig, ax = plt.subplots(figsize=(12, 4))

    # Create horizontal bars with default colors
    bars = []
    for i, (_, row) in enumerate(df_sorted.iterrows()):
        # Plot bar at 0 height if 'Percent Correct' is NaN, otherwise use the value
        plot_height = row['Percent Correct'] if pd.notna(row['Percent Correct']) else 0
        
        bar_container = ax.barh(row['Topic'],
                                plot_height,
                                alpha=0.8,
                                edgecolor='black',
                                label=row['Topic'])
        bars.extend(bar_container) # bar_container is a BarContainer, extend appends its patches

    # Add data labels with percentage and obtained/total
    for i, (bar_patch, (_, row)) in enumerate(zip(bars, df_sorted.iterrows())): # bar_patch is an individual bar Rectangle
        pc_val = row['Percent Correct']
        obt_val = row['Obtained']
        tot_val = row['Total']

        if pd.isna(pc_val):
            label_text = "N/A" # Or Vietnamese equivalent like "Không có"
        else:
            # Ensure obtained and total are numbers for formatting, default to 0 if NaN
            obt_display = obt_val if pd.notna(obt_val) else 0
            tot_display = tot_val if pd.notna(tot_val) else 0
            label_text = f"{pc_val:.1f}% ({obt_display:.0f}/{tot_display:.0f})"
        
        width = bar_patch.get_width() # Use bar_patch
        y_val = bar_patch.get_y() + bar_patch.get_height() / 2 # Use bar_patch
        
        # Set threshold for when to place text inside the bar
        # Only place inside if it's a valid, non-NaN bar and width > 80
        if pd.notna(pc_val) and width > 80:
            ax.text(width - 2, y_val, label_text, va='center', ha='right',
                    fontweight='bold', fontsize=9)
        else:
            # Place text outside for smaller bars or N/A labels
            # For N/A, width is 0, so width + 1 is 1.
            ax.text(width + 1, y_val, label_text, va='center',
                    fontweight='bold', fontsize=9)
            
        # ax.text(bar.get_width() + 1, 
        #         bar.get_y() + bar.get_height()/2, 
        #         label_text, 
        #         va='center', 
        #         fontweight='bold',  # Make text bold
        #         fontsize=9)

    # Formatting
    ax.set_ylabel('Chủ đề', fontsize=12)
    ax.set_xlabel('Điểm (%)', fontsize=12)
    ax.set_title('Phân tích hiệu suất theo chủ đề', fontsize=16)
    ax.set_xlim(0, 100)  # Ensure scale matches original (0-100%)

    # Add grid lines for readability
    ax.grid(axis='x', linestyle='--', alpha=0.7)

    plt.tight_layout()
    fig = plt.gcf()
    plt.close(fig)
    return fig


def format_best_and_worst_topic_to_string(input_data):
    """
    Format best and worst topic by Percent Correct into string.
    """
    # Create a unified DataFrame from input_data
    if not input_data or "by_topic" not in input_data or not input_data.get("by_topic"):
        # If by_topic is missing or empty, return N/A for best/worst
        return {"best_subject": "Không có dữ liệu", "worst_subject": "Không có dữ liệu"} # Vietnamese

    combined_data = []
    # Ensure by_topic_values exists for .get(), default to empty dict if not present
    by_topic_values_data = input_data.get("by_topic_values", {})

    for topic, percent_correct_raw in input_data["by_topic"].items():
        # Scale to 0-100, keep as NaN if raw is NaN
        percent_correct_scaled = (percent_correct_raw * 100) if pd.notna(percent_correct_raw) else np.nan
        
        topic_values = by_topic_values_data.get(topic, {}) # Get values for current topic, or empty dict
        total_score = topic_values.get('total', np.nan) # Default to NaN if 'total' is missing
        obtained_score = topic_values.get('obtained', np.nan) # Default to NaN if 'obtained' is missing
        
        combined_data.append({
            "Topic": topic,
            "Percent Correct": percent_correct_scaled,
            "Total": total_score,
            "Obtained": obtained_score
        })
    df = pd.DataFrame(combined_data)

    # Handle case where DataFrame is created but might be empty after filtering,
    # or if all 'Percent Correct' values are NaN.
    if df.empty or df['Percent Correct'].isna().all():
        return {"best_subject": "Không có dữ liệu", "worst_subject": "Không có dữ liệu"} # Vietnamese

    result = {}
    # Find the index of the best and worst subjects based on Percent Correct
    # idxmax/idxmin skip NaNs by default.
    best_idx = df['Percent Correct'].idxmax()
    best_row = df.loc[best_idx]
    best_subject = f"{best_row['Topic']} - Điểm {best_row['Percent Correct']:.1f}% ({best_row['Obtained']:.1f}/{best_row['Total']:.1f})"
    result['best_subject'] = best_subject

    worst_idx = df['Percent Correct'].idxmin()
    worst_row = df.loc[worst_idx]
    worst_subject = f"{worst_row['Topic']} - Điểm {worst_row['Percent Correct']:.1f}% ({worst_row['Obtained']:.1f}/{worst_row['Total']:.1f})"
    result['worst_subject'] = worst_subject

    return result


def visualise_percent_correct_by_topic_and_subtopic(input_data):
    """
    Visualizes Percent Correct by topic and subtopic as a grouped bar chart,
    with each group individually sorted in descending order.
    """
    # Create a unified DataFrame from input_data
    if (not input_data
        or "by_topic_and_subtopic" not in input_data
        or not input_data.get("by_topic_and_subtopic")):
        # If key data is missing or empty, df will be empty.
        df = pd.DataFrame(columns=["Topic", "Subtopic", "Percent Correct", "Total", "Obtained"])
    else:
        combined_data = []
        # Ensure by_topic_and_subtopic_values exists, default to empty dict
        by_topic_subtopic_values_data = input_data.get("by_topic_and_subtopic_values", {})

        for topic, subtopics_pc in input_data["by_topic_and_subtopic"].items():
            topic_values_data = by_topic_subtopic_values_data.get(topic, {}) # Values for current topic
            for subtopic, percent_correct_raw in subtopics_pc.items():
                percent_correct_scaled = (percent_correct_raw * 100) if pd.notna(percent_correct_raw) else np.nan
                
                subtopic_values = topic_values_data.get(subtopic, {}) # Values for current subtopic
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
    # df is now prepared or empty
    # Handle empty DataFrame case before sorting and plotting
    if df.empty:
        fig, ax = plt.subplots(figsize=(12, 8))
        ax.text(0.5, 0.5, "Không có dữ liệu cho Phân tích hiệu suất theo chủ đề và tiểu nội dung.", # Vietnamese
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title('Phân tích hiệu suất theo chủ đề và tiểu nội dung', fontsize=16) # Vietnamese
        plt.tight_layout()
        fig = plt.gcf()
        plt.close(fig)
        return fig

    df_sorted = df.sort_values(by=["Topic", "Subtopic"], ascending=[False, False])

    # Create figure
    fig, ax = plt.subplots(figsize=(12, 8))  # Adjusted figure size for horizontal orientation

    # Unique topics for grouped bars
    topics = df_sorted["Topic"].unique()
    y_positions = []
    labels = []
    bar_containers = []
    current_y = 0

    # Assign each topic a group
    for topic in topics:
        sub_df = df_sorted[df_sorted["Topic"] == topic]
        y_vals = list(range(current_y, current_y + len(sub_df)))  # Generate y positions
        y_positions.extend(y_vals)
        labels.extend([sub for sub in sub_df["Subtopic"]])
        # labels.extend([f"{topic} | {sub}" for sub in sub_df["Subtopic"]])

        # Plot bar at 0 height if 'Percent Correct' is NaN, otherwise use the value
        plot_heights = sub_df['Percent Correct'].apply(lambda x: x if pd.notna(x) else 0)
        
        bar_collection = ax.barh(y_vals, plot_heights, label=topic, alpha=0.8, edgecolor="black")
        bar_containers.append((topic, bar_collection))

        # Add custom labels with percentage and marks
        for i, (bar_patch, y_val) in enumerate(zip(bar_collection, y_vals)): # Iterate over individual bar patches
            row = sub_df.iloc[i]
            pc_val = row['Percent Correct']
            obt_val = row['Obtained']
            tot_val = row['Total']

            if pd.isna(pc_val):
                label_text = "N/A" # Or Vietnamese "Không có"
            else:
                obt_display = obt_val if pd.notna(obt_val) else 0
                tot_display = tot_val if pd.notna(tot_val) else 0
                label_text = f"{pc_val:.1f}% ({obt_display:.0f}/{tot_display:.0f})"
            
            width = bar_patch.get_width()
            
            if pd.notna(pc_val) and width > 80:
                ax.text(width - 2, y_val, label_text, va='center', ha='right',
                        fontweight='bold', fontsize=9)
            else:
                ax.text(width + 1, y_val, label_text, va='center',
                        fontweight='bold', fontsize=9)

        current_y += len(sub_df) + 1  # Add spacing between groups

    # Formatting
    ax.set_yticks(y_positions)
    ax.set_yticklabels(labels)
    ax.set_ylabel("Chủ đề phụ", fontsize=12)
    ax.set_xlabel("Điểm (%)", fontsize=12)
    ax.set_xlim(0, 100)
    ax.set_title("Phân tích hiệu suất theo chủ đề và tiểu nội dung", fontsize=16)
    # ax.legend(title="Topic")
        
    # For the legend to match exactly with the bar order (top to bottom):
    legend_topics = [item[0] for item in bar_containers[::-1]]
    legend_bars = [item[1] for item in bar_containers[::-1]]
    ax.legend(legend_bars, legend_topics, title="Chủ đề")

    plt.grid(axis='x', linestyle='--', alpha=0.7)

    plt.tight_layout()
    fig = plt.gcf()
    plt.close(fig)
    return fig


def visualise_percent_correct_by_complexity_and_type(data):
    structured_data = {}
    for topic, subtopic in data.items():
        for subtopic, complexities in subtopic.items():
            key = f"[{topic}]\n{subtopic}"
            structured_data[key] = {EXPERTISE_MAPPING[k]: v for k, v in complexities.items() if k in EXPERTISE_MAPPING}  # Apply mapping

    df = pd.DataFrame.from_dict(structured_data, orient="index")
    df = df.replace([None, 'None', 'NaN', 'nan'], np.nan).infer_objects(copy=False)
    df = df.sort_index()

    plt.figure(figsize=(12, 8))
    sns.heatmap(df, annot=True, cmap='coolwarm_r', cbar_kws={'label': "Phần trăm chính xác"})
    plt.title("Phân tích hiệu suất theo mức độ phức hợp của nhận thức", fontsize=16)
    plt.ylabel("[Chủ đề] & Tiểu nội dung", fontsize=12)
    plt.yticks(rotation=0)
    plt.xlabel("Độ phức hợp & Loại", fontsize=12)
    plt.xticks(rotation=0)
    plt.tight_layout()
    fig = plt.gcf()
    plt.close(fig)
    return fig  # Return the current figure


def visualise_time_spent_by_topic(input_data):
    """
    Visualizes Time Spent by topic as a bar chart.
    """
    # Check for empty input_data or empty "by_topic" dictionary
    if not input_data or "by_topic" not in input_data or not input_data.get("by_topic"):
        fig, ax = plt.subplots(figsize=(12, 4))
        ax.text(0.5, 0.5, "Không có dữ liệu cho Thời gian theo chủ đề.", # Vietnamese
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title('Thời gian theo chủ đề', fontsize=16) # Vietnamese
        plt.tight_layout()
        fig = plt.gcf()
        plt.close(fig)
        return fig

    time_data = []
    for topic, time_spent_raw in input_data["by_topic"].items():
        time_data.append({
            "Topic": topic,
            "Time Spent": time_spent_raw if pd.notna(time_spent_raw) else np.nan # Ensure NaNs are preserved
        })
    df = pd.DataFrame(time_data)

    # Additional check if df is empty after processing (e.g., if input_data["by_topic"] was an empty dict)
    if df.empty: # Should be caught by the first check, but good for robustness
        fig, ax = plt.subplots(figsize=(12, 4))
        ax.text(0.5, 0.5, "Không có dữ liệu cho Thời gian theo chủ đề.", # Vietnamese
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title('Thời gian theo chủ đề', fontsize=16) # Vietnamese
        plt.tight_layout()
        fig = plt.gcf()
        plt.close(fig)
        return fig

    # Sort by Topic for consistent display
    df_sorted = df.sort_values('Topic', ascending=False)
    # Handle cases where all 'Time Spent' might be NaN, which would make x_max NaN
    if df_sorted["Time Spent"].notna().any():
        x_max = df_sorted[df_sorted["Time Spent"].notna()]["Time Spent"].max()
    else: # All values are NaN or df is empty (though covered above)
        x_max = 1 # Default x_max if no valid data to prevent errors, plot will show N/A

    # Create figure and axis for horizontal orientation
    fig, ax = plt.subplots(figsize=(12, 4))

    # Create horizontal bars with default colors
    bars = []
    for i, (_, row) in enumerate(df_sorted.iterrows()):
        # Plot bar at 0 height if 'Time Spent' is NaN, otherwise use the value
        plot_height = row['Time Spent'] if pd.notna(row['Time Spent']) else 0
        
        bar_container = ax.barh(row['Topic'],
                                plot_height,
                                alpha=0.8,
                                edgecolor='black',
                                label=row['Topic'])
        bars.extend(bar_container) # bar_container is a BarContainer

    # Add data labels with dynamic positioning
    for i, (bar_patch, (_, row)) in enumerate(zip(bars, df_sorted.iterrows())): # bar_patch is an individual bar Rectangle
        ts_val = row['Time Spent']

        if pd.isna(ts_val):
            label_text = "N/A" # Or Vietnamese "Không có"
        else:
            label_text = f"{ts_val:.1f}"
        
        width = bar_patch.get_width()

        # Dynamic positioning logic, ensure x_max is not 0 to avoid division by zero if all values are 0
        # and ensure ts_val is not NaN for positioning inside the bar
        if pd.notna(ts_val) and x_max > 0 and width > 0.8 * x_max :
            # Place text inside the bar near the end
            x_pos = width - (0.07 * x_max)  # x% padding from end
            color = 'black'  # Use white text for inside dark bars
        else:
            # Place text outside the bar
            x_pos = width + (0.03 * x_max)  # x% padding from end of bar
            color = 'black'

        ax.text(x_pos, 
                bar_patch.get_y() + bar_patch.get_height()/2,
                label_text, 
                va='center', 
                fontweight='bold',  # Make text bold
                fontsize=9,
                color=color
                )

    # Formatting
    ax.set_ylabel('Chủ đề', fontsize=12)
    ax.set_xlabel('Thời gian sử dụng (phút)', fontsize=12)
    ax.set_title('Thời gian theo chủ đề', fontsize=16)

    # Add grid lines for readability
    ax.grid(axis='x', linestyle='--', alpha=0.7)

    plt.tight_layout()
    fig = plt.gcf()
    plt.close(fig)
    return fig


# def visualise_time_spent_by_topic_and_subtopic(data):
#     """
#     Visualizes time spent by topic and subtopic as a grouped bar chart,
#     with each group individually sorted in descending order.
#     """
#     # Convert nested dictionary to DataFrame
#     structured_data = []
#     for topic, subtopics in data.items():
#         for subtopic, time_spent in subtopics.items():
#             structured_data.append([topic, subtopic, time_spent])

#     # Convert to DataFrame
#     df = pd.DataFrame(structured_data, columns=["Topic", "Subtopic", "Time Spent"])

#     # Sort each group (topic) individually by time spent
#     df_sorted = df.sort_values(by=["Topic", "Time Spent"], ascending=[True, False])

#     # Create figure
#     fig, ax = plt.subplots(figsize=(12, 6))

#     # Unique topics for grouped bars
#     topics = df_sorted["Topic"].unique()
#     x_positions = []
#     labels = []
#     current_x = 0

#     # Assign each topic a group
#     for topic in topics:
#         sub_df = df_sorted[df_sorted["Topic"] == topic]
#         x_vals = list(range(current_x, current_x + len(sub_df)))  # Generate x positions
#         x_positions.extend(x_vals)
#         labels.extend([f"{topic}/{sub}" for sub in sub_df["Subtopic"]])

#         ax.bar(x_vals, sub_df["Time Spent"], label=topic, alpha=0.8, edgecolor="black")
#         current_x += len(sub_df) + 1  # Add spacing between groups

#     # Formatting
#     ax.set_xticks(x_positions)
#     ax.set_xticklabels(labels, rotation=45, ha="right")
#     ax.set_ylabel("Time Spent (minutes)")
#     ax.set_title("Time Spent by Topic and Subtopic (Sorted Within Each Group)")
#     ax.legend(title="Topic")

#     for container in ax.containers:
#         ax.bar_label(container, fmt="%d", label_type="edge", fontsize=10)

#     plt.grid(axis='y', linestyle='--', alpha=0.7)
#     plt.tight_layout()

#     return plt.gcf()


def visualise_time_spent_by_topic_and_subtopic(input_data):
    """
    Visualizes time spent by topic and subtopic as a grouped bar chart,
    with each group individually sorted in descending order.
    """
    # Check for empty or malformed input_data
    if not input_data or not isinstance(input_data, dict):
        fig, ax = plt.subplots(figsize=(12, 8))
        ax.text(0.5, 0.5, "Không có dữ liệu cho Thời gian theo chủ đề và tiểu nội dung.", # Vietnamese
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title('Thời gian theo chủ đề và tiểu nội dung', fontsize=16) # Vietnamese
        plt.tight_layout()
        fig = plt.gcf()
        plt.close(fig)
        return fig

    structured_data = []
    for topic, subtopics in input_data.items():
        if isinstance(subtopics, dict): # Ensure subtopics is a dictionary
            for subtopic, time_spent_raw in subtopics.items():
                structured_data.append([
                    topic,
                    subtopic,
                    time_spent_raw if pd.notna(time_spent_raw) else np.nan # Preserve NaNs
                ])
        # else: skip this topic if subtopics is not a dict (or log a warning)
    
    df = pd.DataFrame(structured_data, columns=["Topic", "Subtopic", "Time Spent"])

    # Handle empty DataFrame case (e.g. if input_data was empty or all subtopics were not dicts)
    if df.empty:
        fig, ax = plt.subplots(figsize=(12, 8))
        ax.text(0.5, 0.5, "Không có dữ liệu cho Thời gian theo chủ đề và tiểu nội dung.", # Vietnamese
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title('Thời gian theo chủ đề và tiểu nội dung', fontsize=16) # Vietnamese
        plt.tight_layout()
        fig = plt.gcf()
        plt.close(fig)
        return fig

    # Sort each group (topic) individually by time spent
    df_sorted = df.sort_values(by=["Topic", "Subtopic"], ascending=[False, False])
    # Handle cases where all 'Time Spent' might be NaN
    if df_sorted["Time Spent"].notna().any():
        x_max = df_sorted[df_sorted["Time Spent"].notna()]["Time Spent"].max()
    else: # All values are NaN or df is empty
        x_max = 1 # Default x_max if no valid data

    # Create figure
    fig, ax = plt.subplots(figsize=(12, 8))  # Adjusted figure size for horizontal orientation

    # Unique topics for grouped bars
    topics = df_sorted["Topic"].unique()
    y_positions = []
    labels = []
    bar_containers = []
    current_y = 0
    
    # Assign each topic a group
    for topic in topics:
        sub_df = df_sorted[df_sorted["Topic"] == topic]
        y_vals = list(range(current_y, current_y + len(sub_df)))  # Generate y positions
        y_positions.extend(y_vals)
        labels.extend([sub for sub in sub_df["Subtopic"]])
        # labels.extend([f"{topic} | {sub}" for sub in sub_df["Subtopic"]])

        # Plot bar at 0 height if 'Time Spent' is NaN, otherwise use the value
        plot_heights = sub_df['Time Spent'].apply(lambda x: x if pd.notna(x) else 0)

        bar_collection = ax.barh(y_vals, plot_heights, label=topic, alpha=0.8, edgecolor="black")
        bar_containers.append((topic, bar_collection))

        # Add custom labels with dynamic positioning and make them bold
        for i, (bar_patch, y_val) in enumerate(zip(bar_collection, y_vals)): # Iterate over individual bar patches
            row_data = sub_df.iloc[i]
            ts_val = row_data["Time Spent"]
            
            if pd.isna(ts_val):
                label_text = "N/A" # Or Vietnamese "Không có"
            else:
                label_text = f"{ts_val:.0f}" # Format as integer
            
            width = bar_patch.get_width()
            
            # Dynamic positioning logic, ensure x_max is not 0 and ts_val is not NaN
            if pd.notna(ts_val) and x_max > 0 and width > 0.8 * x_max:
                x_pos = width - (0.07 * x_max)
                color = 'black'
            else:
                # For N/A (width is 0) or small bars, place text outside
                x_pos = width + (0.03 * x_max)
                color = 'black'

            ax.text(
                x_pos,
                y_val,
                label_text,
                va='center',
                fontweight='bold',
                fontsize=9,
                color=color
            )
            
        current_y += len(sub_df) + 1  # Add spacing between groups

    # Formatting
    ax.set_yticks(y_positions)
    ax.set_yticklabels(labels)
    ax.set_ylabel("Tiểu nội dung", fontsize=12)
    ax.set_xlabel("Thời gian sử dụng (phút)", fontsize=12)
    ax.set_title("Thời gian theo chủ đề và tiểu nội dung", fontsize=16)

    # Add some extra space on the right for the labels
    x_max = df_sorted["Time Spent"].max()
    ax.set_xlim(0, x_max * 1.07)  # Add more space for labels

    # For the legend to match exactly with the bar order (top to bottom):
    legend_topics = [item[0] for item in bar_containers[::-1]]
    legend_bars = [item[1] for item in bar_containers[::-1]]
    ax.legend(legend_bars, legend_topics, title="Chủ đề")

    plt.grid(axis='x', linestyle='--', alpha=0.7)  # Changed to x-axis for horizontal bars
    plt.tight_layout()
    fig = plt.gcf()
    plt.close(fig)
    return fig


def visualise_time_spent_by_complexity_and_type(data):
    """
    Visualizes time spent by complexity and type as a heatmap.
    """
    # Manually extract data into a structured dictionary
    structured_data = {}
    for topic, subtopics in data.items():
        for subtopic, complexities in subtopics.items():
            key = f"{topic}/{subtopic}"
            structured_data[key] = {EXPERTISE_MAPPING[k]: v for k, v in complexities.items() if k in EXPERTISE_MAPPING}  # Apply mapping

    # Convert to DataFrame
    df = pd.DataFrame.from_dict(structured_data, orient="index")
    df = df.replace([None, 'None', 'NaN', 'nan'], np.nan)
    df = df.infer_objects(copy=False)

    # Reorder columns based on expertise mapping order
    ordered_columns = list(EXPERTISE_MAPPING.values())
    df = df.reindex(columns=ordered_columns)
    

    # Create heatmap
    fig, ax = plt.subplots(figsize=(12, 6))
    sns.heatmap(df, annot=True, cmap='OrRd', cbar_kws={'label': 'Time Spent (minutes)'}, fmt=".0f", ax=ax)

    plt.title("Time Spent by Complexity and Type")
    plt.ylabel("Topic and Subtopic")
    plt.xlabel("Complexity Type")

    plt.tight_layout()
    fig = plt.gcf()
    plt.close(fig)
    return fig

def visualise_awareness_bands(awareness_bands):
    """
    Visualizes awareness bands as a scatter plot with 9 bands on the x-axis
    and student placements as red markers, ensuring all tick labels are displayed
    by adding an invisible dummy data point at each expertise level.
    """
    # Define the correct expertise order
    EXPERTISE_MAPPING = {
        "low_rem": "Low/Remember", "low_apply": "Low/Apply", "low_eval": "Low/Evaluate",
        "med_rem": "Medium/Remember", "med_apply": "Medium/Apply", "med_eval": "Medium/Evaluate",
        "hi_rem": "High/Remember", "hi_apply": "High/Apply", "hi_eval": "High/Evaluate"
    }

    expertise_order = list(EXPERTISE_MAPPING.values())

    structured_data = []
    for topic, subtopics in awareness_bands.items():
        for subtopic, expertise in subtopics.items():
            if expertise in EXPERTISE_MAPPING:
                structured_data.append([topic, subtopic, EXPERTISE_MAPPING[expertise]])

    df = pd.DataFrame(structured_data, columns=["Topic", "Subtopic", "Expertise Label"])

    # Assign numerical index for expertise labels
    df["Expertise Level"] = df["Expertise Label"].apply(lambda x: expertise_order.index(x))

    # Assign each topic-subtopic a y-axis position
    df["Topic-Subtopic"] = df["Topic"] + "/" + df["Subtopic"]
    df["Y-Position"] = range(len(df))  # Assigning a unique y-position for each topic-subtopic

    # Add invisible dummy points to force all expertise levels to appear
    dummy_data = pd.DataFrame({
        "Expertise Level": range(len(expertise_order)),
        "Y-Position": [-1] * len(expertise_order),  # Invisible points off the main grid
    })

    # Create scatter plot
    fig, ax = plt.subplots(figsize=(12, 6))

    # Set the fixed x-ticks for expertise bands
    ax.set_xticks(range(len(expertise_order)))
    ax.set_xticklabels(expertise_order, rotation=45, ha="right")

    # Scatter plot with real student data (red markers)
    ax.scatter(df["Expertise Level"], df["Y-Position"], color="red", s=150, label="Student Level", marker="o")

    # Scatter plot with invisible dummy data to force x-axis ticks
    ax.scatter(dummy_data["Expertise Level"], dummy_data["Y-Position"], alpha=0)  # Invisible points

    # Label the y-axis with topic-subtopics
    ax.set_yticks(df["Y-Position"])
    ax.set_yticklabels(df["Topic-Subtopic"])

    ax.set_title("Student Awareness Bands Across Topics and Subtopics")
    ax.set_xlabel("Expertise Band")
    ax.set_ylabel("Topic/Subtopic")

    ax.legend()
    plt.grid(axis='x', linestyle='--', alpha=0.7)
    plt.tight_layout()
    fig = plt.gcf()
    plt.close(fig)
    return fig

def visualise_topic_bands_table(topic_bands):
    """
    Organizes topic bands into a prettified Matplotlib table figure where all topics in the same band
    are listed together in one cell, with capitalized band names and bold headers.
    """
    structured_data = []

    for band, topics in topic_bands.items():
        if topics:
            capitalized_band = band.replace("band_", "Band ").title()  # Capitalize "One", "Two", etc.
            topic_list = ", ".join([f"{topic}/{subtopic}" for topic, subtopic in topics])
            structured_data.append([capitalized_band, topic_list])

    # Convert to DataFrame
    df = pd.DataFrame(structured_data, columns=["Band Level", "Topics"])

    # Create figure and axis
    fig, ax = plt.subplots(figsize=(10, len(df) * 0.6 + 1))  # Adjust size dynamically based on data
    ax.axis("tight")
    ax.axis("off")

    # Create table with formatted text
    table = ax.table(cellText=df.values, colLabels=df.columns, cellLoc="center", loc="center")

    # Styling the table
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.auto_set_column_width([0, 1])  # Adjust column width for readability

    # Make the header row bold
    for (i, key) in enumerate(df.columns):
        table[0, i].set_text_props(weight="bold")

    plt.title("Topic Bands Table", fontsize=14, fontweight="bold", pad=12)
    fig = plt.gcf()
    plt.close(fig)
    return fig


def format_topic_bands_data_to_string(topic_bands):
    """
    Organizes topic bands into a formatted strings to for display. 
    """
    formatted_bands = {}

    for band, pairs in topic_bands.items():
        formatted_pairs = []
        for topic_name, subtopic_name in pairs:
            formatted_pairs.append(f"{topic_name} - {subtopic_name}")
        
        formatted_bands[band] = ", ".join(formatted_pairs)
    return formatted_bands

# Section 1
def get_section1_figures(data):
    figures = {
    "percent_correct_by_topic": visualise_percent_correct_by_topic(data["percent_correct"]),
    "percent_correct_by_topic_and_subtopic": visualise_percent_correct_by_topic_and_subtopic(data["percent_correct"]),
    "percent_correct_by_complexity_and_type": visualise_percent_correct_by_complexity_and_type(data["percent_correct"]["by_complexity_and_type"]),
    "time_spent_by_topic": visualise_time_spent_by_topic(data["time_spent"]),
    "time_spent_by_topic_and_subtopic": visualise_time_spent_by_topic_and_subtopic(data["time_spent"]["by_topic_and_subtopic"]),
    "time_spent_by_complexity_and_type": visualise_time_spent_by_complexity_and_type(data["time_spent"]["by_complexity_and_type"]),
    "awareness_bands": visualise_awareness_bands(data["sw_analysis"]["awareness_bands"]["percent_correct"]),
    "topic_strength_bands": visualise_topic_bands_table(data["sw_analysis"]["topic_bands"]["percent_correct"])
    }

    dicts = {
        "best_worst_topics": format_best_and_worst_topic_to_string(data["percent_correct"]),
        "topic_strength_bands": format_topic_bands_data_to_string(data["sw_analysis"]["topic_bands"]["percent_correct"])
    }

    return figures, dicts