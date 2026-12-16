"""Use every complete frozen object observer function without executing its Torch main."""
import ast
import hashlib
from pathlib import Path
import types

ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / "tests/layout_memory_format_reference_v1/reference.py"
PARENT_IDENTITY = {"bytes":32395,"sha256":"fc8865465ccf3027e5ef4550969e2b930597cd6781bf46114a77ea3cfbf42b85"}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(serialization):
    raw = PARENT.read_bytes()
    need(identity(raw) == PARENT_IDENTITY, "complete unchanged independently published observer")
    before = b'\nif __name__ == "__main__":\n    main()\n'
    after = b'\nif False:\n    main()\n'
    need(raw.count(before) == 1 and after not in raw,
         "one explicit main guard is the only receiving change")
    derived = raw.replace(before, after, 1)
    at = raw.index(before)
    need(derived.count(after) == 1 and derived.replace(after, before, 1) == raw
         and derived[:at] + before + derived[at + len(after):] == raw
         and derived.count(b"\n") == raw.count(b"\n"),
         "complete whole/position/global inverse preserves all original code lines")
    filename = str(PARENT.resolve(strict=True))
    expected = compile(raw, filename, "exec", dont_inherit=True, optimize=0)
    actual = compile(derived, filename, "exec", dont_inherit=True, optimize=0)
    def census(code):
        result = {}
        def visit(current):
            for child in current.co_consts:
                if isinstance(child, types.CodeType):
                    key = (child.co_qualname, child.co_firstlineno, child.co_name)
                    result.setdefault(key, []).append(serialization.code_record(child))
                    visit(child)
        visit(code)
        return result
    need(census(expected) == census(actual),
         "all19 fields of every original function/class/nested code object remain exact")
    # Match the actual original writer's __main__ class names. The only replaced
    # module statement above prevents main(); no source observer function or
    # exception handling branch is replaced or synthesized.
    module = types.ModuleType("__main__")
    module.__file__ = filename
    module.__package__ = None
    exec(actual, module.__dict__)
    declared = {}
    def check(nodes, scope, prefix=""):
        for node in nodes:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                value = getattr(scope, node.name)
                need(isinstance(value, types.FunctionType), "complete declared observer callable")
                code = serialization.code_record(value.__code__)
                key = (value.__code__.co_qualname, value.__code__.co_firstlineno, value.__code__.co_name)
                need(key in census(actual) and code in census(actual)[key]
                     and value.__globals__ is module.__dict__,
                     "actual observer callable and its full original globals belong to this complete module")
                declared[prefix + node.name] = code
            elif isinstance(node, ast.ClassDef):
                current = getattr(scope, node.name)
                need(isinstance(current, type) and current.__module__ == "__main__",
                     "unchanged real public argument classes retain original writer module names")
                check(node.body, current, prefix + node.name + ".")
    check(ast.parse(raw, filename=filename).body, module)
    need(PARENT.read_bytes() == raw, "complete original observer source unchanged after receiving load")
    proof = dict(schema="heptatorch.public-layout-memory-format.complete-observer-source.v1",
        original=dict(path=filename, **identity(raw)), received=identity(derived),
        edits=[dict(before=before.decode(), after=after.decode(), count=1, offset=at)],
        whole_source_inverse=True, complete_actual_declared_callables=declared,
        all19_original_function_fields_and_nested_constant_bits_unchanged=True,
        original_function_code_lines_unchanged=True,
        original_reference_main_executed=False, actual_Torch_executed=False,
        reference_expected_outcomes_loaded=False)
    return module, proof


def environment(namespace, dtype_namespace, original_cases):
    # The old, independently native-backed dtype module supplies the sole
    # foreign dtype argument. The empty tuple is an internal isinstance sentinel:
    # no Tensor exists in the selected object domain and no Tensor API is added
    # to the public private namespace.
    class ForeignObservationTypes:
        Tensor = ()
        def __getattr__(self, name):
            return getattr(dtype_namespace, name)
    dtypes = dict(value_types=dict(layout=namespace.layout, memory_format=namespace.memory_format),
                  by_id={}, objects=[], torch=ForeignObservationTypes(),
                  bindings=[getattr(namespace, row["name"]) for row in original_cases.BINDINGS])
    need(all(type(value) is dtypes["value_types"][row["family"]]
             for row, value in zip(original_cases.BINDINGS, dtypes["bindings"])),
         "every original public binding request resolves to an actual native-backed object")
    return dtypes
