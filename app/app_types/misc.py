from typing import List, TypedDict


class QuestionResultDict(TypedDict):
    question_id: str
    question_type: str
    time_taken: int
    difficulty: str
    complexity: str
    topic: str
    sub_topic: str
    total_score: int
    obtained_score: int

class StudentResultDict(TypedDict):
    user_id: str
    attempt_no: int
    total_time: int
    total_score: int
    is_passed: bool
    questions_result: List[QuestionResultDict]  # List of question results

class GenerateReportsRequestDict(TypedDict):
    test_id: str
    test_assignment_id: str
    number_of_questions: int
    # number_of_mcq_questions: int
    # number_of_tf_questions: int
    # number_of_long_answer_questions: int
    # number_of_short_answer_questions: int
    maximum_score: int
    students_result: List[StudentResultDict]  # List of student results
    webhook_url: str
