"""app.py web forms, run offline through fake_streamlit."""
from tests import fake_genai

fake_genai.install()

import database  # noqa: E402
from tests.fake_streamlit import run_app  # noqa: E402
from tests.helpers import DatabaseTestCase  # noqa: E402


class AddCourseFormTests(DatabaseTestCase):
    FORM = {"Code": "SWE 411", "Title": "Software Project Management",
            "Instructor": "Dr. Laila", "Seats": 20, "Credit hours": 2}

    def test_submitting_add_course_form_saves_credit_hours(self):
        run_app("Courses", inputs=self.FORM, submit={"add_course"})
        course = database.search_courses("SWE 411")
        self.assertEqual([(c["title"], c["seats"], c["credit_hours"]) for c in course],
                         [("Software Project Management", 20, 2)])

    def test_credit_hours_input_only_allows_1_to_6(self):
        st = run_app("Courses")
        self.assertEqual(st.widgets["Credit hours"].get("min_value"), 1)
        self.assertEqual(st.widgets["Credit hours"].get("max_value"), 6)

    def test_form_without_code_adds_nothing(self):
        run_app("Courses", inputs={**self.FORM, "Code": ""}, submit={"add_course"})
        self.assertEqual(len(database.list_courses()), 8)
