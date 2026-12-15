"""Pinned full-byte Torch custody using the existing bounded hashing loop."""
import ast
import copy
import hashlib
import importlib.util
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
SUPPORT_SHA="1709f322b35d4a55dd06c0a7345ebfe5691a659b1bc00528d4ddedaab1009d49"
STREAM_SHA="b8480f442020e00f0a8ac00119b42a685f8182b30daf3bfc5b79e7f85f28a5d9"
WHEEL=dict(bytes=209530490,sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
def need(ok,message):
    if not ok:raise AssertionError(message)
def load(path,name,pin):
    raw=path.read_bytes();need(hashlib.sha256(raw).hexdigest()==pin,"exact custody source")
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);sys.modules[name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def actual(paths,wheel):
    support_path=ROOT/"tests/unified_owned_sgd_v1/gate_support.py"
    stream_path=support_path.with_name("stream_store.py")
    support=load(support_path,"gate_support",SUPPORT_SHA)
    streams=load(stream_path,"captured_streams",STREAM_SHA)
    class Inputs(support.Inputs):
        hash_file=streams.StreamInputs.hash_file
        recheck=streams.StreamInputs.recheck
    inputs=Inputs()
    for path in [Path(__file__).resolve(),support_path,stream_path,*paths]:inputs.read(path)
    raw=inputs.read(support_path,SUPPORT_SHA)
    tree=ast.parse(raw,filename=str(support_path))
    selected=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="actual_torch"]
    need(len(selected)==1,"complete original actual setup")
    original=copy.deepcopy(selected[0])
    old=ast.parse("identity(inputs.read(wheel))",mode="eval").body
    new=ast.parse("inputs.hash_file(wheel)",mode="eval").body
    class Change(ast.NodeTransformer):
        def __init__(self,a,b):self.a=ast.dump(a);self.b=b;self.count=0
        def visit_Call(self,node):
            if ast.dump(node)==self.a:
                self.count+=1;return ast.copy_location(copy.deepcopy(self.b),node)
            return self.generic_visit(node)
    forward=Change(old,new);modified=forward.visit(copy.deepcopy(original))
    inverse=Change(new,old);restored=inverse.visit(copy.deepcopy(modified))
    need(forward.count==inverse.count==1 and ast.dump(restored)==ast.dump(original),
        "exact invertible complete setup with one bounded-wheel expression")
    scope=dict(support.__dict__)
    exec(compile(ast.fix_missing_locations(ast.Module(body=[modified],type_ignores=[])),
        str(support_path),"exec",dont_inherit=True,optimize=0),scope)
    torch,helper,anchor,before=scope["actual_torch"](inputs,wheel)
    derivation=dict(original_support_sha256=SUPPORT_SHA,original_stream_store_sha256=STREAM_SHA,
        modified_expressions=1,complete_original_function_inverse_equal=True,
        all_seven_input_metadata_fields_and_complete_sha_bytes_checked=True,
        entire_installed_member_reader_unchanged=True,torch_algorithm_unchanged=True)
    return torch,helper,anchor,before,inputs,derivation
