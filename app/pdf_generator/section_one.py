import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pprint import pprint

EXPERTISE_MAPPING = {
      "low_rem": "Low/Remember", "low_apply": "Low/Apply", "low_eval": "Low/Evaluate",
      "med_rem": "Medium/Remember", "med_apply": "Medium/Apply", "med_eval": "Medium/Evaluate",
      "hi_rem": "High/Remember", "hi_apply": "High/Apply", "hi_eval": "High/Evaluate"
  }

def visualise_percent_correct_by_topic_and_subtopic(data):
    """
    Visualizes Percent Correct by topic and subtopic as a grouped bar chart,
    with each group individually sorted in descending order.
    """
    # Convert nested dictionary to DataFrame
    structured_data = []
    for topic, subtopics in data.items():
        for subtopic, percent_correct in subtopics.items():
            structured_data.append([topic, subtopic, percent_correct])

    # Convert to DataFrame
    df = pd.DataFrame(structured_data, columns=["Topic", "Subtopic", "Percent Correct"])

    # Sort each group (topic) individually by percent correct
    df_sorted = df.sort_values(by=["Topic", "Percent Correct"], ascending=[True, False])

    # Create figure
    fig, ax = plt.subplots(figsize=(12, 6))

    # Unique topics for grouped bars
    topics = df_sorted["Topic"].unique()
    x_positions = []
    labels = []
    current_x = 0

    # Assign each topic a group
    for topic in topics:
        sub_df = df_sorted[df_sorted["Topic"] == topic]
        x_vals = list(range(current_x, current_x + len(sub_df)))  # Generate x positions
        x_positions.extend(x_vals)
        labels.extend([f"{topic}/{sub}" for sub in sub_df["Subtopic"]])

        ax.bar(x_vals, sub_df["Percent Correct"], label=topic, alpha=0.8, edgecolor="black")

        current_x += len(sub_df) + 1  # Add spacing between groups

    # Formatting
    ax.set_xticks(x_positions)
    ax.set_xticklabels(labels, rotation=45, ha="right")
    ax.set_ylabel("Percent Correct")
    ax.set_title("Percent Correct by Topic and Subtopic (Sorted Within Each Group)")
    ax.legend(title="Topic")

    # Display values on bars
    for container in ax.containers:
        ax.bar_label(container, fmt="%.2f", label_type="edge", fontsize=10)

    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()

    return plt.gcf()

def visualise_percent_correct_by_complexity_and_type(data):
  structured_data = {}
  for topic, subtopic in data.items():
    for subtopic, complexities in subtopic.items():
      key = f"{topic}/{subtopic}"
      structured_data[key] = {EXPERTISE_MAPPING[k]: v for k, v in complexities.items() if k in EXPERTISE_MAPPING}  # Apply mapping

  df = pd.DataFrame.from_dict(structured_data, orient="index")

  df = df.apply(pd.to_numeric, errors='coerce') # ensure all data is numeric
  df = df.fillna(0) # handle NaN values if any

  plt.figure(figsize=(12, 6))
  sns.heatmap(df, annot=True, cmap='coolwarm', cbar_kws={'label': "Percent Correct"})
  plt.title("Percent Correct by Complexity and Type")
  plt.ylabel("Topic and Subtopics")
  plt.xlabel("Complexity and Type")

  return plt.gcf()  # Return the current figure

def visualise_time_spent_by_topic_and_subtopic(data):
    """
    Visualizes time spent by topic and subtopic as a grouped bar chart,
    with each group individually sorted in descending order.
    """
    # Convert nested dictionary to DataFrame
    structured_data = []
    for topic, subtopics in data.items():
        for subtopic, time_spent in subtopics.items():
            structured_data.append([topic, subtopic, time_spent])

    # Convert to DataFrame
    df = pd.DataFrame(structured_data, columns=["Topic", "Subtopic", "Time Spent"])

    # Sort each group (topic) individually by time spent
    df_sorted = df.sort_values(by=["Topic", "Time Spent"], ascending=[True, False])

    # Create figure
    fig, ax = plt.subplots(figsize=(12, 6))

    # Unique topics for grouped bars
    topics = df_sorted["Topic"].unique()
    x_positions = []
    labels = []
    current_x = 0

    # Assign each topic a group
    for topic in topics:
        sub_df = df_sorted[df_sorted["Topic"] == topic]
        x_vals = list(range(current_x, current_x + len(sub_df)))  # Generate x positions
        x_positions.extend(x_vals)
        labels.extend([f"{topic}/{sub}" for sub in sub_df["Subtopic"]])

        ax.bar(x_vals, sub_df["Time Spent"], label=topic, alpha=0.8, edgecolor="black")
        current_x += len(sub_df) + 1  # Add spacing between groups

    # Formatting
    ax.set_xticks(x_positions)
    ax.set_xticklabels(labels, rotation=45, ha="right")
    ax.set_ylabel("Time Spent (minutes)")
    ax.set_title("Time Spent by Topic and Subtopic (Sorted Within Each Group)")
    ax.legend(title="Topic")

    for container in ax.containers:
        ax.bar_label(container, fmt="%d", label_type="edge", fontsize=10)

    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()

    return plt.gcf()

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

    df = df.fillna(0)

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
    return plt.gcf()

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
    return plt.gcf()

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

    return plt.gcf()

# Section 1
def get_section1_figures(data):
    figures = {
    "percent_correct_by_topic_and_subtopic": visualise_percent_correct_by_topic_and_subtopic(data["percent_correct"]["by_topic_and_subtopic"]),
    "percent_correct_by_complexity_and_type": visualise_percent_correct_by_complexity_and_type(data["percent_correct"]["by_complexity_and_type"]),
    "time_spent_by_topic_and_subtopic": visualise_time_spent_by_topic_and_subtopic(data["time_spent"]["by_topic_and_subtopic"]),
    "time_spent_by_complexity_and_type": visualise_time_spent_by_complexity_and_type(data["time_spent"]["by_complexity_and_type"]),
    "awareness_bands": visualise_awareness_bands(data["sw_analysis"]["awareness_bands"]["percent_correct"]),
    "topic_strength_bands": visualise_topic_bands_table(data["sw_analysis"]["topic_bands"]["percent_correct"])
    }

    return figures  