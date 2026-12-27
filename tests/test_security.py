import unittest
from realityshift.reporting import render_html
from realityshift.web import ASSETS

class SecurityTests(unittest.TestCase):
    def test_report_escapes_html(self):
        out=render_html({"value":"<script>alert(1)</script>"})
        self.assertNotIn("<script>alert(1)</script>",out)
        self.assertIn("&lt;script&gt;",out)
    def test_frontend_root_is_project(self):
        self.assertTrue((ASSETS/"index.html").exists())
