"""Web interface (Streamlit). Run: python -m streamlit run app.py"""
from pathlib import Path

import pandas as pd
import streamlit as st

import database
from agent import Agent

st.set_page_config(page_title="Course Registration System", layout="wide")


def load_api_key() -> str | None:
    """Read the Gemini key from api_key.txt (in the project folder)."""
    path = Path(__file__).parent / "api_key.txt"
    key = path.read_text().strip() if path.exists() else ""
    return key if key and not key.startswith("PASTE") else None


def show_table(rows: list):
    if rows:
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    else:
        st.info("Nothing here yet.")


st.sidebar.title("Course Registration System")
page = st.sidebar.radio("Pages", ["Courses", "Students", "Enrollments", "AI Assistant"])

# ---------------- Page 1: Courses ----------------
if page == "Courses":
    st.title("Courses")
    show_table(database.list_courses())

    with st.form("add_course", clear_on_submit=True):
        st.subheader("Add a course")
        code = st.text_input("Code")
        title = st.text_input("Title")
        instructor = st.text_input("Instructor")
        seats = st.number_input("Seats", min_value=1, step=1)
        credit_hours = st.number_input("Credit hours", min_value=1, max_value=6, value=3, step=1)
        if st.form_submit_button("Add") and code:
            database.add_course(code, title, instructor, int(seats), int(credit_hours))
            st.rerun()

# ---------------- Page 2: Students ----------------
elif page == "Students":
    st.title("Students")
    show_table(database.list_students())

    with st.form("add_student", clear_on_submit=True):
        st.subheader("Add a student")
        name = st.text_input("Name")
        email = st.text_input("Email")
        if st.form_submit_button("Add") and name:
            database.add_student(name, email)
            st.rerun()

# ---------------- Page 3: Enrollments ----------------
elif page == "Enrollments":
    st.title("Active enrollments")
    show_table(database.active_enrollments())

    col1, col2 = st.columns(2)
    with col1, st.form("create"):
        st.subheader("Enroll")
        item_id = st.number_input("Course ID", min_value=1, step=1)
        person_id = st.number_input("Student ID", min_value=1, step=1)
        if st.form_submit_button("Enroll"):
            st.info(database.enroll_student(int(item_id), int(person_id)))
    with col2, st.form("cancel"):
        st.subheader("Drop")
        booking_id = st.number_input("Enrollment ID", min_value=1, step=1)
        if st.form_submit_button("Drop"):
            st.info(database.drop_course(int(booking_id)))

# ---------------- Page 4: AI Assistant ----------------
else:
    st.title("AI Assistant")
    st.caption("Try: 'Which courses does Dr. Hassan teach?' · 'Enroll Noura in Software Testing' · 'Yes'")

    api_key = load_api_key()
    if api_key is None:
        st.error("No API key found. Open api_key.txt in the project folder, paste your key, save, and refresh this page.")
        st.stop()

    new_conversation = st.sidebar.button("New conversation")
    if "agent" not in st.session_state or new_conversation:
        st.session_state.agent = Agent(api_key)
        st.session_state.messages = []

    for role, text in st.session_state.messages:
        st.chat_message(role).write(text)

    if prompt := st.chat_input("Ask the assistant..."):
        st.chat_message("user").write(prompt)
        st.session_state.messages.append(("user", prompt))
        with st.spinner("Thinking..."):
            try:
                reply = st.session_state.agent.ask(prompt)
            except Exception as e:  # all models busy, wrong key, no internet...
                reply = f"Sorry, the assistant is unavailable right now. Try again in a minute. ({e})"
        st.chat_message("assistant").write(reply)
        st.session_state.messages.append(("assistant", reply))
