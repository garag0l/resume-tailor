import os
import sys
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import resume_lint as rl  # noqa: E402

EX = os.path.join(HERE, "..", "examples")


def rules(text):
    return {f["rule"] for f in rl.lint(text)["findings"]}


STRONG = """Jane Doe
jane@example.com · (555) 555-0100
## Experience
### Engineer, Acme (2023–Present)
- Built a service that cut latency by 40%.
- Led a team of 4 and shipped 12 features.
"""


class WeakBullets(unittest.TestCase):
    def test_responsible_for_flagged(self):
        self.assertIn("weak-opener", rules("- Responsible for managing the database."))

    def test_worked_on_flagged(self):
        self.assertIn("weak-opener", rules("- Worked on the backend team."))

    def test_duties_included_flagged(self):
        self.assertIn("weak-opener", rules("- Duties included answering phones."))

    def test_strong_action_verb_not_flagged(self):
        self.assertNotIn("weak-opener", rules("- Built a pipeline that saved 20 hours a week."))


class Quantify(unittest.TestCase):
    def test_no_numbers_flagged(self):
        txt = "- Managed the team.\n- Led the project.\n- Drove the roadmap."
        self.assertIn("quantify", rules(txt))

    def test_quantified_not_flagged(self):
        txt = "- Managed a team of 8.\n- Cut costs by 30%.\n- Drove $2M in revenue."
        self.assertNotIn("quantify", rules(txt))


class OtherRules(unittest.TestCase):
    def test_pronouns_flagged(self):
        self.assertIn("no-pronouns", rules("- I built the system myself."))

    def test_references_line_flagged(self):
        self.assertIn("references-line", rules("jane@x.com\nReferences available upon request."))

    def test_missing_contact_flagged(self):
        self.assertIn("contact-info", rules("Jane Doe\n- Built things."))

    def test_contact_present_not_flagged(self):
        self.assertNotIn("contact-info", rules("Jane Doe\njane@example.com\n- Built a tool, saved 5 hrs."))

    def test_objective_is_info_not_warn(self):
        findings = rl.lint("Jane\njane@x.com\nObjective:\n- Built a tool used by 3 teams.")["findings"]
        obj = [f for f in findings if f["rule"] == "objective"]
        self.assertTrue(obj)
        self.assertEqual(obj[0]["severity"], "info")

    def test_long_month_flagged(self):
        self.assertIn("date-format", rules("Engineer (January 2022 - Present)\n- Shipped 10 features."))


class Scoring(unittest.TestCase):
    def test_strong_scores_high(self):
        self.assertGreaterEqual(rl.lint(STRONG)["score"], 90)

    def test_weak_scores_low(self):
        weak = open(os.path.join(EX, "weak-resume.md")).read()
        self.assertLess(rl.lint(weak)["score"], 50)

    def test_clean_resume_has_no_findings(self):
        self.assertEqual(rl.lint(STRONG)["findings"], [])

    def test_bundled_good_example_is_clean(self):
        good = open(os.path.join(EX, "resume.md")).read()
        self.assertEqual(rl.lint(good)["counts"]["warn"], 0)


if __name__ == "__main__":
    unittest.main()
