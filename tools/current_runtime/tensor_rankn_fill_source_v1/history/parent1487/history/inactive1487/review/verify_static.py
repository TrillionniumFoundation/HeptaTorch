#!/usr/bin/env python3
"""Read the exact candidate text with the frozen parser; never execute HIA."""
import ast,hashlib,json,re
from pathlib import Path

HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw))
def write_new(name,raw):
    with (HERE/name).open("xb")as f:f.write(raw)

raw=(HERE/"input.json").read_bytes()
need(sha(raw)=="3cdf8ec7dd7e16c9392a52f93c0bf4b7ea12c61e854c80292cfa0c26d4f62037","whole frozen inactive inputs")
d=json.loads(raw);parent=d["parent"]["text"].encode()
need(pin(parent)["sha256"]==d["parent"]["sha256"]and len(parent)==d["parent"]["bytes"],"whole parent")
candidate=parent
for name,before_text in d["originals"].items():
    before=before_text.encode();after=d["changed"][name].encode()
    need(candidate.count(before)==1,"whole original function once")
    forward=before_text
    for edit in d["edits"][name]:
        need(forward.count(edit["before"])==edit["count"]==1,"exact forward count")
        forward=forward.replace(edit["before"],edit["after"],1)
    need(forward==d["changed"][name],"complete forward endpoint")
    reverse=forward
    for edit in reversed(d["edits"][name]):
        need(reverse.count(edit["after"])==1,"exact inverse count")
        reverse=reverse.replace(edit["after"],edit["before"],1)
    need(reverse==before_text,"complete inverse endpoint")
    candidate=candidate.replace(before,after,1)
tail=b"".join(text.encode()for text in d["added"].values());candidate+=tail
need(len(candidate)==d["candidate"]["bytes"]and sha(candidate)==d["candidate"]["sha256"],"whole new candidate")
reverse=candidate[:-len(tail)]
for name,before in d["originals"].items():
    after=d["changed"][name].encode();need(reverse.count(after)==1,"whole candidate inverse occurrence")
    reverse=reverse.replace(after,before.encode(),1)
need(reverse==parent,"full original1486 inverse bytes")
builder=d["builder"]["text"].encode();need(len(builder)==18770 and sha(builder)==d["builder"]["sha256"],"full unchanged parser source")
tree=ast.parse(builder)
functions={"require","signature","parse_source"};globals_={"LIMITS","NAME","HEADER","CALL"}
nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in functions or isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id in globals_ for t in n.targets)]
need(len(nodes)==7,"exact three original functions and four original constants")
namespace={"re":re}
exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),"<exact-frozen-builder-parser>","exec"),namespace)
p=namespace["parse_source"](parent);q=namespace["parse_source"](candidate)
need(p["functions"]==1486 and q["functions"]==1487,"exact function counts")
need(set(q["definitions"])-set(p["definitions"])==set(d["added"]),"exact new function set")
changed=[name for name in p["definitions"]if q["definitions"][name]!=p["definitions"][name]]
need(set(changed)==set(d["changed"]),"only two old function bodies change")
need(list(q["definitions"])==list(p["definitions"])+list(d["added"]),"entire old function order")
ssa=[]
for name in list(d["changed"])+list(d["added"]):
    body=q["definitions"][name];symbols=[]
    for line in body.decode().splitlines():
        if line.startswith("block "):
            params=line.split("(",1)[1][:-1]
            symbols.extend(p.split(":",1)[0]for p in params.split(",")if p)
        else:
            match=re.match(r"  (\w+):\w+ = ",line)
            if match:symbols.append(match[1])
    need(len(symbols)==len(set(symbols)),"full function SSA uniqueness "+name)
    ssa.append(dict(function=name,symbols=len(symbols),**pin(body)))
external=set().union(*q["calls"].values())-q["definitions"].keys()
need(external==(set().union(*p["calls"].values())-p["definitions"].keys()),"no new unresolved external")
for name in ("half_mul_cast","half_mul_result_dtype","integer_i64_to_f32","widen32","rankn_i64_default_dense"):
    need(q["definitions"][name]==p["definitions"][name],"complete reused existing conversion/dense body "+name)
seen=set();pending=list(d["changed"])+list(d["added"])
while pending:
    name=pending.pop()
    if name in seen:continue
    seen.add(name);pending.extend(q["calls"].get(name,set())-seen)
closure={name:pin(q["definitions"][name])if name in q["definitions"]else {"external":True}for name in sorted(seen)}
report=dict(schema="heptatorch.where1487.local-static-two-promotion-check.v1",status="PASS_LOCAL_EXACT_PARSER_WHOLE_INVERSE_AND_SSA_ONLY",parent=pin(parent),candidate=pin(candidate),functions=q["functions"],blocks=q["blocks"],instructions=q["instructions"],full_original1486_recovered=True,unchanged_complete_parent_bodies=1484,changed_parent_bodies=changed,new_functions=list(d["added"]),original_body_order_preserved=True,whole_edits={n:len(e)for n,e in d["edits"].items()},new_or_changed_SSA=ssa,complete_data_path_call_closure=closure,external_functions=sorted(external),scope=d["scope"],fixed_reference_indices=[46,47],new_numeric_matrix_executed=False,existing_reference_reexecuted=False,HIA_executed=False,Torch_executed=False,H_executed=False,compiler_executed=False,native_executed=False,SOURCE_qualification=False,semantic_mutant_kills_claimed=False)
write_new("candidate.hepta",candidate)
write_new("local-static-report.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps({key:report[key]for key in("status","parent","candidate","functions","blocks","instructions","unchanged_complete_parent_bodies","changed_parent_bodies","new_functions","whole_edits","HIA_executed","SOURCE_qualification")},sort_keys=True))
