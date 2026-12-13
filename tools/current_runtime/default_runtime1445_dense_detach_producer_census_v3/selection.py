"""Select the failed entry while preserving the complete original main admission.

Both original modules are retained and checked by whole-file inverses. Every
original task is still planned; this continuation starts only the old entry.
The Half controller's original controls restoration finally remains executable.
"""
import ast
import marshal
import types


def need(value, message):
    if not value:
        raise ValueError('explicit selected original entry: ' + message)


require = need


def definition(raw, name):
    lines = raw.decode().splitlines(keepends=True)
    nodes = [n for n in ast.parse(raw).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))
             and n.name == name]
    require(len(nodes) == 1, 'unique source definition: ' + name)
    node = nodes[0]
    return ''.join(lines[node.lineno - 1:node.end_lineno]).encode()


# Every constructor field is compared, including the full location metadata.
# Marshal v2 omits reference/interning representation but preserves these values.
CODE_FIELDS = ('co_argcount', 'co_posonlyargcount', 'co_kwonlyargcount',
               'co_nlocals', 'co_stacksize', 'co_flags', 'co_code', 'co_consts',
               'co_names', 'co_varnames', 'co_filename', 'co_name', 'co_qualname',
               'co_firstlineno', 'co_linetable', 'co_exceptiontable',
               'co_freevars', 'co_cellvars')


def exact_code_value(left, right):
    if type(left) is not type(right):
        return False
    if isinstance(left, types.CodeType):
        return (all(exact_code_value(getattr(left, name), getattr(right, name))
                    for name in CODE_FIELDS)
                and tuple(left.co_lines()) == tuple(right.co_lines())
                and tuple(left.co_positions()) == tuple(right.co_positions()))
    if isinstance(left, tuple):
        return len(left) == len(right) and all(exact_code_value(a, b) for a, b in zip(left, right))
    if isinstance(left, frozenset):
        remaining = list(right)
        for value in left:
            matching = [i for i, other in enumerate(remaining) if exact_code_value(value, other)]
            if len(matching) != 1:
                return False
            del remaining[matching[0]]
        return not remaining
    return marshal.dumps(left, 2) == marshal.dumps(right, 2)


def function_node(raw, name):
    found = [n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef) and n.name == name]
    need(len(found) == 1, 'one whole definition ' + name)
    return ast.Module(body=found, type_ignores=[])


def compile_main(original, before, after, filename, kind='half'):
    need(original.__name__ == 'main' and not original.__closure__, 'original direct main function')
    need(kind in ('half', 'f64'), 'one declared original compilation path')
    initial = dict(original.__globals__)
    parent = dict(initial)
    parent_code = definition(before, 'main') if kind == 'f64' else function_node(before, 'main')
    exec(compile(parent_code, original.__code__.co_filename, 'exec',
                 dont_inherit=True, optimize=0), parent)
    parent_main_code = parent['main'].__code__
    original_main_code = original.__code__
    parent_wire = marshal.dumps(parent_main_code, 2)
    original_wire = marshal.dumps(original_main_code, 2)
    need(exact_code_value(parent_main_code, original_main_code)
         and exact_code_value(parent_main_code, marshal.loads(parent_wire))
         and exact_code_value(original_main_code, marshal.loads(original_wire))
         and parent_wire == original_wire,
         'actual current main equals the entire frozen original main code, including all nested recipes')
    derived = dict(initial)
    derived_code = definition(after, 'main') if kind == 'f64' else function_node(after, 'main')
    exec(compile(derived_code, filename, 'exec', dont_inherit=True, optimize=0), derived)
    need(set(derived) == set(parent) and all(derived[key] is parent[key] for key in parent if key != 'main'),
         'all original globals and actual Driver, Reference, comparator and run_child objects preserved')
    need(all(derived[name] is original.__globals__[name] for name in ('Driver','run_child','Reference')),
         'no replacement native transport, driver or fixed reference')
    return derived['main']


def cell(value):
    return (lambda: value).__closure__[0]


def select(original, kind, before, after, filename):
    need(kind in ('half', 'f64'), 'two explicit original families')
    if kind == 'f64':
        return compile_main(original, before, after, filename, kind='f64')
    names = original.__code__.co_freevars
    values = dict(zip(names, (value.cell_contents for value in original.__closure__ or ())))
    need(original.__name__ == 'execute' and set(values) == {'controls','entry','main','original'},
         'complete frozen Half controls wrapper with its original finally')
    selected = compile_main(values['main'], before, after, filename)
    closure = tuple(cell(selected) if name == 'main' else previous
                    for name, previous in zip(names, original.__closure__))
    result = types.FunctionType(original.__code__, original.__globals__, original.__name__,
                                original.__defaults__, closure)
    result.__kwdefaults__ = original.__kwdefaults__
    need(result.__code__ is original.__code__ and result.__globals__ is original.__globals__
         and all(result.__closure__[i] is original.__closure__[i]
                 for i, name in enumerate(names) if name != 'main'),
         'unchanged Half wrapper code, all original controls objects and restoration finally')
    return result
