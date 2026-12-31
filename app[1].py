import json
import os
import random
from datetime import date, datetime, timedelta
from pathlib import Path

import streamlit as st

# Optional AI support. The app still works without an API key.
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

DATA_FILE = Path("study_progress.json")
MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")


def load_progress():
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return {"sessions": [], "completed_topics": []}


def save_progress(progress):
    DATA_FILE.write_text(json.dumps(progress, indent=2), encoding="utf-8")


def ask_ai(prompt, mode="explain"):
    """Ask the AI model when OPENAI_API_KEY is configured; otherwise return None."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or OpenAI is None:
        return None

    instructions = {
        "explain": (
            "You are Study Buddy, a patient and friendly tutor. Explain concepts "
            "in simple English for a beginner student. Use a short definition, "
            "a step-by-step explanation, and one everyday example. Ask one "
            "quick check-for-understanding question at the end."
        ),
        "quiz": (
            "You are Study Buddy. Create 5 multiple-choice practice questions "
            "on the requested topic. Give four options (A-D) for each question. "
            "Put the answer key and a one-sentence explanation at the end. "
            "Keep the level suitable for a beginner college student."
        ),
        "revision": (
            "You are Study Buddy. Make concise revision notes for the topic: "
            "key ideas, important terms, common mistakes, and 3 quick recall questions. "
            "Use simple English and avoid inventing facts."
        ),
        "plan": (
            "You are Study Buddy, a practical student study coach. Create a realistic "
            "study plan from the details supplied. Include breaks and short revision."
        ),
    }

    client = OpenAI(api_key=api_key)
    response = client.responses.create(
        model=MODEL,
        instructions=instructions[mode],
        input=prompt,
    )
    return response.output_text


def fallback_explanation(topic):
    return (
        f"Let's understand **{topic}** step by step.\n\n"
        "1. **Start with the meaning:** Write down what the topic is about in one sentence.\n"
        "2. **Break it into parts:** Identify the main terms, rules, or steps.\n"
        "3. **Try an example:** Work through one small example and explain each step aloud.\n\n"
        f"**Your turn:** In your own words, what do you already know about {topic}?"
    )


def fallback_quiz(topic):
    return (
        f"Here is a quick practice task for **{topic}**.\n\n"
        "1. Define the topic in one or two sentences.\n"
        "2. List three important points related to it.\n"
        "3. Give one real-life or practical example.\n"
        "4. What is one common mistake a beginner might make?\n"
        "5. Explain the topic as if you were teaching a friend.\n\n"
        "Try answering without looking at your notes, then check your answers."
    )


def fallback_revision(topic):
    return (
        f"## Revision sheet: {topic}\n\n"
        "- **Main idea:** Write a one-sentence summary.\n"
        "- **Key terms:** List and define the 3–5 most important words.\n"
        "- **Steps or rules:** Note the process, formula, or rules you must remember.\n"
        "- **Example:** Solve or explain one example without checking your notes.\n\n"
        "**Recall check:** Close your notes and explain the topic aloud in 60 seconds."
    )


st.set_page_config(page_title="Study Buddy AI", page_icon="📚", layout="wide")
st.title("📚 Study Buddy AI")
st.caption("Your friendly Python-powered study companion")

progress = load_progress()
ai_enabled = bool(os.getenv("OPENAI_API_KEY")) and OpenAI is not None

with st.sidebar:
    st.header("Your study space")
    student_name = st.text_input("Your name", value="Student")
    st.write("AI answers:", "Enabled" if ai_enabled else "Basic offline mode")
    st.caption("To enable AI, set the OPENAI_API_KEY environment variable.")
    page = st.radio(
        "Choose a tool",
        ["Ask & Learn", "Practice Quiz", "Revision Notes", "Study Planner", "My Progress"],
    )

if page == "Ask & Learn":
    st.subheader("Ask me anything")
    topic = st.text_input("What topic are you studying?", placeholder="e.g. Python loops")
    question = st.text_area(
        "What do you want help with?",
        placeholder="Explain this topic in simple English with an example...",
    )
    if st.button("Explain it", type="primary"):
        if not topic.strip() and not question.strip():
            st.warning("Enter a topic or question first.")
        else:
            prompt = f"Topic: {topic}\nStudent question: {question}"
            with st.spinner("Preparing your explanation..."):
                try:
                    answer = ask_ai(prompt, "explain")
                except Exception as exc:
                    answer = None
                    st.error(f"AI request failed. Using offline help instead. Details: {exc}")
                st.markdown(answer or fallback_explanation(topic or question))
    st.info("Study tip: After reading an explanation, close your notes and explain it in your own words.")

elif page == "Practice Quiz":
    st.subheader("Practice and test yourself")
    topic = st.text_input("Quiz topic", placeholder="e.g. HTML and CSS")
    level = st.selectbox("Difficulty", ["Beginner", "Intermediate", "Exam practice"])
    if st.button("Create practice questions", type="primary"):
        if not topic.strip():
            st.warning("Enter a topic first.")
        else:
            with st.spinner("Creating your practice set..."):
                try:
                    answer = ask_ai(f"Topic: {topic}\nDifficulty: {level}", "quiz")
                except Exception as exc:
                    answer = None
                    st.error(f"AI request failed. Using an offline practice task. Details: {exc}")
                st.markdown(answer or fallback_quiz(topic))
    st.caption("For a full multiple-choice quiz with automatic marking, ask to add an interactive quiz module.")

elif page == "Revision Notes":
    st.subheader("Make quick revision notes")
    topic = st.text_input("Topic to revise", placeholder="e.g. Functions in Python")
    if st.button("Prepare revision notes", type="primary"):
        if not topic.strip():
            st.warning("Enter a topic first.")
        else:
            with st.spinner("Preparing your notes..."):
                try:
                    answer = ask_ai(topic, "revision")
                except Exception as exc:
                    answer = None
                    st.error(f"AI request failed. Using a revision template. Details: {exc}")
                st.markdown(answer or fallback_revision(topic))

elif page == "Study Planner":
    st.subheader("Create a simple study plan")
    subjects = st.text_input("Subjects (separate with commas)", placeholder="Python, Maths, English")
    hours = st.slider("How many hours can you study today?", 1, 10, 3)
    start_time = st.time_input("Start time")
    if st.button("Build my timetable", type="primary"):
        subject_list = [s.strip() for s in subjects.split(",") if s.strip()]
        if not subject_list:
            st.warning("Enter at least one subject.")
        else:
            slots = []
            minutes_each = max(25, int((hours * 60 - 10 * max(0, len(subject_list)-1)) / len(subject_list)))
            current = datetime.combine(date.today(), start_time)
            for i, subject in enumerate(subject_list):
                end = current + timedelta(minutes=minutes_each)
                slots.append((subject, current.strftime("%I:%M %p"), end.strftime("%I:%M %p")))
                current = end + timedelta(minutes=10)
            st.markdown("### Today's timetable")
            for subject, start, end in slots:
                st.write(f"**{start} – {end}:** {subject}")
                st.progress(1.0)
                if subject != subject_list[-1]:
                    st.caption("Then take a 10-minute break.")
            st.success("Keep your phone away during each focus session.")

elif page == "My Progress":
    st.subheader("Track your learning")
    with st.form("progress_form"):
        topic_done = st.text_input("Topic you studied", placeholder="e.g. Python variables")
        minutes = st.number_input("Minutes studied", min_value=1, max_value=600, value=30)
        completed = st.checkbox("I completed this topic")
        submitted = st.form_submit_button("Save study session")
    if submitted:
        if topic_done.strip():
            progress["sessions"].append({
                "topic": topic_done.strip(),
                "minutes": int(minutes),
                "date": date.today().isoformat(),
            })
            if completed and topic_done.strip() not in progress["completed_topics"]:
                progress["completed_topics"].append(topic_done.strip())
            save_progress(progress)
            st.success("Study session saved!")
            st.rerun()
        else:
            st.warning("Enter the topic you studied.")

    total_minutes = sum(item.get("minutes", 0) for item in progress["sessions"])
    col1, col2, col3 = st.columns(3)
    col1.metric("Study sessions", len(progress["sessions"]))
    col2.metric("Time studied", f"{total_minutes // 60}h {total_minutes % 60}m")
    col3.metric("Topics completed", len(progress["completed_topics"]))

    if progress["completed_topics"]:
        st.markdown("### Completed topics")
        for item in progress["completed_topics"]:
            st.write(f"✅ {item}")
    if progress["sessions"]:
        st.markdown("### Recent sessions")
        st.dataframe(progress["sessions"][-10:][::-1], use_container_width=True)
    else:
        st.info("Your progress will appear here after you save your first study session.")

st.divider()
st.caption(f"Keep going, {student_name}! Small, consistent study sessions add up. 🌱")
