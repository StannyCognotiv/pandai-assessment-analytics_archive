import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import pandas as pd

def visualise_user_percentile_distribution(subtopic_performance_data, overall_user_data, user_key, chart_title, x_label):
    """
    Visualizes a specific user's percentile distribution across topics and subtopics
    using a box-and-whisker plot. The user's actual performance is highlighted with a red dot.
    """
    structured_data = []
    user_performance = {}

    # Extract relevant data
    for topic, subtopics in subtopic_performance_data.items():
        for subtopic, values in subtopics.items():
            topic_subtopic_key = f"{topic}/{subtopic}"
            structured_data.append([
                topic_subtopic_key,
                values["min"],
                values["first_q"],
                values["median"],
                values["third_q"],
                values["max"]
            ])
            user_performance[topic_subtopic_key] = overall_user_data[user_key][topic][subtopic]["value"]

    df = pd.DataFrame(structured_data, columns=["Topic/Subtopic", "Min", "Q1", "Median", "Q3", "Max"])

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
    ax.scatter(user_values, range(1, len(user_values) + 1), color="red", marker="o", label="User's Performance", zorder=3)


    # Customize box plot colors
    for box in bp["boxes"]:
        box.set(facecolor="lightblue")

    # Set labels and title
    ax.set_xlabel(x_label)
    ax.set_title(chart_title)

    # Add legend
    ax.legend()

    # Add grid for better readability
    plt.grid(axis="x", linestyle="--", alpha=0.5)

    plt.tight_layout()
    return plt.gcf()

def visualize_user_performance_normal_curve(test_data, all_users_data, user_id, title, x_label):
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

    # Generate x values from the distribution range
    x = np.linspace(mean - 4*std_dev, mean + 4*std_dev, 1000)
    y = stats.norm.pdf(x, mean, std_dev)

    # Create the plot
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(x, y, color="blue", label="Normal Distribution Curve")

    # Shade the area below the normal curve up to the user's score
    x_shade = np.linspace(mean - 4*std_dev, user_score, 300)
    y_shade = stats.norm.pdf(x_shade, mean, std_dev)
    ax.fill_between(x_shade, y_shade, alpha=0.3, color="blue", label=f"User's Percentile: {user_percentile}%")

    # Mark the user's actual score
    ax.axvline(user_score, color="red", linestyle="--", label=f"User's Performance: {user_score:.2f}")

    # Labels and title
    ax.set_xlabel("Test Score")
    ax.set_ylabel("Probability Density")
    ax.set_title(title)

    # Add legend
    ax.legend()

    # Show plot
    plt.show()
    
    return plt.gcf()

def get_section2_figures(data, user_id):
  figures = {
    "percentile_percent_correct_overall": visualize_user_performance_normal_curve(
        data["percent_correct"]["by_test"]["overall"],
        data["percent_correct"]["by_test"]["all_users"],
        user_id,
        "Distribution of Scores",
        "Score Obtained"
    ),
    "percentile_percent_correct_by_subtopic": visualise_user_percentile_distribution(
        data["percent_correct"]["by_topic_and_subtopic"]["overall"],
        data["percent_correct"]["by_topic_and_subtopic"]["all_users"],
        user_id,
        "Percentiles of Subtopic Performance by % of Correct Questions",
        "% of Correctly Answered Questions"
    ),
    "percentile_time_spent_overall": visualize_user_performance_normal_curve(
        data["time_spent"]["by_test"]["overall"],
        data["time_spent"]["by_test"]["all_users"],
        user_id,
        "Distribution of Time Spent",
        "Time Spent"
    ),
    "percentile_time_spent_by_subtopic": visualise_user_percentile_distribution(
        data["time_spent"]["by_topic_and_subtopic"]["overall"],
        data["time_spent"]["by_topic_and_subtopic"]["all_users"],
        user_id,
        "Percentiles of Time Spent on Each Subtopic",
        "Time Spent on Subtopic"
    ),
}

  return figures