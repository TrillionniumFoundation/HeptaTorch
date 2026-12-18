import difflib,hashlib,json,re,stat
from pathlib import Path
R=Path("/data/heptatorch-original35-route-review-r141-v1")
assert not R.exists();R.mkdir()
paths={"actual":Path("/data/heptatorch-root-joint3335-r136-v1/composed/aggregate.hepta"),"canonical":Path("/data/heptatorch-original35-declared-inputs-r138-v3/repository/tools/current_runtime/source/runtime.hepta")}
pins={"actual":"07a3ea8703cc5a7ae5b4f79a60678495544ff35cd607396d33a8f2fc12f4ebad","canonical":"aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"}
raws={};identities={};allb={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def normalized(b,calls=False):
 b=re.sub(rb"^fn [A-Za-z_][A-Za-z_0-9]*\(",b"fn NAME(",b,count=1)
 return re.sub(rb'\{"function":"[A-Za-z_][A-Za-z_0-9]*"\}',b'{"function":"CALL"}',b) if calls else b
for label,path in paths.items():
 a=path.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and path.resolve(strict=True)==path
 raw=path.read_bytes();assert pin(raw)["sha256"]==pins[label]
 matches=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n.*?^end\n",raw,re.M|re.S))
 b={m[1].decode():m[0] for m in matches};assert len(b)==len(matches)==({"actual":3335,"canonical":800}[label])
 assert raw[:matches[0].start()]+b"".join(b.values())==raw
 raws[label]=raw;identities[label]=a;allb[label]=b
actual,old=allb["actual"],allb["canonical"];exact={};shape={}
for name,b in actual.items():
 exact.setdefault(pin(normalized(b))["sha256"],[]).append(name)
 shape.setdefault(pin(normalized(b,True))["sha256"],[]).append(name)
roots=("entry","command","command_argument","valid","getr","getw","dptr","scalar_peek_public","scalar_peek_resolved","so_uget","tensor_dtype","typed_command","typed_fill","dtype_audit","half_dtype_audit","f64_dtype_audit","scalar_previous_dtype_audit","so_tensor_live","so_storage_live","binary","public_f64_binary","to_command","f64_previous_to_command","predicate_command","logical_dispatch","sd_previous_to_command")
rows={}
for name in roots:
 b=old[name];row=dict(canonical=pin(b),actual=pin(actual[name]),same_named_body_equal=b==actual[name],exact_header_rename_candidates=exact.get(pin(normalized(b))["sha256"],[]),callee_rename_only_candidates=shape.get(pin(normalized(b,True))["sha256"],[]))
 for label,body in (("canonical",b),("actual",actual[name])):
  p=R/(label+"-"+name+".hepta");p.write_bytes(body);row[label]["path"]=str(p)
 candidates=[n for n in actual if n==name or n.endswith("_"+name)]
 scored=sorted(((difflib.SequenceMatcher(None,normalized(b).splitlines(),normalized(actual[n]).splitlines(),autojunk=False).ratio(),n) for n in candidates),reverse=True)[:3]
 row["closest_named_sources"]=[]
 for score,n in scored:
  diff="".join(difflib.unified_diff(normalized(b).decode().splitlines(True),normalized(actual[n]).decode().splitlines(True),fromfile="canonical-"+name,tofile=n))
  p=R/("delta-"+name+"--"+n+".diff");p.write_text(diff)
  row["closest_named_sources"].append(dict(name=n,similarity_for_navigation_only=score,body=pin(actual[n]),diff=dict(path=str(p),**pin(diff.encode()))))
 for n in set(row["exact_header_rename_candidates"]+row["callee_rename_only_candidates"]):
  p=R/("candidate-"+n+".hepta")
  if not p.exists():p.write_bytes(actual[n])
 row["candidate_files"]={n:dict(path=str(R/("candidate-"+n+".hepta")),**pin(actual[n])) for n in set(row["exact_header_rename_candidates"]+row["callee_rename_only_candidates"])}
 rows[name]=row
for label,p in paths.items():
 a=identities[label];z=p.lstat();assert p.read_bytes()==raws[label] and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"))
report=dict(schema="heptatorch.original35.actual3335-route-whole-body-comparison.r141.v1",status="SOURCE_COMPARISON_ONLY",source={k:dict(path=str(paths[k]),**pin(v)) for k,v in raws.items()},functions=dict(actual=3335,canonical=800),whole_function_roots=rows,native_executed=False,Torch_executed=False,route_equivalence_qualified=False,original35_qualified=False,similarity_never_used_as_admission=True)
save(R/"index.json",report)
print(json.dumps(dict(root=str(R),index=pin((R/"index.json").read_bytes()),roots=len(rows),same_named_exact=[k for k,v in rows.items() if v["same_named_body_equal"]],renamed_exact={k:v["exact_header_rename_candidates"] for k,v in rows.items() if v["exact_header_rename_candidates"]}),sort_keys=True),flush=True)
