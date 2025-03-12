import numpy as np
import pandas as pd
from typing import Dict, List, Tuple

from analysis.section_one import get_percent_correct_by_topic_subtopic


def get_weakest_subtopics(
    df: pd.DataFrame, top_k: int = 5
) -> Tuple[List, Dict]:
    """
    Identifies the top K weakest subtopics based on the percentage of correct answers.

    Args:
        df: DataFrame with 'topic', 'sub_topic', 'obtained_score', and 'total_score' columns.
        top_k: The number of weakest subtopics to return.

    Returns:
        A tuple containing:
            - A list of tuples: [(score, topic, subtopic), ...] ranked by score (ascending).
            - A dictionary: {'competencies': [(topic, subtopic), ...]} representing the top K weakest.
            Example: ([ (0.4, 'topic1', 'subtopic1'), (0.5, 'topic2', 'subtopic2')], {'competencies': [('topic1', 'subtopic1'), ('topic2', 'subtopic2')]})
    """
    ranked_list = []

    data_dict = get_percent_correct_by_topic_subtopic(df)

    topic_subtopic_data = data_dict["percent_correct"]["by_topic_and_subtopic"]

    for topic, subtopics in topic_subtopic_data.items():
        for subtopic, value in subtopics.items():
            # Convert numpy float to Python float if needed
            if isinstance(value, (np.float64, np.float32)):
                value = float(value)

            ranked_list.append((value, topic, subtopic))
    
    # Sort the list by score in ascending order
    ranked_list.sort(reverse=False)

    weakest_subtopics = []
    for item in ranked_list[:top_k]:
        weakest_subtopics.append((item[1], item[2]))

    return ranked_list, {"competencies": weakest_subtopics}


KNOWLEDGE_RECOMMENDATIONS = {
    "name": "knowledge",
    "methods": [
        {
            "name": "Flashcard Drills",
            "desc": "Use physical or digital flashcards to quiz yourself on key terms, formulas, or definitions. Regular, spaced repetition helps reinforce long-term recall.",
        },
        {
            "name": "Mnemonic Devices",
            "desc": "Create acronyms, rhymes, or mental “hooks” (like “PEMDAS” for the order of operations). Mnemonics help you retrieve information quickly by linking it to a memorable phrase or pattern.",
        },
        {
            "name": "Summarizing & Note-Taking",
            "desc": "Write concise summaries of what you’ve learned. The act of rephrasing content in your own words strengthens your ability to remember essential points.",
        },
    ],
}

APPLICATION_RECOMMENDATIONS = {
    "name": "Application",
    "methods": [
        {
            "name": "Problem-Based Learning (PBL)",
            "desc": "Solve real-world problems or case studies that require using the concepts you’ve studied. This hands-on approach bridges theory and practice.",
        },
        {
            "name": "Teaching Others",
            "desc": "Explain concepts to peers or family members. Teaching forces you to organize knowledge and demonstrate practical understanding, which helps internalize the material.",
        },
        {
            "name": "Simulation or Role-Playing",
            "desc": "Place yourself in a scenario (e.g., a mock business negotiation or scientific experiment) where you must apply theoretical concepts in a realistic context, solidifying your ability to use what you’ve learned.",
        },
    ],
}

COMPREHENSION_RECOMMENDATIONS = {
    "name": "High Comprehension",
    "methods": [
        {
            "name": "Debate & Discussion",
            "desc": "Engage in structured debates or group discussions. Weigh opposing arguments, question assumptions, and defend positions based on evidence, sharpening critical thinking.",
        },
        {
            "name": "Peer Review or Critique",
            "desc": "Evaluate classmates’ or colleagues’ work and provide constructive feedback. Assessing others’ reasoning trains you to spot logical flaws and strengthen your own evaluative skills.",
        },
        {
            "name": "Compare & Contrast",
            "desc": "Draw parallels and distinctions between similar or competing theories, concepts, or methods. Identifying subtle differences and similarities deepens your ability to judge merit and relevance.",
        },
    ],
}

RECOMMENDATIONS_BY_COMPLEXITY = {
    "knowledge": KNOWLEDGE_RECOMMENDATIONS,
    "Application": APPLICATION_RECOMMENDATIONS,
    "High Comprehension": COMPREHENSION_RECOMMENDATIONS,
}


def get_complexity_scores(df: pd.DataFrame) -> List[Dict]:
    """
    Calculates student scores by complexity level.

    Args:
        df: DataFrame with 'complexity', 'obtained_score', and 'total_score' columns.

    Returns:
        A list of dictionaries, sorted by percent_correct (ascending), where each dictionary has:
        'complexity', 'total_obtained_score', 'max_score_achievable', and 'percent_correct'.
        Example: [{'complexity': 'knowledge', 'total_obtained_score': 10, 'max_score_achievable': 20, 'percent_correct': 50.0}]
    """
    # Group by complexity and sum the scores
    complexity_scores = df.groupby('complexity').agg({
        'obtained_score': 'sum',
        'total_score': 'sum'
    }).reset_index()
    
    # Calculate percentage correct
    complexity_scores['percent_correct'] = (complexity_scores['obtained_score'] / 
                                           complexity_scores['total_score'] * 100).round(2)
    
    # Convert to list of dictionaries
    result = []
    for _, row in complexity_scores.iterrows():
        result.append(
            {
                "complexity": row["complexity"],
                "total_obtained_score": int(row["obtained_score"]),
                "max_score_achievable": int(row["total_score"]),
                "percent_correct": float(row["percent_correct"]),
            }
        )
    # Sort by percent_correct in descending order
    result = sorted(result, key=lambda x: x["percent_correct"], reverse=False)

    return result


def get_weakest_complexity_recommendation(df: pd.DataFrame) -> Dict:
    """
    Provides learning recommendations based on the student's weakest complexity level.

    Args:
        df: DataFrame with 'complexity', 'obtained_score', and 'total_score' columns.

    Returns:
        A dictionary: {'skills': {'name': 'knowledge', 'methods': [...]}} with recommendations for the weakest complexity.
        Example: {'skills': {'name': 'knowledge', 'methods': [{'name': 'Flashcard Drills', 'desc': '...'}]}}
    """
    ranked_complexity = get_complexity_scores(df)
    weakest_complexity = ranked_complexity[0]["complexity"]
    return {"skills": RECOMMENDATIONS_BY_COMPLEXITY[weakest_complexity]}


def generate_section_three(df: pd.DataFrame) -> Dict:
    """
    Generates the 'section_three' dictionary, which contains analyses of student's
    weakest competencies and skill development recommendations.

    This function aggregates the results from `get_weakest_subtopics` and
    `get_weakest_complexity_recommendation` to provide insights into the student's
    areas for improvement and suggests targeted learning strategies.

    Args:
        df: DataFrame with student performance data. Must include columns like
            'topic', 'sub_topic', 'obtained_score', 'total_score', and 'complexity'.

    Returns:
        A dictionary containing the 'section_three' data.
    """
    section_three_dict = {}

    _, weakest_subtopics_dict = get_weakest_subtopics(df)
    section_three_dict["competencies"] = weakest_subtopics_dict["competencies"]

    complexity_recommendation_dict = get_weakest_complexity_recommendation(df)
    section_three_dict["skills"] = complexity_recommendation_dict["skills"]

    return section_three_dict