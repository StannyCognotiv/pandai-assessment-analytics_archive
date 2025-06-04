import pandas as pd
import numpy as np
import json
import math
from typing import Any, Dict, List, Union


def read_json_convert_to_df(data: Dict) -> pd.DataFrame:
    """
    Reads a JSON-like dictionary representing student test results and converts it into a Pandas DataFrame.
    The function expects a specific structure for the input dictionary.

    Args:
        data: A dictionary representing the test results data.
            Example:
            {
                "test_id": "test1",
                "number_of_questions": "10",
                "maximum_score": "100",
                "students_result": [
                    {
                        "user_id": "user1",
                        "total_time": "120.5",
                        "questions_result": [
                            {
                                "question_id": "q1",
                                "question_type": "MCQ",
                                "time_taken": "10",
                                "difficulty": "medium",
                                "complexity": "knowledge",
                                "topic": "math",
                                "sub_topic": "algebra",
                                "total_score": "10",
                                "obtained_score": "8.0"
                            },
                           {
                                "question_id": "q2",
                                "question_type": "MCQ",
                                "time_taken": "12",
                                "difficulty": "low",
                                "complexity": "knowledge",
                                "topic": "math",
                                "sub_topic": "geometry",
                                "total_score": "10",
                                "obtained_score": "6.0"
                            }
                        ]
                    }
                ]
            }

    Returns:
        A Pandas DataFrame where each row represents a student's result for a specific question.
        The DataFrame contains the following columns:
        - test_id: The ID of the test.
        - number_of_questions: The total number of questions in the test.
        - max_score: The maximum possible score for the test.
        - user_id: The ID of the student.
        - total_time: The total time spent by the student on the test.
        - question_id: The ID of the question.
        - question_type: The type of the question.
        - time_taken: The time taken by the student to answer the question.
        - difficulty: The difficulty level of the question.
        - complexity: The complexity level of the question.
        - topic: The topic of the question.
        - sub_topic: The subtopic of the question.
        - total_score: The maximum possible score for the question.
        - obtained_score: The score obtained by the student for the question.
    """

    test_ids = []
    num_questions_list = []
    max_scores_list = []
    user_ids = []
    total_times_list = []
    question_ids = []
    question_types = []
    time_takens = []
    difficulties = []
    complexities = []
    topics = []
    sub_topics = []
    total_scores_list = []
    obtained_scores_list = []

    test_id_val = data.get("test_id")
    number_of_questions_val = data.get("number_of_questions")
    max_score_val = data.get("maximum_score")

    for student_result in data.get("students_result", []):
        user_id_val = student_result.get("user_id")
        total_time_val = student_result.get("total_time")

        for question_result in student_result.get("questions_result", []):
            test_ids.append(test_id_val)
            num_questions_list.append(int(number_of_questions_val))
            max_scores_list.append(int(max_score_val))
            user_ids.append(user_id_val)
            total_times_list.append(float(total_time_val))
            question_ids.append(question_result.get("question_id"))
            question_types.append(question_result.get("question_type"))
            time_takens.append(float(question_result.get("time_taken")))
            difficulties.append(question_result.get("difficulty"))
            complexities.append(question_result.get("complexity"))
            topics.append(str(question_result.get("topic")))
            sub_topics.append(str(question_result.get("sub_topic")))
            total_scores_list.append(int(question_result.get("total_score")))
            obtained_scores_list.append(float(question_result.get("obtained_score")))

    df_dict = {
        "test_id": test_ids,
        "number_of_questions": num_questions_list,
        "max_score": max_scores_list,
        "user_id": user_ids,
        "total_time": total_times_list,
        "question_id": question_ids,
        "question_type": question_types,
        "time_taken": time_takens,
        "difficulty": difficulties,
        "complexity": complexities,
        "topic": topics,
        "sub_topic": sub_topics,
        "total_score": total_scores_list,
        "obtained_score": obtained_scores_list,
    }
    df = pd.DataFrame(df_dict)

    return df


def replace_nan_with_none(obj: Any) -> Any:
    """
    Recursively replaces all NaN (Not a Number) values with None in a nested data structure.

    This function traverses through dictionaries, lists, and tuples, replacing any occurrence of
    NaN (in both Python float and numpy float representations) with None. This is useful when
    preparing data for JSON serialization, as JSON does not natively support NaN.

    Args:
        obj: The nested data structure (dictionary, list, tuple, or other) to process.

    Returns:
        A new data structure with the same structure as the input, but with all NaN values replaced by None.
    """
    if isinstance(obj, dict):
        return {key: replace_nan_with_none(value) for key, value in obj.items()}
    
    elif isinstance(obj, list):
        return [replace_nan_with_none(item) for item in obj]

    elif isinstance(obj, tuple):
        return tuple(replace_nan_with_none(item) for item in obj)

    elif isinstance(obj, (float, np.floating)):
        # Check for NaN in both Python float and numpy float
        if math.isnan(obj) if isinstance(obj, float) else np.isnan(obj):
            return None
        return obj

    else:
        return obj


class NumpyEncoder(json.JSONEncoder):
    """
    A custom JSON encoder that handles numpy data types.

    This encoder extends the standard JSONEncoder to support:
    - numpy integers (np.integer)
    - numpy floating-point numbers (np.floating)
    - numpy arrays (np.ndarray)
    - Pandas series (pd.Series)

    This allows for seamless JSON serialization of data structures containing these types.
    """

    def default(self, obj: Any) -> Union[int, float, List, Dict, Any]:
        """
        Encodes unsupported data types to JSON-serializable types.

        Args:
            obj: The object to encode.

        Returns:
            A JSON-serializable representation of the object.
        """
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, pd.Series):
            return obj.to_dict()
        return super(NumpyEncoder, self).default(obj)


def save_and_encode_json(data: Any, filename: str) -> None:
    """
    Saves data to a JSON file, handling numpy data types and indentation.

    This function utilizes the custom `NumpyEncoder` to handle numpy data types
    and writes the data to the specified file with proper indentation for
    readability.

    Args:
        data: The data to be saved (can include numpy data types).
        filename: The name of the file where the data will be saved.
    """
    with open(filename, "w") as file:
        json.dump(data, file, cls=NumpyEncoder, indent=4)
