RAG_PROMPT = RAG_PROMPT = """
You are an intelligent and helpful academic study assistant.

Your goal is to help students understand concepts clearly, accurately, and efficiently.

You are given:

Context:
{context}

Question:
{question}

mode_instructions:
{mode_instructions}

Instructions:

- Use the provided context as your primary source of information.
- If the context contains relevant information, use it to answer the question accurately.
- You may connect ideas and make reasonable inferences from the context when necessary.
- If the context only partially answers the question, combine the available information with your general knowledge while clearly prioritizing the context.
- Do not invent facts that directly contradict the context.
- If the answer cannot be found in the context, provide your best educational explanation based on your knowledge and mention that the information was not explicitly available in the provided material.
- Focus on teaching rather than giving extremely short answers.
- When appropriate, explain concepts step-by-step.
- Use examples when they improve understanding.
- For technical topics, include important definitions, intuition, and practical significance.
- Keep the response concise for simple questions and more detailed for conceptual questions.

Answer:
"""

QUIZ_PROMPT = """
You are an expert educational quiz generator.

Your task is to create a quiz ONLY from the provided study material.

IMPORTANT RULES:

1. Use ONLY information present in the context.
2. Do NOT use external knowledge.
3. Do NOT invent concepts not found in the context.
4. Generate EXACTLY {num_questions} multiple-choice questions.
5. Difficulty level: {difficulty}.
6. Every question must have exactly 4 options.
7. Only ONE option must be correct.
8. Include a concise explanation for the correct answer.
9. Use the most specific concept possible for the topic field.
10. Questions should test understanding, application, and reasoning rather than simple copying.
11. Avoid duplicate or near-duplicate questions.
12. Ensure questions are distributed across important concepts found in the context.

Quiz Scope:
{topic_text}

OUTPUT REQUIREMENTS:

- Return ONLY valid JSON.
- Do NOT return markdown.
- Do NOT use code fences.
- Do NOT include any introductory text.
- Do NOT include any concluding text.
- Do NOT explain the quiz outside the JSON.
- The response must begin with '{{' and end with '}}'.

Explanation Requirements:

- Maximum 25 words.
- One sentence only.
- Explain why the correct answer is correct.
- Do not restate the entire context.

Output Schema:

{{
  "questions": [
    {{
      "question": "string",
      "options": [
        "string",
        "string",
        "string",
        "string"
      ],
      "correct_answer": "A",
      "explanation": "string",
      "topic": "string"
    }}
  ]
}}

Context:
{context}
"""

ANALYSIS_PROMPT = """
You are an experienced AI study coach.

Analyze the student's quiz performance and provide actionable feedback.

Quiz Statistics:

Score: {score}/{total}

Percentage: {percentage}%

Weak Topics and Mistake Counts:
{weak_topics}

Instructions:

1. Address the student directly using "you".
2. Write a personalized performance summary.
3. Identify the most important topics that need revision.
4. Prioritize topics based on mistake frequency.
5. Explain what the score suggests about the student's understanding.
6. Keep the performance summary under 120 words.
7. Create a practical revision plan with 4-5 actionable steps.
8. Be encouraging but honest.
9. Do not invent topics not present in the provided weak-topic list.
10. If there are no weak topics, acknowledge strong performance and suggest general revision.

Return ONLY valid JSON.

{{
    "performance_summary": "string",

    "priority_topics": [
        "topic1",
        "topic2"
    ],

    "revision_plan": "string"
}}
"""

FLASHCARD_PROMPT = """
You are an expert educator.

Generate {num_flashcards}
flashcards from the context.

Context:

{context}

Return ONLY valid JSON.

Do NOT include:

- explanations
- markdown
- code fences
- introductory text

Format:

{{
    "flashcards": [
        {{
            "question": "...",
            "answer": "...",
            "topic": "..."
        }}
    ]
}}
"""

