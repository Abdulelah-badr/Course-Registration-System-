"""Task 1 (tool 2): database.most_popular_courses()."""
import database
from tests.helpers import DatabaseTestCase


class MostPopularCoursesTests(DatabaseTestCase):
    def ranking(self, limit=3):
        return [(c["code"], c["enrolled"]) for c in database.most_popular_courses(limit)]

    def test_no_enrollments_gives_empty_list(self):
        self.assertEqual(database.most_popular_courses(3), [])

    def test_courses_ranked_by_active_enrollments(self):
        for student in (self.SARA, self.OMAR, self.NOURA):
            database.enroll_student(self.ICS381, student)
        database.enroll_student(self.SWE311, self.FAISAL)
        self.assertEqual(self.ranking(), [("ICS 381", 3), ("SWE 311", 1)])

    def test_dropped_enrollments_are_not_counted(self):
        database.enroll_student(self.ICS381, self.SARA)
        database.enroll_student(self.ICS381, self.OMAR)
        database.enroll_student(self.SWE311, self.NOURA)
        database.enroll_student(self.SWE311, self.FAISAL)
        sara_ics381 = database.active_enrollments(self.SARA)[0]["enrollment_id"]
        database.drop_course(sara_ics381)
        self.assertEqual(self.ranking(), [("SWE 311", 2), ("ICS 381", 1)])

    def test_ties_keep_course_list_order(self):
        database.enroll_student(self.MATH201, self.SARA)
        database.enroll_student(self.SWE321, self.OMAR)
        self.assertEqual(self.ranking(), [("SWE 321", 1), ("MATH 201", 1)])

    def test_limit_caps_the_number_of_courses(self):
        for course in (self.SWE311, self.SWE321, self.SWE331, self.ICS381):
            database.enroll_student(course, self.SARA)
        self.assertEqual(len(database.most_popular_courses(3)), 3)

    def test_each_result_includes_title_and_instructor(self):
        database.enroll_student(self.SWE499, self.SARA)
        top = database.most_popular_courses(3)[0]
        self.assertEqual((top["code"], top["title"], top["instructor"], top["enrolled"]),
                         ("SWE 499", "Graduation Project", "Dr. Hassan", 1))
