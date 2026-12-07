"""run_agent_tests.py (Tasks 3 and 4), driven by a fake agent so no key is needed."""
import io
import contextlib
from pathlib import Path

from tests import fake_genai

fake_genai.install()

import agent  # noqa: E402
import database  # noqa: E402
import run_agent_tests as runner  # noqa: E402
from tests.helpers import DatabaseTestCase  # noqa: E402


class FakeAgent:
    """Stands in for agent.Agent: `behaviour(message)` returns the reply (and may change data)."""

    def __init__(self, behaviour):
        self.behaviour = behaviour

    def ask(self, message):
        return self.behaviour(message)


def noura_enrolled_on_yes(message):
    if message == "Yes":
        database.enroll_student(3, 3)  # Noura in SWE 331
        return "Done, Noura is enrolled in SWE 331."
    return "Shall I enroll Noura Fahad in SWE 331 Software Testing?"


class RunTestsTests(DatabaseTestCase):
    MESSAGES = [
        ("Enroll Noura in Software Testing", "Asks to confirm.", (0, 0)),
        ("Yes", "Creates the enrollment.", (1, 0)),
    ]

    def test_rows_record_each_reply_and_its_data_change(self):
        rows = runner.run_tests(lambda: FakeAgent(noura_enrolled_on_yes), self.MESSAGES, pause=0)
        self.assertEqual([(r["reply"], r["change"], r["data_ok"]) for r in rows], [
            ("Shall I enroll Noura Fahad in SWE 331 Software Testing?", (0, 0), True),
            ("Done, Noura is enrolled in SWE 331.", (1, 0), True),
        ])

    def test_data_change_that_was_not_expected_is_flagged(self):
        def enrolls_without_asking(message):
            database.enroll_student(3, 3)
            return "Enrolled."
        rows = runner.run_tests(lambda: FakeAgent(enrolls_without_asking), self.MESSAGES[:1], pause=0)
        self.assertEqual((rows[0]["change"], rows[0]["data_ok"]), ((1, 0), False))

    def test_conversation_starts_from_fresh_sample_data(self):
        database.add_student("Leftover Student", "left@example.com")
        rows = runner.run_tests(lambda: FakeAgent(lambda m: str(len(database.list_students()))),
                                self.MESSAGES[:1], pause=0)
        self.assertEqual(rows[0]["reply"], "4")

    def test_agent_error_is_recorded_and_the_run_continues(self):
        def busy_then_ok(message):
            if message != "Yes":
                raise RuntimeError("503 UNAVAILABLE")
            return "ok"
        rows = runner.run_tests(lambda: FakeAgent(busy_then_ok), self.MESSAGES, pause=0)
        self.assertEqual([r["reply"] for r in rows], ["ERROR: 503 UNAVAILABLE", "ok"])


class PromptComparisonTests(DatabaseTestCase):
    def test_before_uses_original_prompt_and_after_uses_current_prompt(self):
        prompts_seen = []

        def make_agent():
            prompts_seen.append(agent.SYSTEM_PROMPT)
            return FakeAgent(lambda m: "reply")

        new_prompt = agent.SYSTEM_PROMPT
        runner.run_prompt_comparison(make_agent, [("rule", None, "hello")], pause=0)
        self.assertEqual(prompts_seen, [runner.ORIGINAL_SYSTEM_PROMPT, new_prompt])
        self.assertNotEqual(runner.ORIGINAL_SYSTEM_PROMPT, new_prompt)
        self.assertEqual(agent.SYSTEM_PROMPT, new_prompt)  # restored afterwards

    def test_full_course_scenario_makes_swe499_full_in_both_runs(self):
        r1 = runner.PROMPT_COMPARISONS[0]
        seats_left = lambda m: str(database.search_courses("SWE 499")[0]["available"])  # noqa: E731
        rows = runner.run_prompt_comparison(lambda: FakeAgent(seats_left), [r1], pause=0)
        self.assertEqual((rows[0]["before"], rows[0]["after"]), ("0", "0"))


class ReportTests(DatabaseTestCase):
    def test_report_keeps_the_markdown_table_intact(self):
        tests = [{"n": 1, "message": "Hi | there", "expected": "Greets.", "reply": "line 1\nline | 2",
                  "change": (0, 0), "data_ok": True}]
        comparisons = [{"rule": "R1", "message": "Enroll Sara in SWE 499",
                        "before": "It is full.", "after": "It is full. Try SWE 311."}]
        out = Path(self._tmp) / "results.md"
        runner.write_report(tests, comparisons, out)
        text = out.read_text(encoding="utf-8")
        self.assertIn("| 1 | Hi \\| there | Greets. | line 1<br>line \\| 2 | no change | OK |  |", text)
        self.assertIn("It is full. Try SWE 311.", text)

    def test_unexpected_change_is_written_as_check(self):
        tests = [{"n": 1, "message": "m", "expected": "e", "reply": "r",
                  "change": (1, 0), "data_ok": False}]
        out = Path(self._tmp) / "results.md"
        runner.write_report(tests, [], out)
        self.assertIn("| +1 enrollment | CHECK |", out.read_text(encoding="utf-8"))


class MainTests(DatabaseTestCase):
    def test_missing_key_stops_with_a_clear_message(self):
        key_file = Path(self._tmp) / "api_key.txt"
        key_file.write_text("PASTE_YOUR_KEY_HERE\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = runner.main(key_path=key_file)
        self.assertEqual(code, 1)
        self.assertIn("No API key", out.getvalue())
