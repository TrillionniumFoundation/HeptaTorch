#!/usr/bin/env python3
"""Move whole original functions between dependency-related units under every original limit."""
from pathlib import Path
from collections import Counter,defaultdict
import argparse,hashlib,importlib.util,json,os,re,stat,time
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(path):
 s=importlib.util.spec_from_file_location("unchanged_partition_checker",path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--input",type=Path,required=True);ap.add_argument("--runtime",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--max-moves",type=int,default=512);ap.add_argument("--builder",type=Path,required=True);a=ap.parse_args()
 assert not a.output.exists();a.output.mkdir(parents=True)
 os.umask(0o022);inputs={};snapshots={}
 def bind(path,expected=None):
  path=Path(path).absolute();s=path.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,("regular single-link644",str(path))
  b=path.read_bytes();t=path.lstat();identity=lambda q:[q.st_dev,q.st_ino,q.st_size,stat.S_IMODE(q.st_mode),q.st_nlink,q.st_mtime_ns,q.st_ctime_ns]
  assert identity(s)==identity(t)and len(b)==s.st_size
  if expected is not None:assert pin(b)["sha256"]==expected
  assert str(path)not in snapshots or snapshots[str(path)]==b
  assert str(path)not in inputs or inputs[str(path)]["physical_identity"]==identity(s)
  snapshots[str(path)]=b;inputs[str(path)]={**pin(b),"mode":stat.S_IMODE(s.st_mode),"physical_identity":identity(s)}
  return b
 assert pin(bind(a.builder))==dict(bytes=18770,sha256="46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71")
 bind(Path(__file__).resolve());B=module(a.builder);runtime=bind(a.runtime);core=B.parse_source(runtime)["definitions"]
 original_report_raw=bind(a.input/"partition.json");original_report=json.loads(original_report_raw)
 assert original_report["schema"]=="heptatorch.complete-runtime-partition.v1"and original_report["status"]=="SOURCE_CHECKED_NATIVE_NOT_RUN"
 baseline=original_report["partition_capacity"];records=baseline["source_units"]
 assert baseline["global_patch_capacity"]==32768 and baseline["conservative_instruction_ceiling"]==7000 and baseline["original_unit_limits"]==B.LIMITS
 assert baseline["all_original_unit_limits_preserved"]and baseline["original_topological_order_unchanged"]and baseline["complete_original_partition_source_inverse"]
 assert baseline["source"]==pin(runtime)and original_report["source_sha256"]==pin(runtime)["sha256"]
 for path,sha in original_report["inputs"].items():bind(Path(path),sha)
 old_manifest_raw=bind(a.input/"manifest.json");old_manifest=json.loads(old_manifest_raw)
 assert pin(old_manifest_raw)["sha256"]==original_report["manifest_sha256"]
 check_runtime,old_units,old_summary=B.check_sources(old_manifest,a.input,bind)
 assert check_runtime==runtime and all(original_report[k]==v for k,v in old_summary.items())
 raw={row["name"]:bind(a.input/"units"/(row["name"]+".hepta"),row["sha256"])for row in records}
 def exact_input(sha):
  found=[Path(p)for p,v in original_report["inputs"].items()if v==sha];assert len(found)==1;return found[0]
 original_capacity=exact_input("a630e0770b048f593296d257bfe91cde8d15a758cfe3bcca0b2cf0f6051ab563")
 original_partition=exact_input("b82846dd36ffb9d6891e6da69fd97288efcbe11706a5f69f86f8f381ca5b5da9")
 C=module(original_capacity);O=module(original_partition)
 _,whole_inverse=C.derive(bind(original_partition))
 assert whole_inverse==baseline["partition_derivation"]
 prefix=records[1]["name"].rsplit("_",1)[0]
 reproduced,reproduced_report=C.pack(runtime,raw["rng03"],raw["owners"],prefix,B,O.partition)
 reproduced_report["complete_original_partition_source_inverse"]=True;reproduced_report["partition_derivation"]=whole_inverse
 assert B.json_bytes(reproduced_report)==B.json_bytes(baseline)
 assert reproduced==[(row["name"],raw[row["name"]])for row in records]
 for r in records:assert pin(raw[r["name"]])=={k:r[k]for k in("bytes","sha256")}
 names=[r["name"]for r in records[1:-1]];groups=[set(B.parse_source(raw[n],unit=True)["definitions"])for n in names]
 all_original={n:b for name in names for n,b in B.parse_source(raw[name],unit=True)["definitions"].items()}
 assert all_original==core
 order=[n for name in names for n in B.parse_source(raw[name],unit=True)["definitions"]];position={n:i for i,n in enumerate(order)}
 unit_of={n:i for i,g in enumerate(groups)for n in g};calls={n:Counter(t.decode()for t in B.CALL.findall(b))for n,b in core.items()}
 users=defaultdict(Counter)
 for n,targets in calls.items():
  for t,count in targets.items():
   if t in core:users[t][n]+=count
 assert all(t not in core or unit_of[t]<=unit_of[n]for n,cs in calls.items()for t in cs)
 rng=B.parse_source(raw[records[0]["name"]],unit=True);external=set(rng["exports"])
 assert all(t in core or t in external for cs in calls.values()for t in cs)
 decl={n:re.sub(rb" entry\(\w+\)$",b" external()",(rng["definitions"][n]if n in external else core[n]).split(b"\n")[0])+b"\n"for n in set(core)|external}
 metric={n:(b.count(b" = "),len(re.findall(rb"^block ",b,re.M)),len(b))for n,b in core.items()}
 def details(i,group,render=False):
  local=sorted(group,key=position.__getitem__);imports=set().union(*(set(calls[n])for n in local))-group
  instructions=sum(metric[n][0]for n in local);blocks=sum(metric[n][1]for n in local)
  header=f"hia-asm.v1 hepta.hia.program.v8 {names[i]}\nexports({','.join(local)})\n".encode()
  size=len(header)+sum(len(decl[t])for t in imports)+sum(metric[n][2]for n in local)
  values=dict(source_bytes=size,functions=len(group|imports),instructions=instructions,blocks=blocks)
  valid=bool(group)and instructions<=7000 and all(values[k]<=B.LIMITS[k]for k in values)
  cost=sum(c for n in local for t,c in calls[n].items()if t not in group)
  body=header+b"".join(decl[t]for t in sorted(imports))+b"".join(core[n]for n in local)if render else None
  return valid,cost,values,body
 fixed=sum(sum(t.decode()in B.parse_source(raw[n],unit=True)["imports"]for t in B.CALL.findall(raw[n]))for n in(records[0]["name"],records[-1]["name"]))
 original_cost=fixed+sum(details(i,g)[1]for i,g in enumerate(groups));assert original_cost==baseline["external_call_sites"] and original_cost<=32768
 moves=[];start=time.monotonic();stop_reason=None
 for iteration in range(a.max_moves):
  candidates=[]
  for n in order:
   src=unit_of[n]
   for dst in sorted({unit_of[t]for t in calls[n]if t in core}|{unit_of[u]for u in users[n]}):
    if dst<0 or dst>=len(groups)or len(groups[src])<=1:continue
    if any(t in core and unit_of[t]>dst for t in calls[n]):continue
    if any(unit_of[u]<dst for u in users[n]):continue
    before=sum(c for t,c in calls[n].items()if t not in core or unit_of[t]!=src)+sum(c for u,c in users[n].items()if unit_of[u]!=src)
    after=sum(c for t,c in calls[n].items()if t not in core or unit_of[t]!=dst)+sum(c for u,c in users[n].items()if unit_of[u]!=dst)
    gain=before-after
    if gain>0:candidates.append((-gain,n,src,dst))
  chosen=None
  for neg,n,src,dst in sorted(candidates):
   outgoing=groups[src]-{n};incoming=groups[dst]|{n}
   if not details(src,outgoing)[0]or not details(dst,incoming)[0]:continue
   chosen=(neg,n,src,dst,outgoing,incoming);break
  if chosen is None:stop_reason="no_positive_single_function_dependency_unit_move_with_all_original_limits";break
  neg,n,src,dst,outgoing,incoming=chosen;old_cost=details(src,groups[src])[1]+details(dst,groups[dst])[1]
  new_cost=details(src,outgoing)[1]+details(dst,incoming)[1]
  assert old_cost-new_cost==-neg
  groups[src]=outgoing;groups[dst]=incoming;unit_of[n]=dst
  moves.append(dict(function=n,source_unit=names[src],destination_unit=names[dst],external_calls_saved=-neg,body=pin(core[n])))
  if len(moves)%16==0:print(json.dumps(dict(moves=len(moves),calls=original_cost-sum(m["external_calls_saved"]for m in moves),elapsed=time.monotonic()-start)),flush=True)
 else:stop_reason="explicit_source_search_move_bound"
 out=a.output;manifest={"schema":"heptatorch.complete-runtime-source.v1","name":"whole_source_capacity_refinement_v1","runtime":{"path":"runtime.hepta","sha256":B.sha(runtime),**{k:B.parse_source(runtime)[k]for k in("functions","blocks","instructions")}},"units":[]}
 (out/"runtime.hepta").write_bytes(runtime);(out/"units").mkdir();rendered={}
 for i,g in enumerate(groups):
  valid,cost,values,b=details(i,g,True);assert valid;B.parse_source(b,unit=True);rendered[names[i]]=b
 rendered[records[0]["name"]]=raw[records[0]["name"]];rendered[records[-1]["name"]]=raw[records[-1]["name"]]
 for row in records:
  n=row["name"];b=rendered[n];(out/"units"/(n+".hepta")).write_bytes(b);manifest["units"].append(dict(name=n,path="units/"+n+".hepta",sha256=B.sha(b)))
 (out/"manifest.json").write_bytes(B.json_bytes(manifest))
 _,_,checked=B.check_sources(manifest,out,B.read_file)
 final_cost=fixed+sum(details(i,g)[1]for i,g in enumerate(groups));assert final_cost==original_cost-sum(m["external_calls_saved"]for m in moves)
 assert final_cost<=32768 and len(rendered)<=64
 # Restore the exact original units from the immutable complete body map and original ordering.
 inverse={}
 for row in records[1:-1]:
  n=row["name"];p=B.parse_source(raw[n],unit=True);original_names=list(p["definitions"]);imports=set(p["imports"])
  reconstructed=f"hia-asm.v1 hepta.hia.program.v8 {n}\nexports({','.join(original_names)})\n".encode()+b"".join(decl[t]for t in sorted(imports))+b"".join(core[t]for t in original_names)
  assert reconstructed==raw[n];inverse[n]=dict(before=pin(raw[n]),after=pin(rendered[n]),original_order=original_names,current_order=sorted(groups[names.index(n)],key=position.__getitem__),entire_original_unit_inverse=True)
 result=dict(schema="heptatorch.whole-source-unit-refinement.v1",status="PASS_COMPLETE_ORIGINAL_SOURCE_CHECK_ONLY",source=pin(runtime),units=len(rendered),functions=len(core),original_external_calls=original_cost,external_calls=final_cost,original_headroom=32768-original_cost,headroom=32768-final_cost,saved=original_cost-final_cost,moves=moves,search_stop=stop_reason,elapsed=time.monotonic()-start,all_function_bytes_unchanged=True,aggregate_bytes_unchanged=True,unchanged_support=True,unique_all_exports=True,module_DAG_acyclic=True,original_limits=B.LIMITS,additional_instruction_limit=7000,global_patch_capacity=32768,source_check=checked,whole_original_unit_inverse=inverse,compiler_executed=False,linker_executed=False,native_executed=False,numerical_qualification_granted=False)
 result.update(original_partition_report=pin(original_report_raw),original_manifest=pin(old_manifest_raw),whole_original_capacity_report_reproduced=True,whole_original_unit_sources_reproduced=True)
 for path,data in list(snapshots.items()):assert bind(Path(path))==data
 result["inputs"]=inputs
 (out/"report.json").write_bytes(B.json_bytes(result))
 (out/"original-partition-report.json").write_bytes(original_report_raw)
 (out/"original-manifest.json").write_bytes(old_manifest_raw)
 print(json.dumps({k:result[k]for k in("status","units","functions","original_external_calls","external_calls","headroom","saved","search_stop","elapsed")},sort_keys=True),flush=True)
if __name__=="__main__":main()
