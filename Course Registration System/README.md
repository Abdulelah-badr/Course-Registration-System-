# Course Registration System with an AI Agent

A web application for managing a department's courses, students and enrollments. It includes an AI assistant that understands **Arabic and English**: type a request like *"Which courses does Dr. Hassan teach?"* or *"Enroll Noura in Software Testing"*, and the assistant does the work by calling the system's own Python functions (tools). It asks for confirmation before it changes any data.

Built for **SENG498 – Fund. of Artificial Intelligence**, University of Hail (Project 5).

## Features

- **Courses:** list all courses with seats, credit hours and seats still available, and add new courses.
- **Students:** list and add students.
- **Enrollments:** enroll a student or drop an enrollment. Full courses and duplicate enrollments are refused.
- **AI Assistant:** chat in Arabic or English. The agent can search courses, find students, show a student's enrollments, show the most popular courses, enroll, drop, and register new students.

## Built with

| Part | Tool |
|---|---|
| Language | Python 3.10 or newer |
| Web interface | [Streamlit](https://docs.streamlit.io) |
| Database | SQLite (built into Python) |
| AI model | Google Gemini API, free tier ([function calling](https://ai.google.dev/gemini-api/docs/function-calling)) |

## Getting started

### 1. Install the libraries

**Windows**
```
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**Mac / Linux**
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Add your Gemini API key

1. Get a free key at [aistudio.google.com/apikey](https://aistudio.google.com/apikey).
2. Create a file named `api_key.txt` in this folder and paste the key into it, with nothing else in the file.

> `api_key.txt` is listed in `.gitignore`, so it is never uploaded. Keep your key private.

### 3. Create the database

```
python setup_db.py
```

This creates `course_registration.db` with 8 sample courses and 4 students. Run it again any time to reset the data.

### 4. Run the app

```
python -m streamlit run app.py
```

Your browser opens at **http://localhost:8501**. Keep the terminal open while you use the app, and press `Ctrl + C` to stop it.

Next time, you only need to activate the environment (step 1, second line) and run the app.

## Try the AI assistant

Open the **AI Assistant** page and type:

| Message | What the agent does |
|---|---|
| Which courses does Dr. Hassan teach? | Lists SWE 311, ICS 381 and SWE 499 |
| Enroll Noura in Software Testing | Asks you to confirm first |
| Yes | Creates the enrollment (check the Enrollments page) |
| Enroll Sara and Omar in SWE 499 | Explains there is only 1 seat and suggests other courses |
| ما هي المادة الأكثر تسجيلاً؟ | Answers in Arabic with the most popular course |
| Solve my homework | Politely refuses: it only helps with registration |

## How the agent works

```
User → Chat page → Agent.ask() → Gemini model → the model picks a tool
     → the tool reads or changes the database → the result goes back to the model → reply
```

The model never touches the database directly. It can only ask to call one of these tools (in `agent.py`):

| Tool | What it does | Changes data? |
|---|---|---|
| `search_courses(keyword)` | Finds courses by code, title or instructor | No |
| `find_student(name)` | Finds students by name | No |
| `get_student_enrollments(student_id)` | A student's active enrollments | No |
| `get_most_popular_course()` | Top 3 courses by active enrollments *(added by our team)* | No |
| `enroll_student(course_id, student_id)` | Enrolls a student | Yes, after the user confirms |
| `drop_course(enrollment_id)` | Drops an enrollment | Yes, after the user confirms |
| `register_student(name, email)` | Adds a student; checks the name, the email (@) and duplicates *(added by our team)* | Yes, after the user confirms |

## Our changes

Beyond the starter code, our team added:
- two new tools (`register_student` and `get_most_popular_course`);
- a new `credit_hours` field on courses;
- two new system prompt rules;
- a fix for slow models: a 60-second limit, and switching to the backup model on a timeout.

See [CHANGES.md](CHANGES.md) for the details.

## Project structure

```
app.py               The 4 web pages (Streamlit)
agent.py             The Agent class, its 7 tools and the system prompt
database.py          All reads and writes to the database
setup_db.py          Creates the tables and sample data
check_models.py      Shows which Gemini models work with your key
run_agent_tests.py   Sends 10 test messages to the real agent and saves the replies
tests/               Automated tests (run offline, no key needed)
requirements.txt     Python libraries
CHANGES.md           What our team changed and why
```

## Testing

**Automated tests** (no API key or internet needed):

```
python -m unittest
```

40 tests cover the seat limits, duplicate enrollments, dropping, model fallback, the new field, the new tools and the Add-a-course form.

**Real agent test** (uses your key):

```
python run_agent_tests.py
```

This sends 10 test messages (including 3 the agent must refuse) and saves every reply to `agent_test_results.md`. It uses its own database, so your data is not changed.

## Free-tier limits

The free Gemini tier allows about **5 requests per minute** and **20 requests per day** per model. One chat message uses 2–3 requests. If you see a busy or limit error (429 or 503), wait a minute; the agent automatically switches to the backup model.

## Troubleshooting

| Problem | Fix |
|---|---|
| "No API key found" on the AI page | Create `api_key.txt` with your key, save it, and refresh the page |
| Error 404 (model not found) | Run `python check_models.py` and copy the `MODELS = [...]` line it prints into `agent.py` |
| Error 429 or 503 | Free models are busy or over the limit. Wait a minute (or until the next day for the daily limit) |
| The page stopped working | The server stopped (terminal closed or computer restarted). Run step 4 again |
| Messy test data | Run `python setup_db.py` to reset |

## Team

| Name | Student ID | Role |
|---|---|---|
| [Name] | [ID] | Team leader |
| [Name] | [ID] | [Role] |
| [Name] | [ID] | [Role] |
| [Name] | [ID] | [Role] |
| [Name] | [ID] | [Role] |

Instructor: [Instructor's name] · SENG498, First Semester 2026–2027, University of Hail
