import ast
import math
from fractions import Fraction


class _Evaluator(ast.NodeVisitor):
    def __init__(self, names):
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
        raise ValueError('Unsupported binary op')

    def visit_UnaryOp(self, node):
        val = self.visit(node.operand)
        if isinstance(node.op, ast.UAdd):
            return +val
        if isinstance(node.op, ast.USub):
            return -val
        raise ValueError('Unsupported unary op')

    def visit_Call(self, node):
        if not isinstance(node.func, ast.Name):
            raise ValueError('Only simple calls')
        name = node.func.id
        if name not in self.names:
            raise NameError(f'Unknown function: {name}')
        func = self.names[name]
        args = [self.visit(a) for a in node.args]
        return func(*args)

    def visit_Name(self, node):
        if node.id in self.names:
            return self.names[node.id]
        raise NameError(f'Unknown name: {node.id}')

    def visit_Constant(self, node):
        return node.value

    def visit_Num(self, node):
        return node.n


def _to_rad(x, mode):
    if mode == 'DEG':
        return math.radians(x)
    if mode == 'GRAD':
        return x * math.pi / 200.0
    return x


def _from_rad(x, mode):
    if mode == 'DEG':
        return math.degrees(x)
    if mode == 'GRAD':
        return x * 200.0 / math.pi
    return x


def eval_expr(expr, mode='RAD', extra=None):
    if extra is None:
        extra = {}
    expr = expr.replace('^', '**')
    expr = expr.replace('%', '/100')
    tree = ast.parse(expr, mode='eval')
    names = {
        'pi': math.pi,
        'e': math.e,
        'sin': lambda x: math.sin(_to_rad(x, mode)),
        'cos': lambda x: math.cos(_to_rad(x, mode)),
        'tan': lambda x: math.tan(_to_rad(x, mode)),
        'asin': lambda x: _from_rad(math.asin(x), mode),
        'acos': lambda x: _from_rad(math.acos(x), mode),
        'atan': lambda x: _from_rad(math.atan(x), mode),
        'sqrt': math.sqrt,
        'ln': math.log,
        'log': lambda x, base=10: math.log(x, base),
        'abs': abs,
        'round': round,
        'fact': lambda n: math.factorial(int(n)),
        'comb': getattr(math, 'comb', lambda n,k: 0),
        'perm': getattr(math, 'perm', lambda n,k: 0),
        'complex': complex,
        'Fraction': Fraction,
    }
    names.update(extra)
    evaluator = _Evaluator(names)
    return evaluator.visit(tree)


class Calculator:
    def __init__(self):
        self.last = 0.0
        self.mode = 'RAD'
        self.memory = {}
        self.history = []

    def set_mode(self, m):
        if m not in ('RAD', 'DEG', 'GRAD'):
            raise ValueError('mode must be RAD/DEG/GRAD')
        self.mode = m

    def evaluate(self, expr):
        val = eval_expr(expr, mode=self.mode, extra={'ans': self.last, **self.memory})
        self.last = val
        self.history.append((expr, val))
        return val

    def store(self, key):
        self.memory[key] = self.last

    def recall(self, key):
        return self.memory.get(key, 0)


# module-level calculator instance and simple wrappers for JS
_CALC = Calculator()

def evaluate_expr(expr):
    return _CALC.evaluate(expr)

def set_mode(m):
    _CALC.set_mode(m)

def get_mode():
    return _CALC.mode

def store_key(k):
    _CALC.store(k)

def recall_key(k):
    return _CALC.recall(k)

def get_history():
    return _CALC.history
