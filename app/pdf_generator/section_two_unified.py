import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import pandas as pd
from app.utils.i18n_utils import get_string

def visualise_user_percentile_distribution_topic(topic_performance_data, overall_user_data, user_key, performance_chart, language_code: str, translations: dict):
    """
    Visualizes a specific user's percentile distribution across topics.
    """
    chart_title_key = 'section_two.score_comparison_topic_title' if performance_chart else 'section_two.time_spent_comparison_topic_title'
    x_label_key = 'common.score_percentage' if performance_chart else 'common.time_spent_minutes'
    no_data_message_key = 'section_two.no_data_topic_performance'
    user_performance_legend_key = 'section_two.user_performance_legend'
    topic_axis_label_key = 'common.topic'


    if not topic_performance_data or not isinstance(topic_performance_data, dict):
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.text(0.5, 0.5, get_string(no_data_message_key, language_code, translations),
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(get_string(chart_title_key, language_code, translations), fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig

    data_for_df = []
    multiplier = 100 if performance_chart else 1

    for topic, values in topic_performance_data.items():
        if not isinstance(values, dict): continue

        user_val = np.nan
        try:
            if overall_user_data and user_key in overall_user_data and \
               isinstance(overall_user_data[user_key], dict) and \
               topic in overall_user_data[user_key] and \
               isinstance(overall_user_data[user_key][topic], dict) and \
               "value" in overall_user_data[user_key][topic]:
                raw_user_val = overall_user_data[user_key][topic]["value"]
                user_val = float(raw_user_val) * multiplier
        except (ValueError, TypeError, KeyError):
            pass

        data_for_df.append({
            "Topic": topic,
            "Min": values.get("min", np.nan) * multiplier,
            "Q1": values.get("first_q", np.nan) * multiplier,
            "Median": values.get("median", np.nan) * multiplier,
            "Q3": values.get("third_q", np.nan) * multiplier,
            "Max": values.get("max", np.nan) * multiplier,
            "UserValue": user_val
        })

    if not data_for_df:
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.text(0.5, 0.5, get_string('section_two.no_valid_topic_data_display', language_code, translations),
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(get_string(chart_title_key, language_code, translations), fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig
        
    df = pd.DataFrame(data_for_df)
    df = df.sort_values("Topic", ascending=False)
    df_plot = df.dropna(subset=["Min", "Q1", "Median", "Q3", "Max"], how='all')
    
    if df_plot.empty:
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.text(0.5, 0.5, get_string('section_two.no_valid_distribution_data_plot', language_code, translations),
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(get_string(chart_title_key, language_code, translations), fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig

    boxplot_data = df_plot[["Min", "Q1", "Median", "Q3", "Max"]].values.tolist()
    labels = df_plot["Topic"].tolist()
    user_values = df_plot["UserValue"].tolist()

    fig, ax = plt.subplots(figsize=(10, 4))
    bp = ax.boxplot(boxplot_data, vert=False, patch_artist=True, showmeans=False, tick_labels=labels)
    ax.scatter(user_values, range(1, len(user_values) + 1), color="red", marker="o", label=get_string(user_performance_legend_key, language_code, translations), zorder=3)

    for box in bp["boxes"]:
        box.set(facecolor="lightblue")

    ax.set_xlabel(get_string(x_label_key, language_code, translations), fontsize=12)
    ax.set_ylabel(get_string(topic_axis_label_key, language_code, translations), fontsize=12)
    ax.set_title(get_string(chart_title_key, language_code, translations), fontsize=16)
    ax.legend()
    plt.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.close(fig)
    return fig

def visualise_user_percentile_distribution_subtopic(subtopic_performance_data, overall_user_data, user_key, performance_chart, language_code: str, translations: dict):
    """
    Visualizes a specific user's percentile distribution across subtopics.
    """
    chart_title_key = 'section_two.score_comparison_subtopic_title' if performance_chart else 'section_two.time_spent_comparison_subtopic_title'
    x_label_key = 'common.score_percentage' if performance_chart else 'common.time_spent_minutes'
    no_data_message_key = 'section_two.no_data_subtopic_performance'
    user_performance_legend_key = 'section_two.user_performance_legend'
    subtopic_axis_label_key = 'section_one.topic_subtopic_axis_label' # Reusing from section_one: "[Topic] & Subtopic"

    if not subtopic_performance_data or not isinstance(subtopic_performance_data, dict):
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, get_string(no_data_message_key, language_code, translations),
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(get_string(chart_title_key, language_code, translations), fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig

    data_for_df = []
    multiplier = 100 if performance_chart else 1

    for topic, subtopics_dist_data in subtopic_performance_data.items():
        if not isinstance(subtopics_dist_data, dict): continue

        for subtopic, values in subtopics_dist_data.items():
            if not isinstance(values, dict): continue

            user_val = np.nan
            try:
                if overall_user_data and user_key in overall_user_data and \
                   isinstance(overall_user_data[user_key], dict) and \
                   topic in overall_user_data[user_key] and \
                   isinstance(overall_user_data[user_key][topic], dict) and \
                   subtopic in overall_user_data[user_key][topic] and \
                   isinstance(overall_user_data[user_key][topic][subtopic], dict) and \
                   "value" in overall_user_data[user_key][topic][subtopic]:
                    raw_user_val = overall_user_data[user_key][topic][subtopic]["value"]
                    user_val = float(raw_user_val) * multiplier
            except (ValueError, TypeError, KeyError):
                pass
            
            topic_subtopic_key = f"[{topic}]\n{subtopic}"
            data_for_df.append({
                "Topic/Subtopic": topic_subtopic_key,
                "Min": values.get("min", np.nan) * multiplier,
                "Q1": values.get("first_q", np.nan) * multiplier,
                "Median": values.get("median", np.nan) * multiplier,
                "Q3": values.get("third_q", np.nan) * multiplier,
                "Max": values.get("max", np.nan) * multiplier,
                "UserValue": user_val
            })
            
    if not data_for_df:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, get_string('section_two.no_valid_subtopic_data_display', language_code, translations),
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(get_string(chart_title_key, language_code, translations), fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig

    df = pd.DataFrame(data_for_df)
    df = df.sort_values("Topic/Subtopic", ascending=False)
    df_plot = df.dropna(subset=["Min", "Q1", "Median", "Q3", "Max"], how='all')

    if df_plot.empty:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, get_string('section_two.no_valid_distribution_data_subtopics_plot', language_code, translations),
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(get_string(chart_title_key, language_code, translations), fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig

    boxplot_data = df_plot[["Min", "Q1", "Median", "Q3", "Max"]].values.tolist()
    labels = df_plot["Topic/Subtopic"].tolist()
    user_values = df_plot["UserValue"].tolist()

    fig, ax = plt.subplots(figsize=(10, 6))
    bp = ax.boxplot(boxplot_data, vert=False, patch_artist=True, showmeans=False, labels=labels)
    ax.scatter(user_values, range(1, len(user_values) + 1), color="red", marker="o", label=get_string(user_performance_legend_key, language_code, translations), zorder=3)

    for box in bp["boxes"]:
        box.set(facecolor="lightblue")

    ax.set_xlabel(get_string(x_label_key, language_code, translations), fontsize=12)
    ax.set_ylabel(get_string(subtopic_axis_label_key, language_code, translations), fontsize=12)
    ax.set_title(get_string(chart_title_key, language_code, translations), fontsize=16)
    ax.legend()
    plt.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.close(fig)
    return fig

def visualize_user_performance_normal_curve(test_data, all_users_data, user_id, performance_chart, language_code: str, translations: dict):
    """
    Visualizes a user's performance on a normal distribution curve.
    """
    title_key = 'section_two.score_distribution_title' if performance_chart else 'section_two.time_spent_distribution_title'
    x_label_key = 'common.score_percentage' if performance_chart else 'common.time_spent_minutes'
    error_invalid_test_data_key = 'section_two.error_invalid_test_data'
    error_user_data_not_found_key = 'section_two.error_user_data_not_found'
    error_invalid_data_types_key = 'section_two.error_invalid_data_types'
    normal_dist_legend_key = 'section_two.normal_distribution_legend'
    user_percentile_legend_key = 'section_two.user_percentile_legend' # e.g. "User's Percentile: {percentile}%"
    user_performance_value_legend_key = 'section_two.user_performance_value_legend' # e.g. "User's Performance: {score}"


    fig_error, ax_error = plt.subplots(figsize=(10, 5))
    def show_error_plot(message_key, **kwargs):
        message = get_string(message_key, language_code, translations, **kwargs)
        ax_error.text(0.5, 0.5, message, horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax_error.set_xticks([]); ax_error.set_yticks([])
        ax_error.set_title(get_string(title_key, language_code, translations), fontsize=16)
        plt.tight_layout()
        plt.close(fig_error)
        return fig_error

    if not isinstance(test_data, dict) or not all(k in test_data for k in ["mean", "std_dev"]):
        return show_error_plot(error_invalid_test_data_key)
    
    user_id_str = str(user_id)
    if not isinstance(all_users_data, dict) or \
       user_id_str not in all_users_data or \
       not isinstance(all_users_data[user_id_str], dict) or \
       not all(k in all_users_data[user_id_str] for k in ["value", "percentile"]):
        return show_error_plot(error_user_data_not_found_key, user_id=user_id_str)

    try:
        mean = float(test_data["mean"])
        std_dev = float(test_data["std_dev"])
        user_score_raw = float(all_users_data[user_id_str]["value"])
        user_percentile = float(all_users_data[user_id_str]["percentile"]) # Already 0-100
    except (ValueError, TypeError):
        return show_error_plot(error_invalid_data_types_key)

    user_score = user_score_raw * 100 if performance_chart else user_score_raw
    mean_adj = mean * 100 if performance_chart else mean
    std_dev_adj = std_dev * 100 if performance_chart else std_dev
    
    # Ensure std_dev is positive to avoid issues with linspace and norm.pdf
    if std_dev_adj <= 0:
        std_dev_adj = 1e-6 # A very small positive number

    # Close the error figure since we don't need it for successful execution
    plt.close(fig_error)

    x = np.linspace(mean_adj - 4*std_dev_adj, mean_adj + 4*std_dev_adj, 1000)
    y = stats.norm.pdf(x, mean_adj, std_dev_adj)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(x, y, color="blue", label=get_string(normal_dist_legend_key, language_code, translations))

    x_shade = np.linspace(mean_adj - 4*std_dev_adj, user_score, 300)
    y_shade = stats.norm.pdf(x_shade, mean_adj, std_dev_adj)
    
    # Using .format() for placeholders within the translated string
    percentile_label = get_string(user_percentile_legend_key, language_code, translations).format(percentile=f"{user_percentile:.0f}") # percentile is already 0-100
    ax.fill_between(x_shade, y_shade, alpha=0.3, color="blue", label=percentile_label)
    
    performance_label = get_string(user_performance_value_legend_key, language_code, translations).format(score=f"{user_score:.1f}")
    ax.axvline(user_score, color="red", linestyle="--", label=performance_label)

    ax.set_xlabel(get_string(x_label_key, language_code, translations), fontsize=12)
    ax.set_title(get_string(title_key, language_code, translations), fontsize=16)
    ax.legend()
    
    # Set x-axis limits based on performance_chart to ensure 0-100 for scores
    if performance_chart:
        ax.set_xlim(0, 100)
        # Optional: adjust y-axis if needed, though usually auto-scaling is fine
        # ax.set_ylim(bottom=0) 
    # For time spent, auto-scaling of x-axis is generally fine unless specific limits are needed.

    return fig

def get_section2_figures(data, user_id, language_code: str, translations: dict):
  # Determine notice text based on student count
  student_count = data.get("student_count", 30)  # Default to 30 if not present
  if student_count < 30:
    notice_text = get_string("section_two.notice_title", language_code, translations)
    notice_info_text = get_string("section_two.notice_info", language_code, translations)
  else:
    notice_text = ""
    notice_info_text = ""

  figures = {
    "percentile_percent_correct_overall": visualize_user_performance_normal_curve(
        data["percent_correct"]["by_test"]["overall"],
        data["percent_correct"]["by_test"]["all_users"],
        user_id,
        True, # performance_chart
        language_code, translations
    ),
    "percentile_percent_correct_by_topic": visualise_user_percentile_distribution_topic(
        topic_performance_data = data["percent_correct"]["by_topic"]["overall"], 
        overall_user_data = data["percent_correct"]["by_topic"]["all_users"], 
        user_key = user_id, 
        performance_chart = True,
        language_code=language_code, translations=translations
    ),
    "percentile_percent_correct_by_subtopic": visualise_user_percentile_distribution_subtopic(
        data["percent_correct"]["by_topic_and_subtopic"]["overall"],
        data["percent_correct"]["by_topic_and_subtopic"]["all_users"],
        user_id,
        True, # performance_chart
        language_code=language_code, translations=translations
    ),
    "percentile_time_spent_overall": visualize_user_performance_normal_curve(
        data["time_spent"]["by_test"]["overall"],
        data["time_spent"]["by_test"]["all_users"],
        user_id,
        False, # performance_chart
        language_code, translations
    ),
    "percentile_time_spent_topic": visualise_user_percentile_distribution_topic(
        topic_performance_data = data["time_spent"]["by_topic"]["overall"], 
        overall_user_data = data["time_spent"]["by_topic"]["all_users"], 
        user_key = user_id, 
        performance_chart = False,
        language_code=language_code, translations=translations
    ),
    "percentile_time_spent_by_subtopic": visualise_user_percentile_distribution_subtopic(
        data["time_spent"]["by_topic_and_subtopic"]["overall"],
        data["time_spent"]["by_topic_and_subtopic"]["all_users"],
        user_id,
        False, # performance_chart
        language_code=language_code, translations=translations
    )
  }

  section_two_text = {
    "notice": notice_text,
    "notice_info": notice_info_text
  }

  return figures, section_two_text