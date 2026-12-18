"""Whole-file reversible route migration for the three existing F64 AD writers.

Only dtype4/requires1 factories use60029. Ordinary97 requests, fixed literals,
all numerical/ownership assertions, cleanup and reference populations remain.
Historical two-case expected-failure diagnostics remain frozen historical code.
No native program or Torch process is executed by this producer.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path

SPECS = {
    "numeric-native":("tests/numeric_predicates/native.py","numeric-native.py",12082,"04a8c9568b25edab6805ce768092dbd7bcd88f69"),
    "literal-cases":("tests/common2699_f64_factory_successor_v1/cases.py","factory-cases.py",2101,"ba0e74e2a26f2ca250d9bb919cc52037d13919bf"),
    "literal-engine":("tests/common2699_f64_factory_successor_v1/engine.py","factory-engine.py",9561,"ddc138c78d13adb08e8694470c8c596c0448a281"),
    "matmul-probe":("tests/combined2806_matmul94_v1/probe.py","matmul-probe.py",12157,"ebe7c6106d941c659b681c3a0febccb5ed8a3f2f"),
}
NEW_FACTORY = b'''
def ad_factory(sample, requires=True, suffix=None):
    """Explicit F64 AD route, retaining every byte of the original payload."""
    packet = factory(sample, requires, suffix)
    if int(requires) != 1:
        return packet
    return packet[:32] + struct.pack("<Q", 60029) + packet[40:]
'''

def need(value,message):
    if not value:
        raise ValueError("explicit F64 fixture route: "+str(message))

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def git(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def once(raw,old,new,label):
    need(raw.count(old)==1,"one complete edit: "+label)
    at=raw.index(old)
    changed=raw[:at]+new+raw[at+len(old):]
    need(changed[:at]+old+changed[at+len(new):]==raw,"whole edit inverse")
    return changed,dict(label=label,offset=at,old=old.decode(),new=new.decode())

def complete_function(raw,name,cls=None):
    tree=ast.parse(raw)
    scope=tree.body
    if cls is not None:
        matches=[x for x in scope if isinstance(x,ast.ClassDef) and x.name==cls]
        need(len(matches)==1,"unique original class");scope=matches[0].body
    matches=[x for x in scope if isinstance(x,ast.FunctionDef) and x.name==name]
    need(len(matches)==1,"unique entire original function "+name)
    node=matches[0]
    return b"".join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])

def derive(kind,raw):
    need(kind in SPECS and type(raw) is bytes,"declared exact source kind")
    relative,filename,size,oid=SPECS[kind]
    need(len(raw)==size and git(raw)==oid,"entire immutable writer basis")
    ast.parse(raw)
    current=raw;edits=[]
    def apply(old,new,label):
        nonlocal current
        current,row=once(current,old,new,label);edits.append(row)
    if kind=="numeric-native":
        apply(b"        cfg=struct.pack('<8Q',len(shape),int(requires),",
              b"        factory_opcode=60029 if dtype==4 and int(requires)==1 else 97\n        cfg=struct.pack('<8Q',len(shape),int(requires),",
              "conditional F64 requires1 only")
        apply(b"packet+=struct.pack('<8Q',97,dtype,96,0,0,0,0,0)+cfg+raw",
              b"packet+=struct.pack('<8Q',factory_opcode,dtype,96,0,0,0,0,0)+cfg+raw",
              "only factory route word")
        apply(b"self.check('literal typed factory response',[r['opcode'] for r in records],[97])",
              b"self.check('literal typed factory response',[r['opcode'] for r in records],[factory_opcode])",
              "same exact one-record opcode equality")
    elif kind=="matmul-probe":
        apply(b'        cfg=struct.pack("<8Q",len(shape),spec["requires"],',
              b'        factory_opcode=60029 if dtype==4 and spec["requires"]==1 else 97\n        cfg=struct.pack("<8Q",len(shape),spec["requires"],',
              "conditional F64 requires1 only")
        apply(b'struct.pack("<8Q",97,dtype,96,0,0,0,0,0)+cfg+raw',
              b'struct.pack("<8Q",factory_opcode,dtype,96,0,0,0,0,0)+cfg+raw',
              "only factory route word")
        apply(b'rows[0]["opcode"]==97,"actual original typed factory"',
              b'rows[0]["opcode"]==factory_opcode,"actual original typed factory"',
              "same exact one-record opcode equality")
    elif kind=="literal-cases":
        need(not any(isinstance(x,ast.FunctionDef) and x.name=="ad_factory" for x in ast.parse(raw).body),"new helper absent")
        current+=NEW_FACTORY
        edits.append(dict(label="append explicit route while preserving entire historical factory",
                          offset=len(raw),old="",new=NEW_FACTORY.decode()))
    else:
        apply(b'cases.factory(sample,suffix=UNKNOWN)',b'cases.ad_factory(sample,suffix=UNKNOWN)',
              "explicit factory prefix rollback route")
        apply(b'n.issue(cases.factory(sample))',b'n.issue(cases.ad_factory(sample))',
              "explicit factory successful route")
        apply(b'n.check("one exact literal factory response",[r["opcode"] for r in records],[97])',
              b'n.check("one exact literal factory response",[r["opcode"] for r in records],[60029])',
              "same exact one-record opcode equality")
    recovered=current
    for row in reversed(edits):
        at=row["offset"];old=row["old"].encode();new=row["new"].encode()
        need(recovered[at:at+len(new)]==new,"inverse whole replacement")
        recovered=recovered[:at]+old+recovered[at+len(new):]
    need(recovered==raw,"entire original file inverse")
    ast.parse(current)
    # These preserve complete original code, not merely numerical-assert counts.
    original_ast=ast.parse(raw);derived_ast=ast.parse(current)
    unchanged=[]
    if kind in ("numeric-native","matmul-probe"):
        original_class=next(x for x in original_ast.body if isinstance(x,ast.ClassDef) and x.name=="Observer")
        for node in original_class.body:
            if isinstance(node,ast.FunctionDef) and node.name!="create":
                need(complete_function(raw,node.name,"Observer")==complete_function(current,node.name,"Observer"),"complete original Observer method")
                unchanged.append("Observer."+node.name)
    for node in original_ast.body:
        if isinstance(node,ast.FunctionDef) and not (kind=="literal-engine" and node.name=="execute"):
            need(complete_function(raw,node.name)==complete_function(current,node.name),"complete unchanged module function")
            unchanged.append(node.name)
    if kind=="literal-engine":
        need(complete_function(raw,"legacy_probe")==complete_function(current,"legacy_probe"),"frozen historical diagnostic retained")
    return current,dict(schema="heptatorch.f64-factory60029.fixture-route-inverse.v1",
        kind=kind,original_relative_path=relative,original_git_sha1=oid,
        original=pin(raw),derived=pin(current),whole_file_inverse=True,edits=edits,
        unchanged_complete_functions=unchanged,
        only_F64_requires1_route_migrated=True,all_other_request_bytes_preserved=True,
        all_numerical_ownership_error_cleanup_assertions_preserved=True,
        exact_response_echo_assertion_changed_with_route=True,
        original_case_populations_not_reduced=True,
        original_legacy_refusal_predicates_unchanged=True,
        historical_two_case_expected_failure_mode_not_relabelled_as_new_acceptance=True,
        native_or_Torch_executed=False,qualification_transferred=False)

def source_paths():
    return [Path(__file__).resolve()]

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--basis",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    rows={};before={}
    for kind,(relative,filename,_,_) in SPECS.items():
        raw=(a.basis/filename).read_bytes();before[filename]=raw
        derived,proof=derive(kind,raw)
        target=a.output/relative;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as f:f.write(derived)
        target.chmod(0o644);need(target.read_bytes()==derived,"complete derived output reread")
        rows[kind]=proof
    need(all((a.basis/n).read_bytes()==b for n,b in before.items()),"all entire basis sources unchanged")
    report=dict(status="PASS_THREE_FACTORY_WRITER_FAMILIES_FOUR_WHOLE_SOURCE_INVERSES_ONLY",
        writer_families=3,derived_source_files=4,proofs=rows,native_or_Torch_executed=False,
        source_route_execution_controls_required=True,reference_numerical_and_native_replay_required=True)
    (a.output/"source-admission.json").write_bytes(encode(report))
    print(json.dumps({k:report[k] for k in ["status","writer_families","derived_source_files","native_or_Torch_executed"]},sort_keys=True),flush=True)

if __name__=="__main__":
    main()
