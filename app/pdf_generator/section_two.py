import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import pandas as pd

def visualise_user_percentile_distribution_topic(topic_performance_data, overall_user_data, user_key, chart_title, x_label, performance_chart):
    """
    Visualizes a specific user's percentile distribution across topics and subtopics
    using a box-and-whisker plot. The user's actual performance is highlighted with a red dot.
    """
    
    if not topic_performance_data or not isinstance(topic_performance_data, dict):
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.text(0.5, 0.5, "No data available for Topic Performance.",
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(chart_title, fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig

    data_for_df = []
    multiplier = 100 if performance_chart else 1

    for topic, values in topic_performance_data.items():
        if not isinstance(values, dict): continue # Skip if topic data is not a dict

        user_val = np.nan # Default to NaN
        try:
            # Attempt to get user's specific performance for this topic
            # Ensure overall_user_data and user_key are valid before deep indexing
            if overall_user_data and user_key in overall_user_data and \
               isinstance(overall_user_data[user_key], dict) and \
               topic in overall_user_data[user_key] and \
               isinstance(overall_user_data[user_key][topic], dict) and \
               "value" in overall_user_data[user_key][topic]:
                
                raw_user_val = overall_user_data[user_key][topic]["value"]
                user_val = float(raw_user_val) * multiplier
            # If any key is missing or value is not convertible to float, user_val remains np.nan
        except (ValueError, TypeError, KeyError): # Add KeyError here for safety, though not in original
            pass # user_val remains np.nan

        data_for_df.append({
            "Topic": topic,
            "Min": values.get("min", np.nan) * multiplier,
            "Q1": values.get("first_q", np.nan) * multiplier,
            "Median": values.get("median", np.nan) * multiplier,
            "Q3": values.get("third_q", np.nan) * multiplier,
            "Max": values.get("max", np.nan) * multiplier,
            "UserValue": user_val
        })

    if not data_for_df: # If loop didn't append anything (e.g. all topic values were not dicts)
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.text(0.5, 0.5, "No valid topic data to display.",
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(chart_title, fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig
        
    df = pd.DataFrame(data_for_df)
    df = df.sort_values("Topic", ascending=False)

    # Prepare data for box plot directly from DataFrame
    # Filter out rows where all boxplot stats are NaN to avoid error with ax.boxplot
    df_plot = df.dropna(subset=["Min", "Q1", "Median", "Q3", "Max"], how='all')
    
    if df_plot.empty: # If all rows had all NaNs for boxplot stats
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.text(0.5, 0.5, "No valid distribution data to plot.",
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(chart_title, fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig

    boxplot_data = df_plot[["Min", "Q1", "Median", "Q3", "Max"]].values.tolist()
    labels = df_plot["Topic"].tolist()
    user_values = df_plot["UserValue"].tolist() # These can be NaN, scatter plot handles it

    # Create box plot
    fig, ax = plt.subplots(figsize=(10, 4))
    bp = ax.boxplot(boxplot_data, vert=False, patch_artist=True, showmeans=False, tick_labels=labels)

    # Scatter plot to overlay user's actual performance on the box plot
    ax.scatter(user_values, range(1, len(user_values) + 1), color="red", marker="o", label="User's Performance", zorder=3)


    # Customize box plot colors
    for box in bp["boxes"]:
        box.set(facecolor="lightblue")

    # Set labels and title
    ax.set_xlabel(x_label, fontsize=12)
    ax.set_ylabel("Topic", fontsize=12)
    ax.set_title(chart_title, fontsize=16)

    # Add legend
    ax.legend()

    # Add grid for better readability
    plt.grid(axis="x", linestyle="--", alpha=0.5)

    plt.tight_layout()
    plt.close(fig)
    return fig

def visualise_user_percentile_distribution_subtopic(subtopic_performance_data, overall_user_data, user_key, chart_title, x_label, performance_chart):
    """
    Visualizes a specific user's percentile distribution across topics and subtopics
    using a box-and-whisker plot. The user's actual performance is highlighted with a red dot.
    """
    if not subtopic_performance_data or not isinstance(subtopic_performance_data, dict):
        fig, ax = plt.subplots(figsize=(10, 6)) # Adjusted figsize
        ax.text(0.5, 0.5, "No data available for Subtopic Performance.",
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(chart_title, fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig

    data_for_df = []
    multiplier = 100 if performance_chart else 1

    for topic, subtopics_dist_data in subtopic_performance_data.items():
        if not isinstance(subtopics_dist_data, dict): continue # Skip if topic's subtopics data is not a dict

        for subtopic, values in subtopics_dist_data.items():
            if not isinstance(values, dict): continue # Skip if subtopic data is not a dict

            user_val = np.nan # Default to NaN
            try:
                # Attempt to get user's specific performance for this topic's subtopic
                if overall_user_data and user_key in overall_user_data and \
                   isinstance(overall_user_data[user_key], dict) and \
                   topic in overall_user_data[user_key] and \
                   isinstance(overall_user_data[user_key][topic], dict) and \
                   subtopic in overall_user_data[user_key][topic] and \
                   isinstance(overall_user_data[user_key][topic][subtopic], dict) and \
                   "value" in overall_user_data[user_key][topic][subtopic]:
                    
                    raw_user_val = overall_user_data[user_key][topic][subtopic]["value"]
                    user_val = float(raw_user_val) * multiplier
            except (ValueError, TypeError, KeyError): # Added KeyError for safety
                pass # user_val remains np.nan
            
            topic_subtopic_key = f"[{topic}]\n{subtopic}" # Keep the original key format for labels

            data_for_df.append({
                "Topic/Subtopic": topic_subtopic_key, # This will be used for sorting and labels
                "Min": values.get("min", np.nan) * multiplier,
                "Q1": values.get("first_q", np.nan) * multiplier,
                "Median": values.get("median", np.nan) * multiplier,
                "Q3": values.get("third_q", np.nan) * multiplier,
                "Max": values.get("max", np.nan) * multiplier,
                "UserValue": user_val
            })
            
    if not data_for_df:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, "No valid subtopic data to display.",
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(chart_title, fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig

    df = pd.DataFrame(data_for_df)
    df = df.sort_values("Topic/Subtopic", ascending=False)

    # Prepare data for box plot directly from DataFrame
    df_plot = df.dropna(subset=["Min", "Q1", "Median", "Q3", "Max"], how='all')

    if df_plot.empty:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, "No valid distribution data to plot for subtopics.",
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(chart_title, fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig

    boxplot_data = df_plot[["Min", "Q1", "Median", "Q3", "Max"]].values.tolist()
    labels = df_plot["Topic/Subtopic"].tolist()
    user_values = df_plot["UserValue"].tolist()

    # Create box plot
    fig, ax = plt.subplots(figsize=(10, 6))
    bp = ax.boxplot(boxplot_data, vert=False, patch_artist=True, showmeans=False, labels=labels)

    # Scatter plot to overlay user's actual performance on the box plot
    ax.scatter(user_values, range(1, len(user_values) + 1), color="red", marker="o", label="User's Performance", zorder=3)


    # Customize box plot colors
    for box in bp["boxes"]:
        box.set(facecolor="lightblue")

    # Set labels and title
    ax.set_xlabel(x_label, fontsize=12)
    ax.set_ylabel("[Topic] & Subtopic", fontsize=12)
    ax.set_title(chart_title, fontsize=16)

    # Add legend
    ax.legend()

    # Add grid for better readability
    plt.grid(axis="x", linestyle="--", alpha=0.5)

    plt.tight_layout()
    plt.close(fig)
    return fig

def visualize_user_performance_normal_curve(test_data, all_users_data, user_id, title, x_label, performance_chart):
    """
    Visualizes a user's performance on a normal distribution curve.

    Parameters:
    - test_data: dict containing 'mean' and 'std_dev' of test performance.
    - all_users_data: dict containing individual users' percentile and value.
    - user_id: The ID of the specific user to highlight.
    - title: Title of the plot (default: "User Performance on Normal Distribution").
    """

    # --- Input Validation and Data Extraction ---
    fig_error, ax_error = plt.subplots(figsize=(10, 5)) # Pre-create for error cases

    def show_error_plot(message):
        ax_error.text(0.5, 0.5, message, horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax_error.set_xticks([]); ax_error.set_yticks([])
        ax_error.set_title(title, fontsize=16)
        plt.tight_layout()
        plt.close(fig_error)
        return fig_error

    if not isinstance(test_data, dict) or not all(k in test_data for k in ["mean", "std_dev"]):
        return show_error_plot("Invalid or missing test distribution data (mean/std_dev).")
    
    user_id_str = str(user_id)
    if not isinstance(all_users_data, dict) or \
       user_id_str not in all_users_data or \
       not isinstance(all_users_data[user_id_str], dict) or \
       not all(k in all_users_data[user_id_str] for k in ["value", "percentile"]):
        return show_error_plot(f"User data for ID '{user_id_str}' not found or incomplete.")

    try:
        mean = float(test_data["mean"])
        std_dev = float(test_data["std_dev"])
        user_score = float(all_users_data[user_id_str]["value"])
        user_percentile = float(all_users_data[user_id_str]["percentile"]) # Percentile is usually 0-100 already
    except (ValueError, TypeError):
        return show_error_plot("Invalid data types for mean, std_dev, or user score/percentile.")

    if performance_chart:
        mean *= 100
        std_dev *= 100
        user_score *= 100

    # Generate x values from the distribution range
    x = np.linspace(mean - 4*std_dev, mean + 4*std_dev, 1000)
    y = stats.norm.pdf(x, mean, std_dev)

    # Close the unused error figure since we're proceeding with successful execution
    plt.close(fig_error)

    # Create the plot
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(x, y, color="blue", label="Normal Distribution Curve")

    # Shade the area below the normal curve up to the user's score
    x_shade = np.linspace(mean - 4*std_dev, user_score, 300)
    y_shade = stats.norm.pdf(x_shade, mean, std_dev)
    ax.fill_between(x_shade, y_shade, alpha=0.3, color="blue", label=f"User's Percentile: {user_percentile}%")

    # Mark the user's actual score
    ax.axvline(user_score, color="red", linestyle="--", label=f"User's Performance: {user_score:.1f}")

    # Labels and title
    ax.set_xlabel(x_label, fontsize=12)
    ax.set_title(title, fontsize=16)

    # Add legend
    ax.legend()
    plt.close(fig)
    return fig

def get_section2_figures(data, user_id):
  # Determine notice text based on student count
  student_count = data.get("student_count", 30)  # Default to 30 if not present
  if student_count < 30:
    notice_text = "\nImportant: " 
    notice_info_text = "Since your test cluster included fewer than 30 students, this analysis is based on a smaller group than statistically recommended. While this gives you a useful picture of how you're doing, the specific percentile numbers are less precise than they would be with a larger group.\nFocus on the overall patterns - whether you're performing above, at, or below the group average - rather than the exact percentile numbers.\n" 
  else:
    notice_text = ""
    notice_info_text = ""

  figures = {
    "percentile_percent_correct_overall": visualize_user_performance_normal_curve(
        data["percent_correct"]["by_test"]["overall"],
        data["percent_correct"]["by_test"]["all_users"],
        user_id,
        "Distribution of Score",
        "Score (%)",
        True
    ),
    "percentile_percent_correct_by_topic": visualise_user_percentile_distribution_topic(
        topic_performance_data = data["percent_correct"]["by_topic"]["overall"], 
        overall_user_data = data["percent_correct"]["by_topic"]["all_users"], 
        user_key = user_id, 
        chart_title = "Comparison of Score by Topic", 
        x_label = "Score (%)", 
        performance_chart = True
    ),
    "percentile_percent_correct_by_subtopic": visualise_user_percentile_distribution_subtopic(
        data["percent_correct"]["by_topic_and_subtopic"]["overall"],
        data["percent_correct"]["by_topic_and_subtopic"]["all_users"],
        user_id,
        "Comparison of Score by Subtopic",
        "Score (%)",
        True
    ),
    "percentile_time_spent_overall": visualize_user_performance_normal_curve(
        data["time_spent"]["by_test"]["overall"],
        data["time_spent"]["by_test"]["all_users"],
        user_id,
        "Distribution of Time Spent",
        "Time Spent (Mins)",
        False
    ),
    "percentile_time_spent_topic": visualise_user_percentile_distribution_topic(
        topic_performance_data = data["time_spent"]["by_topic"]["overall"], 
        overall_user_data = data["time_spent"]["by_topic"]["all_users"], 
        user_key = user_id, 
        chart_title = "Comparison of Time Spent by Topic", 
        x_label = "Time Spent (Mins)", 
        performance_chart = False
    ),
    "percentile_time_spent_by_subtopic": visualise_user_percentile_distribution_subtopic(
        data["time_spent"]["by_topic_and_subtopic"]["overall"],
        data["time_spent"]["by_topic_and_subtopic"]["all_users"],
        user_id,
        "Comparison of Time Spent by Subtopic",
        "Time Spent (Mins)",
        False
    )
  }

  section_two_text = {
    "notice": notice_text,
    "notice_info": notice_info_text
  }

  return figures, section_two_text