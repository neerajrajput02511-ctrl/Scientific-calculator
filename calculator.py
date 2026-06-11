import ast
import math
import importlib
import json
import os
from fractions import Fraction
from typing import Any, Dict, List, Optional


def _try_import_numpy():
    try:
        return importlib.import_module('numpy')
    except Exception:
        return None


_np = _try_import_numpy()


def _to_radians(x, mode: str):
    if mode == 'DEG':
        return math.radians(x)
    if mode == 'GRAD':
        return x * math.pi / 200.0
    return x


def _from_radians(x, mode: str):
    if mode == 'DEG':
        return math.degrees(x)
    if mode == 'GRAD':
        return x * 200.0 / math.pi
    return x


class _Evaluator(ast.NodeVisitor):
    def __init__(self, names: Dict[str, Any]):
        self.names = names

    def visit(self, node):
        return super().visit(node)

    def visit_Expression(self, node):
        return self.visit(node.body)

    def visit_BinOp(self, node):
        left = self.visit(node.left)
        right = self.visit(node.right)
        op = node.op
        if isinstance(op, ast.Add):
            return left + right
        if isinstance(op, ast.Sub):
            return left - right
        if isinstance(op, ast.Mult):
            return left * right
        if isinstance(op, ast.Div):
            return left / right
        if isinstance(op, ast.Pow):
            return left ** right
        if isinstance(op, ast.Mod):
            return left % right
        raise ValueError(f"Unsupported binary operator: {op}")

    def visit_UnaryOp(self, node):
        operand = self.visit(node.operand)
        if isinstance(node.op, ast.UAdd):
            return +operand
        if isinstance(node.op, ast.USub):
            return -operand
        raise ValueError("Unsupported unary operator")

    def visit_Call(self, node):
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
        else:
            raise ValueError("Only simple function calls allowed")
        if func_name not in self.names:
            raise NameError(f"Unknown function: {func_name}")
        func = self.names[func_name]
        args = [self.visit(a) for a in node.args]
        kwargs = {kw.arg: self.visit(kw.value) for kw in node.keywords}
        return func(*args, **kwargs)

    def visit_Name(self, node):
        if node.id in self.names:
            return self.names[node.id]
        raise NameError(f"Unknown identifier: {node.id}")

    def visit_Constant(self, node):
        return node.value

    def visit_Num(self, node):
        return node.n

    def visit_List(self, node):
        return [self.visit(e) for e in node.elts]

    def visit_Tuple(self, node):
        return tuple(self.visit(e) for e in node.elts)


def _build_names(mode: str, extra: Dict[str, Any] = None) -> Dict[str, Any]:
    names: Dict[str, Any] = {}
    # basic constants
    names['pi'] = math.pi
    names['e'] = math.e
    names['Fraction'] = Fraction
    # memory placeholders will be injected by caller

    # trig and inverse trig respecting mode
    def _wrap_trig(fn):
        return lambda x: fn(_to_radians(x, mode))

    def _wrap_itrig(fn):
        return lambda x: _from_radians(fn(x), mode)

    names.update({
        'sin': _wrap_trig(math.sin),
        'cos': _wrap_trig(math.cos),
        'tan': _wrap_trig(math.tan),
        'asin': _wrap_itrig(math.asin),
        'acos': _wrap_itrig(math.acos),
        'atan': _wrap_itrig(math.atan),
        'sinh': math.sinh,
        'cosh': math.cosh,
        'tanh': math.tanh,
        'asinh': math.asinh,
        'acosh': math.acosh,
        'atanh': math.atanh,
        'ln': math.log,
        'log': lambda x, base=10: math.log(x, base),
        'sqrt': math.sqrt,
        'abs': abs,
        'round': round,
        'fact': lambda n: math.factorial(int(n)),
        'perm': getattr(math, 'perm', lambda n, k: 0),
        'comb': getattr(math, 'comb', lambda n, k: 0),
    })

    # complex support: allow j suffix (Python uses j)
    names['complex'] = complex

    # numpy matrix helper if available
    if _np is not None:
        names['matrix'] = _np.array
        names['dot'] = _np.dot

    if extra:
        names.update(extra)
    return names


def eval_expr(expr: str, mode: str = 'RAD', extra_names: Dict[str, Any] = None) -> Any:
    """Evaluate mathematical expression with supported functions and mode.

    - `mode` : 'RAD' (default), 'DEG', or 'GRAD'
    - replaces `^` with `**`, `%` with `/100`, and `i` with `j` for complex
    """
    if extra_names is None:
        extra_names = {}
    # normalizations
    expr = expr.replace('^', '**')
    expr = expr.replace('%', '/100')
    # allow i as imaginary unit
    # careful to not replace variable names containing 'i' — do a simple replace for standalone 'i'
    expr = expr.replace(' i', ' j').replace('i ', 'j ').replace('(i', '(j')
    expr = expr.replace('i)', 'j)')

    tree = ast.parse(expr, mode='eval')
    names = _build_names(mode, extra_names)
    evaluator = _Evaluator(names)
    return evaluator.visit(tree)


def quadratic_roots(a: float, b: float, c: float) -> List[complex]:
    """Return roots of ax^2 + bx + c."""
    if a == 0:
        if b == 0:
            return []
        return [(-c / b,)]
    disc = b * b - 4 * a * c
    if disc >= 0:
        r1 = (-b + math.sqrt(disc)) / (2 * a)
        r2 = (-b - math.sqrt(disc)) / (2 * a)
    else:
        r1 = complex(-b, math.sqrt(-disc)) / (2 * a)
        r2 = complex(-b, -math.sqrt(-disc)) / (2 * a)
    return [r1, r2]


def solve_linear_system(a: List[List[float]], b: List[float]) -> Optional[List[float]]:
    """Solve Ax = b. Uses numpy if available; supports basic fallback for 2x2."""
    if _np is not None:
        A = _np.array(a, dtype=float)
        B = _np.array(b, dtype=float)
        x = _np.linalg.solve(A, B)
        return x.tolist()
    # fallback for 2x2
    if len(a) == 2 and len(a[0]) == 2 and len(b) == 2:
        (a11, a12), (a21, a22) = a
        det = a11 * a22 - a12 * a21
        if det == 0:
            return None
        x = (b[0] * a22 - a12 * b[1]) / det
        y = (a11 * b[1] - b[0] * a21) / det
        return [x, y]
    return None


class Calculator:
    def __init__(self):
        self.last = 0.0
        self.mode = 'RAD'
        self.memory: Dict[str, Any] = {}
        self.history = []
        self.state_file = os.path.join(os.getcwd(), 'scicalc_state.json')

    def set_mode(self, mode: str):
        mode = mode.upper()
        if mode not in ('RAD', 'DEG', 'GRAD'):
            raise ValueError('mode must be RAD, DEG, or GRAD')
        self.mode = mode

    def store_memory(self, key: str, value: Any):
        self.memory[key] = value

    def recall_memory(self, key: str) -> Any:
        return self.memory.get(key, 0)

    def evaluate(self, expr: str) -> Any:
        value = eval_expr(expr, mode=self.mode, extra_names={**self.memory, 'ans': self.last})
        self.last = value
        self.history.append((expr, value))
        return value

    def save_state(self, path: Optional[str] = None) -> None:
        if path is None:
            path = self.state_file
        data = {
            'mode': self.mode,
            'memory': self.memory,
            'history': self.history,
            'last': self.last,
        }
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, default=str)

    def load_state(self, path: Optional[str] = None) -> None:
        if path is None:
            path = self.state_file
        if not os.path.exists(path):
            return
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        self.mode = data.get('mode', self.mode)
        self.memory = data.get('memory', self.memory)
        self.history = data.get('history', self.history)
        self.last = data.get('last', self.last)

    def quad(self, a: float, b: float, c: float):
        return quadratic_roots(a, b, c)

    def solve_system(self, A: List[List[float]], B: List[float]):
        return solve_linear_system(A, B)


if __name__ == '__main__':
    calc = Calculator()
    print('Advanced Calculator ready. Use `python cli.py` or `python gui.py`.')
