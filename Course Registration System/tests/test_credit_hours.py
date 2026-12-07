"""Task 2: new field credit_hours on Course."""
import sqlite3

import database
from tests.helpers import DatabaseTestCase


class CreditHoursTests(DatabaseTestCase):
    def test_sample_courses_have_their_credit_hours(self):
        hours = {c["code"]: c["credit_hours"] for c in database.list_courses()}
        self.assertEqual(hours, {
            "SWE 311": 3, "SWE 321": 3, "SWE 331": 3, "ICS 381": 3,
            "ICS 343": 4, "ICS 324": 4, "MATH 201": 3, "SWE 499": 4,
        })

    def test_add_course_stores_credit_hours(self):
        new_id = database.add_course("SWE 411", "Software Project Management", "Dr. Laila", 20, 2)
        course = next(c for c in database.list_courses() if c["id"] == new_id)
        self.assertEqual(course["credit_hours"], 2)
        self.assertEqual(course["available"], 20)

    def test_search_results_include_credit_hours(self):
        result = database.search_courses("Database Systems")
        self.assertEqual([(c["code"], c["credit_hours"]) for c in result], [("ICS 324", 4)])

    def test_credit_hours_outside_1_to_6_are_rejected(self):
        for bad in (0, 7):
            with self.subTest(credit_hours=bad), self.assertRaises(sqlite3.IntegrityError):
                database.add_course("BAD 100", "Bad course", "Dr. X", 10, bad)
        self.assertEqual(len(database.list_courses()), 8)
