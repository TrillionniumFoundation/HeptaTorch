"""Select one complete original method; do not change any assertion or factory call."""
import ast
import copy
import sys
import types
from common import METHOD, require, pin

def selected_nodes(source):
    tree = ast.parse(source)
    classes = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "TestAutograd"]
    require(len(classes) == 1, "one original TestAutograd class")
    cls = classes[0]
    require([ast.unparse(n) for n in cls.bases] == ["TestCase"] and not cls.keywords
            and cls.decorator_list == [], "original class base and decorators")
    methods = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == METHOD]
    teardown = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "tearDown"]
    require(len(methods) == len(teardown) == 1 and not methods[0].decorator_list, "whole original method and teardown")
    method = copy.deepcopy(methods[0])
    require(ast.unparse(method.args) == "self", "original method has no new test parameters")
    attrs = [copy.deepcopy(n) for n in cls.body if isinstance(n, ast.Assign)
             and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
             and n.targets[0].id == "hw_classification"]
    require(len(attrs) == 1 and ast.unparse(attrs[0].value) == "HardwareClassification.GENERIC",
            "original generic hardware metadata")
    assertions = sorted([n for n in ast.walk(method) if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name)
        and n.func.value.id == "self" and n.func.attr.startswith("assert")], key=lambda n: n.lineno)
    factories = sorted([n for n in ast.walk(method) if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name)
        and n.func.value.id == "torch" and n.func.attr == "randn"], key=lambda n: n.lineno)
    require(len(assertions) == 9 and len(factories) == 2, "whole nine assertions and both original draws")
    for n in factories:
        require([ast.literal_eval(x) for x in n.args] == [5, 5]
                and [(x.arg, ast.literal_eval(x.value)) for x in n.keywords] == [("requires_grad", True)],
                "unchanged original factory arguments")
    return cls, method, copy.deepcopy(teardown[0]), attrs, {
        "whole_test_file": pin(source),
        "whole_method_AST": ast.dump(method, include_attributes=False),
        "whole_teardown_AST": ast.dump(teardown[0], include_attributes=False),
        "assertion_lines": [n.lineno for n in assertions],
        "assertion_names": [n.func.attr for n in assertions],
        "factory_lines": [n.lineno for n in factories],
        "add_lines": [n.lineno for n in ast.walk(method) if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Add)],
        "method_and_decorators_exactly_original": True,
        "no_original_statement_or_parameter_changed": True,
    }

def reference_class(source, path, torch, cu):
    original, method, teardown, attrs, record = selected_nodes(source)
    selected = copy.deepcopy(original)
    selected.body = attrs + [method, teardown]
    module = ast.fix_missing_locations(ast.Module(body=[selected], type_ignores=[]))
    name = "fixed_original_next_functions_reference"
    require(name not in sys.modules, "fresh original selected class")
    item = types.ModuleType(name)
    item.__file__ = str(path)
    item.__dict__.update(torch=torch, TestCase=cu.TestCase, HardwareClassification=cu.HardwareClassification)
    sys.modules[name] = item
    exec(compile(module, str(path), "exec"), item.__dict__)
    cls = item.__dict__["TestAutograd"]
    require(cls.__bases__ == (cu.TestCase,) and cls.assertEqual is cu.TestCase.assertEqual
            and cls.setUp is cu.TestCase.setUp, "actual original TestCase and setup")
    return cls, record

def native_method(source, path, backend):
    _, method, _, _, record = selected_nodes(source)
    namespace = {"torch": backend, "__name__": "explicit_native_next_functions_transport"}
    exec(compile(ast.fix_missing_locations(ast.Module(body=[method], type_ignores=[])),
                 str(path), "exec"), namespace)
    return namespace[METHOD], record

def direct_original_location(frame, path):
    return frame is not None and frame.f_code.co_filename == str(path) and frame.f_code.co_name == METHOD
