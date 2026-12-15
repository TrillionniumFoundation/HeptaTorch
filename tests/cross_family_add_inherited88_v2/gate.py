#!/usr/bin/env python3
"""Explicit whole-source221 derivation for the distinct frozen mixed88 scope."""
import hashlib,types
from pathlib import Path
import support
HERE=Path(__file__).resolve().parent
ORIGINAL_SHA="6dcf557df0225bf24b45bfab1b2981d1b0d7bc212ebfc47f983b13dea639bb73"
SCOPE_SHA="a53e12ac4226afcb4e87d6143a0e7d587574afeea614ccc272c42b3870ed6786"
need=support.need
def part(text,name):
    start=text.index("def "+name+"(");end=text.find("\ndef ",start+1)
    return text[start:len(text)if end<0 else end+1]
def derive():
    path=HERE/"frozen/gate221.py";raw=path.read_bytes();scope=(HERE/"scope.py").read_bytes()
    need(support.sha(raw)==ORIGINAL_SHA and support.sha(scope)==SCOPE_SHA,"whole frozen physical gate and explicit mixed scope")
    original=raw.decode();changes=[];derived=original
    def replace(before,after,count=1):
        nonlocal derived
        need(derived.count(before)==count,"complete exact declared adaptation context")
        cursor=0
        for _ in range(count):
            at=derived.index(before,cursor);changes.append((at,before,after))
            derived=derived[:at]+after+derived[at+len(before):];cursor=at+len(after)
    replace(part(derived,"all_owned"),part(scope.decode(),"all_owned"))
    replace(part(derived,"execute_case"),part(scope.decode(),"execute_case"))
    setup=part(derived,"setup");new=setup
    edits=[
      ('state=dict(base=base,views=[]','state=dict(spec=spec,base=base,views=[]'),
      ('parent="base"if i==0 else"v"+str(i-1)','parent="base"if g["parent"]<0 else"v"+str(g["parent"])'),
      ('create=(221,1,7,public[parent]','create=(2300,1,11 if g["family"]==217 else 7,public[parent]'),
      ('    if len(spec["views"])==64:controls.append(("depth65",copy.deepcopy(spec["views"][-1])))\n',
       '    if spec["topology"]=="alternating8":\n        for family in(217,220):\n            g=copy.deepcopy(spec["views"][-1]);g["family"]=family;controls.append(("depth9-"+str(family),g))\n'),
      ('        raw=f.native.geometry(view_constructor(spec,g));run.call(((221,1,7,root,run.wire.Payload(raw),len(raw),0,0),),label="bounded-create-refusal-"+name,error=7)\n',
       '        before=run.owner("bounded-create-before-"+name,True)\n        raw=f.native.geometry(view_constructor(spec,g));run.call(((2300,1,11 if g.get("family",220)==217 else 7,root,run.wire.Payload(raw),len(raw),0,0),),label="bounded-create-refusal-"+name,error=7)\n        need(run.owner("bounded-create-after-"+name,True)==before,"whole Owner rollback for every bounded constructor refusal")\n')]
    for before,after in edits:
        need(new.count(before)==1,"whole original construction context");new=new.replace(before,after,1)
    inverse=new
    for before,after in reversed(edits):
        need(inverse.count(after)==1,"whole construction inverse context");inverse=inverse.replace(after,before,1)
    need(inverse==setup,"complete setup body inverse")
    replace(setup,new)
    replace('"observer221.py"','"observer223.py"')
    for before,after in (("(221,","(2300,"),("op=221 if","op=2300 if"),("if op==221 else","if op==2300 else")):
        count=derived.count(before);need(count>0,"actual protocol adaptation");replace(before,after,count)
    inverse=derived
    for at,before,after in reversed(changes):
        need(inverse[at:at+len(after)]==after,"exact current bytes at each inverse replacement offset")
        inverse=inverse[:at]+before+inverse[at+len(after):]
    need(inverse.encode()==raw,"entire original physical gate recovered from actual derived bytes")
    unchanged=("audit_memory","witnesses","state_capture","capture","project")
    need(all(part(derived,n)==part(original,n)for n in unchanged),"complete original ownership/table/raw image primitives unchanged")
    proof=dict(schema="heptatorch.cross-family-mixed88.physical-gate-derivation.v1",
        original_sha256=ORIGINAL_SHA,scope_sha256=SCOPE_SHA,derived_sha256=support.sha(derived.encode()),
        whole_original_source_inverse=True,explicit_scope_cases=88,supported=80,refused=8,
        unchanged_complete_primitives=list(unchanged),full_owner_late_rollback_publication_and_release_predicates_preserved=True,
        original148_inputs_not_relabelled=True)
    return path,derived.encode(),proof
path,source,ADMISSION=derive();implementation=types.ModuleType("cross_complete_mixed88_gate");implementation.__file__=str(path)
exec(compile(source,str(path)+":explicit-mixed88","exec",dont_inherit=True,optimize=0),implementation.__dict__)
framework=implementation.framework
execute_case=implementation.execute_case
