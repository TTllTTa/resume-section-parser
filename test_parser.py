"""标准库 unittest，不需要装任何依赖：python -m unittest -v"""
import json
from pathlib import Path
import subprocess
import sys
import unittest

from parser import parse, section


class SectionTest(unittest.TestCase):
    def test_stops_at_next_heading_without_colon(self):
        text = "教育经历\n南京邮电大学 软件工程\n实习经历\n某公司 Java 开发"
        self.assertEqual(["南京邮电大学 软件工程"], section(text, "教育经历"))

    def test_heading_with_inline_content(self):
        text = "技能：Java、MySQL\n实习经历：某公司"
        self.assertEqual(["Java、MySQL"], section(text, "技能"))

    def test_stops_at_colon_line(self):
        text = "项目经历\n项目 A\n自我评价：认真"
        self.assertEqual(["项目 A"], section(text, "项目经历"))

    def test_missing_section_returns_empty(self):
        self.assertEqual([], section("教育经历\n学校", "实习经历"))


class ParseTest(unittest.TestCase):
    def test_extracts_basic_info(self):
        text = "张三\n电话 13800000000\n邮箱 zhang@example.com\n教育经历\n某大学"
        result = parse(text)
        self.assertEqual("张三", result["BASIC_INFO"]["name"])
        self.assertEqual("13800000000", result["BASIC_INFO"]["phone"])
        self.assertEqual("zhang@example.com", result["BASIC_INFO"]["email"])
        self.assertEqual(["某大学"], result["EDUCATION"])

    def test_empty_text(self):
        self.assertIn("errorMessage", parse("   "))


class CliTest(unittest.TestCase):
    def test_sample_file_outputs_json(self):
        root = Path(__file__).resolve().parent
        result = subprocess.run(
            [sys.executable, "parser.py", "sample-resume.txt"],
            cwd=root,
            check=False,
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(0, result.returncode, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual("张三", data["BASIC_INFO"]["name"])
        self.assertIn("南京邮电大学 软件工程（本科） 2024.09 - 2028.06", data["EDUCATION"])


if __name__ == "__main__":
    unittest.main()
