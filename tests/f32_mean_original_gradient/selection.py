"""Select the exact upstream method; retain every original body statement."""
import ast
import copy
import sys
import types
from collections.abc import Sequence
from common import METHOD,require,pin

def selected_nodes(source):
    tree=ast.parse(source);cs=[x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=="TestCommon"]
    require(len(cs)==1,"one original TestCommon");cls=cs[0]
    require(len(cls.bases)==1 and ast.unparse(cls.bases[0])=="TestCase" and not cls.keywords
        and [ast.unparse(x) for x in cls.decorator_list]==["unMarkDynamoStrictTest"],"original class base/marker")
    ms=[x for x in cls.body if isinstance(x,ast.FunctionDef) and x.name==METHOD]
    require(len(ms)==1 and [ast.unparse(x) for x in ms[0].decorator_list]==["_variant_ops(op_db)"],
        "original fixed-device selection")
    m=copy.deepcopy(ms[0]);old=ast.dump(m,include_attributes=False);m.decorator_list=[]
    restored=copy.deepcopy(m);restored.decorator_list=copy.deepcopy(ms[0].decorator_list)
    require(ast.dump(restored,include_attributes=False)==old,"only method selection decorator removed")
    attrs=[copy.deepcopy(x) for x in cls.body if isinstance(x,ast.Assign) and len(x.targets)==1
        and isinstance(x.targets[0],ast.Name) and x.targets[0].id in ("exact_dtype","hw_classification")]
    require({x.targets[0].id:ast.unparse(x.value) for x in attrs}==
        {"exact_dtype":"True","hw_classification":"HardwareClassification.ACCELERATOR"},"original class metadata")
    return cls,m,attrs,{"whole_test_file":pin(source),"original_method_AST":old,
        "body_AST_exactly_original":True,"all_nested_loops_branches_assertions_retained":True,
        "only_method_selection_decorator_removed":True,"method_line":m.lineno,"method_end_line":m.end_lineno}

def reference_class(source,path,torch,cu):
    original,m,attrs,record=selected_nodes(source);cls=copy.deepcopy(original);cls.body=attrs+[m]
    module=ast.fix_missing_locations(ast.Module(body=[cls],type_ignores=[]))
    name="fixed_original_mean_variant_reference"
    require(name not in sys.modules,"fresh selected original-method module")
    selected=types.ModuleType(name);selected.__file__=str(path);ns=selected.__dict__
    ns.update(torch=torch,TestCase=cu.TestCase,HardwareClassification=cu.HardwareClassification,
        unMarkDynamoStrictTest=cu.unMarkDynamoStrictTest,clone_input_helper=cu.clone_input_helper)
    sys.modules[name]=selected
    exec(compile(module,str(path),"exec"),ns);result=ns["TestCommon"]
    require(result.assertEqual is cu.TestCase.assertEqual and result.setUp is cu.TestCase.setUp
        and result.tearDown is cu.TestCase.tearDown and result.exact_dtype is True
        and result.dynamo_strict is False,"unchanged actual original TestCase and metadata")
    return result,record

def native_method(source,path,backend,clone_source):
    _,m,_,record=selected_nodes(source);clone=ast.parse(clone_source)
    require(len(clone.body)==1 and isinstance(clone.body[0],ast.FunctionDef)
        and clone.body[0].name=="clone_input_helper","complete original clone helper")
    ns={"torch":backend,"Sequence":Sequence,"__name__":"explicit_native_mean_variant_transport"}
    exec(compile(ast.fix_missing_locations(ast.Module(body=clone.body+[m],type_ignores=[])),str(path),"exec"),ns)
    return ns[METHOD],record

def original_location(frame,path,sample_ids):
    while frame is not None:
        if frame.f_code.co_filename==str(path) and frame.f_code.co_name in (
            "_test_consistency_helper","_test_inplace_preserve_storage"):
            sample=frame.f_locals.get("sample")
            require(sample is not None and id(sample.input) in sample_ids,"actual original sample identity")
            return {"phase":frame.f_code.co_name,"line":frame.f_lineno,"sample":sample_ids[id(sample.input)]}
        frame=frame.f_back
    return None
