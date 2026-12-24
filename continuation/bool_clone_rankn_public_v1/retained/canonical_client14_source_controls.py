"""Whole current-client imports and finite protocol routing SOURCE controls."""
import ast
import contextlib
import hashlib
import importlib
import importlib.abc
import importlib.util
import operator
from pathlib import Path
import sys
import threading
import types
import weakref

BEFORE = {
    "heptatorch/_tensor.py": {
        "blob_sha": "e5272c57fc18cf36300cf7fdf36ac16bec2ce21e",
        "bytes": 103233,
        "sha256": "23f8b9ed69f3e12f32bff8ca38efbd78cafa627eed96f7a4c634f725cc06a4bc"
    },
    "heptatorch/_functional_binary.py": {
        "blob_sha": "2f8491c7ff50c95b9c72cb616f1e50ba0edd7315",
        "bytes": 7133,
        "sha256": "794827aa111fa932f48210f18fb82828744ff52bfbee166db720e64ce52136ff"
    },
    "heptatorch/_functional_ops.py": {
        "blob_sha": "7ba5b7a996b68b5ddee5dfc71e6d57abe01f56ee",
        "bytes": 2265,
        "sha256": "fef6bbed2d2817d3fe29ce49a82a3bc33b4c364055e0dd6787e2bb3eb88728ea"
    },
    "heptatorch/__init__.py": {
        "blob_sha": "3869801170b1f795bfb965ff277dc6f875cd4ed6",
        "bytes": 2408,
        "sha256": "e3812278e769d9ab10d5a5d570511b94330a9ba78e0efba4d875741c53ff436f"
    },
    "heptatorch/_functional.py": {
        "blob_sha": "df7f870f28cce8ab072b0f9da2e503a61827a28f",
        "bytes": 26059,
        "sha256": "c6ca8c4d77a85b2c25e63ce3e6a2c2a436018ef449dc3f51c217b93aa7b2b808"
    },
    "heptatorch/_functional_complex.py": {
        "blob_sha": "42bd25fe42a686ba0227b9e52d700283e67512b7",
        "bytes": 268,
        "sha256": "141cab0e1b1f09ceb769799a5b657f6a6dfeb7129cc03b1d5f6be1bb7cd08a2f"
    },
    "heptatorch/_functional_partition.py": {
        "blob_sha": "11bb36134d9affab334c7e3965add88bfba4702d",
        "bytes": 9086,
        "sha256": "82dd31e3dc809bdf850c2fa2c068d69524dea30de64918298892dea4faf1f688"
    },
    "heptatorch/_functional_selection.py": {
        "blob_sha": "ea4df2b900530e54069ed24039d9c033a3487f68",
        "bytes": 733,
        "sha256": "726327a975ff739ccd626ef21db7e2fed00875458aa826d0c142dcc033fd36fa"
    },
    "heptatorch/_grad_mode.py": {
        "blob_sha": "a6002b6d68be32c868acb140fa27bcf0741aa4a4",
        "bytes": 3980,
        "sha256": "a6b2d39e51dfad1d04844347614403da054426099fa3cdfcfed260ce718d0dbc"
    },
    "heptatorch/_hooks.py": {
        "blob_sha": "8dfe4a180fe653e78dff0f0116c9e2231dbb0f64",
        "bytes": 1834,
        "sha256": "65fe58f96d94f2206e3818a75070ff173ad56c7c685be870444c721db203e6b4"
    },
    "heptatorch/_native.py": {
        "blob_sha": "bd3466576dd1a9c21560a59b6b921038dee86747",
        "bytes": 18703,
        "sha256": "ce15c2ea99a847073e6b3d9cc8e65c1daee95043403c83298591c3149ea00b2b"
    },
    "heptatorch/_rankn.py": {
        "blob_sha": "e1a7fbc761c086da0efb90b0f6531c35bb1de1c6",
        "bytes": 6554,
        "sha256": "4de2c21e65e7da1b2250c93378e7f784a6f8419cf447d48e17e8e6f2865ff158"
    },
    "heptatorch/nn.py": {
        "blob_sha": "0be2614fd937a8e7e8a0db0b4f0607d44687d975",
        "bytes": 66100,
        "sha256": "d122cd65a82c3768fa5ed08bb90af889934dd70cb68de7fe58fb163c1d17e34d"
    },
    "heptatorch/optim.py": {
        "blob_sha": "5c777e5190e4a192703359b38607cef0645eccf2",
        "bytes": 20596,
        "sha256": "18e07fed7172cd4596c1025eb478b6fbf32e48ecadd9ee3ee485953c7e45f81e"
    }
}
AFTER = {
    "heptatorch/_tensor.py": {
        "blob_sha": "81c744bf4ad43422c268e2aa157a69bae0c9a28b",
        "bytes": 106952,
        "sha256": "e2589016c51720878b49ab15b4e165953c8549a61f542fc4495f8b2135c2417b"
    },
    "heptatorch/_functional_binary.py": {
        "blob_sha": "2de0e92ebdad8671a9a6223b78dcfad4102f6108",
        "bytes": 9165,
        "sha256": "27c1b93313826227ffaac6add8580229c21c94ce636db70cc1fcaa026df569ac"
    },
    "heptatorch/_functional_ops.py": {
        "blob_sha": "7ba5b7a996b68b5ddee5dfc71e6d57abe01f56ee",
        "bytes": 2265,
        "sha256": "fef6bbed2d2817d3fe29ce49a82a3bc33b4c364055e0dd6787e2bb3eb88728ea"
    },
    "heptatorch/__init__.py": {
        "blob_sha": "e28201ea72ef226c7c9c38fe3d864e850e060c32",
        "bytes": 2713,
        "sha256": "9abbdc3bf22ce3083cae80fe4e4f3846497dbaab17655a14d6f8446065440232"
    },
    "heptatorch/_functional.py": {
        "blob_sha": "df7f870f28cce8ab072b0f9da2e503a61827a28f",
        "bytes": 26059,
        "sha256": "c6ca8c4d77a85b2c25e63ce3e6a2c2a436018ef449dc3f51c217b93aa7b2b808"
    },
    "heptatorch/_functional_complex.py": {
        "blob_sha": "42bd25fe42a686ba0227b9e52d700283e67512b7",
        "bytes": 268,
        "sha256": "141cab0e1b1f09ceb769799a5b657f6a6dfeb7129cc03b1d5f6be1bb7cd08a2f"
    },
    "heptatorch/_functional_partition.py": {
        "blob_sha": "11bb36134d9affab334c7e3965add88bfba4702d",
        "bytes": 9086,
        "sha256": "82dd31e3dc809bdf850c2fa2c068d69524dea30de64918298892dea4faf1f688"
    },
    "heptatorch/_functional_selection.py": {
        "blob_sha": "ea4df2b900530e54069ed24039d9c033a3487f68",
        "bytes": 733,
        "sha256": "726327a975ff739ccd626ef21db7e2fed00875458aa826d0c142dcc033fd36fa"
    },
    "heptatorch/_grad_mode.py": {
        "blob_sha": "a6002b6d68be32c868acb140fa27bcf0741aa4a4",
        "bytes": 3980,
        "sha256": "a6b2d39e51dfad1d04844347614403da054426099fa3cdfcfed260ce718d0dbc"
    },
    "heptatorch/_hooks.py": {
        "blob_sha": "8dfe4a180fe653e78dff0f0116c9e2231dbb0f64",
        "bytes": 1834,
        "sha256": "65fe58f96d94f2206e3818a75070ff173ad56c7c685be870444c721db203e6b4"
    },
    "heptatorch/_native.py": {
        "blob_sha": "bd3466576dd1a9c21560a59b6b921038dee86747",
        "bytes": 18703,
        "sha256": "ce15c2ea99a847073e6b3d9cc8e65c1daee95043403c83298591c3149ea00b2b"
    },
    "heptatorch/_rankn.py": {
        "blob_sha": "e1a7fbc761c086da0efb90b0f6531c35bb1de1c6",
        "bytes": 6554,
        "sha256": "4de2c21e65e7da1b2250c93378e7f784a6f8419cf447d48e17e8e6f2865ff158"
    },
    "heptatorch/nn.py": {
        "blob_sha": "0be2614fd937a8e7e8a0db0b4f0607d44687d975",
        "bytes": 66100,
        "sha256": "d122cd65a82c3768fa5ed08bb90af889934dd70cb68de7fe58fb163c1d17e34d"
    },
    "heptatorch/optim.py": {
        "blob_sha": "5c777e5190e4a192703359b38607cef0645eccf2",
        "bytes": 20596,
        "sha256": "18e07fed7172cd4596c1025eb478b6fbf32e48ecadd9ee3ee485953c7e45f81e"
    }
}
OPERATIONS = [
    ("bitwise_and", 158, 1, "and"),
    ("bitwise_or", 158, 2, "or"),
    ("bitwise_xor", 158, 3, "xor"),
    ("bitwise_left_shift", 158, 4, "lshift"),
    ("bitwise_right_shift", 158, 5, "rshift"),
    ("floor_divide", 150, 4, "floordiv"),
    ("remainder", 150, 5, "mod"),
    ("fmod", 150, 6, None),
]
OPERATOR = {"and": operator.and_, "or": operator.or_, "xor": operator.xor,
            "lshift": operator.lshift, "rshift": operator.rshift,
            "floordiv": operator.floordiv, "mod": operator.mod}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def verify_imported_client_modules(mapping, package, package_name):
    """Require all fourteen source modules and the one original nn alias."""
    need(type(mapping) is dict and len(mapping) == 14,
         "exact complete client14 canonical module mapping")
    expected = {package_name if path == "heptatorch/__init__.py"
                else package_name + "." + path[len("heptatorch/"):-3].replace("/", ".")
                for path in AFTER}
    need(set(mapping) == expected, "exactly all14 declared canonical module names")
    alias = package_name + ".nn.functional"
    loaded = {name for name in sys.modules
              if name == package_name or name.startswith(package_name + ".")}
    need(loaded - {alias} == expected,
         "exactly all14 client modules imported")
    modules = {name: sys.modules[name] for name in expected}
    need(all(type(module) is types.ModuleType and module.__name__ == name
             for name, module in modules.items())
         and len({id(module) for module in modules.values()}) == 14,
         "fourteen distinct canonical source module objects")
    need(modules[package_name] is package
         and package.nn is modules[package_name + ".nn"]
         and alias in loaded
         and sys.modules[alias] is modules[package_name + "._functional"]
         and package.nn.functional is modules[package_name + "._functional"],
         "only original nn.functional alias bound to the canonical functional module")
    need(loaded == expected | {alias},
         "exact canonical module and original alias registry")
    return dict(canonical_modules=sorted(expected), aliases={
        alias: package_name + "._functional"}, canonical_module_count=14,
        alias_count=1, registry_name_count=15)


@contextlib.contextmanager
def import_client(raw14, root, package_name):
    """Import all original package bytes under an isolated package identity."""
    need(type(raw14) is dict and set(raw14) == set(AFTER), "exact complete client14 roster")
    need(package_name.isidentifier() and not any(
        key == package_name or key.startswith(package_name + ".") for key in sys.modules),
        "fresh isolated client package identity")
    mapping = {}
    for path, raw in raw14.items():
        need(type(raw) is bytes, "complete byte source")
        leaf = path[len("heptatorch/"):-3].replace("/", ".")
        name = package_name if leaf == "__init__" else package_name + "." + leaf
        mapping[name] = (path, raw, leaf == "__init__")
    class Loader(importlib.abc.MetaPathFinder, importlib.abc.Loader):
        def find_spec(self, fullname, path=None, target=None):
            if fullname not in mapping:
                if fullname.startswith(package_name + "."):
                    raise ImportError("undeclared client source " + fullname)
                return None
            filename, raw, package = mapping[fullname]
            return importlib.util.spec_from_loader(fullname, self, is_package=package)
        def create_module(self, spec):
            return None
        def exec_module(self, module):
            path, raw, package = mapping[module.__name__]
            module.__file__ = str(Path(root) / path)
            if package:
                module.__path__ = [str(Path(root) / "heptatorch")]
            exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    loader = Loader()
    sys.meta_path.insert(0, loader)
    try:
        package = importlib.import_module(package_name)
        for name in mapping:
            importlib.import_module(name)
        verify_imported_client_modules(mapping, package, package_name)
        yield package
    finally:
        sys.meta_path.remove(loader)
        for name in tuple(sys.modules):
            if name == package_name or name.startswith(package_name + "."):
                del sys.modules[name]


def existing_bodies(raw14):
    result = {}
    for path, raw in raw14.items():
        tree = ast.parse(raw, filename=path)
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                key = (path, node.name)
                need(key not in result, "unique original top-level callable")
                result[key] = ast.dump(node, include_attributes=False)
            elif isinstance(node, ast.ClassDef):
                for child in node.body:
                    if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        # Property getter/setter pairs have the same Python name.
                        suffix = tuple(ast.dump(d, include_attributes=False) for d in child.decorator_list)
                        key = (path, node.name, child.name, suffix)
                        need(key not in result, "unique complete decorated method")
                        result[key] = ast.dump(child, include_attributes=False)
    return result


def exercise_routes(raw14, tag):
    records = []
    with import_client(raw14, "/source-only-client14", tag) as package:
        for name, opcode, action, symbol in OPERATIONS:
            need(name in package.__all__ and callable(getattr(package, name, None)),
                 "public function and export " + name)
            need(callable(getattr(package.Tensor, name, None)), "public method " + name)
        meta = {}
        class Native:
            closed = False
            def __init__(self):
                self.commands = []
                self.next_handle = (1 << 32) | (1 << 24) | 32
                self.failure = None
            def command(self, opcode, *fields):
                self.commands.append((opcode, *fields))
                if self.failure is not None:
                    error, self.failure = self.failure, None
                    raise error
                self.next_handle += 1
                return package.Response(opcode, self.next_handle, b"")
        def session():
            value = package.TensorSession.__new__(package.TensorSession)
            value.native = Native()
            value._gate = threading.RLock()
            value._tensors = weakref.WeakValueDictionary()
            value._grad_nodes = weakref.WeakValueDictionary()
            value._requires_partial_backward = False
            return value
        first, second = session(), session()
        def operand(owner, slot, dtype=None, grad=False):
            value = owner._wrap(package.Response(0, (1 << 32) | (1 << 24) | slot, b""))
            meta[(id(owner), value._handle)] = types.SimpleNamespace(
                dtype=package.int64 if dtype is None else dtype, requires_grad=grad)
            return value
        def metadata(value):
            return meta[(id(value._session), value._handle)]
        package.Tensor.metadata = metadata
        left, right, foreign = operand(first, 1), operand(first, 2), operand(second, 1)
        need(left is not right and left._session is right._session, "distinct SOURCE fixture handles")
        def success(label, call, expected):
            first.native.commands.clear()
            result = call()
            need(first.native.commands == [expected], "one exact native command " + label)
            need(isinstance(result, package.Tensor) and result._session is first and result._rankn
                 and result._handle not in (left._handle, right._handle),
                 "native result wrapped as independent rank-N handle " + label)
            records.append(dict(case=label, commands=[list(expected)], kind="exact-route"))
            return result
        def rejection(label, call, kind, expected_commands=(), exact=None):
            first.native.commands.clear()
            try:
                call()
            except BaseException as error:
                need(type(error) is kind and (exact is None or error is exact),
                     "exact SOURCE refusal class/identity " + label)
            else:
                raise ValueError("missing SOURCE refusal " + label)
            need(first.native.commands == list(expected_commands), "SOURCE refusal command extent " + label)
            records.append(dict(case=label, commands=[list(item) for item in expected_commands],
                                kind="refusal", error_type=kind.__name__))
        for name, opcode, action, symbol in OPERATIONS:
            expected = (opcode, 1, action, left._handle, right._handle)
            function = getattr(package, name)
            success(name + "-function", lambda: function(left, right), expected)
            success(name + "-method", lambda: getattr(left, name)(right), expected)
            if symbol is not None:
                success(name + "-operator", lambda: OPERATOR[symbol](left, right), expected)
                success(name + "-reflected-method",
                        lambda: getattr(right, "__r" + symbol + "__")(left), expected)
            success(name + "-same-handle", lambda: function(left, left),
                    (opcode, 1, action, left._handle, left._handle))
            rejection(name + "-foreign-session", lambda: function(left, foreign), ValueError)
            for side, operand_value in (("left", left), ("right", right)):
                key = (id(first), operand_value._handle)
                original_meta = meta[key]
                for dtype in (package.float32, package.float64, package.bool,
                              package.complex64, package.complex128):
                    meta[key] = types.SimpleNamespace(dtype=dtype, requires_grad=False)
                    rejection(name + "-" + side + "-dtype-" + dtype.name,
                              lambda: function(left, right), NotImplementedError)
                meta[key] = types.SimpleNamespace(dtype=package.int64, requires_grad=True)
                rejection(name + "-" + side + "-requires-grad",
                          lambda: function(left, right), NotImplementedError)
                meta[key] = original_meta
                operand_value._released = True
                rejection(name + "-" + side + "-released",
                          lambda: function(left, right), package.ProtocolError)
                operand_value._released = False
            first.native.closed = True
            rejection(name + "-closed-session", lambda: function(left, right), package.ProtocolError)
            first.native.closed = False
            rejection(name + "-non-tensor-input", lambda: function(1, right), TypeError)
            rejection(name + "-out-not-exposed", lambda: function(left, right, out=left), TypeError)
            for number, scalar in enumerate((0, -1, True, 1.5, complex(1, 2))):
                rejection(name + "-function-scalar-" + str(number),
                          lambda: function(left, scalar), TypeError)
                rejection(name + "-method-scalar-" + str(number),
                          lambda: getattr(left, name)(scalar), TypeError)
                if symbol is not None:
                    rejection(name + "-operator-scalar-" + str(number),
                              lambda: OPERATOR[symbol](left, scalar), TypeError)
                    rejection(name + "-reverse-scalar-" + str(number),
                              lambda: OPERATOR[symbol](scalar, right), TypeError)
            for status in (1, 2, 3, 7):
                error = package.NativeError(status)
                first.native.failure = error
                rejection(name + "-native-error-" + str(status),
                          lambda: function(left, right), package.NativeError, (expected,), error)
                success(name + "-after-error-" + str(status),
                        lambda: function(left, right), expected)
        need(len({row["case"] for row in records}) == len(records), "complete unique SOURCE case roster")
        need(len([row for row in records if row["kind"] == "exact-route"]) == 70,
             "all30 method/function/operator routes, eight same-handle and32 continuation controls")
        return dict(status="PASS_PUBLIC_I64_PROTOCOL_ROUTE_SOURCE_CONTROLS",
                    source_only=True, actual_HIA_execution=False, Torch_executed=False,
                    fake_transport_used_only_for_SOURCE=True, public_operations=8,
                    public_functions=8, methods=8, forward_operators=7, reflected_methods=7,
                    successful_route_controls=70, all_controls=len(records), controls=records)


def verify_public_routes(original14, final14):
    need(type(original14) is dict and type(final14) is dict
         and set(original14) == set(final14) == set(BEFORE), "exact original/final complete14")
    for path in BEFORE:
        need(type(original14[path]) is bytes and type(final14[path]) is bytes
             and identity(original14[path]) == BEFORE[path]
             and identity(final14[path]) == AFTER[path], "whole fixed current/final client " + path)
        compile(original14[path], path, "exec", dont_inherit=True, optimize=0)
        compile(final14[path], path, "exec", dont_inherit=True, optimize=0)
    before, after = existing_bodies(original14), existing_bodies(final14)
    need(all(key in after and after[key] == value for key, value in before.items()),
         "all existing top-level functions and methods unchanged as complete AST bodies")
    added = set(after) - set(before)
    expected = {("heptatorch/_functional_binary.py", "_i64_operands")}
    expected.update(("heptatorch/_functional_binary.py", item[0]) for item in OPERATIONS)
    expected.add(("heptatorch/_tensor.py", "Tensor", "_i64_binary", ()))
    for name, opcode, action, symbol in OPERATIONS:
        expected.add(("heptatorch/_tensor.py", "Tensor", name, ()))
        if symbol is not None:
            expected.add(("heptatorch/_tensor.py", "Tensor", "__" + symbol + "__", ()))
            expected.add(("heptatorch/_tensor.py", "Tensor", "__r" + symbol + "__", ()))
    need(added == expected and len(added) == 32, "exact32 added transport callables")
    result = exercise_routes(final14, "hia_i64_public_source_candidate")
    mutations = [
        ("wrong-left-shift-action", "heptatorch/_functional_binary.py",
         "return input._i64_binary(158, 4, other)", "return input._i64_binary(158, 5, other)"),
        ("wrong-and-opcode", "heptatorch/_functional_binary.py",
         "return input._i64_binary(158, 1, other)", "return input._i64_binary(150, 1, other)"),
        ("wrong-reflected-order", "heptatorch/_tensor.py",
         "left, right = (other_handle, handle) if reverse else (handle, other_handle)\n            row = self._session.native.command(opcode, 1, operation, left, right)",
         "left, right = (handle, other_handle) if reverse else (handle, other_handle)\n            row = self._session.native.command(opcode, 1, operation, left, right)"),
        ("removed-left-dtype-admission", "heptatorch/_tensor.py",
         "if (left_meta.dtype is not int64 or right_meta.dtype is not int64",
         "if (False or right_meta.dtype is not int64"),
        ("removed-left-grad-admission", "heptatorch/_tensor.py",
         "or left_meta.requires_grad or right_meta.requires_grad",
         "or False or right_meta.requires_grad"),
        ("incorrect-result-domain", "heptatorch/_tensor.py",
         "row = self._session.native.command(opcode, 1, operation, left, right)\n            return self._session._wrap(row, rankn=True)",
         "row = self._session.native.command(opcode, 1, operation, left, right)\n            return self._session._wrap(row, rankn=False)"),
        ("missing-fmod-export", "heptatorch/__init__.py",
         '    "floor_divide", "remainder", "fmod",',
         '    "floor_divide", "remainder",'),
    ]
    rejected = []
    for number, (label, path, old, new) in enumerate(mutations):
        old, new = old.encode(), new.encode()
        need(final14[path].count(old) == 1, "unique complete mutation site " + label)
        mutant = dict(final14)
        mutant[path] = mutant[path].replace(old, new, 1)
        compile(mutant[path], path, "exec", dont_inherit=True, optimize=0)
        try:
            exercise_routes(mutant, "hia_i64_public_source_mutation_" + str(number))
        except ValueError as error:
            need(str(error), "actual mutation rejection explanation")
            rejected.append(dict(control=label, caught=type(error).__name__, message=str(error)))
        else:
            raise ValueError("SOURCE routing mutation escaped: " + label)
    result.update(all14_compiled=True, existing_complete_callables_unchanged=len(before),
                  added_complete_callables=len(added), targeted_mutations=rejected,
                  all7_targeted_mutations_rejected=len(rejected) == 7,
                  exact_Torch_error_messages_qualified=False,
                  scalar_mixed_dtype_inplace_out_qualified=False,
                  native_numeric_qualification=False)
    return result
