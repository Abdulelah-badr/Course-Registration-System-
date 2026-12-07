"""Characterization tests: behaviour of the original code that must not change."""
import database
from tests.helpers import DatabaseTestCase


class SampleDataTests(DatabaseTestCase):
    def test_sample_data_has_8_courses_and_4_students(self):
        self.assertEqual(len(database.list_courses()), 8)
        self.assertEqual([s["name"] for s in database.list_students()],
                         ["Sara Ali", "Omar Khalid", "Noura Fahad", "Faisal Saad"])

    def test_search_by_instructor_finds_the_three_dr_hassan_courses(self):
        codes = sorted(c["code"] for c in database.search_courses("Hassan"))
        self.assertEqual(codes, ["ICS 381", "SWE 311", "SWE 499"])


class EnrollmentRuleTests(DatabaseTestCase):
    def test_enrolling_reduces_available_seats_by_one(self):
        msg = database.enroll_student(self.SWE331, self.NOURA)
        self.assertTrue(msg.startswith("Done"), msg)
        swe331 = database.search_courses("SWE 331")[0]
        self.assertEqual(swe331["available"], 24)

    def test_full_course_rejects_second_student(self):
        database.enroll_student(self.SWE499, self.SARA)
        msg = database.enroll_student(self.SWE499, self.OMAR)
        self.assertTrue(msg.startswith("Error"), msg)
        self.assertIn("no seats left", msg)
        self.assertEqual(len(database.active_enrollments()), 1)

    def test_duplicate_active_enrollment_is_rejected(self):
        database.enroll_student(self.SWE311, self.SARA)
        msg = database.enroll_student(self.SWE311, self.SARA)
        self.assertTrue(msg.startswith("Error"), msg)
        self.assertEqual(len(database.active_enrollments(self.SARA)), 1)

    def test_drop_frees_the_seat_for_another_student(self):
        database.enroll_student(self.SWE499, self.SARA)
        enrollment_id = database.active_enrollments(self.SARA)[0]["enrollment_id"]
        self.assertTrue(database.drop_course(enrollment_id).startswith("Done"))
        self.assertTrue(database.enroll_student(self.SWE499, self.OMAR).startswith("Done"))

    def test_dropping_twice_is_an_error(self):
        database.enroll_student(self.SWE311, self.SARA)
        enrollment_id = database.active_enrollments(self.SARA)[0]["enrollment_id"]
        database.drop_course(enrollment_id)
        self.assertTrue(database.drop_course(enrollment_id).startswith("Error"))
