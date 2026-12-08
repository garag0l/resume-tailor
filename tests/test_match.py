import os
import sys
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import match_report as m  # noqa: E402

EX = os.path.join(HERE, "..", "examples")

JD = """Senior Security Engineer
Requirements:
- Minimum 5 years of experience in penetration testing
- Strong experience with Burp Suite and AWS
- OSCP certification required
Nice to have:
- Kubernetes (k8s) and Docker
"""
RESUME = """Offensive Security Engineer
- Led penetration testing of web applications using Burp Suite.
- Ran AWS cloud security reviews.
Skills: Python, Burp Suite, AWS, GWAPT
"""


class Terms(unittest.TestCase):
    def test_alias_aws(self):
        self.assertIn("amazon web services", m.terms_in("we use AWS heavily"))

    def test_alias_k8s(self):
        self.assertIn("kubernetes", m.terms_in("deploying on k8s"))

    def test_multiword_penetration_testing(self):
        self.assertIn("penetration testing", m.terms_in("did some pen testing"))

    def test_stopwords_dropped(self):
        self.assertNotIn("experience", m.terms_in("5 years experience required"))

    def test_trailing_period_stripped(self):
        # "efforts." must not survive as its own term
        self.assertNotIn("efforts.", m.terms_in("led security efforts."))


class Keywords(unittest.TestCase):
    def test_component_words_deduped(self):
        kws = {k["term"] for k in m.jd_keywords(JD)}
        self.assertIn("penetration testing", kws)
        self.assertNotIn("penetration", kws)
        self.assertNotIn("testing", kws)

    def test_must_level_detected(self):
        lvl = {k["term"]: k["level"] for k in m.jd_keywords(JD)}
        self.assertEqual(lvl.get("oscp"), "must")

    def test_nice_level_detected(self):
        lvl = {k["term"]: k["level"] for k in m.jd_keywords(JD)}
        self.assertEqual(lvl.get("docker"), "nice")


class Analyse(unittest.TestCase):
    def setUp(self):
        self.r = m.analyse(RESUME, JD)

    def test_score_is_percentage(self):
        self.assertTrue(0 <= self.r["match_score"] <= 100)

    def test_covered_has_burp_and_aws(self):
        covered = {t["term"] for t in self.r["covered"]}
        self.assertIn("burp suite", covered)
        self.assertIn("amazon web services", covered)

    def test_oscp_is_a_required_gap(self):
        self.assertIn("oscp", {t["term"] for t in self.r["missing_must_have"]})

    def test_covered_plus_missing_equals_total(self):
        self.assertEqual(self.r["counts"]["covered"] + self.r["counts"]["missing"],
                         self.r["counts"]["jd_keywords"])

    def test_years_extracted(self):
        self.assertEqual(self.r["years_required"][0]["years"], 5)

    def test_relevant_bullets_surface_real_lines(self):
        bullets = [b["bullet"] for b in self.r["relevant_bullets"]]
        self.assertTrue(any("penetration testing" in b.lower() for b in bullets))

    def test_no_invented_coverage(self):
        # kubernetes is only in the JD, never in the resume -> must be missing, never covered
        self.assertNotIn("kubernetes", {t["term"] for t in self.r["covered"]})


class Files(unittest.TestCase):
    def test_runs_on_bundled_examples(self):
        resume = open(os.path.join(EX, "resume.md")).read()
        jd = open(os.path.join(EX, "job-description.txt")).read()
        r = m.analyse(resume, jd)
        self.assertGreater(r["match_score"], 0)
        self.assertIn("render ok", "render ok" if m.render(r) else "")


if __name__ == "__main__":
    unittest.main()
