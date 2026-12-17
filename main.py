import argparse
import ast
import re
import sys
from pathlib import Path
from typing import Callable

Value = str | int | float | bool | None | list["Value"]
NAME = r"[A-Za-z_][A-Za-z0-9_]*"
CREATE = re.compile(rf"create\s+({NAME})\s*=\s*(.+)")
SET = re.compile(rf"set\s+({NAME})\s*=\s*(.+)")
ARRAY_SET = re.compile(rf"set\s+({NAME})\[(.+)\]\s*=\s*(.+)")
STRING = re.compile(r'"(?:\\.|[^"\\])*"')
PHRASES = (
    ("is greater than or equal to", ">="), ("is less than or equal to", "<="),
    ("is greater than", ">"), ("is less than", "<"),
    ("is equal to", "=="), ("is not equal to", "!="),
)


class ShyamLangError(Exception):
    pass


class _Break(Exception):
    pass


class _Continue(Exception):
    pass


class _Return(Exception):
    def __init__(self, value: Value):
        self.value = value


class Environment(dict[str, Value]):
    def __init__(self, parent: "Environment | None" = None):
        super().__init__()
        self.parent = parent

    def __contains__(self, key):
        return dict.__contains__(self, key) or (self.parent is not None and key in self.parent)

    def __getitem__(self, key):
        if dict.__contains__(self, key):
            return dict.__getitem__(self, key)
        if self.parent is not None:
            return self.parent[key]
        raise KeyError(key)

    def assign(self, key: str, value: Value):
        if dict.__contains__(self, key):
            dict.__setitem__(self, key, value)
        elif self.parent is not None and key in self.parent:
            self.parent.assign(key, value)
        else:
            raise KeyError(key)


def display(value: Value) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, list):
        return "[" + ", ".join(display(item) for item in value) + "]"
    return str(value)


def type_name(value: Value) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, str):
        return "string"
    if type(value) is int:
        return "integer"
    if type(value) is float:
        return "float"
    if isinstance(value, list):
        return "array"
    raise ShyamLangError("Unsupported value type.")


def parse_string(text: str, line: int) -> str:
    if not STRING.fullmatch(text):
        raise ShyamLangError(f"Line {line}: Invalid string literal.")
    try:
        result = ast.literal_eval(text)
    except (SyntaxError, ValueError):
        raise ShyamLangError(f"Line {line}: Invalid string literal.") from None
    if not isinstance(result, str):
        raise ShyamLangError(f"Line {line}: Invalid string literal.")
    return result


class Evaluator:
    def __init__(self, variables: Environment, line: int, caller):
        self.variables = variables
        self.line = line
        self.caller = caller

    def fail(self, message="Invalid expression"):
        raise ShyamLangError(f"Line {self.line}: {message}.")

    def eval(self, node: ast.expr) -> Value:
        if isinstance(node, ast.Constant) and type(node.value) in (str, int, float, bool, type(None)):
            return node.value
        if isinstance(node, ast.Name):
            if node.id == "true": return True
            if node.id == "false": return False
            if node.id == "null": return None
            if node.id not in self.variables:
                self.fail(f"Variable '{node.id}' is not defined")
            return self.variables[node.id]
        if isinstance(node, ast.List):
            return [self.eval(item) for item in node.elts]
        if isinstance(node, ast.Subscript):
            container, index = self.eval(node.value), self.eval(node.slice)
            if not isinstance(container, list): self.fail("Indexing requires an array value")
            if type(index) is not int: self.fail("Array indexes must be integers")
            try: return container[index]
            except IndexError: self.fail("Array index is out of range")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
            return self.caller(node.func.id, [self.eval(arg) for arg in node.args], self.line)
        if isinstance(node, ast.BoolOp):
            if isinstance(node.op, ast.And): return all(bool(self.eval(item)) for item in node.values)
            if isinstance(node.op, ast.Or): return any(bool(self.eval(item)) for item in node.values)
        if isinstance(node, ast.UnaryOp):
            value = self.eval(node.operand)
            if isinstance(node.op, ast.Not): return not bool(value)
            if type(value) not in (int, float): self.fail("Arithmetic requires numeric operands")
            if isinstance(node.op, ast.USub): return -value
            if isinstance(node.op, ast.UAdd): return value
        if isinstance(node, ast.BinOp):
            left, right = self.eval(node.left), self.eval(node.right)
            if isinstance(node.op, ast.Add):
                if isinstance(left, list) and isinstance(right, list): return left + right
                if isinstance(left, str) or isinstance(right, str): return display(left) + display(right)
            if type(left) not in (int, float) or type(right) not in (int, float):
                self.fail("Arithmetic requires numeric operands")
            if isinstance(node.op, ast.Add): return left + right
            if isinstance(node.op, ast.Sub): return left - right
            if isinstance(node.op, ast.Mult): return left * right
            if isinstance(node.op, (ast.Div, ast.Mod)):
                if right == 0: self.fail("Division by zero")
                return left / right if isinstance(node.op, ast.Div) else left % right
        if isinstance(node, ast.Compare):
            left = self.eval(node.left)
            for op, part in zip(node.ops, node.comparators):
                right = self.eval(part)
                if isinstance(op, (ast.Gt, ast.Lt, ast.GtE, ast.LtE)) and (type(left) not in (int, float) or type(right) not in (int, float)):
                    self.fail("Comparison requires numeric operands")
                if isinstance(op, ast.Eq): ok = left == right
                elif isinstance(op, ast.NotEq): ok = left != right
                elif isinstance(op, ast.Gt): ok = left > right
                elif isinstance(op, ast.Lt): ok = left < right
                elif isinstance(op, ast.GtE): ok = left >= right
                elif isinstance(op, ast.LtE): ok = left <= right
                else: self.fail()
                if not ok: return False
                left = right
            return True
        self.fail()


def parse_value(text: str, line: int, variables: Environment, caller) -> Value:
    text = text.strip()
    for prefix in ("add ", "subtract ", "multiply ", "divide ", "remainder of "):
        if text.startswith(prefix):
            operators = {
                "add ": (r"(.+?)\s+and\s+(.+)", lambda a,b:a+b),
                "subtract ": (r"(.+?)\s+from\s+(.+)", lambda a,b:b-a),
                "multiply ": (r"(.+?)\s+and\s+(.+)", lambda a,b:a*b),
                "divide ": (r"(.+?)\s+by\s+(.+)", lambda a,b:a/b),
                "remainder of ": (r"(.+?)\s+divided by\s+(.+)", lambda a,b:a%b),
            }
            pattern, operation = operators[prefix]
            match = re.fullmatch(pattern, text[len(prefix):])
            if not match: raise ShyamLangError(f"Line {line}: Invalid arithmetic syntax; expected an English arithmetic operation.")
            a,b = (parse_value(item, line, variables, caller) for item in match.groups())
            if type(a) not in (int,float) or type(b) not in (int,float):
                raise ShyamLangError(f"Line {line}: Arithmetic requires numeric operands.")
            if prefix in ("divide ", "remainder of ") and b == 0:
                raise ShyamLangError(f"Line {line}: Division by zero.")
            return operation(a,b)
    for name in ("string", "integer", "float", "boolean"):
        prefix = name + " of "
        if text.startswith(prefix):
            value = parse_value(text[len(prefix):], line, variables, caller)
            try:
                if name == "string": return display(value)
                if name == "integer": return int(value)
                if name == "float": return float(value)
                if isinstance(value, bool): return value
                if type(value) in (int, float): return value != 0
                if isinstance(value, str) and value.strip().lower() in ("true", "false"):
                    return value.strip().lower() == "true"
                raise ValueError
            except (TypeError, ValueError, OverflowError):
                raise ShyamLangError(f"Line {line}: Cannot convert value to {name}.") from None
    for prefix, method in (("uppercase ", str.upper), ("lowercase ", str.lower)):
        if text.startswith(prefix):
            value = parse_value(text[len(prefix):], line, variables, caller)
            if not isinstance(value, str): raise ShyamLangError(f"Line {line}: {prefix.strip()} requires a string value.")
            return method(value)
    if text.startswith("length of "):
        value = parse_value(text[10:], line, variables, caller)
        if isinstance(value, (str, list)): return len(value)
        raise ShyamLangError(f"Line {line}: length requires a string or array value.")
    if text.startswith("type of "):
        return type_name(parse_value(text[8:], line, variables, caller))
    if STRING.fullmatch(text): return parse_string(text, line)
    if text == "true": return True
    if text == "false": return False
    if text == "null": return None
    try: tree = ast.parse(text, mode="eval")
    except SyntaxError: raise ShyamLangError(f"Line {line}: Invalid expression.") from None
    return Evaluator(variables, line, caller).eval(tree.body)


def strip_comment(text: str) -> str:
    quoted = escaped = False
    for index, char in enumerate(text):
        if quoted and escaped: escaped = False
        elif quoted and char == "\\": escaped = True
        elif char == '"': quoted = not quoted
        elif char == "#" and not quoted: return text[:index]
    return text


def run_source(source: str, output: Callable[[str], None] = print, input_fn: Callable[[str], str] = input) -> None:
    lines = [(number, clean.strip()) for number, raw in enumerate(source.splitlines(),1) if (clean := strip_comment(raw).strip())]
    variables = Environment()
    functions = {}
    call_depth = 0
    loop_depth = 0
    call_loop_depths = []

    def parse_block(index: int, stops: set[str]):
        result = []
        while index < len(lines):
            line_no, text = lines[index]
            if text in stops or (text.startswith("else if ") and "else if" in stops):
                return result, index + 1, (line_no, text)
            if text.startswith("end"):
                raise ShyamLangError(f"Line {line_no}: Invalid end syntax; expected 'end'.")
            if text == "else" or text.startswith("else if"):
                raise ShyamLangError(f"Line {line_no}: Unexpected else; else must follow an if block.")
            if text == "if" or text.startswith("if "):
                condition = text[2:].strip()
                if not condition: raise ShyamLangError(f"Line {line_no}: Invalid if syntax; expected a condition.")
                then, index, marker = parse_block(index+1, {"else", "else if", "end"})
                branches = []
                while marker and marker[1].startswith("else if "):
                    branch_line = marker[0]
                    cond = marker[1][8:].strip()
                    body, index, marker = parse_block(index, {"else", "else if", "end"})
                    branches.append((branch_line, cond, body))
                otherwise = []
                if marker and marker[1] == "else": otherwise, index, marker = parse_block(index, {"end"})
                if not marker or marker[1] != "end": raise ShyamLangError(f"Line {line_no}: Missing end for if statement.")
                result.append(("if", line_no, condition, then, branches, otherwise)); continue
            if text == "while" or text.startswith("while "):
                cond = text[5:].strip()
                if not cond: raise ShyamLangError(f"Line {line_no}: Invalid while syntax; expected a condition.")
                body, index, marker = parse_block(index+1, {"end"})
                if not marker: raise ShyamLangError(f"Line {line_no}: Missing end for while loop.")
                result.append(("while", line_no, cond, body)); continue
            match = re.fullmatch(rf"for\s+({NAME})\s+in\s+(.+)", text)
            if text.startswith("for "):
                if not match: raise ShyamLangError(f"Line {line_no}: Invalid for syntax; expected 'for name in array'.")
                body, index, marker = parse_block(index+1, {"end"})
                if not marker: raise ShyamLangError(f"Line {line_no}: Missing end for for loop.")
                result.append(("for", line_no, match.group(1), match.group(2), body)); continue
            match = re.fullmatch(rf"function\s+({NAME})\s*\((.*)\)", text)
            if text.startswith("function"):
                if not match: raise ShyamLangError(f"Line {line_no}: Invalid function syntax; expected 'function name(parameters)'.")
                name, params_text = match.groups()
                params = [part.strip() for part in params_text.split(",")] if params_text.strip() else []
                if any(not re.fullmatch(NAME, p) for p in params) or len(set(params)) != len(params): raise ShyamLangError(f"Line {line_no}: Invalid function parameters.")
                body, index, marker = parse_block(index+1, {"end"})
                if not marker: raise ShyamLangError(f"Line {line_no}: Missing end for function '{name}'.")
                result.append(("function", line_no, name, params, body)); continue
            result.append(("statement", line_no, text)); index += 1
        return result, index, None

    def condition(text, scope, line):
        parts = re.split(r'("(?:\\.|[^"\\])*"?)', text)
        for index in range(0, len(parts), 2):
            for phrase, symbol in PHRASES:
                parts[index] = re.sub(
                    rf"\s+{re.escape(phrase)}\s+", f" {symbol} ", parts[index]
                )
        text = "".join(parts)
        try: return bool(parse_value(text, line, scope, call_function))
        except ShyamLangError as error:
            if str(error) == f"Line {line}: Invalid expression." and any(phrase in text for phrase, _ in PHRASES):
                raise ShyamLangError(f"Line {line}: Invalid comparison syntax.") from None
            if str(error) == f"Line {line}: Invalid expression.": raise ShyamLangError(f"Line {line}: Invalid condition.") from None
            raise

    def call_function(name, args, line):
        nonlocal call_depth
        if name not in functions: raise ShyamLangError(f"Line {line}: Function '{name}' is not defined.")
        params, body, def_line = functions[name]
        if len(args) != len(params): raise ShyamLangError(f"Line {line}: Function '{name}' expects {len(params)} argument(s), got {len(args)}.")
        if call_depth >= 100: raise ShyamLangError(f"Line {line}: Maximum function call depth exceeded.")
        local = Environment(variables); local.update(zip(params,args)); call_depth += 1; call_loop_depths.append(loop_depth)
        try: execute(body, local)
        except _Return as returned: return returned.value
        finally: call_loop_depths.pop(); call_depth -= 1
        return None

    def execute(nodes, scope=None):
        nonlocal loop_depth
        if scope is None:
            scope = variables
        for node in nodes:
            kind = node[0]
            if kind == "if":
                _, line, cond, yes, branches, no = node
                if condition(cond,scope,line): execute(yes,scope)
                else:
                    done = False
                    for branch_line, branch_cond, body in branches:
                        if condition(branch_cond,scope,branch_line): execute(body,scope); done=True; break
                    if not done: execute(no,scope)
                continue
            if kind == "function":
                _, line, name, params, body = node
                if name in functions: raise ShyamLangError(f"Line {line}: Function '{name}' is already defined.")
                functions[name]=(params,body,line); continue
            if kind == "while":
                _, line, cond, body = node; count=0
                while condition(cond,scope,line):
                    if count >= 10000: raise ShyamLangError(f"Line {line}: While loop exceeded 10000 iterations.")
                    count+=1; loop_depth+=1
                    try: execute(body,scope)
                    except _Continue: pass
                    except _Break: break
                    finally: loop_depth-=1
                continue
            if kind == "for":
                _, line, name, expr, body = node
                iterable=parse_value(expr,line,scope,call_function)
                if not isinstance(iterable,list): raise ShyamLangError(f"Line {line}: A for loop requires an array value.")
                for item in list(iterable):
                    scope[name]=item; loop_depth+=1
                    try: execute(body,scope)
                    except _Continue: pass
                    except _Break: break
                    finally: loop_depth-=1
                continue
            _, line, text = node
            parts = text.split(maxsplit=1)
            command = parts[0]
            arg = parts[1] if len(parts) > 1 else ""
            if command in ("break","continue"):
                allowed = call_loop_depths[-1] if call_loop_depths else 0
                if loop_depth <= allowed: raise ShyamLangError(f"Line {line}: {command} can only be used inside a loop.")
                raise _Break() if command == "break" else _Continue()
            if command == "return":
                if not call_depth: raise ShyamLangError(f"Line {line}: return can only be used inside a function.")
                raise _Return(parse_value(arg,line,scope,call_function) if arg else None)
            match = ARRAY_SET.fullmatch(text)
            if match:
                name, idx_text, val_text = match.groups()
                if name not in scope: raise ShyamLangError(f"Line {line}: Variable '{name}' is not defined.")
                arr=scope[name]; idx=parse_value(idx_text,line,scope,call_function)
                if not isinstance(arr,list): raise ShyamLangError(f"Line {line}: Indexing requires an array value.")
                if type(idx) is not int: raise ShyamLangError(f"Line {line}: Array indexes must be integers.")
                if idx < -len(arr) or idx >= len(arr): raise ShyamLangError(f"Line {line}: Array index is out of range.")
                arr[idx]=parse_value(val_text,line,scope,call_function); continue
            match = re.fullmatch(rf"append\s+(.+)\s+to\s+({NAME})",text)
            if match:
                value_text,name=match.groups()
                if name not in scope: raise ShyamLangError(f"Line {line}: Variable '{name}' is not defined.")
                if not isinstance(scope[name],list): raise ShyamLangError(f"Line {line}: append requires an array variable.")
                scope[name].append(parse_value(value_text,line,scope,call_function)); continue
            if command in ("create","set"):
                match=(CREATE if command=="create" else SET).fullmatch(text)
                syntax=f"{command} name = value"
                if not match: raise ShyamLangError(f"Line {line}: Invalid {command} syntax; expected {syntax}.")
                name,value_text=match.groups()
                if command=="create" and dict.__contains__(scope,name): raise ShyamLangError(f"Line {line}: Variable '{name}' is already defined.")
                if command=="set" and name not in scope: raise ShyamLangError(f"Line {line}: Variable '{name}' is not defined.")
                value=parse_value(value_text,line,scope,call_function)
                if command=="create": scope[name]=value
                else: scope.assign(name,value)
            elif command=="show": output(display(parse_value(arg,line,scope,call_function)))
            elif command=="ask":
                if not arg: raise ShyamLangError(f'Line {line}: Invalid ask syntax; expected ask "prompt".')
                scope["answer"]=input_fn(parse_string(arg,line))
            else: raise ShyamLangError(f"Line {line}: Unknown command '{command}'.")

    statements, _, marker = parse_block(0,set())
    if marker: raise ShyamLangError(f"Line {marker[0]}: Unexpected '{marker[1]}'; no matching if block.")
    execute(statements)


def main(argv: list[str] | None = None) -> int:
    parser=argparse.ArgumentParser(description="Run a ShyamLang source file.")
    parser.add_argument("file",type=Path,help="Path to a .shyam source file")
    args=parser.parse_args(argv)
    try: source=args.file.read_text(encoding="utf-8")
    except OSError as error:
        print(f"Error: cannot read '{args.file}': {error.strerror}.",file=sys.stderr); return 1
    try: run_source(source)
    except ShyamLangError as error: print(error,file=sys.stderr); return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
