"""Retain two exact original status5 factory predicates as explicit historical failures."""
import ast
import json
import math
import struct
import textwrap
from types import SimpleNamespace
import binding
import cases

PREDICATES = {
    "one-negative-zero": "tests/f64_view/native.py",
    "positive-negative-zero": "tests/f64_view/legacy_successors.py",
}

def fixed(relative):
    lock=json.loads((binding.HERE/"source-lock.json").read_bytes())
    raw=(binding.ROOT/relative).read_bytes()
    binding.need(binding.bytes_identity(raw)==lock["fixed_sources"][relative], "complete unchanged original refusal source")
    return raw.decode()

def function(source,name):
    rows=source.splitlines(keepends=True)
    nodes=[n for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name]
    binding.need(len(nodes)==1, "unique whole original function "+name)
    n=nodes[0]
    return "".join(rows[n.lineno-1:n.end_lineno])

def build():
    original=fixed(PREDICATES["one-negative-zero"])
    whole=function(original,"packet_controls")
    rows=whole.splitlines(keepends=True)
    body=ast.parse(whole).body[0]
    helper=next(n for n in body.body if isinstance(n,ast.FunctionDef) and n.name=="refused")
    helper_text="".join(rows[helper.lineno-1:helper.end_lineno])
    start=next(i for i,line in enumerate(rows) if line=="    cfg = struct.pack('<8Q', 1, 1, 2, 0, 0, 0, 160, 16)\n")
    selected="".join(rows[start:start+3])
    binding.need(selected.endswith("            5, 'original public F64 requires-grad refusal retained')\n"),
                 "whole original public F64 status5 predicate")
    raw_function=function(fixed("tests/f64_view/cases.py"),"raw_input")
    first="def retained_original_factory_refusal(n, spec):\n    controls = 0\n"+helper_text+selected
    scope=dict(struct=struct,math=math,MASK=(1<<64)-1)
    exec(compile(raw_function+"\n"+first,"<complete-original-f64-factory-fragments>","exec"),scope)

    old=fixed(PREDICATES["positive-negative-zero"])
    oldrows=old.splitlines(keepends=True)
    begin=next(i for i,line in enumerate(oldrows)
               if line=="        cfg = struct.pack('<8Q', 1, 1, 2, 0, 0, 0, 160, 16)\n")
    second_text="".join(oldrows[begin:begin+6])
    binding.need(second_text.endswith("        n.check(name + '/no-records', records, [])\n")
                 and "n.check(name + '/status', status, 5)" in second_text,
                 "whole exact original public192 factory request and refusal")
    second=(
        "def retained_scope_factory_refusal(n, wire):\n"+
        textwrap.indent(textwrap.dedent(second_text),"    "))
    scope2=dict(struct=struct)
    exec(compile(second,"<complete-original-public192-factory-fragments>","exec"),scope2)
    proofs={}
    for key,relative,fragment,whole_text in (
        ("one-negative-zero",PREDICATES["one-negative-zero"],helper_text+selected,whole),
        ("positive-negative-zero",PREDICATES["positive-negative-zero"],second_text,old)):
        proofs[key]=dict(original_path=relative, original_source=binding.bytes_identity(fixed(relative).encode()),
            complete_original_fragment=fragment, original_fragment=binding.bytes_identity(fragment.encode()),
            containing_source=binding.bytes_identity(whole_text.encode()), expected_native_status=5,
            expected_empty_records=True, original_predicate_changed=False,
            whole_historical_group_executed=False)
    def first_run(n):
        spec={"base":{"shape":[2],"words":[0x3ff0000000000000,0x8000000000000000]}}
        return scope["retained_original_factory_refusal"](n,spec)
    def second_run(n):
        class OriginalIssueInterface:
            def __init__(self): self.check=n.check
            def issue(self,commands,label): return n.issue(n.wire.packet(commands))
        return scope2["retained_scope_factory_refusal"](OriginalIssueInterface(),n.wire)
    return {"one-negative-zero":first_run,"positive-negative-zero":second_run},proofs

def source_check(wire):
    functions,proofs=build()
    for sample in cases.cases()[::2]:
        seen=[]
        class Recorder:
            def __init__(self): self.wire=wire
            def issue(self,request):
                seen.append(request)
                return 5,[],None,None
            def check(self,label,actual,expected): binding.need(actual==expected,label)
        functions[sample["packet"]](Recorder())
        binding.need(len(seen)==1 and seen[0]==cases.factory(sample),
                     "byte-for-byte original packet with unchanged old status5 check")
        proofs[sample["packet"]].update(request_bytes=len(seen[0]),request_sha256=binding.sha(seen[0]),
            request_hex=seen[0].hex(), source_only_recording_fixture=True,
            native_executed_in_source_check=False)
    return proofs
