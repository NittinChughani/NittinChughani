import unittest
from unittest.mock import patch
from xml.etree import ElementTree
import generate_profile_stats as stats

class ProfileStatsTests(unittest.TestCase):
    def test_counts_are_public_and_complete(self):
        with patch.object(stats, "request", return_value={"total_count": 118, "incomplete_results": False}) as request:
            self.assertEqual(stats.search_count("pr"), 118)
            self.assertIn("is:public", request.call_args.args[1]["q"])
            self.assertEqual(stats.commit_count(), 118)
            self.assertIn("is:public", request.call_args.args[1]["q"])
        for bad in [{"total_count": 10, "incomplete_results": True}, {"total_count": -1, "incomplete_results": False}, {}]:
            with self.assertRaises(RuntimeError):
                stats.checked_count(bad)

    def test_version_changes_only_with_svg(self):
        source = '<img src="https://raw.githubusercontent.com/NittinChughani/NittinChughani/main/assets/github-stats.svg" width="100%" />'
        first = stats.versioned_readme(source, "<svg>A</svg>")
        self.assertEqual(first, stats.versioned_readme(first, "<svg>A</svg>"))
        second = stats.versioned_readme(first, "<svg>B</svg>")
        self.assertNotEqual(first, second)
        self.assertEqual(second.count("?v="), 1)
        with self.assertRaises(RuntimeError):
            stats.versioned_readme("Missing image", "<svg/>")

    def test_required_language_logos(self):
        for name in ["Dart", "Rust", "Kotlin"]:
            self.assertIsNotNone(stats.embedded_logo(name, 0, 0))
            svg = stats.make_dashboard_svg([], [(name, 1)])
            ElementTree.fromstring(svg)
            self.assertIn(name + " logo", svg)

    def test_dashboard(self):
        svg = stats.make_dashboard_svg([("PUBLIC REPOS", 10), ("STARS EARNED", 5), ("PUBLIC COMMITS", 800), ("PUBLIC PULL REQUESTS", 118)], [("JavaScript", 100), ("Python", 50)])
        ElementTree.fromstring(svg)
        for value in ["118", "PUBLIC PULL REQUESTS", "JavaScript logo", "Python logo"]:
            self.assertIn(value, svg)
