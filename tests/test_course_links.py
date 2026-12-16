from pathlib import Path
import unittest
from course_links import rendered, reverse_links

ROOT = Path(__file__).resolve().parents[1]


class CourseLinksTests(unittest.TestCase):
    def test_all_checked_in_links_match_their_single_catalog(self):
        output = rendered(ROOT)
        self.assertEqual(len(output), 6)
        for path, contents in output.items():
            with self.subTest(path=path):
                self.assertEqual(path.read_text(encoding="utf-8"), contents)

    def test_multiple_lectures_and_multiple_explorations(self):
        catalog = {
            "first": {"title":"First research question", "lectures":[2,3]},
            "second": {"title":"Second research question", "lectures":[3,4]},
            "third": {"title":"No course mapping yet", "lectures":[]},
        }
        reverse = reverse_links(catalog, {i:"Lecture" for i in range(1,5)})
        self.assertEqual([slug for slug,_ in reverse[3]], ["first","second"])
        self.assertEqual([slug for slug,_ in reverse[4]], ["second"])
        self.assertEqual(reverse[1], [])

    def test_duplicate_and_unknown_lecture_fail_closed(self):
        for lectures in ([1,1],[99]):
            with self.subTest(lectures=lectures), self.assertRaises(ValueError):
                reverse_links({"first":{"title":"A preview","lectures":lectures}}, {1:"An introduction"})
