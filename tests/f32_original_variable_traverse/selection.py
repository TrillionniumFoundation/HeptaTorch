"""Select the entire original nested-cycle method, including its original GC call."""
import ast
import copy
import gc
import sys
import types
from common import METHOD, require, pin
HELPER = "get_out_and_unrefed_cycle"

def selected_nodes(source):
    tree = ast.parse(source)
    classes = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "TestAutograd"]
    require(len(classes) == 1, "one original TestAutograd class")
    cls = classes[0]
    require([ast.unparse(n) for n in cls.bases] == ["TestCase"] and not cls.keywords
            and cls.decorator_list == [], "original class base and decorators")
    methods = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == METHOD]
    teardown = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "tearDown"]
    require(len(methods) == len(teardown) == 1 and not methods[0].decorator_list,
            "whole original method and teardown")
    method = copy.deepcopy(methods[0])
    require(ast.unparse(method.args) == "self", "no new test parameters")
    attrs = [copy.deepcopy(n) for n in cls.body if isinstance(n, ast.Assign)
             and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
             and n.targets[0].id == "hw_classification"]
    require(len(attrs) == 1 and ast.unparse(attrs[0].value) == "HardwareClassification.GENERIC",
            "original class hardware metadata")
    nested = [n for n in ast.walk(method) if isinstance(n, ast.FunctionDef) and n is not method]
    require(len(nested) == 1 and nested[0].name == HELPER and not nested[0].decorator_list
            and ast.unparse(nested[0].args) == "", "complete original nested cycle function")
    calls = [n for n in ast.walk(method) if isinstance(n, ast.Call)]
    assertions = [n for n in calls if isinstance(n.func, ast.Attribute)
                  and isinstance(n.func.value, ast.Name) and n.func.value.id == "self"
                  and n.func.attr.startswith("assert")]
    factories = sorted([n for n in calls if isinstance(n.func, ast.Attribute)
                        and isinstance(n.func.value, ast.Name) and n.func.value.id == "torch"
                        and n.func.attr == "randn"], key=lambda n:n.lineno)
    require(not assertions and len(factories) == 2, "original method has no self.assert and two draws")
    require(ast.unparse(factories[0]) == "torch.randn(10, requires_grad=True)"
            and ast.unparse(factories[1]) == "torch.randn(out.size())", "unchanged original factory calls")
    operations = sorted([n for n in calls if isinstance(n.func, ast.Attribute)
                         and n.func.attr in ("view", "collect", "backward")], key=lambda n:n.lineno)
    require([ast.unparse(n) for n in operations] ==
            ["inp.view(10, 1)", "tmp.view(10)", "gc.collect()", "out.backward(torch.randn(out.size()))"],
            "two complete views, actual GC and downstream backward")
    return cls, method, copy.deepcopy(teardown[0]), attrs, {
        "whole_test_file":pin(source),
        "whole_method_AST":ast.dump(method, include_attributes=False),
        "whole_teardown_AST":ast.dump(teardown[0], include_attributes=False),
        "assertion_lines":[], "assertion_names":[],
        "factory_lines":[n.lineno for n in factories],
        "operation_locations":[{"line":n.lineno, "operation":("gc.collect" if n.func.attr=="collect" else n.func.attr)}
                               for n in operations],
        "original_nested_cycle_function":HELPER,
        "method_and_decorators_exactly_original":True,
        "no_original_statement_or_parameter_changed":True,
    }

def reference_class(source, path, torch, cu):
    original, method, teardown, attrs, record = selected_nodes(source)
    selected = copy.deepcopy(original)
    selected.body = attrs + [method, teardown]
    module = ast.fix_missing_locations(ast.Module(body=[selected], type_ignores=[]))
    name = "fixed_original_variable_traverse_reference"
    require(name not in sys.modules, "fresh selected original class")
    item = types.ModuleType(name)
    item.__file__ = str(path)
    item.__dict__.update(torch=torch, gc=gc, TestCase=cu.TestCase,
                         HardwareClassification=cu.HardwareClassification)
    sys.modules[name] = item
    exec(compile(module, str(path), "exec"), item.__dict__)
    cls = item.__dict__["TestAutograd"]
    require(cls.__bases__ == (cu.TestCase,) and cls.assertEqual is cu.TestCase.assertEqual
            and cls.setUp is cu.TestCase.setUp, "actual original TestCase and setup")
    return cls, record

def native_method(source, path, backend):
    _, method, _, _, record = selected_nodes(source)
    namespace = {"torch":backend, "gc":gc, "__name__":"explicit_native_variable_traverse_transport"}
    exec(compile(ast.fix_missing_locations(ast.Module(body=[method], type_ignores=[])),
                 str(path), "exec"), namespace)
    return namespace[METHOD], record

def direct_original_location(frame, path):
    return (frame is not None and frame.f_code.co_filename == str(path)
            and frame.f_code.co_name in (METHOD, HELPER))
