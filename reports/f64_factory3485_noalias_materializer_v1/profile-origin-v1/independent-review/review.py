import ast,hashlib,json
from pathlib import Path
R=Path("/dev/shm/heptatorch-materializer-profile-origin-c10d-v1")
P=R/"repository/tools/current_runtime/f64_factory3485_noalias_materializer_v1"
seen={}
def need(x,m):
 if not x:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 before=p.stat();b=p.read_bytes();need(before==p.stat(),"stable whole source")
 seen[str(p)]={"bytes":len(b),"sha256":sha(b)};return b
def defs(b):
 t=b.decode();return[(n.name,ast.get_source_segment(t,n))for n in ast.parse(t).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))]
g=json.loads(read(R/"source-generation-v2/inverse.json"));c=json.loads(read(R/"controls-v2/report.json"));checks={}
pins={"prepare_execution.py":(33973,"721e44d9a46866f90b2a76bb46b4e861f2219b898a9d6f2b5f6ea8d708dc9b10"),"derive.py":(11958,"5b91cef88137eeeb92a4674c228bb3fd98be617a1bb901ab9c551e59c033d9fe")}
for name,key in (("prepare_execution.py","prepare"),("derive.py","generator")):
 old=read(R/"basis"/name);new=read(P/name);proof=g[key];restored=new
 need((len(old),sha(old))==pins[name]==(proof["before"]["bytes"],proof["before"]["sha256"]),"fixed original")
 need((len(new),sha(new))==(proof["after"]["bytes"],proof["after"]["sha256"]),"derived endpoint")
 for row in reversed(proof["edits"]):
  at=row["offset"];before=row["before"].encode();after=row["after"].encode()
  need(type(at)is int and restored[at:at+len(after)]==after,"inverse span")
  restored=restored[:at]+before+restored[at+len(after):]
 need(restored==old,"whole inverse")
 left,right=defs(old),defs(new)
 need([x[0]for x in left]==[x[0]for x in right],"every duplicate definition occurrence")
 changed=list(dict.fromkeys(x[0]for x,y in zip(left,right,strict=True)if x!=y))
 unchanged=list(dict.fromkeys(x[0]for x,y in zip(left,right,strict=True)if x==y and x[0]not in changed))
 need(proof["changed_definitions"]==changed and proof["unchanged_complete_definitions"]==unchanged,"exact changed/unchanged names")
 checks[key]={"edits":len(proof["edits"]),"occurrences":len(left),"changed":changed,"unchanged":unchanged,"whole_inverse":True}
need(checks["prepare"]["edits"]==4 and checks["generator"]["edits"]==2,"exact edit populations")
origin=read(P/"profile_origin.py")
need(not any(isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=="admit_pair"for n in ast.walk(ast.parse(origin))),"selector does not execute pair")
text=(P/"prepare_execution.py").read_text()
need(text.index("materializer_sources =")<text.index("origin_bridge.select_profile("),"integration copy paths fixed before original selection")
need((c["positive_controls"],c["negative_controls"])==(3,25),"control populations")
need(c["unchanged_actual_profile_Inputs_used"]is True and c["any_binding_reader_invoked"]is False and c["original_admit_pair_invoked"]is False,"pure original Inputs controls")
need(c["complete_original_c1ec_prepare_inverse"]==g["prepare"]and c["complete_original_c1ec_generator_inverse"]==g["generator"],"whole controls proof consistency")
needle='    profile, replay = profile_module.admit_pair(prior_profile["build_directory"], prior_profile["second_build_directory"],\n        callback.verify, expected_build_sha256=(prior_profile["build_sha256"], prior_profile["second_build_sha256"]),\n        bind=inputs.bind)\n    need(profile == prior_profile and replay["profile_sha256"] == receipt["profile_sha256"],\n         "complete physical build/source admission replays before source adaptation")\n'
need(text.count(needle)==1 and (R/"basis/prepare_execution.py").read_text().count(needle)==1,"unchanged actual admission and complete profile/hash predicates")
for p,row in seen.items():need(sha(Path(p).read_bytes())==row["sha256"],"whole source recheck")
result={"schema":"heptatorch.E48.materializer.profile-origin-independent-source-review.v1","status":"PASS_INDEPENDENT_PROFILE_ORIGIN_SOURCE_REVIEW_ONLY","checks":checks,"source_inputs":seen,"selector":{"bytes":len(origin),"sha256":sha(origin)},"actual_selector_controls_reexecuted":False,"production_source_executed":False,"pair_executed":False,"native_executed":False,"Torch_executed":False,"original206_materialized":False,"original33_executed":False,"original35_qualified":False}
raw=(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
out=Path("/dev/shm/heptatorch-noalias-root-recovery-c10d-v1/profile-origin-independent-review.json")
with out.open("xb")as f:f.write(raw)
print(json.dumps({"status":result["status"],"path":str(out),"bytes":len(raw),"sha256":sha(raw)}))
