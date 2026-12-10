import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from main import ShyamLangError, main, run_source


class ShyamLangInterpreterTests(unittest.TestCase):
    def test_shows_string_and_stored_values(self):
        output = []
        source = '''
show "Hello World!"
create name = "Shyam"
create age = 22
create is_student = true
create is_employed = false
show name
show age
show is_student
show is_employed
'''

        run_source(source, output.append)

        self.assertEqual(
            output,
            ["Hello World!", "Shyam", "22", "true", "false"],
        )

    def test_ignores_empty_lines_and_accepts_tab_separator(self):
        output = []

        run_source('\n  \nshow\t"Ready"\n', output.append)

        self.assertEqual(output, ["Ready"])

    def test_undefined_variable_error_includes_line_number(self):
        with self.assertRaisesRegex(
            ShyamLangError, r"Line 3: Variable 'missing' is not defined\."
        ):
            run_source('\n\nshow missing')

    def test_invalid_syntax_error_includes_line_number(self):
        with self.assertRaisesRegex(ShyamLangError, "Line 2: Invalid create syntax"):
            run_source('\ncreate age 22')

    def test_cli_executes_a_shyam_file(self):
        with tempfile.TemporaryDirectory() as directory:
            source_file = Path(directory) / "example.shyam"
            source_file.write_text('create age = 22\nshow age\n', encoding="utf-8")
            stdout = io.StringIO()

            with redirect_stdout(stdout):
                result = main([str(source_file)])

        self.assertEqual(result, 0)
        self.assertEqual(stdout.getvalue(), "22\n")

    def test_cli_reports_source_errors_to_stderr(self):
        with tempfile.TemporaryDirectory() as directory:
            source_file = Path(directory) / "broken.shyam"
            source_file.write_text("show absent\n", encoding="utf-8")
            stderr = io.StringIO()

            with redirect_stderr(stderr):
                result = main([str(source_file)])

        self.assertEqual(result, 1)
        self.assertIn("Line 1: Variable 'absent' is not defined.", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()