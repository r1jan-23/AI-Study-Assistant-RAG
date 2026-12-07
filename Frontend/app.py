import streamlit as st

from api import (
    APIError,
    evaluate_quiz,
    generate_quiz,
    get_analysis,
    send_chat_message,
    upload_pdf,
    generate_flashcards,
)
from components import (
    ANSWER_LETTERS,
    build_submitted_answers,
    extract_answer,
    get_question_options,
    get_question_text,
    get_questions,
    option_label,
    render_analysis,
    render_api_error,
    render_chat_history,
)


st.set_page_config(
    page_title="AI Study Assistant",
    layout="wide",
)


def inject_custom_css() -> None:
    st.markdown(
        """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

            html, body, [class*="css"] {
                font-family: 'Inter', sans-serif;
            }

            .stApp {
                background:
                    radial-gradient(circle at top left, rgba(99, 102, 241, 0.16), transparent 30rem),
                    radial-gradient(circle at top right, rgba(20, 184, 166, 0.12), transparent 28rem),
                    linear-gradient(135deg, #0b1020 0%, #111827 45%, #0f172a 100%);
                color: #e5e7eb;
            }

            #MainMenu,
            footer {
                visibility: hidden;
            }

            header {
                visibility: visible;
                background: transparent;
            }

            [data-testid="stHeader"] {
                background: transparent;
            }

            [data-testid="collapsedControl"] {
                visibility: visible;
            }

            .block-container {
                max-width: 1180px;
                padding-top: 2rem;
                padding-bottom: 4rem;
            }

            section[data-testid="stSidebar"] {
                background: rgba(15, 23, 42, 0.86);
                border-right: 1px solid rgba(255, 255, 255, 0.08);
                backdrop-filter: blur(18px);
            }

            section[data-testid="stSidebar"] * {
                color: #e5e7eb;
            }

            section[data-testid="stSidebar"] h1,
            section[data-testid="stSidebar"] h2,
            section[data-testid="stSidebar"] h3 {
                color: #f8fafc;
                font-weight: 700;
            }

            section[data-testid="stSidebar"] div[role="radiogroup"] label {
                border-radius: 12px;
                padding: 0.55rem 0.75rem;
                margin-bottom: 0.25rem;
                transition: all 0.18s ease;
            }

            section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
                background: rgba(255, 255, 255, 0.08);
            }

            .hero-card {
                text-align: center;
                padding: 3rem 2rem 2.75rem;
                margin-bottom: 1.5rem;
                border-radius: 28px;
                background:
                    linear-gradient(135deg, rgba(255, 255, 255, 0.14), rgba(255, 255, 255, 0.06));
                border: 1px solid rgba(255, 255, 255, 0.16);
                box-shadow: 0 24px 80px rgba(0, 0, 0, 0.28);
                backdrop-filter: blur(22px);
            }

            .hero-title {
                margin: 0;
                color: #f8fafc;
                font-size: clamp(2.25rem, 5vw, 4rem);
                font-weight: 800;
                letter-spacing: 0;
                line-height: 1.05;
            }

            .hero-subtitle {
                max-width: 760px;
                margin: 1rem auto 0;
                color: #cbd5e1;
                font-size: 1.12rem;
                line-height: 1.7;
                font-weight: 450;
            }

            .hero-divider {
                height: 1px;
                width: 100%;
                margin: 0 0 2rem;
                background: linear-gradient(
                    90deg,
                    transparent,
                    rgba(255, 255, 255, 0.28),
                    transparent
                );
            }

            div[data-testid="stVerticalBlock"] > div:has(> .stForm),
            div[data-testid="stExpander"],
            div[data-testid="stDataFrame"],
            div[data-testid="stPlotlyChart"] {
                border-radius: 18px;
            }

            .stForm {
                padding: 1.25rem;
                border-radius: 18px;
                background: rgba(255, 255, 255, 0.08);
                border: 1px solid rgba(255, 255, 255, 0.12);
                box-shadow: 0 18px 50px rgba(0, 0, 0, 0.18);
                backdrop-filter: blur(16px);
            }

            div[data-testid="stMetric"] {
                padding: 1.1rem 1.2rem;
                border-radius: 18px;
                background: rgba(255, 255, 255, 0.09);
                border: 1px solid rgba(255, 255, 255, 0.12);
                box-shadow: 0 14px 40px rgba(0, 0, 0, 0.16);
                backdrop-filter: blur(16px);
            }

            div[data-testid="stMetric"] label {
                color: #cbd5e1;
            }

            div[data-testid="stMetricValue"] {
                color: #f8fafc;
                font-weight: 750;
            }

            h1, h2, h3 {
                color: #f8fafc;
                letter-spacing: 0;
            }

            p, span, label, div {
                color: inherit;
            }

            .stMarkdown,
            .stCaption,
            .stText,
            .stWrite {
                color: #e5e7eb;
            }

            .stButton > button,
            .stDownloadButton > button,
            button[kind="primary"] {
                border-radius: 12px;
                border: 1px solid rgba(255, 255, 255, 0.16);
                background: linear-gradient(135deg, #f8fafc, #dbeafe);
                color: #0f172a;
                font-weight: 700;
                transition: all 0.18s ease;
                box-shadow: 0 12px 32px rgba(15, 23, 42, 0.24);
            }

            .stButton > button:hover,
            .stDownloadButton > button:hover,
            button[kind="primary"]:hover {
                transform: translateY(-1px);
                box-shadow: 0 18px 42px rgba(15, 23, 42, 0.32);
                border-color: rgba(255, 255, 255, 0.32);
            }

            .stButton > button:disabled {
                opacity: 0.55;
                transform: none;
                box-shadow: none;
            }

            div[data-baseweb="select"] > div,
            div[data-baseweb="input"] > div,
            textarea,
            input {
                border-radius: 12px !important;
                background: rgba(255, 255, 255, 0.08) !important;
                border-color: rgba(255, 255, 255, 0.14) !important;
                color: #f8fafc !important;
            }

            div[data-testid="stFileUploader"] {
                padding: 1.25rem;
                border-radius: 18px;
                background: rgba(255, 255, 255, 0.08);
                border: 1px dashed rgba(255, 255, 255, 0.22);
                backdrop-filter: blur(16px);
            }

            div[data-testid="stChatMessage"] {
                border-radius: 18px;
                background: rgba(255, 255, 255, 0.08);
                border: 1px solid rgba(255, 255, 255, 0.1);
                backdrop-filter: blur(16px);
            }

            div[data-testid="stAlert"] {
                border-radius: 14px;
            }

            hr {
                border-color: rgba(255, 255, 255, 0.12);
            }

            [data-testid="stExpander"] {
                background: rgba(255, 255, 255, 0.07);
                border: 1px solid rgba(255, 255, 255, 0.1);
                backdrop-filter: blur(14px);
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero() -> None:
    st.markdown(
        """
        <div class="hero-card">
            <h1 class="hero-title">📚 AI Study Assistant</h1>
            <p class="hero-subtitle">
                Learn smarter with AI-powered quizzes, personalized analytics, and revision plans.
            </p>
        </div>
        <div class="hero-divider"></div>
        """,
        unsafe_allow_html=True,
    )


def init_session_state() -> None:
    defaults = {
        "chat_history": [],
        "generated_quiz": None,
        "quiz_answers": {},
        "evaluation_result": None,
        "analysis_result": None,
        "flashcards": None,
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def upload_pdf_page() -> None:
    st.subheader("Upload PDF")
    st.caption("Upload study material for the backend to ingest.")

    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"],
        accept_multiple_files=False,
    )

    upload_disabled = uploaded_file is None

    if st.button("Upload PDF", type="primary", disabled=upload_disabled):
        try:
            with st.spinner("Uploading PDF..."):
                response = upload_pdf(uploaded_file)

            st.success("PDF uploaded successfully.")

            with st.expander("Upload response"):
                st.json(response)

        except APIError as exc:
            render_api_error(exc)


def study_chat_page() -> None:
    st.subheader("Study Chat")
    st.caption("Ask questions from your uploaded material.")

    mode = st.selectbox(
        "Mode",
        options=["normal", "beginner", "interview", "exam"],
        index=0,
    )

    render_chat_history()

    question = st.chat_input("Ask a question")

    if not question:
        return

    st.session_state.chat_history.append(
        {
            "role": "human",
            "content": question,
        }
    )

    with st.chat_message("user"):
        st.markdown(question)

    try:
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = send_chat_message(
                    question=question,
                    mode=mode,
                    chat_history=st.session_state.chat_history,
                )
                answer = extract_answer(response)

            st.markdown(answer)

        st.session_state.chat_history.append(
            {
                "role": "ai",
                "content": answer,
            }
        )

    except APIError as exc:
        st.session_state.chat_history.pop()
        render_api_error(exc)


def quiz_generation_section() -> None:
    st.subheader("Quiz")
    st.caption("Generate a quiz and submit your answers for evaluation.")

    with st.form("quiz_generation_form"):
        topic = st.text_input("Topic optional")
        difficulty = st.selectbox(
            "Difficulty",
            options=["easy", "medium", "hard"],
            index=1,
        )
        num_questions = st.number_input(
            "Number of questions",
            min_value=1,
            max_value=25,
            value=5,
            step=1,
        )

        generate_clicked = st.form_submit_button(
            "Generate Quiz",
            type="primary",
        )

    if not generate_clicked:
        return

    try:
        with st.spinner("Generating quiz..."):
            quiz = generate_quiz(
                topic=topic,
                difficulty=difficulty,
                num_questions=int(num_questions),
            )

        st.session_state.generated_quiz = quiz
        st.session_state.quiz_answers = {}
        st.session_state.evaluation_result = None
        st.session_state.analysis_result = None

        st.success("Quiz generated successfully.")

    except APIError as exc:
        render_api_error(exc)


def quiz_attempt_section() -> None:
    quiz = st.session_state.generated_quiz

    if not quiz:
        return

    questions = get_questions(quiz)

    if not questions:
        st.warning("No questions were returned by the backend.")
        st.json(quiz)
        return

    st.subheader("Quiz Attempt")

    for index, question in enumerate(questions):
        question_text = get_question_text(question)
        options = get_question_options(question)
        letters = ANSWER_LETTERS[: len(options)]

        st.markdown(f"**{index + 1}. {question_text}**")

        if options:
            selected_letter = st.radio(
                "Select an answer",
                options=letters,
                key=f"quiz_answer_{index}",
                format_func=lambda letter, opts=options: option_label(letter, opts),
                label_visibility="collapsed",
            )

            st.session_state.quiz_answers[index] = selected_letter

        else:
            selected_text = st.text_input(
                "Your answer",
                key=f"quiz_answer_{index}",
            )

            st.session_state.quiz_answers[index] = selected_text

        st.divider()

    all_answered = all(
        st.session_state.quiz_answers.get(index)
        for index in range(len(questions))
    )

    if not st.button("Submit Quiz", type="primary", disabled=not all_answered):
        return

    try:
        submitted_answers = build_submitted_answers(quiz)

        with st.spinner("Evaluating quiz..."):
            evaluation = evaluate_quiz(
                quiz=quiz,
                answers=submitted_answers,
            )

        st.session_state.evaluation_result = evaluation
        st.session_state.analysis_result = None

        with st.spinner("Generating analysis..."):
            analysis = get_analysis(evaluation)

        st.session_state.analysis_result = analysis
        st.success("Quiz evaluated successfully.")

    except APIError as exc:
        render_api_error(exc)


def quiz_analysis_section() -> None:
    evaluation = st.session_state.evaluation_result
    analysis = st.session_state.analysis_result

    if not evaluation or not analysis:
        return

    render_analysis(
        evaluation=evaluation,
        analysis=analysis,
    )


def quiz_page() -> None:
    quiz_generation_section()
    quiz_attempt_section()
    quiz_analysis_section()

def flashcards_page():

    st.subheader("📚 AI Flashcards")

    st.caption(
        "Generate revision flashcards from uploaded study material."
    )

    topic = st.text_input(
        "Topic (optional)"
    )

    num_cards = st.slider(
        "Number of Flashcards",
        min_value=5,
        max_value=20,
        value=10
    )

    if st.button(
        "Generate Flashcards",
        type="primary"
    ):

        try:

            with st.spinner(
                "Generating flashcards..."
            ):

                result = generate_flashcards(
                    topic=topic,
                    num_flashcards=num_cards
                )

            st.session_state.flashcards = (
                result["flashcards"]
            )

            st.success(
                "Flashcards generated successfully."
            )

        except APIError as exc:

            render_api_error(exc)

    flashcards = st.session_state.get(
        "flashcards"
    )

    if not flashcards:
        return

    st.markdown("---")

    for i, card in enumerate(
        flashcards,
        start=1
    ):

        with st.expander(
            f"📖 Card {i} • {card.get('topic', 'General')}"
        ):

            st.markdown(
                f"### ❓ {card['question']}"
            )

            st.markdown("---")

            st.success(
                card["answer"]
            )

            
def main() -> None:
    inject_custom_css()
    init_session_state()
    render_hero()

    st.sidebar.title("AI Study Assistant")

    page = st.sidebar.radio(
        "Navigation",
        options=[
            "Upload PDF",
            "Study Chat",
            "Quiz",
            "Flashcards",
        ],
    )

    if page == "Upload PDF":
        upload_pdf_page()

    elif page == "Study Chat":
        study_chat_page()

    elif page == "Quiz":
        quiz_page()
    
    elif page == "Flashcards":
        flashcards_page()


if __name__ == "__main__":
    main()