from pydantic import BaseModel
from typing import List, Literal, Optional

#each mcq jo llm output de rha hai uska validation hoga ->
class Question(BaseModel):
    question: str
    options: List[str]
    correct_answer: Literal["A","B","C","D"]
    explanation: str
    topic: str
#poore quiz ka validation isse krege
class Quiz(BaseModel):
    questions: List[Question]

#user input validate krne k liye
class QuizRequest(BaseModel):
    topic: Optional[str] = None
    difficulty: Literal["easy","medium","hard"]
    num_questions: int

## -->quiz response
#answer jo user ne submit kia h
class SubmittedAnswer(BaseModel):
    question_index: int
    selected_answer: Literal[
        "A",
        "B",
        "C",
        "D"
    ]
#for each question kya topic correct sab hai
class QuestionResult(BaseModel):
    question_index: int
    selected_answer: str
    correct_answer: str
    is_correct: bool
    topic: str

#main class jo sare questions ka result aur kya score k=rha sb store krta h
class QuizResult(BaseModel):
    score: int
    total: int
    percentage: float
    weak_topics: dict[str, int]
    question_results: List[
        QuestionResult
    ]

from typing import List


class SubmittedAnswer(BaseModel):
    question_index: int

    selected_answer: str


class QuizSubmission(
    BaseModel
):
    quiz: Quiz

    answers: List[
        SubmittedAnswer
    ]