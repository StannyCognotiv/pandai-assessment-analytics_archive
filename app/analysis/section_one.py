import numpy as np
import pandas as pd
from typing import Dict, List


def get_overall_score_summary(df: pd.DataFrame) -> Dict:
    """
    Calculates the overall score summary for a student.

    Args:
        df: DataFrame with 'obtained_score' and 'total_score' columns.

    Returns:
        A dictionary with 'overall_score_summary' key, containing the student's
        total score, total possible score, and score percentage.
        Example: {'overall_score_summary': {'student_score': 60, 'overall_score': 100, 'score_percentage': 0.6}}
    """
    if df.empty:
        return {"overall_score_summary": {}}

    student_score = df["obtained_score"].sum()
    overall_score = df["total_score"].sum()

    if overall_score == 0:
        score_percentage = np.nan
    else:
        score_percentage = student_score / overall_score

    overall_score_summary = {
        "student_score": student_score,
        "overall_score": overall_score,
        "score_percentage": score_percentage,
    }

    return {"overall_score_summary": overall_score_summary}


def get_percent_correct_by_topic(df: pd.DataFrame) -> Dict:
    """
    Calculates the percentage of correct answers by topic.

    Args:
        df: DataFrame with 'topic', 'obtained_score', and 'total_score' columns.

    Returns:
        A dictionary representing the percentage of correct answers by topic and subtopic.
        Example: {'percent_correct': {'by_topic': {'topic_one': 0.6}}}
    """
    if df.empty:
        return {"percent_correct": {"by_topic": {}}}

    grouped = df.groupby("topic")

    result = {}
    values = {}
    for topic, group in grouped:
        total_score = group["total_score"].sum()
        obtained_score = group["obtained_score"].sum()

        if total_score == 0:
            percentage_correct = np.nan
        else:
            percentage_correct = obtained_score / total_score

        if topic not in result:
            result[topic] = {}
            values[topic] = {}

        result[topic] = round(percentage_correct, 5)
        values[topic]['total'] = total_score
        values[topic]['obtained'] = obtained_score

    return {"percent_correct": {"by_topic": result, "by_topic_values": values}}



def get_percent_correct_by_topic_subtopic(df: pd.DataFrame) -> Dict:
    """
    Calculates the percentage of correct answers by topic and subtopic.

    Args:
        df: DataFrame with 'topic', 'sub_topic', 'obtained_score', and 'total_score' columns.

    Returns:
        A dictionary representing the percentage of correct answers by topic and subtopic.
        Example: {'percent_correct': {'by_topic_and_subtopic': {'topic_one': {'subtopic_one': 0.6, 'subtopic_two': 0.4}}}}
    """
    if df.empty:
        return {"percent_correct": {"by_topic_and_subtopic": {}}}

    grouped = df.groupby(["topic", "sub_topic"])

    result = {}
    values = {}
    for (topic, sub_topic), group in grouped:
        total_score = group["total_score"].sum()
        obtained_score = group["obtained_score"].sum()


        if total_score == 0:
            percentage_correct = np.nan
        else:
            percentage_correct = obtained_score / total_score

        if topic not in result:
            result[topic] = {}
            values[topic] = {}

        if sub_topic not in values[topic]:
            values[topic][sub_topic] = {}

        result[topic][sub_topic] = round(percentage_correct, 5)
        values[topic][sub_topic]['total'] = total_score
        values[topic][sub_topic]['obtained'] = obtained_score

    return {"percent_correct": {"by_topic_and_subtopic": result, "by_topic_and_subtopic_values": values}}


def get_time_spent_by_topic(df: pd.DataFrame) -> Dict:
    """
    Calculates the total time spent by topic.

    Args:
        df: DataFrame with 'topic' and 'time_taken' columns.

    Returns:
        A dictionary with the total time spent by topic and subtopic.
        Example: {'time_spent': {'by_topic': {'topic_one': 100}}}
    """
    if df.empty:
        return {"time_spent": {"by_topic": {}}}

    # Group by topic and sub_topic
    grouped = df.groupby("topic")

    result = {}
    for (topic), group in grouped:
        total_time = group["time_taken"].sum()

        if topic not in result:
            result[topic] = {}

        result[topic] = total_time

    return {"time_spent": {"by_topic": result}}


def get_time_spent_by_topic_subtopic(df: pd.DataFrame) -> Dict:
    """
    Calculates the total time spent by topic and subtopic.

    Args:
        df: DataFrame with 'topic', 'sub_topic', and 'time_taken' columns.

    Returns:
        A dictionary with the total time spent by topic and subtopic.
        Example: {'time_spent': {'by_topic_and_subtopic': {'topic_one': {'subtopic_one': 100, 'subtopic_two': 200}}}}
    """
    if df.empty:
        return {"time_spent": {"by_topic_and_subtopic": {}}}

    # Group by topic and sub_topic
    grouped = df.groupby(["topic", "sub_topic"])

    result = {}
    for (topic, sub_topic), group in grouped:
        total_time = group["time_taken"].sum()

        if topic not in result:
            result[topic] = {}

        result[topic][sub_topic] = total_time

    return {"time_spent": {"by_topic_and_subtopic": result}}


def get_percent_correct_by_topic_subtopic_complexity_type(df: pd.DataFrame) -> Dict:
    """
    Calculates the percentage of correct answers by topic, subtopic, difficulty, and complexity.

    Args:
        df: DataFrame with 'topic', 'sub_topic', 'difficulty', 'complexity',
            'obtained_score', and 'total_score' columns.

    Returns:
        A dictionary with the percentage of correct answers.
        Example: {'by_complexity_and_type': {'topic_one': {'subtopic_one': {'low_rem': 0.4, 'low_apply': 0.4}}}}
    """

    complexity_mapping = {
        "knowledge": "rem",
        "Application": "apply",
        "High Comprehension": "eval",
    }
    
    # Create a mapping for difficulty to the keys in the output format
    difficulty_mapping = {
        'low': 'low',
        'medium': 'med',
        'high': 'hi'
    }
    
    # Initialize the result dictionary
    result = {"by_complexity_and_type": {}}
    
    # Get unique topics and subtopics
    topics = df['topic'].unique()
    
    # For each topic
    for topic in topics:
        result["by_complexity_and_type"][topic] = {}

        subtopics = df[df["topic"] == topic]["sub_topic"].unique()

        for subtopic in subtopics:
            result["by_complexity_and_type"][topic][subtopic] = {}
            
            # Filter data for this topic and subtopic
            filtered_df = df[(df['topic'] == topic) & (df['sub_topic'] == subtopic)]
            
            # If no data for this combination, continue
            if filtered_df.empty:
                continue
            
            # Calculate statistics for each difficulty and complexity combination
            for difficulty in ["low", "medium", "high"]:
                for complexity in ["knowledge", "Application", "High Comprehension"]:
                    # Create the key for this combination
                    stat_key = f"{difficulty_mapping[difficulty]}_{complexity_mapping[complexity]}"
                    
                    # Filter data for this difficulty and complexity
                    combo_df = filtered_df[(filtered_df['difficulty'] == difficulty) & 
                                          (filtered_df['complexity'] == complexity)]
                    
                    # Calculate the ratio of obtained score to total score
                    if not combo_df.empty and combo_df['total_score'].sum() > 0:
                        ratio = combo_df['obtained_score'].sum() / combo_df['total_score'].sum()
                    else:
                        ratio = np.nan
                    
                    # Add to result
                    result["by_complexity_and_type"][topic][subtopic][stat_key] = round(ratio, 1)
    
    return result


def get_time_spent_by_topic_subtopic_complexity_type(df: pd.DataFrame) -> Dict:
    """
    Calculates total time spent by topic, subtopic, difficulty, and complexity.

    Args:
        df: DataFrame with 'topic', 'sub_topic', 'difficulty', 'complexity', and 'time_taken' columns.

    Returns:
        A dictionary with total time spent.
        Example: {'by_complexity_and_type': {'topic_one': {'subtopic_one': {'low_rem': 100, 'low_apply': 100}}}}
    """
    complexity_mapping = {
        "knowledge": "rem",
        "Application": "apply",
        "High Comprehension": "eval",
    }

    difficulty_mapping = {"low": "low", "medium": "med", "high": "hi"}

    result = {"by_complexity_and_type": {}}

    topics = df["topic"].unique()

    for topic in topics:
        result["by_complexity_and_type"][topic] = {}

        subtopics = df[df["topic"] == topic]["sub_topic"].unique()

        for subtopic in subtopics:
            result["by_complexity_and_type"][topic][subtopic] = {}
            # Filter data for this topic and subtopic
            filtered_df = df[(df["topic"] == topic) & (df["sub_topic"] == subtopic)]

            # If no data for this combination, continue
            if filtered_df.empty:
                continue
            
            # Calculate statistics for each difficulty and complexity combination
            for difficulty in ["low", "medium", "high"]:
                for complexity in ["knowledge", "Application", "High Comprehension"]:
                    # Create the key for this combination
                    stat_key = f"{difficulty_mapping[difficulty]}_{complexity_mapping[complexity]}"
                    
                    # Filter data for this difficulty and complexity
                    combo_df = filtered_df[(filtered_df['difficulty'] == difficulty) & 
                                          (filtered_df['complexity'] == complexity)]
                    
                    # Calculate the total time spent
                    if not combo_df.empty:
                        time_sum = combo_df['time_taken'].sum()
                        if pd.isna(time_sum):
                            total_time = np.nan
                        else:
                            total_time = int(time_sum)
                    else:
                        total_time = np.nan
                    
                    # Add to result
                    result["by_complexity_and_type"][topic][subtopic][stat_key] = total_time
    
    return result


def categorize_performance_by_topic_subtopic(data_dict: Dict) -> Dict:
    """
    Categorizes topic-subtopic pairs into performance bands based on percent correct.

    Args:
        data_dict: Dictionary with percent correct data.
            Example: {'percent_correct': {'by_topic_and_subtopic': {'topic1': {'subtopic1': 0.6}}}}

    Returns:
        Dictionary of topic-subtopic pairs categorized into bands.
        Example: {'percent_correct': {'band_one': [('topic1', 'subtopic1')], 'band_two': [('topic2', 'subtopic2')]}}
    """
    bands = {
        "band_one": [0.8, 1.01],  # Very Strong - [80, 100)
        "band_two": [0.6, 0.8],  # Strong - [60, 80)
        "band_three": [0.4, 0.6],  # Average - [40, 60)
        "band_four": [0.2, 0.4],  # Weak - [20, 40)
        "band_five": [0.0, 0.2],  # Very Weak - [0, 20)
    }

    output = {
        "percent_correct": {
            "band_one": [],
            "band_two": [],
            "band_three": [],
            "band_four": [],
            "band_five": [],
        }
    }

    topic_subtopic_data = data_dict["percent_correct"]["by_topic_and_subtopic"]

    for topic, subtopics in topic_subtopic_data.items():
        for subtopic, value in subtopics.items():
            # Convert numpy float to Python float if needed
            if isinstance(value, (np.float64, np.float32)):
                value = float(value)

            # Determine which band the value belongs to
            for band_name, (lower, upper) in bands.items():
                if lower <= value < upper:
                    # Add (topic, subtopic) tuple to the appropriate band
                    output["percent_correct"][band_name].append((topic, subtopic))
                    break

    return output


def sort_time_spent_by_topic_subtopic(time_spent_dict: Dict) -> List:
    """
    Sorts topic-subtopic pairs by time spent in descending order.

    Args:
        time_spent_dict: Dictionary with time spent by topic and subtopic.
            Example: {'by_topic_and_subtopic': {'1': {'1': 61, '2': 75, '3': 125}, '2': {'1': 71, '2': 124, '3': 137}}}

    Returns:
        A sorted list of topic-subtopic tuples, ordered by time spent (descending).
        Example: [('2', '3'), ('4', '2'), ('2', '2'), ('1', '3'), ('3', '3'), ('3', '1'), ('2', '1'), ('4', '1'), ('1','2'), ('4', '3'), ('1','1'), ('3','2')]
    """
    if not time_spent_dict or "by_topic_and_subtopic" not in time_spent_dict:
        return []

    topic_subtopic_data = time_spent_dict["by_topic_and_subtopic"]
    time_spent_list = []

    for topic, subtopics in topic_subtopic_data.items():
        for subtopic, time_spent in subtopics.items():
            time_spent_list.append((time_spent, topic, subtopic))

    time_spent_list.sort(reverse=True)

    sorted_topic_subtopics = [(topic, subtopic) for time_spent, topic, subtopic in time_spent_list]

    return sorted_topic_subtopics


def evaluate_performance_by_complexity(data_dict: Dict) -> Dict:
    """
    Evaluates student performance by complexity for each topic and subtopic.

    Args:
        data_dict: Dictionary with complexity data.
        Example: {'by_complexity_and_type': {'topic1': {'subtopic1': {'low_rem': 0.4}}}}

    Returns:
        Dictionary with overall complexity value for each topic and subtopic.
        Example: {'topic1': {'subtopic1': 'med_apply'}}
    """
    complexity_type_values = {
        "low_rem": 1,
        "low_apply": 2,
        "low_eval": 3,
        "med_rem": 4,
        "med_apply": 5,
        "med_eval": 6,
        "hi_rem": 7,
        "hi_apply": 8,
        "hi_eval": 9,
    }
    
    # Create reverse mapping to convert back from value to complexity-type
    value_to_complexity_type = {v: k for k, v in complexity_type_values.items()}

    result = {}

    for topic, subtopics in data_dict["by_complexity_and_type"].items():
        result[topic] = {}

        for subtopic, scores in subtopics.items():
            valid_weighted_scores = []
            valid_values_sum = 0
            valid_count = 0
            for complexity_type, score in scores.items():
                # Skip NaN values
                if isinstance(score, float) and np.isnan(score):
                    continue
                
                # Convert numpy float to Python float if needed
                if isinstance(score, (np.float64, np.float32)):
                    score = float(score)
                
                # Get the value for this complexity-type
                value = complexity_type_values[complexity_type]
                
                # Multiply score by value and add to list
                weighted_score = score * value
                valid_weighted_scores.append(weighted_score)
                valid_values_sum += value
                valid_count += 1
            
            # Calculate average weighted score
            if valid_count > 0:
                average_weighted_score = sum(valid_weighted_scores) / valid_values_sum

                rounded_value = round(average_weighted_score * valid_count)

                # Ensure the rounded value is within our range
                rounded_value = max(1, min(9, rounded_value))
                
                # Convert back to complexity-type combination
                overall_value = value_to_complexity_type[rounded_value]

                result[topic][subtopic] = overall_value
            else:
                result[topic][subtopic] = None

    return result


def generate_section_one(df: pd.DataFrame) -> Dict:
    """
    Generates the 'section_one' dictionary, which contains various analyses of student performance.

    This function aggregates the results from multiple analysis functions to provide a comprehensive
    overview of student performance, including overall scores, percent correct by topic/subtopic,
    time spent, and strengths/weaknesses analysis.

    Args:
        df: DataFrame with student performance data. Must include columns like
            'obtained_score', 'total_score', 'topic', 'sub_topic', 'time_taken', 'difficulty', 'complexity'.

    Returns:
        A dictionary containing the 'section_one' data.
    """
    section_one_dict = {}

    # Overall Score Summary
    overall_score_summary_dict = get_overall_score_summary(df)
    section_one_dict["overall_score_summary"] = overall_score_summary_dict["overall_score_summary"]

    # Percent Correct
    percent_correct_by_topic_dict = get_percent_correct_by_topic(df)
    section_one_dict["percent_correct"] = percent_correct_by_topic_dict["percent_correct"]

    percent_correct_by_topic_subtopic_dict = get_percent_correct_by_topic_subtopic(df)
    section_one_dict["percent_correct"]["by_topic_and_subtopic"] = percent_correct_by_topic_subtopic_dict["percent_correct"]["by_topic_and_subtopic"]
    section_one_dict["percent_correct"]["by_topic_and_subtopic_values"] = percent_correct_by_topic_subtopic_dict["percent_correct"]["by_topic_and_subtopic_values"]

    percent_correct_by_topic_subtopic_complexity_type_dict = get_percent_correct_by_topic_subtopic_complexity_type(df)
    section_one_dict["percent_correct"]["by_complexity_and_type"] = percent_correct_by_topic_subtopic_complexity_type_dict["by_complexity_and_type"]

    # Time Spent
    time_spent_by_topic_dict = get_time_spent_by_topic(df)
    section_one_dict["time_spent"] = time_spent_by_topic_dict["time_spent"]

    time_spent_by_topic_subtopic_dict = get_time_spent_by_topic_subtopic(df)
    section_one_dict["time_spent"]['by_topic_and_subtopic'] = time_spent_by_topic_subtopic_dict["time_spent"]['by_topic_and_subtopic']

    time_spent_by_topic_subtopic_complexity_type_dict = get_time_spent_by_topic_subtopic_complexity_type(df)
    section_one_dict["time_spent"]["by_complexity_and_type"] = time_spent_by_topic_subtopic_complexity_type_dict["by_complexity_and_type"]

    # Strengths and Weaknesses Analysis
    section_one_dict["sw_analysis"] = {}
    performance_by_topic_subtopic_dict = categorize_performance_by_topic_subtopic(get_percent_correct_by_topic_subtopic(df))
    section_one_dict["sw_analysis"]["topic_bands"] = {}
    section_one_dict["sw_analysis"]["topic_bands"]["percent_correct"] = performance_by_topic_subtopic_dict["percent_correct"]
    # section_one_dict["sw_analysis"]["topic_bands"]["time_spent"] = sort_time_spent_by_topic_subtopic(time_spent_by_topic_subtopic_dict['time_spent'])

    # Awareness Band
    awareness_band_by_topic_subtopic_dict = evaluate_performance_by_complexity(get_percent_correct_by_topic_subtopic_complexity_type(df))
    section_one_dict["sw_analysis"]["awareness_bands"] = {}
    section_one_dict["sw_analysis"]["awareness_bands"]["percent_correct"] = awareness_band_by_topic_subtopic_dict

    return section_one_dict