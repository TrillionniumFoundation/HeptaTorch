import hashlib,json,os,resource,signal,stat,sys,tempfile,time,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
started=time.monotonic_ns();q=json.loads(sys.stdin.buffer.read());modules={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
for row in q["controllers"]:
 raw=row["whole_utf8"].encode();assert pin(raw)==row["pin"]
 module=types.ModuleType("_bounded_source_origin_"+row["role"]);module.__file__="<frozen-"+row["role"]+">";exec(compile(raw,module.__file__,"exec"),module.__dict__);modules[row["role"]]=module
P=modules["producer"];C=modules["reader"];profile=json.loads(q["profile"]);expected=json.loads(q["expected_package"]);assert pin(q["profile"].encode())==P.EXPECTED_PROFILE==C.PROFILE
observed=[];directory=Path(tempfile.mkdtemp(prefix="heptatorch-fresh-origin-controller-selfcheck-v1-",dir="/tmp"))
body=b"new controlled source-origin fixture\n";original=directory/"ordinary";original.write_bytes(body);before=P.read(original);assert before==body and C.whole(original)==body
observed.append(dict(name="ordinary_whole_read",status="PASS",path=str(original),entity=P.WATCH[str(original)]["entity"]))
def rejected(name,fn):
 try:fn()
 except (AssertionError,OSError,ValueError) as error:observed.append(dict(name=name,status="REJECTED",exception=type(error).__name__,reason=str(error)))
 else:raise AssertionError("invalid fixture admitted "+name)
link=directory/"symlink";link.symlink_to(original)
rejected("producer_rejects_leaf_symlink",lambda:P.read(link));rejected("reader_rejects_leaf_symlink",lambda:C.whole(link))
child=directory/"child";child.mkdir();childfile=child/"one";childfile.write_bytes(body);alias=directory/"alias";alias.symlink_to(child,target_is_directory=True)
rejected("producer_rejects_parent_symlink",lambda:P.read(alias/"one"));rejected("reader_rejects_parent_symlink",lambda:C.whole(alias/"one"))
rejected("producer_rejects_traversal",lambda:P.safe(directory,"../outside"));rejected("reader_rejects_traversal",lambda:C.relative(directory,"../outside"))
rejected("producer_rejects_duplicate_JSON",lambda:P.parse(b'{"a":1,"a":2}'));rejected("reader_rejects_duplicate_JSON",lambda:C.document(b'{"a":1,"a":2}'))
rejected("producer_rejects_nonfinite_JSON",lambda:P.parse(b'{"a":NaN}'));rejected("reader_rejects_nonfinite_JSON",lambda:C.document(b'{"a":NaN}'))
replacement=directory/"replacement";replacement.write_bytes(body);replacement.replace(original);new_entity=P.entity(original.stat())
assert new_entity!=observed[0]["entity"]
rejected("producer_rejects_same_bytes_new_inode",lambda:P.read(original));rejected("reader_rejects_same_bytes_new_inode",lambda:C.whole(original))
members=[];groups={}
for group,directory_name,count in C.GROUPS:
 groups[group]={}
 for name,want in profile["files"].items():
  if name.startswith(directory_name+"/"):
   short=name[len(directory_name)+1:];row=dict(path="/fixture/fresh-origin/"+name,**want);groups[group][short]=row;members.append(dict(group=group,name=short,source=row))
 assert len(groups[group])==count
scope={"test_only":"metadata fixture, not a physical gate"};builder=dict(path="/fixture/fresh-origin/"+profile["builder"]["path"],**C.BUILDER)
inspector=dict(profile["stack_inspector"],path="/fixture/fresh-origin/"+profile["stack_inspector"]["path"])
producer=dict(path="/fixture/frozen-producer.py",**C.PRODUCER);obs=dict(path="/fixture/observations",bytes=1,sha256="1"*64);srow=dict(path="/fixture/scope",bytes=1,sha256="2"*64);inv=dict(path="/fixture/inverse",bytes=1,sha256="3"*64)
index=dict(schema="heptatorch.current110.fresh-production-source-origin.v1",status="FRESH_110_MEMBERS_AND_112_PACKAGE_PROVENANCE",run_id="bounded-fixture-only",publication_head="4"*40,**groups,functions=4483,blocks=44388,instructions=210013,external_calls=26550,unit_count=64,limits=profile["original14_limits"],parent_index=None,original_index=None,actual_native=None,qualification=None,full_SOURCE_admission=None,original32_admission=None,model_gate_authorized=False,source_derivation=profile["source_derivation"],production_builder=builder,production_stack_inspector=inspector,candidate_profile=C.PROFILE,source_origin_observations=obs,composition_scope=scope,created_by=producer)
validate=lambda value:C.inspect_index(value,profile,members,obs,srow,inv,"4"*40,"bounded-fixture-only",producer,scope,builder,inspector)
validate(index);refusals=C.negative_index_controls(index,validate);assert len(refusals)==13
metadata_origin=Path("/fixture/origin")
metadata_observed=dict(initial_cgroup=dict(path="/source-origin-producer",memory_max_bytes=2147483648))
metadata_production=dict(candidate_profile_mutated=False,SOURCE_executed=False,native_executed=False,Torch_executed=False,Core_models_started=False,Core_gate_grant_issued=False,full_pytorch_rewrite_complete=False,original32_admission=None,full_SOURCE_admission=None,fresh65_qualification=None,machine64_qualification=None,original3043_qualification=None,original_strict_scope_reexecuted=True,original_twenty_four_scope_refusals_passed=True,final_cgroup=dict(path="/source-origin-producer",memory_max_bytes=2147483648),readiness=dict(path=str(metadata_origin/"FULL_SOURCE_READINESS.json")))
C.inspect_production_metadata(metadata_production,metadata_observed,metadata_origin)
metadata_refusals=C.negative_production_metadata_controls(metadata_production,metadata_observed,metadata_origin);assert len(metadata_refusals)==19
report=dict(schema="heptatorch.fresh-origin.controllers-bounded-actual-selfcheck.v1",status="PASS_COMPILATION_IO_AND_REFUSAL_FIXTURES_ONLY",controllers=[dict(role=r["role"],pin=r["pin"]) for r in q["controllers"]],real_IO_fixture=observed,new_actual_inode_observed_in_this_test=new_entity,metadata_fixture_population=len(members),origin_refusal_fixtures=refusals,production_metadata_refusal_fixtures=metadata_refusals,elapsed_ns=time.monotonic_ns()-started,resources=dict(cpu_seconds=10,alarm_seconds=15,address_space_bytes=268435456),SOURCE_executed=False,physical_full112_source_executed=False,native_executed=False,model_executed=False,full_SOURCE_admission=None,fixture_scope="Actual Python parse/import and new isolated IO/refusal fixtures only; no production-source or original resource qualification.")
print(json.dumps(report,sort_keys=True,separators=(",",":")));signal.alarm(0)
