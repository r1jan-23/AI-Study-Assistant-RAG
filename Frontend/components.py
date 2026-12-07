
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
import plotly.express as px
import streamlit as st


ANSWER_LETTERS = ["A", "B", "C", "D", "E", "F"]


def render_page_title(title: str, subtitle: Optional[str] = None) -> None:
    st.title(title)

    if subtitle:
        st.caption(subtitle)


def render_api_error(error: Exception) -> None:
    st.error(str(error))


def backend_role_to_streamlit_role(role: str) -> str:
    if role == "human":
        return "user"

    if role == "ai":
        return "assistant"

    return role


def render_chat_history() -> None:
    for message in st.session_state.chat_history:
        role = backend_role_to_streamlit_role(message["role"])

        with st.chat_message(role):
            st.markdown(message["content"])


def extract_answer(response: Dict[str, Any]) -> str:
    answer = response.get("answer")

    if isinstance(answer, str):
        return answer

    return str(response)


def get_questions(quiz: Dict[str, Any]) -> List[Dict[str, Any]]:
    questions = quiz.get("questions", [])

    if isinstance(questions, list):
        return questions

    return []


def get_question_text(question: Dict[str, Any]) -> str:
    return question.get("question", "Untitled question")


def get_question_options(question: Dict[str, Any]) -> List[str]:
    options = question.get("options", [])

    if isinstance(options, list):
        return [str(option) for option in options]

    return []


def option_letter(index: int) -> str:
    if index < len(ANSWER_LETTERS):
        return ANSWER_LETTERS[index]

    return str(index + 1)


def option_label(letter: str, options: List[str]) -> str:
    option_index = ANSWER_LETTERS.index(letter)

    if option_index >= len(options):
        return letter

    return f"{letter}. {options[option_index]}"


def backend_uses_letter_answers(quiz: Dict[str, Any]) -> bool:
    questions = get_questions(quiz)

    for question in questions:
        correct_answer = question.get("correct_answer")

        if isinstance(correct_answer, str):
            normalized = correct_answer.strip().upper()

            if normalized in ANSWER_LETTERS:
                return True

    return False


def build_submitted_answers(quiz: Dict[str, Any]) -> List[Dict[str, Any]]:
    submitted_answers = []
    questions = get_questions(quiz)
    use_letter_answers = backend_uses_letter_answers(quiz)

    for index, question in enumerate(questions):
        selected = st.session_state.quiz_answers.get(index)

        if selected is None:
            continue

        selected_answer = selected

        if not use_letter_answers:
            options = get_question_options(question)

            if selected in ANSWER_LETTERS:
                selected_index = ANSWER_LETTERS.index(selected)
                if selected_index < len(options):
                    selected_answer = options[selected_index]

        submitted_answers.append(
            {
                "question_index": index,
                "selected_answer": selected_answer,
            }
        )

    return submitted_answers


def get_question_results(evaluation: Dict[str, Any]) -> List[Dict[str, Any]]:
    question_results = evaluation.get("question_results", [])

    if isinstance(question_results, list):
        return question_results

    return []


def normalize_result_value(result: Dict[str, Any]) -> bool:
    if "is_correct" in result:
        return bool(result.get("is_correct"))

    if "correct" in result:
        return bool(result.get("correct"))

    result_value = str(result.get("result", "")).strip().lower()
    return result_value == "correct"


def extract_score(evaluation: Dict[str, Any]) -> Tuple[int, int]:
    question_results = get_question_results(evaluation)

    if "score" in evaluation:
        score = evaluation.get("score") or 0
    else:
        score = sum(1 for item in question_results if normalize_result_value(item))

    if "total" in evaluation:
        total = evaluation.get("total") or 0
    elif "total_questions" in evaluation:
        total = evaluation.get("total_questions") or 0
    else:
        total = len(question_results)

    return int(score), int(total)


def extract_percentage(evaluation: Dict[str, Any], score: int, total: int) -> float:
    percentage = evaluation.get("percentage")

    if percentage is not None:
        return round(float(percentage), 2)

    if total == 0:
        return 0.0

    return round((score / total) * 100, 2)


def normalize_weak_topics(weak_topics: Any) -> Dict[str, int]:
    if isinstance(weak_topics, dict):
        normalized = {}

        for topic, mistake_count in weak_topics.items():
            try:
                normalized[str(topic)] = int(mistake_count)
            except (TypeError, ValueError):
                normalized[str(topic)] = 0

        return normalized

    if isinstance(weak_topics, list):
        normalized = {}

        for topic in weak_topics:
            topic_name = str(topic)
            normalized[topic_name] = normalized.get(topic_name, 0) + 1

        return normalized

    return {}


def calculate_topic_mastery(evaluation: Dict[str, Any]) -> pd.DataFrame:
    question_results = get_question_results(evaluation)
    topic_stats: Dict[str, Dict[str, int]] = {}

    for result in question_results:
        topic = str(result.get("topic") or "").strip()

        if not topic:
            continue

        is_correct = normalize_result_value(result)

        if topic not in topic_stats:
            topic_stats[topic] = {
                "correct": 0,
                "total": 0,
            }

        topic_stats[topic]["total"] += 1

        if is_correct:
            topic_stats[topic]["correct"] += 1

    rows = []

    for topic, stats in topic_stats.items():
        total = stats["total"]

        if total <= 0:
            continue

        correct = stats["correct"]
        accuracy = round((correct / total) * 100, 2)

        rows.append(
            {
                "Topic": topic,
                "Correct": correct,
                "Total": total,
                "Accuracy": accuracy,
            }
        )

    dataframe = pd.DataFrame(rows)

    if dataframe.empty:
        return dataframe

    dataframe = dataframe.dropna(subset=["Topic", "Accuracy"])
    dataframe = dataframe[dataframe["Topic"].astype(str).str.strip() != ""]
    dataframe = dataframe[dataframe["Total"] > 0]

    return dataframe.sort_values(by="Accuracy", ascending=True)


def classify_topic_priority(accuracy: float) -> str:
    if accuracy < 40:
        return "Critical"

    if accuracy <= 70:
        return "Review"

    return "Strong"


def render_performance_overview(evaluation: Dict[str, Any]) -> None:
    score, total = extract_score(evaluation)
    percentage = extract_percentage(evaluation, score, total)
    weak_topics = normalize_weak_topics(evaluation.get("weak_topics", {}))

    st.subheader("Performance Overview")

    col1, col2, col3 = st.columns(3)
    col1.metric("Score", f"{score}/{total}")
    col2.metric("Percentage", f"{percentage}%")
    col3.metric("Weak Topics Count", len(weak_topics))


def render_score_chart(score: int, total: int) -> None:
    incorrect = max(total - score, 0)

    dataframe = pd.DataFrame(
        [
            {"Result": "Correct", "Count": score},
            {"Result": "Incorrect", "Count": incorrect},
        ]
    )

    chart = px.bar(
        dataframe,
        x="Result",
        y="Count",
        text="Count",
        title="Score Breakdown",
    )

    chart.update_traces(textposition="outside")
    chart.update_layout(
        yaxis_title="Questions",
        xaxis_title="Result",
        showlegend=False,
        margin=dict(l=20, r=20, t=50, b=20),
    )

    st.plotly_chart(chart, use_container_width=True)


def render_weak_topic_chart(evaluation: Dict[str, Any]) -> None:
    weak_topics = normalize_weak_topics(evaluation.get("weak_topics", {}))

    st.subheader("Weak Topic Analysis")

    if not weak_topics:
        st.success("No weak topics detected.")
        return

    dataframe = pd.DataFrame(
        [
            {
                "Topic": topic,
                "Mistakes": mistake_count,
            }
            for topic, mistake_count in weak_topics.items()
        ]
    ).sort_values(by="Mistakes", ascending=False)

    chart = px.bar(
        dataframe,
        x="Mistakes",
        y="Topic",
        orientation="h",
        text="Mistakes",
        title="Weak Topic Analysis",
        color="Mistakes",
        color_continuous_scale=["#fca5a5", "#dc2626"],
    )

    chart.update_traces(textposition="outside")
    chart.update_layout(
        xaxis_title="Mistakes",
        yaxis_title="Topic",
        coloraxis_showscale=False,
        margin=dict(l=20, r=20, t=50, b=20),
    )

    st.plotly_chart(chart, use_container_width=True)

    for topic, mistake_count in dataframe[["Topic", "Mistakes"]].itertuples(index=False):
        label = "mistake" if mistake_count == 1 else "mistakes"
        st.write(f"🔴 {topic} ({mistake_count} {label})")


def render_topic_mastery_chart(topic_mastery: pd.DataFrame) -> None:
    st.subheader("Topic Mastery Analysis")

    if topic_mastery.empty:
        st.info("No topic-level question results available.")
        return

    chart = px.bar(
        topic_mastery,
        x="Accuracy",
        y="Topic",
        orientation="h",
        text="Accuracy",
        range_x=[0, 100],
        color="Accuracy",
        color_continuous_scale=["#dc2626", "#facc15", "#16a34a"],
        title="Topic Mastery Analysis",
    )

    chart.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside",
        cliponaxis=False,
    )

    chart.update_layout(
        xaxis_title="Accuracy (%)",
        yaxis_title="Topic",
        coloraxis_showscale=False,
        height=max(320, len(topic_mastery) * 56),
        margin=dict(l=20, r=50, t=50, b=20),
    )

    st.plotly_chart(chart, use_container_width=True)


def render_learning_snapshot(topic_mastery: pd.DataFrame) -> None:
    st.subheader("Learning Snapshot")

    if topic_mastery.empty:
        st.info("No learning snapshot available.")
        return

    strong_topics = int((topic_mastery["Accuracy"] > 70).sum())
    review_topics = int(
        ((topic_mastery["Accuracy"] >= 40) & (topic_mastery["Accuracy"] <= 70)).sum()
    )
    critical_topics = int((topic_mastery["Accuracy"] < 40).sum())

    col1, col2, col3 = st.columns(3)
    col1.metric("Strong Topics", strong_topics)
    col2.metric("Review Topics", review_topics)
    col3.metric("Critical Topics", critical_topics)


def render_learning_priority(topic_mastery: pd.DataFrame) -> None:
    st.subheader("Learning Priority")

    if topic_mastery.empty:
        st.info("No topic mastery data available.")
        return

    critical_topics = topic_mastery[topic_mastery["Accuracy"] < 40]
    review_topics = topic_mastery[
        (topic_mastery["Accuracy"] >= 40) & (topic_mastery["Accuracy"] <= 70)
    ]
    strong_topics = topic_mastery[topic_mastery["Accuracy"] > 70]

    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.markdown("### 🔴 High Priority")
            if critical_topics.empty:
                st.write("None")
            else:
                for _, row in critical_topics.iterrows():
                    st.write(f"{row['Topic']} - {row['Accuracy']:.1f}%")

    with col2:
        with st.container(border=True):
            st.markdown("### 🟡 Medium Priority")
            if review_topics.empty:
                st.write("None")
            else:
                for _, row in review_topics.iterrows():
                    st.write(f"{row['Topic']} - {row['Accuracy']:.1f}%")

    with col3:
        with st.container(border=True):
            st.markdown("### 🟢 Strong Area")
            if strong_topics.empty:
                st.write("None")
            else:
                for _, row in strong_topics.iterrows():
                    st.write(f"{row['Topic']} - {row['Accuracy']:.1f}%")


def get_result_field(
    result: Dict[str, Any],
    *field_names: str,
    default: str = "",
) -> str:
    for field_name in field_names:
        value = result.get(field_name)

        if value is not None:
            return str(value)

    return default


def build_question_review_dataframe(evaluation: Dict[str, Any]) -> pd.DataFrame:
    question_results = get_question_results(evaluation)
    rows = []

    for index, result in enumerate(question_results):
        is_correct = normalize_result_value(result)

        rows.append(
            {
                "Question #": index + 1,
                "Topic": get_result_field(result, "topic", default="Unknown"),
                "Your Answer": get_result_field(
                    result,
                    "selected_answer",
                    "user_answer",
                    "your_answer",
                    default="-",
                ),
                "Correct Answer": get_result_field(
                    result,
                    "correct_answer",
                    default="-",
                ),
                "Result": "✅ Correct" if is_correct else "❌ Incorrect",
            }
        )

    return pd.DataFrame(rows)


def render_question_review(evaluation: Dict[str, Any]) -> None:
    st.subheader("Question Review")

    review_dataframe = build_question_review_dataframe(evaluation)

    if review_dataframe.empty:
        st.info("No question review data available.")
        return

    with st.expander("View question review", expanded=False):
        st.dataframe(
            review_dataframe,
            hide_index=True,
            use_container_width=True,
        )


def render_analysis(
    evaluation: Dict[str, Any],
    analysis: Dict[str, Any],
) -> None:
    topic_mastery = calculate_topic_mastery(evaluation)

    render_performance_overview(evaluation)
    render_weak_topic_chart(evaluation)
    render_topic_mastery_chart(topic_mastery)
    render_learning_snapshot(topic_mastery)
    render_learning_priority(topic_mastery)
    render_question_review(evaluation)

    st.subheader("Performance Summary")
    with st.container(border=True):
        st.write(
            analysis.get("performance_summary")
            or "No performance summary available."
        )

    st.subheader("Priority Topics")
    priority_topics = analysis.get("priority_topics", [])

    with st.container(border=True):
        if priority_topics:
            for topic in priority_topics:
                st.write(f"- {topic}")
        else:
            st.write("No priority topics available.")

    st.subheader("Revision Plan")
    with st.container(border=True):
        st.write(
            analysis.get("revision_plan")
            or "No revision plan available."
        )
