#!/usr/bin/env python3
"""Bind complete fixed917d/old147 sources and their actual Query call closures. No models."""
from __future__ import annotations
import ast,hashlib,json,os,resource,signal,stat,time,types,zlib
from pathlib import Path
ROOT=Path("/tmp/heptatorch-source4483-parent-integration-v1")
CURRENT=Path("/tmp/heptatorch-finite-owner53077317654-whole-read-v1/actual-whole-read-v1/restored-package112/source82/tools/current_runtime/source/runtime.hepta")
PINS={
 "semantic":dict(bytes=15713632,sha256="45d72545811e3a850ae3d8e8280059e287b38debbd00e7a96f1de0b2adbf890c"),
 "relation":dict(bytes=5854320,sha256="9e9343ad024be2db2105ccaef2f1b25040852469e2e059dca33c47801babdc5f"),
 "reference":dict(bytes=15697409,sha256="38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6"),
 "current":dict(bytes=15674964,sha256="917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2"),
 "builder":dict(bytes=18797,sha256="e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"),
 "query":dict(bytes=350582,sha256="6337613b90c1cf70a1ffae40c487d18a5d0e0b1ff25a4cb08bee513caf1b5706")
}
TARGET="native_f32_graph_external_owner_r46_v1"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(xs):
 d={}
 for k,v in xs:need(k not in d,"unique key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique,parse_constant=lambda x:need(False,"finite JSON"))
def fields(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def whole(path,want):
 path=Path(path);need(path.is_absolute(),"absolute source")
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW);before=os.fstat(fd)
 try:
  need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and before.st_size==want["bytes"],"complete unique source")
  with os.fdopen(fd,"rb",closefd=False) as f:b=f.read(want["bytes"]+1)
  need(fields(before)==fields(os.fstat(fd))==fields(path.lstat()) and pin(b)==want,"complete whole source pin/nine fields/EOF")
  return b,dict(path=str(path),**pin(b),nine_fields=fields(before),whole_EOF=True)
 finally:os.close(fd)
def put(path,b):
 with path.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==b,"whole created output")
 return dict(path=str(path),**pin(b))
def identity_row(row):return {k:row[k] for k in ("bytes","sha256")}
def closure(parsed):
 seen=set();pending=[TARGET]
 while pending:
  name=pending.pop()
  if name in seen:continue
  need(name in parsed["definitions"],"complete local Query callee "+name)
  seen.add(name);pending.extend(sorted(parsed["calls"][name]-seen,reverse=True))
 return sorted(seen)
def reconstruct(semantic,relation):
 need(pin(semantic)==PINS["semantic"] and relation["current_physical"]==PINS["reference"] and relation["current_semantic"]==PINS["semantic"],"whole original147 endpoints")
 rows=relation["complete33_projections"];need(len(rows)==33 and len({r["function"] for r in rows})==33,"all33 distinct original projections")
 physical=semantic
 for r in reversed(rows):
  a,s=r["actual_physical"]["text"].encode(),r["semantic"]["text"].encode()
  need(pin(a)==identity_row(r["actual_physical"]) and pin(s)==identity_row(r["semantic"]),"whole projection bodies")
  need(physical.count(s)==1,"one complete semantic body")
  physical=physical.replace(s,a,1)
 need(pin(physical)==PINS["reference"],"whole recovered original147 physical runtime")
 forward=physical
 for r in rows:
  a,s=r["actual_physical"]["text"].encode(),r["semantic"]["text"].encode()
  need(forward.count(a)==1,"one complete physical body");forward=forward.replace(a,s,1)
 need(forward==semantic,"complete original33 forward and reverse")
 return physical
def compare(builder,reference,current):
 old=builder.parse_source(reference);new=builder.parse_source(current)
 need(old["functions"]==4470 and new["functions"]==4483,"whole distinct original/current function sets")
 for parsed in (old,new):
  need(set(parsed["definitions"])==set(parsed["signatures"])==set(parsed["calls"]),"full defined ABI/call population")
 external={tag:[dict(caller=name,callees=sorted(targets-p["definitions"].keys())) for name,targets in sorted(p["calls"].items()) if not targets<=p["definitions"].keys()] for tag,p in (("before",old),("after",new))}
 previous=set(old["definitions"]);present=set(new["definitions"]);need(previous<=present,"no removed original aggregate function")
 old_closure=closure(old);new_closure=closure(new);need(len(old_closure)==395,"complete original395 Query closure")
 common=sorted(previous&present);changed=[n for n in common if old["definitions"][n]!=new["definitions"][n]]
 abi_changed=[n for n in common if old["signatures"][n]!=new["signatures"][n]]
 global_rows=[dict(function=n,before=pin(old["definitions"][n]),after=pin(new["definitions"][n]),body_equal=old["definitions"][n]==new["definitions"][n],ABI_equal=old["signatures"][n]==new["signatures"][n]) for n in common]
 rows=[]
 for name in sorted(set(old_closure)|set(new_closure)):
  row=dict(function=name,in_original_closure=name in old_closure,in_current_closure=name in new_closure)
  for tag,p in (("before",old),("after",new)):
   if name in p["definitions"]:
    body=p["definitions"][name];row[tag]=dict(**pin(body),whole_utf8=body.decode(),ABI=[[t.decode("ascii") for t in group] for group in p["signatures"][name]],ordered_calls=[t.decode() for t in builder.CALL.findall(body)])
  if "before" in row and "after" in row:row["whole_body_equal"]=row["before"]["whole_utf8"]==row["after"]["whole_utf8"];row["ABI_equal"]=row["before"]["ABI"]==row["after"]["ABI"];row["ordered_calls_equal"]=row["before"]["ordered_calls"]==row["after"]["ordered_calls"]
  rows.append(row)
 return dict(schema="heptatorch.current4483.reference147.complete-query-closure-source-relation.v1",original=pin(reference),current=pin(current),original_counts={k:old[k] for k in ("functions","blocks","instructions")},current_counts={k:new[k] for k in ("functions","blocks","instructions")},aggregate_external_call_sites_outside_defined_body_inventory=external,target=TARGET,original_closure=old_closure,current_closure=new_closure,complete_closure_rows=rows,all4470_original_body_rows=global_rows,added_functions=sorted(present-previous),changed_bodies=changed,changed_ABI=abi_changed,changed_in_Query_closure=[n for n in changed if n in set(old_closure)|set(new_closure)],whole_closure_membership_equal=old_closure==new_closure,source_only=True,semantic_equivalence_proven=False,original_Query_models_executed=False,Core_gate_grant_issued=False,full_SOURCE_admission=None,newer_6e6_or_where_empty_source_inherited=False)
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(45)
 started=time.monotonic();CPU=time.process_time()
 paths=dict(semantic=ROOT/"reference147-restored-v1/CURRENT_SEMANTIC_VIEW.hepta",relation=ROOT/"reference147-restored-v1/COMPLETE_SOURCE_RELATION.json",current=CURRENT,builder=ROOT/"CURRENT_BUILDER.py",query=ROOT/"ORIGINAL_QUERY_CURRENT147.py")
 inputs={k:whole(p,PINS[k]) for k,p in paths.items()}
 reference=reconstruct(inputs["semantic"][0],parse(inputs["relation"][0]))
 m=types.ModuleType("_exact_source_parser_only");m.__file__=str(paths["builder"]);exec(compile(inputs["builder"][0],m.__file__,"exec"),m.__dict__)
 relation=compare(m,reference,inputs["current"][0])
 out=ROOT/"query-closure-relation-v3";out.mkdir()
 reference_row=put(out/"REFERENCE147_RUNTIME.hepta",reference)
 decoded=enc(relation);compressed=zlib.compress(decoded,9)
 proof=put(out/"COMPLETE_QUERY_CLOSURE_RELATION.json",decoded);packed=put(out/"COMPLETE_QUERY_CLOSURE_RELATION.json.zlib",compressed)
 d=zlib.decompressobj();back=d.decompress(compressed,len(decoded)+1);need(d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b"" and back==decoded,"strict whole actual relation zlib inverse")
 for k,p in paths.items():need(whole(p,PINS[k])==inputs[k],"all five complete input entities unchanged")
 report=dict(schema="heptatorch.current4483.query-closure-source-inspection.v1",status="PASS_COMPLETE_FIXED_SOURCE_RELATION_ONLY",inputs={k:v[1] for k,v in inputs.items()},original_physical_restored=reference_row,complete_relation=proof,complete_compressed_relation=packed,original_counts=relation["original_counts"],current_counts=relation["current_counts"],original_closure_count=len(relation["original_closure"]),current_closure_count=len(relation["current_closure"]),whole_closure_membership_equal=relation["whole_closure_membership_equal"],changed_in_Query_closure=relation["changed_in_Query_closure"],all_changed_bodies=relation["changed_bodies"],all_changed_ABI=relation["changed_ABI"],all_added_functions=relation["added_functions"],CPU_seconds=time.process_time()-CPU,elapsed_seconds=time.monotonic()-started,model_executed=False,native_executed=False,semantic_equivalence_proven=False,full_SOURCE_admission=None,newer_source_identity_inherited=False)
 report_row=put(out/"REPORT.json",enc(report));print(json.dumps(dict(report=report_row,**{k:report[k] for k in ("status","elapsed_seconds","original_closure_count","current_closure_count","whole_closure_membership_equal","changed_in_Query_closure","all_changed_bodies","all_changed_ABI","all_added_functions")}),sort_keys=True))
 signal.alarm(0)
if __name__=="__main__":main()
