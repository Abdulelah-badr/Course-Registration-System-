# What we changed (Student Guide, Part 3)

> After you get this version, run `python setup_db.py` once. The database needs the new `credit_hours` column.

## Task 1: Two new agent tools (`agent.py`)

| Tool | What it does | Parameters | Example message that triggers it |
|---|---|---|---|
| `register_student` | Registers a new student. It rejects an empty name, an email without `@`, or an email already in use. It changes data, so the agent asks the user to confirm first. | `name`, `email` | "Register a new student: Khalid Nasser, khalid@example.com" |
| `get_most_popular_course` | Shows up to 3 courses with the most active enrollments, highest first. | none | "What is the most popular course?" / "ما هي المادة الأكثر تسجيلاً؟" |

Both are in the `TOOLS` list. New database function: `database.most_popular_courses(limit)`. Dropped enrollments are not counted.

## Task 2: New field `credit_hours` on Course

| File | Change |
|---|---|
| `setup_db.py` | New column `credit_hours INTEGER NOT NULL DEFAULT 3`, allowed values 1–6; sample values for all 8 courses |
| `database.py` | `add_course(code, title, instructor, seats, credit_hours)` |
| `app.py` | "Credit hours" input (1–6, default 3) on the **Add a course** form |
| `agent.py` | `search_courses` docstring tells the model that results include credit hours |

For the class diagram: add `credit_hours: int` to **Course**, add `register_student()` and `get_most_popular_course()` to the Agent's tools, and add `most_popular_courses()` to the database methods.

## Task 3: Two new system prompt rules (`agent.py`, `SYSTEM_PROMPT`)

- **R1:** If a course has no seats left, say it is full and suggest up to three other courses that still have seats (same instructor or similar subject).
- **R2:** Before calling `register_student`, make sure there is a full name and an email containing @; ask for anything missing and never invent an email.

The confirmation rule also covers `register_student` now, because it changes data. For the before/after conversation, `run_agent_tests.py` runs the same message with the original and the new prompt.

## Task 4: Agent testing (10 messages, including 3 refusals)

```
python run_agent_tests.py
```

This needs your key in `api_key.txt` and takes about 2 minutes. It writes every real reply to `agent_test_results.md`, plus an automatic **Data check** that shows whether the database changed only when it should have. Read the replies and fill in Pass / Fail. It uses its own `agent_test.db`, so `course_registration.db` is not touched.

## Bug found in testing (fixed in `agent.py`)

The first real test runs failed 4 of 10 messages with **504 DEADLINE_EXCEEDED**. The first model was overloaded (503), so the agent moved to the backup model, which needed about 20 seconds for a tool call. But `agent.py` gave up after exactly 20 seconds, and a 504 was not on the list of errors that switch model.

- **Fix:** the time limit is now 60 seconds (the Student Guide already says to wait up to 40 s), and a 504 also switches to the next model.
- **Tests:** `SlowModelTests` in `tests/test_agent_baseline.py`.

Also: `run_agent_tests.py` now waits 35 seconds between messages, because the free tier allows only 5 requests per minute per model.

**Free-tier limits:** 5 requests per minute and **20 requests per day** per model. One chat message uses 2–3 requests and a full `run_agent_tests.py` run uses about 30, so run it at most once a day and not on demo day.

## Model list updated (1 Dec 2026)

Both original models (`gemini-3.8-flash` and `gemini-3.6-flash`) were overloaded, so every chat ended with error 503. Following the Student Guide, we ran `python check_models.py` and put the two models that answered (`gemini-3.5-flash-lite` and `gemini-3.1-flash-lite`) first in `MODELS`. The original two stay as backups. Both lite models were checked with a real tool call (they listed Dr. Hassan's courses with the correct credit hours).

## Automated tests (no key or internet needed)

```
python -m unittest
```

40 tests: the original behaviour (seat limits, duplicates, drop, model fallback, slow models), the new field, both new tools and the Add-course form.
