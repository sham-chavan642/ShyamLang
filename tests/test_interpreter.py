import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch
try:
    from shyamlang.cli import main as cli_main
except ModuleNotFoundError:
    cli_main = None
from pathlib import Path

try:
    from ShyamLang.main import ShyamLangError, main, run_source
except ModuleNotFoundError as error:
    if error.name != "ShyamLang":
        raise
    from main import ShyamLangError, main, run_source


class ShyamLangInterpreterTests(unittest.TestCase):
    def test_lexer_reports_unterminated_string_with_line_number(self):
        with self.assertRaisesRegex(
            ShyamLangError,
            r"Line 2: Unterminated string literal\."
        ):
            run_source('show "complete"\nshow "unterminated')

    def test_lexer_preserves_hash_in_strings_and_strips_trailing_comment(self):
        output = []
        run_source('show "topic #1" # this comment is ignored\n', output.append)
        self.assertEqual(output, ["topic #1"])

    def test_lexer_accepts_escaped_quotes_in_strings(self):
        output = []
        run_source(r'show "Say \"hello\""' + '\n', output.append)
        self.assertEqual(output, ['Say "hello"'])

    def test_string_methods_uppercase_lowercase(self):
        output = []
        run_source(
            'create name = "shyam chavan"\nshow uppercase name\nshow lowercase name',
            output.append,
        )
        self.assertEqual(output, ["SHYAM CHAVAN", "shyam chavan"])

    def test_string_length_and_array_length(self):
        output = []
        run_source(
            'create name = "shyam"\nshow length of name\ncreate arr = [1, 2, 3]\nshow length of arr',
            output.append,
        )
        self.assertEqual(output, ["5", "3"])

    def test_uppercase_lowercase_errors(self):
        with self.assertRaisesRegex(ShyamLangError, r"Line 1: uppercase requires a string value."):
            run_source("show uppercase 123")
        with self.assertRaisesRegex(ShyamLangError, r"Line 1: lowercase requires a string value."):
            run_source("show lowercase true")
        with self.assertRaisesRegex(
            ShyamLangError,
            r"Line 2: length requires a string, array, or dictionary value\.",
        ):
            run_source("create n = 10\nshow length of n")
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

    def test_cli_check_run_and_init(self):
        if cli_main is None:
            self.skipTest("shyamlang package is unavailable")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source_file = root / "valid.shyam"
            source_file.write_text('show "valid"\n', encoding="utf-8")
            stdout = io.StringIO()
            with redirect_stdout(stdout):
                check_result = cli_main(["check", str(source_file)])
            self.assertEqual(check_result, 0)
            self.assertIn("OK:", stdout.getvalue())

            project = root / "demo-project"
            with redirect_stdout(io.StringIO()):
                init_result = cli_main(["init", str(project)])
            self.assertEqual(init_result, 0)
            self.assertTrue((project / "hello.shyam").is_file())
            self.assertTrue((project / "shyam.json").is_file())

    def test_cli_reports_source_errors_to_stderr(self):
        with tempfile.TemporaryDirectory() as directory:
            source_file = Path(directory) / "broken.shyam"
            source_file.write_text("show absent\n", encoding="utf-8")
            stderr = io.StringIO()

            with redirect_stderr(stderr):
                result = main([str(source_file)])

        self.assertEqual(result, 1)
        self.assertIn("Line 1: Variable 'absent' is not defined.", stderr.getvalue())

    def test_cli_check_does_not_prompt_for_input(self):
        if cli_main is None:
            self.skipTest("shyamlang package is unavailable")
        with tempfile.TemporaryDirectory() as directory:
            source_file = Path(directory) / "prompt.shyam"
            source_file.write_text('ask "Enter a value"\n', encoding="utf-8")
            stdout = io.StringIO()
            with redirect_stdout(stdout), patch("sys.stdin", io.StringIO("")):
                result = cli_main(["check", str(source_file)])

        self.assertEqual(result, 0)
        self.assertIn("OK:", stdout.getvalue())
        self.assertNotIn("Enter a value", stdout.getvalue())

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

    def test_logical_expressions_short_circuit_and_follow_precedence(self):
        output = []
        run_source('''
show true or missing == 1
show false and missing == 1
show not false and 2 < 3 < 4
''', output.append)
        self.assertEqual(output, ["true", "false", "true"])

    def test_arrays_support_indexing_concatenation_and_language_display(self):
        output = []
        run_source('''
create first = [1, true]
create second = first + ["Shyam"]
show second
show second[0]
show second[1]
show second[2]
show type of second
''', output.append)
        self.assertEqual(output, ["[1, true, Shyam]", "1", "true", "Shyam", "array"])

    def test_array_index_errors_are_friendly(self):
        with self.assertRaisesRegex(ShyamLangError, r"Line 2: Array index is out of range\."):
            run_source("create values = [1]\nshow values[1]")
        with self.assertRaisesRegex(ShyamLangError, r"Line 2: Array indexes must be integers\."):
            run_source('create values = [1]\nshow values["0"]')

    def test_explicit_value_conversions(self):
        output = []
        run_source('''
create age = integer of "20"
create price = float of "2.5"
create label = string of age
create active = boolean of 1
show age + 1
show price
show label
show active
''', output.append)
        self.assertEqual(output, ["21", "2.5", "20", "true"])

    def test_boolean_conversion_and_english_comparisons_preserve_strings(self):
        output = []
        run_source('''
create disabled = boolean of "false"
create enabled = boolean of "TRUE"
create phrase = "the phrase is greater than something"
if phrase is equal to "the phrase is greater than something"
    show disabled
    show enabled
end
''', output.append)
        self.assertEqual(output, ["false", "true"])

    def test_while_for_break_continue_and_nested_loops(self):
        output = []
        run_source('''
create index = 0
create total = 0
while index < 5
    set index = index + 1
    if index == 2
        continue
    end
    if index == 5
        break
    end
    set total = total + index
end
create pairs = [[1, 2], [3]]
for row in pairs
    for item in row
        set total = total + item
    end
end
show total
''', output.append)
        self.assertEqual(output, ["14"])

    def test_for_loop_iterates_arrays_and_breaks(self):
        output = []
        run_source('''
create values = [1, 2, 3, 4]
create total = 0
for value in values
    if value == 4
        break
    end
    set total = total + value
end
show total
''', output.append)
        self.assertEqual(output, ["6"])

    def test_while_loop_iteration_limit_is_friendly(self):
        with self.assertRaisesRegex(
            ShyamLangError, r"Line 1: While loop exceeded 10000 iterations\."
        ):
            run_source("while true\nend")

    def test_functions_parameters_return_recursion_and_scope(self):
        output = []
        run_source('''
create total = 10
function add_to_total(amount)
    create temporary = total + amount
    set total = temporary
    return temporary
end
function factorial(value)
    if value <= 1
        return 1
    else
        return value * factorial(value - 1)
    end
end
show add_to_total(5)
show total
show factorial(5)
''', output.append)
        self.assertEqual(output, ["15", "15", "120"])

    def test_function_errors_and_top_level_return(self):
        with self.assertRaisesRegex(ShyamLangError, r"Function 'missing' is not defined"):
            run_source("show missing()")
        with self.assertRaisesRegex(ShyamLangError, r"expects 1 argument\(s\), got 0"):
            run_source("function one(value)\nreturn value\nend\nshow one()")
        with self.assertRaisesRegex(ShyamLangError, r"return can only be used inside a function"):
            run_source("return 1")

    def test_function_without_parameters_uses_a_local_scope(self):
        output = []
        run_source('''
function local_value()
    create answer = 7
    return answer
end
show local_value()
''', output.append)
        self.assertEqual(output, ["7"])

    def test_array_update_append_and_iteration(self):
        output = []
        run_source('''
create values = [1, 2]
set values[0] = 4
append 3 to values
create total = 0
for item in values
    set total = total + item
end
show values
show total
''', output.append)
        self.assertEqual(output, ["[4, 2, 3]", "9"])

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

    def test_create_supports_all_value_types(self):
        output = []
        source = '''
create name = "Shyam"
create age = 22
create marks = 85.5
create isStudent = true
create isEmployed = false

show name
show age
show marks
show isStudent
show isEmployed

set age = 23

show age
'''

        run_source(source, output.append)

        self.assertEqual(output, ["Shyam", "22", "85.5", "true", "false", "23"])

    def test_duplicate_create_reports_line_number(self):
        with self.assertRaisesRegex(
            ShyamLangError, r"Line 3: Variable 'age' is already defined\."
        ):
            run_source("\ncreate age = 20\ncreate age = 21")

    def test_show_reports_undefined_variable_with_line_number(self):
        with self.assertRaisesRegex(
            ShyamLangError, r"Line 2: Variable 'missing' is not defined\."
        ):
            run_source("\nshow missing")

    def test_set_requires_an_existing_variable_with_line_number(self):
        with self.assertRaisesRegex(
            ShyamLangError, r"Line 2: Variable 'age' is not defined\."
        ):
            run_source("\nset age = 23")

    def test_official_create_syntax_supports_all_value_types(self):
        output = []
        source = '''
create name = "Shyam"
create age   =   20
create marks = 85.5
create isStudent = true

show name
show age
show marks
show isStudent
'''

        run_source(source, output.append)

        self.assertEqual(output, ["Shyam", "20", "85.5", "true"])

    def test_example_program_with_variable_calculations(self):
        output = []
        source = '''
create name = "Shyam"
create age = 20
create a = 10
create b = 20

show name
show age

create total = add a and b
show total

create result = multiply 5 and 4
show result

set age = 21
show age
'''

        run_source(source, output.append)

        self.assertEqual(output, ["Shyam", "20", "30", "20", "21"])

    def test_english_arithmetic_operations(self):
        output = []
        source = '''
create a = 10
create b = 20
show add a and b
show subtract 10 from 20
show multiply 5 and 4
show divide 20 by 5
show remainder of 10 divided by 3
'''

        run_source(source, output.append)

        self.assertEqual(output, ["30", "10", "20", "4.0", "1"])

    def test_arithmetic_results_can_be_stored_and_calculated(self):
        output = []
        source = '''
create a = 12
create b = 4
create quotient = divide a by b
create doubled = multiply quotient and 3
show doubled
'''

        run_source(source, output.append)

        self.assertEqual(output, ["9.0"])

    def test_create_rejects_invalid_syntax_with_line_number(self):
        with self.assertRaisesRegex(
            ShyamLangError, r"Line 2: Invalid create syntax; expected create name = value\."
        ):
            run_source("\ncreate age 20")

    def test_arithmetic_rejects_non_numeric_operands(self):
        with self.assertRaisesRegex(
            ShyamLangError, r"Line 3: Arithmetic requires numeric operands\."
        ):
            run_source('\ncreate name = "Shyam"\ncreate result = add name and 10')

    def test_english_division_by_zero_is_a_line_numbered_error(self):
        with self.assertRaisesRegex(ShyamLangError, r"Line 1: Division by zero\."):
            run_source("create result = divide 20 by 0")

    def test_if_else_adult_example(self):
        output = []
        run_source('''
create age = 20
if age > 18
    show "You are an adult"
else
    show "You are a minor"
end
''', output.append)
        self.assertEqual(output, ["You are an adult"])

    def test_symbolic_comparisons_in_conditions_cover_supported_values(self):
        output = []
        run_source('''
create age = 20
create name = "Shyam"
create isStudent = true
if age > 18
    show "greater"
end
if age < 21
    show "less"
end
if age >= 20
    show "greater or equal"
end
if age <= 20
    show "less or equal"
end
if age == 20
    show "equal"
end
if age != 21
    show "not equal"
end
if name == "Shyam"
    show "string equality"
end
if isStudent == true
    show "boolean equality"
end
''', output.append)
        self.assertEqual(
            output,
            [
                "greater",
                "less",
                "greater or equal",
                "less or equal",
                "equal",
                "not equal",
                "string equality",
                "boolean equality",
            ],
        )

    def test_invalid_symbolic_condition_reports_clear_error(self):
        with self.assertRaisesRegex(
            ShyamLangError, r"Line 2: Invalid condition\."
        ):
            run_source("create age = 20\nif age >=\nend")

    def test_else_if_grade_example(self):
        output = []
        run_source('''
create marks = 85
if marks is greater than or equal to 90
    show "Grade A"
else if marks is greater than or equal to 75
    show "Grade B"
else
    show "Grade C"
end
''', output.append)
        self.assertEqual(output, ["Grade B"])

    def test_and_logical_operator_example(self):
        output = []
        run_source('''
create age = 22
create hasID = true
if age is greater than 18 and hasID is equal to true
    show "Entry allowed"
else
    show "Entry denied"
end
''', output.append)
        self.assertEqual(output, ["Entry allowed"])

    def test_or_and_not_logical_operators(self):
        output = []
        run_source('''
create isAdmin = false
create hasID = true
if isAdmin is equal to true or hasID is equal to true
    show "or worked"
end
if not isAdmin is equal to true
    show "not worked"
end
''', output.append)
        self.assertEqual(output, ["or worked", "not worked"])

    def test_all_comparison_operators(self):
        output = []
        run_source('''
create n = 10
if n is less than 11
    show "less"
end
if n is greater than 9
    show "greater"
end
if n is equal to 10
    show "equal"
end
if n is not equal to 11
    show "not equal"
end
if n is greater than or equal to 10
    show "gte"
end
if n is less than or equal to 10
    show "lte"
end
''', output.append)
        self.assertEqual(output, ["less", "greater", "equal", "not equal", "gte", "lte"])

    def test_nested_if_statements(self):
        output = []
        run_source('''
create age = 20
create hasID = true
if age is greater than 18
    if hasID is equal to true
        show "Allowed"
    else
        show "ID required"
    end
else
    show "Too young"
end
''', output.append)
        self.assertEqual(output, ["Allowed"])

    def test_false_condition_does_not_execute_inner_statements(self):
        output = []
        run_source('''
create age = 15
if age is greater than 18
    show "wrong"
    create changed = 1
end
show age
''', output.append)
        self.assertEqual(output, ["15"])

    def test_missing_end_reports_if_line(self):
        with self.assertRaisesRegex(
            ShyamLangError, r"Line 2: Missing end for if statement\."
        ):
            run_source('\nif true\n    show "missing end"')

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

    def test_ask_stores_input_in_answer(self):
        output = []
        prompts = []

        def fake_input(prompt):
            prompts.append(prompt)
            return "Shyam"

        run_source(
            'ask "Enter your name"\ncreate name = answer\nshow name',
            output.append,
            fake_input,
        )

        self.assertEqual(prompts, ["Enter your name"])
        self.assertEqual(output, ["Shyam"])

    def test_ask_requires_a_string_prompt(self):
        with self.assertRaisesRegex(
            ShyamLangError, r'Line 1: Invalid ask syntax; expected ask "prompt"\.'
        ):
            run_source("ask")

    def test_string_concatenation_with_variables_and_values(self):
        output = []
        run_source(
            'create name = "Shyam"\ncreate greeting = "Hello " + name\ncreate score = "Score: " + 85\nshow greeting\nshow score',
            output.append,
        )
        self.assertEqual(output, ["Hello Shyam", "Score: 85"])

    def test_string_length_and_type_built_ins(self):
        output = []
        run_source(
            'create name = "Shyam"\ncreate age = 20\ncreate marks = 85.5\ncreate ok = true\nshow length of name\nshow type of name\nshow type of age\nshow type of marks\nshow type of ok',
            output.append,
        )
        self.assertEqual(output, ["5", "string", "integer", "float", "boolean"])

    def test_length_rejects_non_string_value_with_line_number(self):
        with self.assertRaisesRegex(
            ShyamLangError, r"Line 2: length requires a string, array, or dictionary value\."
        ):
            run_source("create age = 20\nshow length of age")

    def test_length_supports_dictionaries_in_both_forms(self):
        output = []
        run_source('''
create person = {"name": "Shyam", "age": 20}
show length of person
show length(person)
''', output.append)
        self.assertEqual(output, ["2", "2"])

    def test_dictionaries_support_literals_access_and_update(self):
        output = []
        run_source('''
create person = {"name": "Shyam", "age": 20}
show person["name"]
set person["age"] = 21
show person["age"]
show type of person
''', output.append)
        self.assertEqual(output, ["Shyam", "21", "dictionary"])

    def test_power_range_and_collection_built_ins(self):
        output = []
        run_source('''
show 2 ** 8
create values = range(1, 6)
show values
show length(values)
show sort([3, 1, 2])
show reverse([1, 2, 3])
show search([10, 20, 30], 20)
''', output.append)
        self.assertEqual(output, ["256", "[1, 2, 3, 4, 5]", "5", "[1, 2, 3]", "[3, 2, 1]", "1"])

    def test_range_iterates_in_for_loops(self):
        output = []
        run_source('''
create total = 0
for value in range(1, 6)
    set total = total + value
end
show total
''', output.append)
        self.assertEqual(output, ["15"])

    def test_string_built_ins(self):
        output = []
        run_source('''
show uppercase("shyam")
show lowercase("SHYAM")
show replace("I am new", "new", "ready")
show split("a,b,c", ",")
show trim("  shyam  ")
show join("-", ["a", "b", "c"])
''', output.append)
        self.assertEqual(output, ["SHYAM", "shyam", "I am ready", "[a, b, c]", "shyam", "a-b-c"])

    def test_dictionary_delete_and_iteration(self):
        output = []
        run_source('''
create person = {"name": "Shyam", "age": 20}
delete "age" from person
show person
for key in person
    show key
end
''', output.append)
        self.assertEqual(output, ["{name: Shyam}", "name"])

    def test_collection_and_file_built_ins(self):
        output = []
        run_source('''
create values = [1, 2, 3]
create added = append(values, 4)
create removed = remove(added, 2)
show pop(removed)
show removed
show write_file("test-output.txt", "Hello")
show append_file("test-output.txt", " Shyam")
show read_file("test-output.txt")
show file_exists("test-output.txt")
''', output.append)
        self.assertEqual(output, ["4", "[1, 3, 4]", "true", "true", "Hello Shyam", "true"])
        Path("test-output.txt").unlink(missing_ok=True)

    def test_file_access_rejects_paths_outside_project_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            outside = Path(directory) / "secret.txt"
            outside.write_text("secret", encoding="utf-8")
            with self.assertRaisesRegex(ShyamLangError, r"file access is restricted"):
                run_source(f'show read_file("{outside.as_posix()}")')

    def test_day_three_example_program(self):
        output = []
        run_source(
            '''# ShyamLang Day 3
ask "Enter your name"
create name = answer
create greeting = "Hello " + name
show greeting
create age = 20
create marks = 85.5
show length of name
show type of age
show type of marks''',
            output.append,
            lambda prompt: "Shyam",
        )
        self.assertEqual(
            output,
            ["Hello Shyam", "5", "integer", "float"],
        )


if __name__ == "__main__":
    unittest.main()