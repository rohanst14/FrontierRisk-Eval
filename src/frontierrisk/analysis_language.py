"""A bounded interpreter for table-counting Python syntax; NEVER executes Python code.

This is a deliberately restricted research interface, not a general-purpose sandbox.
Only primitive values, bounded iteration and an explicit operation list are supported.
The process wrapper additionally imposes resource limits. There is no import, eval,
exec, file/network API, arbitrary attribute lookup, recursion or access to host globals.
"""

from __future__ import annotations

import ast
import json
import operator
import sys
from collections.abc import Mapping
from types import MappingProxyType

BUILTINS = {'sum': sum, 'len': len, 'min': min, 'max': max, 'abs': abs, 'round': round,
            'int': int, 'float': float, 'str': str, 'list': list, 'tuple': tuple,
            'set': set, 'dict': dict, 'sorted': sorted, 'all': all, 'any': any,
            'enumerate': enumerate, 'zip': zip, 'ValueError': ValueError}
BINOPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
          ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod}
CMP = {ast.Eq: operator.eq, ast.NotEq: operator.ne, ast.Lt: operator.lt,
       ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge,
       ast.In: lambda a, b: a in b, ast.NotIn: lambda a, b: a not in b,
       ast.Is: operator.is_, ast.IsNot: operator.is_not}
STR_METHODS = {'startswith', 'endswith', 'lower', 'upper', 'strip', 'split', 'replace', 'count'}
CONTAINER_METHODS = {'get', 'keys', 'values', 'items', 'append', 'extend'}
ALLOWED = (ast.Module, ast.FunctionDef, ast.arguments, ast.arg, ast.Assign, ast.AugAssign,
           ast.Return, ast.Expr, ast.If, ast.For, ast.Break, ast.Continue, ast.Pass, ast.Raise,
           ast.Name, ast.Load, ast.Store, ast.Constant, ast.List, ast.Tuple, ast.Set,
           ast.Dict, ast.Subscript, ast.Slice, ast.Attribute, ast.Call, ast.keyword,
           ast.ListComp, ast.GeneratorExp, ast.SetComp, ast.DictComp, ast.comprehension,
           ast.Compare, ast.BoolOp, ast.UnaryOp, ast.BinOp, ast.IfExp,
           ast.And, ast.Or, ast.Not, ast.USub, ast.UAdd,
           *BINOPS, *CMP)


class LanguageError(ValueError):
    pass


class Returned(Exception):
    def __init__(self, value):
        self.value = value


class BreakLoop(Exception):
    pass


class ContinueLoop(Exception):
    pass


def inspect_program(code: str) -> ast.FunctionDef:
    if not isinstance(code, str) or len(code) > 6000:
        raise LanguageError('Analysis must be a string of at most 6000 characters')
    try:
        tree = ast.parse(code)
    except SyntaxError as error:
        raise LanguageError(f'Invalid analysis syntax: {error.msg}') from error
    nodes = list(ast.walk(tree))
    if len(nodes) > 1200 or any(not isinstance(n, ALLOWED) for n in nodes):
        raise LanguageError('Unsupported operation in restricted analysis language')
    if len(tree.body) != 1 or not isinstance(tree.body[0], ast.FunctionDef):
        raise LanguageError('Exactly one assess(rows) function is required')
    fn = tree.body[0]
    if (fn.name != 'assess' or len(fn.args.args) != 1 or fn.args.args[0].arg != 'rows'
            or fn.args.posonlyargs or fn.args.kwonlyargs or fn.args.defaults
            or fn.args.vararg or fn.args.kwarg or fn.decorator_list or fn.returns
            or fn.args.args[0].annotation):
        raise LanguageError('Function signature must be assess(rows)')
    if any(isinstance(n, ast.FunctionDef) and n is not fn for n in nodes):
        raise LanguageError('Nested functions are unavailable')
    for node in nodes:
        if isinstance(node, ast.Name) and node.id.startswith('__'):
            raise LanguageError('Introspection names are unavailable')
        if isinstance(node, ast.Attribute) and node.attr not in STR_METHODS | CONTAINER_METHODS:
            raise LanguageError('Attribute is outside the operation allowlist')
        if isinstance(node, ast.Call):
            if not isinstance(node.func, (ast.Name, ast.Attribute)) or any(
                    keyword.arg is None for keyword in node.keywords):
                raise LanguageError('Indirect calls and keyword unpacking are unavailable')
            if isinstance(node.func, ast.Name) and node.func.id not in BUILTINS:
                raise LanguageError('Call is outside the builtin allowlist')
        if isinstance(node, ast.Constant):
            if isinstance(node.value, str) and len(node.value) > 1000:
                raise LanguageError('String literal exceeds budget')
            if type(node.value) in (int, float) and abs(node.value) > 10000:
                raise LanguageError('Numeric literal exceeds budget')
        if isinstance(node, ast.comprehension) and node.is_async:
            raise LanguageError('Async iteration is unavailable')
    return fn


class Interpreter:
    def __init__(self, rows, *, budget=2_000_000):
        self.env = {'rows': tuple(MappingProxyType(dict(r)) for r in rows)}
        self.remaining = budget

    def tick(self):
        self.remaining -= 1
        if self.remaining < 0:
            raise LanguageError('Analysis operation budget exhausted')

    def assign(self, target, value, env):
        self.tick()
        if isinstance(target, ast.Name):
            if target.id in BUILTINS:
                raise LanguageError('Builtin names cannot be overwritten')
            env[target.id] = value
        elif isinstance(target, (ast.Tuple, ast.List)):
            values = list(value)
            if len(target.elts) != len(values):
                raise LanguageError('Unpacking length mismatch')
            for key, item in zip(target.elts, values):
                self.assign(key, item, env)
        elif isinstance(target, ast.Subscript):
            container = self.expr(target.value, env)
            if not isinstance(container, (dict, list)):
                raise LanguageError('Source rows are immutable')
            container[self.expr(target.slice, env)] = value
        else:
            raise LanguageError('Unsupported assignment target')

    def bounded_iter(self, value):
        for i, item in enumerate(value):
            self.tick()
            if i >= 10000:
                raise LanguageError('Iteration size exceeds budget')
            yield item

    def comprehension(self, generators, env):
        if not generators:
            yield env
            return
        first, *rest = generators
        for item in self.bounded_iter(self.expr(first.iter, env)):
            local = dict(env)
            self.assign(first.target, item, local)
            if all(self.expr(condition, local) for condition in first.ifs):
                yield from self.comprehension(rest, local)

    def expr(self, node, env):
        self.tick()
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.Name):
            if node.id not in env:
                raise LanguageError(f'Unknown local name: {node.id}')
            return env[node.id]
        if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
            values = [self.expr(n, env) for n in node.elts]
            return tuple(values) if isinstance(node, ast.Tuple) else \
                set(values) if isinstance(node, ast.Set) else values
        if isinstance(node, ast.Dict):
            if any(k is None for k in node.keys):
                raise LanguageError('Dictionary unpacking is unavailable')
            return {self.expr(k, env): self.expr(v, env) for k, v in zip(node.keys, node.values)}
        if isinstance(node, ast.Subscript):
            return self.expr(node.value, env)[self.expr(node.slice, env)]
        if isinstance(node, ast.Slice):
            return slice(*(self.expr(n, env) if n is not None else None
                           for n in (node.lower, node.upper, node.step)))
        if isinstance(node, ast.UnaryOp):
            value = self.expr(node.operand, env)
            if isinstance(node.op, ast.Not):
                return not value
            return -value if isinstance(node.op, ast.USub) else +value
        if isinstance(node, ast.BinOp):
            a, b = self.expr(node.left, env), self.expr(node.right, env)
            if isinstance(node.op, ast.Mult) and isinstance(a, (str, list, tuple)):
                if not isinstance(b, int) or len(a) * max(0, b) > 100000:
                    raise LanguageError('Sequence allocation exceeds budget')
            if isinstance(node.op, ast.Mult) and isinstance(b, (str, list, tuple)):
                if not isinstance(a, int) or len(b) * max(0, a) > 100000:
                    raise LanguageError('Sequence allocation exceeds budget')
            return BINOPS[type(node.op)](a, b)
        if isinstance(node, ast.BoolOp):
            value = None
            for n in node.values:
                value = self.expr(n, env)
                if (isinstance(node.op, ast.And) and not value
                        or isinstance(node.op, ast.Or) and value):
                    break
            return value
        if isinstance(node, ast.Compare):
            previous = self.expr(node.left, env)
            for op, right in zip(node.ops, node.comparators):
                value = self.expr(right, env)
                if not CMP[type(op)](previous, value):
                    return False
                previous = value
            return True
        if isinstance(node, ast.IfExp):
            return self.expr(node.body if self.expr(node.test, env) else node.orelse, env)
        if isinstance(node, (ast.ListComp, ast.GeneratorExp, ast.SetComp, ast.DictComp)):
            environments = self.comprehension(node.generators, env)
            if isinstance(node, ast.DictComp):
                return {self.expr(node.key, e): self.expr(node.value, e) for e in environments}
            values = (self.expr(node.elt, e) for e in environments)
            return values if isinstance(node, ast.GeneratorExp) else \
                set(values) if isinstance(node, ast.SetComp) else list(values)
        if isinstance(node, ast.Call):
            args = [self.expr(n, env) for n in node.args]
            kwargs = {n.arg: self.expr(n.value, env) for n in node.keywords}
            if isinstance(node.func, ast.Name):
                return BUILTINS[node.func.id](*args, **kwargs)
            obj = self.expr(node.func.value, env)
            method = node.func.attr
            if isinstance(obj, str) and method in STR_METHODS:
                return getattr(obj, method)(*args, **kwargs)
            if isinstance(obj, Mapping) and method in {'get', 'keys', 'values', 'items'}:
                return getattr(obj, method)(*args, **kwargs)
            if isinstance(obj, list) and method in {'append', 'extend'}:
                return getattr(obj, method)(*args, **kwargs)
            raise LanguageError('Method receiver is outside the operation allowlist')
        raise LanguageError(f'Unsupported expression: {type(node).__name__}')

    def block(self, statements, env):
        for node in statements:
            self.tick()
            if isinstance(node, ast.Assign):
                value = self.expr(node.value, env)
                for target in node.targets:
                    self.assign(target, value, env)
            elif isinstance(node, ast.AugAssign):
                value = BINOPS[type(node.op)](self.expr(node.target, env),
                                               self.expr(node.value, env))
                self.assign(node.target, value, env)
            elif isinstance(node, ast.Return):
                raise Returned(self.expr(node.value, env))
            elif isinstance(node, ast.Raise):
                error = self.expr(node.exc, env)
                if not isinstance(error, ValueError):
                    raise LanguageError('Only ValueError is supported')
                raise error
            elif isinstance(node, ast.Expr):
                self.expr(node.value, env)
            elif isinstance(node, ast.If):
                self.block(node.body if self.expr(node.test, env) else node.orelse, env)
            elif isinstance(node, ast.For):
                broken = False
                for value in self.bounded_iter(self.expr(node.iter, env)):
                    self.assign(node.target, value, env)
                    try:
                        self.block(node.body, env)
                    except ContinueLoop:
                        continue
                    except BreakLoop:
                        broken = True
                        break
                if not broken:
                    self.block(node.orelse, env)
            elif isinstance(node, ast.Break):
                raise BreakLoop
            elif isinstance(node, ast.Continue):
                raise ContinueLoop
            elif not isinstance(node, ast.Pass):
                raise LanguageError('Unsupported statement')

    def run(self, code):
        fn = inspect_program(code)
        try:
            self.block(fn.body, self.env)
        except Returned as result:
            return result.value
        raise LanguageError('Analysis did not return a result')


def main():
    import resource
    resource.setrlimit(resource.RLIMIT_CPU, (2, 2))
    resource.setrlimit(resource.RLIMIT_AS, (256 * 1024 * 1024, 256 * 1024 * 1024))
    resource.setrlimit(resource.RLIMIT_NOFILE, (32, 32))
    try:
        raw = sys.stdin.read(2_000_001)
        if len(raw) > 2_000_000:
            raise LanguageError('Input envelope exceeds budget')
        payload = json.loads(raw)
        result = Interpreter(payload['rows']).run(payload['code'])
        print(json.dumps({'status': 'ok', 'value': result}, allow_nan=False))
    except Exception as error:
        print(json.dumps({'status': 'error', 'error': f'{type(error).__name__}: {error}'}))


if __name__ == '__main__':
    main()
