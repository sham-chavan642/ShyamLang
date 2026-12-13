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

    def test_supports_decimal_values_and_arithmetic_precedence(self):
        output = []
        source = '''
create price = 99.50
create total = 10 + 20
create result = 10 + 5 * 2
create grouped = (10 + 5) * 2
create difference = 20 - 5
create quotient = 10 / 4
show price
show total
show result
show grouped
show difference
show quotient
'''

        run_source(source, output.append)

        self.assertEqual(output, ["99.5", "30", "20", "30", "15", "2.5"])

    def test_supports_variable_reassignment_and_comparisons(self):
        output = []
        source = '''
create score = 40
set score = score + 40
show score
show score > 50
show score < 100
show score == 80
show score != 70
'''

        run_source(source, output.append)

        self.assertEqual(output, ["80", "true", "true", "true", "true"])

    def test_comments_are_ignored_but_hashes_in_strings_are_preserved(self):
        output = []
        source = '''
# A whole-line comment
create message = "value # kept" # trailing comment
show message # show the value
'''

        run_source(source, output.append)

        self.assertEqual(output, ["value # kept"])

    def test_expression_errors_include_line_number(self):
        with self.assertRaisesRegex(ShyamLangError, r"Line 2:.*expression"):
            run_source("\ncreate result = 1 +\n")

    def test_division_by_zero_is_a_line_numbered_language_error(self):
        with self.assertRaisesRegex(ShyamLangError, r"Line 1:.*zero"):
            run_source("create result = 10 / 0")

    def test_reassignment_requires_an_existing_variable(self):
        with self.assertRaisesRegex(
            ShyamLangError, r"Line 1: Variable 'score' is not defined\."
        ):
            run_source("set score = 10")

    def test_remember_say_and_change_support_all_value_types(self):
        output = []
        source = '''
remember name as "Shyam"
remember age as 22
remember marks as 85.5
remember isStudent as true
remember isEmployed as false

say name
say age
say marks
say isStudent
say isEmployed

change age to 23

say age
'''

        run_source(source, output.append)

        self.assertEqual(output, ["Shyam", "22", "85.5", "true", "false", "23"])

    def test_remember_rejects_invalid_syntax_with_line_number(self):
        with self.assertRaisesRegex(
            ShyamLangError, r"Line 2: Invalid remember syntax; expected remember name as value\."
        ):
            run_source('\nremember age 22')

    def test_say_reports_undefined_variable_with_line_number(self):
        with self.assertRaisesRegex(
            ShyamLangError, r"Line 2: Variable 'missing' is not defined\."
        ):
            run_source("\nsay missing")

    def test_change_requires_an_existing_variable_with_line_number(self):
        with self.assertRaisesRegex(
            ShyamLangError, r"Line 2: Variable 'age' is not defined\."
        ):
            run_source("\nchange age to 23")

    def test_official_put_syntax_supports_all_value_types(self):
        output = []
        source = '''
put name = "Shyam"
put age = 20
put marks = 85.5
put isStudent = true

say name
say age
say marks
say isStudent
'''

        run_source(source, output.append)

        self.assertEqual(output, ["Shyam", "20", "85.5", "true"])

    def test_example_program_with_variable_calculations(self):
        output = []
        source = '''
put name = "Shyam"
put age = 20
put a = 10
put b = 20

say name
say age

put total = add a and b
say total

put result = multiply 5 and 4
say result

change age to 21
say age
'''

        run_source(source, output.append)

        self.assertEqual(output, ["Shyam", "20", "30", "20", "21"])

    def test_english_arithmetic_operations(self):
        output = []
        source = '''
put a = 10
put b = 20
say add a and b
say subtract 10 from 20
say multiply 5 and 4
say divide 20 by 5
say remainder of 10 divided by 3
'''

        run_source(source, output.append)

        self.assertEqual(output, ["30", "10", "20", "4.0", "1"])

    def test_arithmetic_results_can_be_stored_and_calculated(self):
        output = []
        source = '''
put a = 12
put b = 4
put quotient = divide a by b
put doubled = multiply quotient and 3
say doubled
'''

        run_source(source, output.append)

        self.assertEqual(output, ["9.0"])

    def test_put_rejects_invalid_syntax_with_line_number(self):
        with self.assertRaisesRegex(
            ShyamLangError, r"Line 2: Invalid put syntax; expected put name = value\."
        ):
            run_source("\nput age 20")

    def test_arithmetic_rejects_non_numeric_operands(self):
        with self.assertRaisesRegex(
            ShyamLangError, r"Line 3: Arithmetic requires numeric operands\."
        ):
            run_source('\nput name = "Shyam"\nput result = add name and 10')

    def test_english_division_by_zero_is_a_line_numbered_error(self):
        with self.assertRaisesRegex(ShyamLangError, r"Line 1: Division by zero\."):
            run_source("put result = divide 20 by 0")

    def test_if_else_adult_example(self):
        output = []
        run_source('''
put age = 20
if age is greater than 18
    say "Adult"
else
    say "Minor"
end
''', output.append)
        self.assertEqual(output, ["Adult"])

    def test_else_if_grade_example(self):
        output = []
        run_source('''
put marks = 85
if marks is greater than or equal to 90
    say "Grade A"
else if marks is greater than or equal to 75
    say "Grade B"
else
    say "Grade C"
end
''', output.append)
        self.assertEqual(output, ["Grade B"])

    def test_and_logical_operator_example(self):
        output = []
        run_source('''
put age = 22
put hasID = true
if age is greater than 18 and hasID is equal to true
    say "Entry allowed"
else
    say "Entry denied"
end
''', output.append)
        self.assertEqual(output, ["Entry allowed"])

    def test_or_and_not_logical_operators(self):
        output = []
        run_source('''
put isAdmin = false
put hasID = true
if isAdmin is equal to true or hasID is equal to true
    say "or worked"
end
if not isAdmin is equal to true
    say "not worked"
end
''', output.append)
        self.assertEqual(output, ["or worked", "not worked"])

    def test_all_comparison_operators(self):
        output = []
        run_source('''
put n = 10
if n is less than 11
    say "less"
end
if n is greater than 9
    say "greater"
end
if n is equal to 10
    say "equal"
end
if n is not equal to 11
    say "not equal"
end
if n is greater than or equal to 10
    say "gte"
end
if n is less than or equal to 10
    say "lte"
end
''', output.append)
        self.assertEqual(output, ["less", "greater", "equal", "not equal", "gte", "lte"])

    def test_nested_if_statements(self):
        output = []
        run_source('''
put age = 20
put hasID = true
if age is greater than 18
    if hasID is equal to true
        say "Allowed"
    else
        say "ID required"
    end
else
    say "Too young"
end
''', output.append)
        self.assertEqual(output, ["Allowed"])

    def test_false_condition_does_not_execute_inner_statements(self):
        output = []
        run_source('''
put age = 15
if age is greater than 18
    say "wrong"
    put changed = 1
end
say age
''', output.append)
        self.assertEqual(output, ["15"])

    def test_missing_end_reports_if_line(self):
        with self.assertRaisesRegex(
            ShyamLangError, r"Line 2: Missing end for if statement\."
        ):
            run_source('\nif true\n    say "missing end"')

    def test_unexpected_else_reports_line_number(self):
        with self.assertRaisesRegex(
            ShyamLangError, r"Line 1: Unexpected else"
        ):
            run_source('else\n')

    def test_invalid_comparison_syntax_reports_line_number(self):
        with self.assertRaisesRegex(
            ShyamLangError, r"Line 1: Invalid comparison syntax\."
        ):
            run_source('if 10 is greater than\nend')


if __name__ == "__main__":
    unittest.main()