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
        ax.text(0.5, 0.5, "Không có dữ liệu cho hiệu suất chủ đề.", # Vietnamese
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
            if overall_user_data and user_key in overall_user_data and \
               isinstance(overall_user_data[user_key], dict) and \
               topic in overall_user_data[user_key] and \
               isinstance(overall_user_data[user_key][topic], dict) and \
               "value" in overall_user_data[user_key][topic]:
                
                raw_user_val = overall_user_data[user_key][topic]["value"]
                user_val = float(raw_user_val) * multiplier
        except (ValueError, TypeError, KeyError):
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

    if not data_for_df:
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.text(0.5, 0.5, "Không có dữ liệu chủ đề hợp lệ để hiển thị.", # Vietnamese
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(chart_title, fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig
        
    df = pd.DataFrame(data_for_df)
    df = df.sort_values("Topic", ascending=False)

    df_plot = df.dropna(subset=["Min", "Q1", "Median", "Q3", "Max"], how='all')
    
    if df_plot.empty:
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.text(0.5, 0.5, "Không có dữ liệu phân phối hợp lệ để vẽ biểu đồ.", # Vietnamese
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(chart_title, fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig

    boxplot_data = df_plot[["Min", "Q1", "Median", "Q3", "Max"]].values.tolist()
    labels = df_plot["Topic"].tolist()
    user_values = df_plot["UserValue"].tolist()

    # Create box plot
    fig, ax = plt.subplots(figsize=(10, 4))
    bp = ax.boxplot(boxplot_data, vert=False, patch_artist=True, showmeans=False, tick_labels=labels)

    # Scatter plot to overlay user's actual performance on the box plot
    ax.scatter(user_values, range(1, len(user_values) + 1), color="red", marker="o", label="Hiệu suất của người dùng", zorder=3)


    # Customize box plot colors
    for box in bp["boxes"]:
        box.set(facecolor="lightblue")

    # Set labels and title
    ax.set_xlabel(x_label, fontsize=12)
    ax.set_ylabel("Chủ đề", fontsize=12)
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
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, "Không có dữ liệu cho hiệu suất tiểu nội dung.", # Vietnamese
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(chart_title, fontsize=16)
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
        ax.text(0.5, 0.5, "Không có dữ liệu tiểu nội dung hợp lệ để hiển thị.", # Vietnamese
                horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(chart_title, fontsize=16)
        plt.tight_layout()
        plt.close(fig)
        return fig

    df = pd.DataFrame(data_for_df)
    df = df.sort_values("Topic/Subtopic", ascending=False)

    df_plot = df.dropna(subset=["Min", "Q1", "Median", "Q3", "Max"], how='all')

    if df_plot.empty:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, "Không có dữ liệu phân phối hợp lệ để vẽ biểu đồ cho tiểu nội dung.", # Vietnamese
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
    ax.scatter(user_values, range(1, len(user_values) + 1), color="red", marker="o", label="Hiệu suất của người dùng", zorder=3)


    # Customize box plot colors
    for box in bp["boxes"]:
        box.set(facecolor="lightblue")

    # Set labels and title
    ax.set_xlabel(x_label, fontsize=12)
    ax.set_ylabel("[Chủ đề] & Tiểu nội dung", fontsize=12)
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
    fig_error, ax_error = plt.subplots(figsize=(10, 5))

    def show_error_plot(message):
        ax_error.text(0.5, 0.5, message, horizontalalignment='center', verticalalignment='center', fontsize=12, color='gray')
        ax_error.set_xticks([]); ax_error.set_yticks([])
        ax_error.set_title(title, fontsize=16)
        plt.tight_layout()
        plt.close(fig_error)
        return fig_error

    if not isinstance(test_data, dict) or not all(k in test_data for k in ["mean", "std_dev"]):
        return show_error_plot("Dữ liệu phân phối thử nghiệm không hợp lệ hoặc bị thiếu (mean/std_dev).") # Vietnamese
    
    user_id_str = str(user_id)
    if not isinstance(all_users_data, dict) or \
       user_id_str not in all_users_data or \
       not isinstance(all_users_data[user_id_str], dict) or \
       not all(k in all_users_data[user_id_str] for k in ["value", "percentile"]):
        return show_error_plot(f"Không tìm thấy hoặc không đầy đủ dữ liệu người dùng cho ID '{user_id_str}'.") # Vietnamese

    try:
        mean = float(test_data["mean"])
        std_dev = float(test_data["std_dev"])
        user_score = float(all_users_data[user_id_str]["value"])
        user_percentile = float(all_users_data[user_id_str]["percentile"])
    except (ValueError, TypeError):
        return show_error_plot("Kiểu dữ liệu không hợp lệ cho mean, std_dev, điểm người dùng hoặc percentile.") # Vietnamese

    if performance_chart:
        mean *= 100
        std_dev *= 100
        user_score *= 100
        # user_percentile is already a percentage

    # Note: User removed the std_dev < 1e-6 check in the English version, so omitting here too.
    # If std_dev is very small or zero, linspace and norm.pdf will handle it (often resulting in a spike).

    # Close the error figure since we don't need it for successful execution
    plt.close(fig_error)

    # Generate x values from the distribution range
    x = np.linspace(mean - 4*std_dev, mean + 4*std_dev, 1000)
    y = stats.norm.pdf(x, mean, std_dev)

    # Create the plot
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(x, y, color="blue", label="Đường cong phân phối chuẩn")

    # Shade the area below the normal curve up to the user's score
    x_shade = np.linspace(mean - 4*std_dev, user_score, 300)
    y_shade = stats.norm.pdf(x_shade, mean, std_dev)
    ax.fill_between(x_shade, y_shade, alpha=0.3, color="blue", label=f"Phần trăm của người dùng: {user_percentile}%")

    # Mark the user's actual score
    ax.axvline(user_score, color="red", linestyle="--", label=f"Hiệu suất của người dùng: {user_score:.1f}")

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
    notice_text = "\nQuan trọng: "
    notice_info_text = "Vì nhóm thi của bạn có ít hơn 30 học sinh, phân tích này dựa trên một nhóm nhỏ hơn so với khuyến nghị thống kê. Mặc dù điều này cho bạn cái nhìn tổng quan hữu ích về kết quả của mình, các con số phần trăm cụ thể sẽ kém chính xác hơn so với khi có nhóm lớn hơn.\nHãy tập trung vào các xu hướng tổng thể - bạn đang thể hiện ở mức trên, ngang bằng, hay dưới mức trung bình của nhóm - thay vì chú ý đến các con số phần trăm chính xác.\n"
  else:
    notice_text = ""
    notice_info_text = ""

  figures = {
    "percentile_percent_correct_overall": visualize_user_performance_normal_curve(
        data["percent_correct"]["by_test"]["overall"],
        data["percent_correct"]["by_test"]["all_users"],
        user_id,
        "Phân phối điểm số",
        "Điểm (%)",
        True
    ),
    "percentile_percent_correct_by_topic": visualise_user_percentile_distribution_topic(
        topic_performance_data = data["percent_correct"]["by_topic"]["overall"], 
        overall_user_data = data["percent_correct"]["by_topic"]["all_users"], 
        user_key = user_id, 
        chart_title = "So sánh điểm số theo chủ đề", 
        x_label = "Điểm (%)", 
        performance_chart = True
    ),
    "percentile_percent_correct_by_subtopic": visualise_user_percentile_distribution_subtopic(
        data["percent_correct"]["by_topic_and_subtopic"]["overall"],
        data["percent_correct"]["by_topic_and_subtopic"]["all_users"],
        user_id,
        "So sánh điểm số theo tiểu nội dung",
        "Điểm (%)",
        True
    ),
    "percentile_time_spent_overall": visualize_user_performance_normal_curve(
        data["time_spent"]["by_test"]["overall"],
        data["time_spent"]["by_test"]["all_users"],
        user_id,
        "Phân phối thời gian sử dụng",
        "Thời gian sử dụng (phút)",
        False
    ),
    "percentile_time_spent_topic": visualise_user_percentile_distribution_topic(
        topic_performance_data = data["time_spent"]["by_topic"]["overall"], 
        overall_user_data = data["time_spent"]["by_topic"]["all_users"], 
        user_key = user_id, 
        chart_title = "So sánh thời gian theo chủ đề", 
        x_label = "Thời gian sử dụng (phút)", 
        performance_chart = False
    ),
    "percentile_time_spent_by_subtopic": visualise_user_percentile_distribution_subtopic(
        data["time_spent"]["by_topic_and_subtopic"]["overall"],
        data["time_spent"]["by_topic_and_subtopic"]["all_users"],
        user_id,
        "So sánh thời gian theo tiểu nội dung",
        "Thời gian sử dụng (phút)",
        False
    )
  }

  section_two_text = {
    "notice": notice_text,
    "notice_info": notice_info_text
  }

  return figures, section_two_text