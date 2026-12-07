"""Task 1: the two new agent tools, register_student and get_most_popular_course."""
from tests import fake_genai

fake_genai.install()

import agent  # noqa: E402
import database  # noqa: E402
from tests.helpers import DatabaseTestCase  # noqa: E402


class RegisterStudentToolTests(DatabaseTestCase):
    def emails(self):
        return [s["email"] for s in database.list_students()]

    def test_valid_student_is_saved_and_reported_done(self):
        msg = agent.register_student("Khalid Nasser", "khalid@example.com")
        self.assertTrue(msg.startswith("Done"), msg)
        self.assertIn("#5", msg)
        self.assertEqual([(s["id"], s["name"], s["email"]) for s in database.find_student("Nasser")],
                         [(5, "Khalid Nasser", "khalid@example.com")])

    def test_surrounding_spaces_are_removed(self):
        agent.register_student("  Khalid Nasser ", " khalid@example.com ")
        self.assertEqual(database.find_student("Nasser")[0]["name"], "Khalid Nasser")
        self.assertIn("khalid@example.com", self.emails())

    def test_rejected_inputs_add_nobody(self):
        cases = {
            "empty name": ("   ", "khalid@example.com"),
            "missing email": ("Khalid Nasser", ""),
            "email without @": ("Khalid Nasser", "khalid.example.com"),
            "email already used": ("Sara Ahmed", "SARA@example.com"),
        }
        for case, (name, email) in cases.items():
            with self.subTest(case):
                msg = agent.register_student(name, email)
                self.assertTrue(msg.startswith("Error"), msg)
        self.assertEqual(len(database.list_students()), 4)


class MostPopularCourseToolTests(DatabaseTestCase):
    def test_returns_courses_ranked_by_enrollments(self):
        database.enroll_student(self.ICS381, self.SARA)
        database.enroll_student(self.ICS381, self.OMAR)
        database.enroll_student(self.SWE311, self.NOURA)
        result = agent.get_most_popular_course()
        self.assertEqual([(c["code"], c["enrolled"]) for c in result],
                         [("ICS 381", 2), ("SWE 311", 1)])

    def test_returns_at_most_three_courses(self):
        for course in (self.SWE311, self.SWE321, self.SWE331, self.ICS381):
            database.enroll_student(course, self.SARA)
        self.assertEqual(len(agent.get_most_popular_course()), 3)


class NewToolsAreGivenToTheModelTests(DatabaseTestCase):
    def test_chat_receives_all_seven_tools(self):
        agent.Agent("test-key")
        names = sorted(t.__name__ for t in fake_genai.Client.last.chats.created[0].config.tools)
        self.assertEqual(names, ["drop_course", "enroll_student", "find_student",
                                 "get_most_popular_course", "get_student_enrollments",
                                 "register_student", "search_courses"])
