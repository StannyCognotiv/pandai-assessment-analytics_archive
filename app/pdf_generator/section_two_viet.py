import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import pandas as pd

def visualise_user_percentile_distribution_topic(topic_performance_data, overall_user_data, user_key, chart_title, x_label, performance_chart):
    """
    Visualizes a specific user's percentile distribution across topics and subtopics
    using a box-and-whisker plot. The user's actual performance is highlighted with a red dot.
    """
    
    structured_data = []
    user_performance = {}

    # Extract relevant data
    if performance_chart:
        for topic, values in topic_performance_data.items():
            structured_data.append([
                topic,
                values["min"] * 100,
                values["first_q"] * 100,
                values["median"] * 100,
                values["third_q"] * 100,
                values["max"] * 100
            ])
            # user_performance[topic] = overall_user_data[user_key][topic]["value"] * 100
            try:
                value = float(overall_user_data[user_key][topic]["value"])
                user_performance[topic] = overall_user_data[user_key][topic]["value"]  * 100
            except (ValueError, TypeError):
                user_performance[topic] = 0
    else:
        for topic, values in topic_performance_data.items():
            structured_data.append([
                topic,
                values["min"],
                values["first_q"],
                values["median"],
                values["third_q"],
                values["max"]
            ])
            # user_performance[topic] = overall_user_data[user_key][topic]["value"]
            try:
                value = float(overall_user_data[user_key][topic]["value"])
                user_performance[topic] = overall_user_data[user_key][topic]["value"]
            except (ValueError, TypeError):
                user_performance[topic] = 0

    df = pd.DataFrame(structured_data, columns=["Topic", "Min", "Q1", "Median", "Q3", "Max"])
    df = df.sort_values("Topic", ascending = False)

    # Prepare data for box plot
    boxplot_data = []
    labels = []
    user_values = []  # Store user percentile for overlaying

    for _, row in df.iterrows():
        boxplot_data.append([row["Min"], row["Q1"], row["Median"], row["Q3"], row["Max"]])
        user_values.append(user_performance[row["Topic"]])
        labels.append(row["Topic"])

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

    return plt.gcf()

def visualise_user_percentile_distribution_subtopic(subtopic_performance_data, overall_user_data, user_key, chart_title, x_label, performance_chart):
    """
    Visualizes a specific user's percentile distribution across topics and subtopics
    using a box-and-whisker plot. The user's actual performance is highlighted with a red dot.
    """
    structured_data = []
    user_performance = {}

    # Extract relevant data
    if performance_chart:
        for topic, subtopics in subtopic_performance_data.items():
            for subtopic, values in subtopics.items():
                topic_subtopic_key = f"[{topic}]\n{subtopic}"
                structured_data.append([
                    topic_subtopic_key,
                    values["min"] * 100,
                    values["first_q"] * 100,
                    values["median"] * 100,
                    values["third_q"] * 100,
                    values["max"] * 100
                ])
                # user_performance[topic_subtopic_key] = overall_user_data[user_key][topic][subtopic]["value"] * 100
                try:
                    value = float(overall_user_data[user_key][topic][subtopic]["value"])
                    user_performance[topic_subtopic_key] = overall_user_data[user_key][topic][subtopic]["value"] * 100
                except (ValueError, TypeError):
                    user_performance[topic_subtopic_key] = 0
    else:
        for topic, subtopics in subtopic_performance_data.items():
            for subtopic, values in subtopics.items():
                topic_subtopic_key = f"[{topic}]\n{subtopic}"
                structured_data.append([
                    topic_subtopic_key,
                    values["min"],
                    values["first_q"],
                    values["median"],
                    values["third_q"],
                    values["max"]
                ])
                # user_performance[topic_subtopic_key] = overall_user_data[user_key][topic][subtopic]["value"]
                try:
                    value = float(overall_user_data[user_key][topic][subtopic]["value"])
                    user_performance[topic_subtopic_key] = overall_user_data[user_key][topic][subtopic]["value"]
                except (ValueError, TypeError):
                    user_performance[topic_subtopic_key] = 0

    df = pd.DataFrame(structured_data, columns=["Topic/Subtopic", "Min", "Q1", "Median", "Q3", "Max"])
    df = df.sort_values("Topic/Subtopic", ascending = False)

    # Prepare data for box plot
    boxplot_data = []
    labels = []
    user_values = []  # Store user percentile for overlaying

    for _, row in df.iterrows():
        boxplot_data.append([row["Min"], row["Q1"], row["Median"], row["Q3"], row["Max"]])
        user_values.append(user_performance[row["Topic/Subtopic"]])
        labels.append(row["Topic/Subtopic"])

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
    return plt.gcf()

def visualize_user_performance_normal_curve(test_data, all_users_data, user_id, title, x_label, performance_chart):
    """
    Visualizes a user's performance on a normal distribution curve.

    Parameters:
    - test_data: dict containing 'mean' and 'std_dev' of test performance.
    - all_users_data: dict containing individual users' percentile and value.
    - user_id: The ID of the specific user to highlight.
    - title: Title of the plot (default: "User Performance on Normal Distribution").
    """

    # Extract normal distribution parameters
    mean = test_data["mean"]
    std_dev = test_data["std_dev"]

    # Extract user performance
    user_score = all_users_data[str(user_id)]["value"]
    user_percentile = all_users_data[str(user_id)]["percentile"]

    if performance_chart:
        mean *= 100
        std_dev *= 100
        user_score *= 100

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
    
    return plt.gcf()

def get_section2_figures(data, user_id):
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
    ),
}

  return figures