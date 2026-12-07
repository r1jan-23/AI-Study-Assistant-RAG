from collections import Counter

from Backend.Schema.quiz_schema import (
    Quiz,
    QuizResult,
    QuestionResult
)
from Backend.Services.quiz_service import generate_quiz


def evaluate_quiz(
    quiz: Quiz,
    user_answers: list[str]
) -> QuizResult:
    if len(user_answers) != len(quiz.questions):
        raise ValueError(
            "Number of answers must match number of questions."
        )
    score = 0

    wrong_topics = []

    question_results = []

    for idx, question in enumerate(
        quiz.questions
    ):

        selected = user_answers[idx]

        correct = question.correct_answer

        is_correct = (
            selected == correct
        )

        if is_correct:

            score += 1

        else:

            wrong_topics.append(
                question.topic
            )

        question_results.append(

            QuestionResult(
                question_index=idx,

                selected_answer=selected,

                correct_answer=correct,

                is_correct=is_correct,

                topic=question.topic
            )

        )

    total = len(
        quiz.questions
    )

    percentage = (
        score / total
    ) * 100

    topic_counts = Counter(
        wrong_topics
    )

    weak_topics = dict(
        topic_counts.most_common()
    )

    return QuizResult(

        score=score,

        total=total,

        percentage=round(
            percentage,
            2
        ),

        weak_topics=weak_topics,

        question_results=question_results

    )

if __name__ == "__main__":

    quiz = generate_quiz(
        topic="Self Attention",
        difficulty="easy",
        num_questions=5
    )

    result = evaluate_quiz(
        quiz,
        ["A", "B", "C", "D", "A"]
    )

    print(result)