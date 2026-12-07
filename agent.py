"""The AI agent: tools (Python functions) + a Gemini model that decides when to call them."""
from google import genai
from google.genai import errors, types

import database

# Free-tier models to try, in order. If one is busy (503), too slow (504) or over its
# limit (429), the agent switches to the next one and keeps the conversation.
# Run "python check_models.py" to see which models work for your key right now.
# Lite models first: on 1 Dec 2026 they answered tool calls correctly in about 2 s, while
# gemini-3.8-flash and gemini-3.6-flash were busy (503) or too slow (504). Four models also
# give four free daily quotas (20 requests each).
MODELS = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-3.6-flash", "gemini-3.8-flash"]


# ---------------- Tools the agent can call ----------------
# The model reads each function's NAME, TYPE HINTS and DOCSTRING to decide when to call it.
# Write clear docstrings: they are instructions for the AI.

def search_courses(keyword: str) -> list:
    """Search courses by any part of: code, title, instructor.
    Each result has an id, 'credit_hours' and 'available' (how many seats are left).
    Use an empty string to list all courses."""
    return database.search_courses(keyword)


def find_student(name: str) -> list:
    """Find students whose name contains the given text. Returns id, name and email."""
    return database.find_student(name)


def get_student_enrollments(student_id: int) -> list:
    """List the active enrollments of one student."""
    return database.active_enrollments(student_id)


def enroll_student(course_id: int, student_id: int) -> str:
    """Enroll a student in a course. CHANGES DATA: only call after the user has confirmed."""
    return database.enroll_student(course_id, student_id)


def drop_course(enrollment_id: int) -> str:
    """Drop an enrollment by its enrollment id. CHANGES DATA: only call after the user has confirmed."""
    return database.drop_course(enrollment_id)


# ---- New tools (Task 1) ----

def register_student(name: str, email: str) -> str:
    """Register a new student with a full name and an email address.
    CHANGES DATA: only call after the user has confirmed the name and email.
    Returns a message that starts with Done or Error."""
    name, email = name.strip(), email.strip()
    if not name:
        return "Error: the student's name is missing."
    if "@" not in email:
        return "Error: a valid email address (containing @) is required."
    if any((s["email"] or "").lower() == email.lower() for s in database.list_students()):
        return f"Error: a student with the email {email} already exists."
    new_id = database.add_student(name, email)
    return f"Done: student #{new_id} registered: {name} ({email})."


def get_most_popular_course() -> list:
    """Show the most popular courses: up to 3 courses with the most active enrollments,
    highest first. Each result has code, title, instructor and 'enrolled' (number of students).
    An empty list means no student is enrolled in any course yet."""
    return database.most_popular_courses(3)


TOOLS = [search_courses, find_student, get_student_enrollments, enroll_student, drop_course,
         register_student, get_most_popular_course]

# Task 3: the last two rules are new. The confirmation rule now also covers register_student.
# The original prompt is kept in run_agent_tests.py for the before/after comparison.
SYSTEM_PROMPT = """You are the Course Registration Assistant.
- Only help with this system's courses, students and enrollments.
  For anything else, politely say what you can help with.
- Always use the tools to get real data. Never invent names, ids or numbers.
- Before calling enroll_student, drop_course or register_student, tell the user exactly
  what you will do and wait for them to say yes.
- If a name matches more than one record, ask the user which one they mean.
- If a tool returns a message starting with "Error", explain it simply to the user.
- Reply in the same language the user writes in (Arabic or English). Keep replies short.
- If a course has no seats left (available is 0), say that it is full and suggest up to
  three other courses that still have seats, preferring the same instructor or a similar
  subject. Use search_courses to find them.
- Before calling register_student, make sure you have the student's full name and an
  email address that contains @. If either is missing, ask the user for it.
  Never invent an email address."""


class Agent:
    """Holds the Gemini client and the chat session (the Agent class in your class diagram)."""

    def __init__(self, api_key: str):
        # Keep the client as an attribute so Python does not close it while the app runs.
        self.client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                # milliseconds: give up after 60 s instead of hanging. 20 s was too short: in our
                # tests the backup model needed about 20 s for a tool call (504 DEADLINE_EXCEEDED).
                timeout=60_000,
                retry_options=types.HttpRetryOptions(attempts=1),  # no retry: switch model instead
            ),
        )
        self.model_index = 0
        self.chat = self._new_chat()

    @property
    def model(self) -> str:
        return MODELS[self.model_index]

    def _new_chat(self, history=None):
        return self.client.chats.create(
            model=self.model,
            config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT, tools=TOOLS),
            history=history,  # keep the conversation when switching model
        )

    def ask(self, message: str) -> str:
        """Send the user's message. The SDK runs any tools the model asks for automatically."""
        while True:
            try:
                return self.chat.send_message(message).text or "(no reply)"
            except errors.APIError as e:
                busy = e.code in (404, 429, 503, 504)
                if busy and self.model_index < len(MODELS) - 1:
                    history = self.chat.get_history()
                    self.model_index += 1
                    self.chat = self._new_chat(history)
                    continue
                raise
