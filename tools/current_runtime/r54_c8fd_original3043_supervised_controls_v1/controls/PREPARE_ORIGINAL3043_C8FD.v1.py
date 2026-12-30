"""Prepare unchanged original3043 requests after actual current SOURCE/cold admission."""
import argparse,ast,copy,hashlib,json,os,stat,types
from pathlib import Path
ALLOWED=set("binding binding_request client_kind client_root cold_authority cold_report native output purpose schema source_index worker saved_axes_binding_contract".split())
ADDED=set("original_case_controller original_case_request current_control_projection current_request_projection current_source_contract new_execution_contract".split())
ACTUAL_ALLOWED=set("binding binding_request client_kind client_root cold_authority cold_report current_control_projection current_source_contract native original_case_controller original_case_request output source_index worker".split())
IDS={
"controller":(29175,"f5cdbcf4ecde73794819f3201b6b8128cfa572976faac07c5553c8350f37bb7f"),
"published_controller":(14916,"86fca0999f5845c09bf3d4647e1b7d677c89a7dac5999298b508ae39e255e04e"),
"published_request":(33784,"2406e578c72dac395e8dc2b99ec9b6001fe8c1db14812cdba976ca596d26a283"),
"actual544_request":(38844,"54c8f3e04412619ba37d51829f5818ffcf7abb66e73cbe027d04a8e0d9ef8661"),
"controller_inverse":(96544,"78d6a1b398c5c17b7d11c450063a6f86c9fde9cfd78583e1d2920fc2c9e85bdb"),
"canonical":(38354,"c49245e68ef54efc11ac29d0788f2c7dcc14df6a078bf6397032a0634a36301d"),
"matching":(38341,"e3a976895ac8176f55920f715fd9ed5c8d6866c473efdcd911da8c4e474ac0a5"),
"target_index":(41463,"e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672"),
"target_composition":(22939,"c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a"),
"target_origin":(41460,"0dd9e43aae796df57d0469b4817ad83385351ab8da82d34f75885e708214273e"),
"target_member_map":(96385,"60ccb3bdcd74ff4d55f79be3ac76faa6f442eaebb7916162557a890020f6a22d"),
"target_native":(16773120,"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef"),
"target_cold_v4":(109077,"c958e7c2c8780429c99aecb705535ddc22ffb7922df9522654f755e761a53254"),
"target_cold_v5":(109082,"40842f42517ef407a5d14a594917d1c35d9e189bf4ecdcd58db885da400fc3ca"),
"canonical_launch":(42545,"bd4c6da52bfd9becb0ea8c7eb3c94c69935c9984ad5666cb28d58a9e525c03b4"),
"matching_launch":(42531,"a3420b2d7cc70c615cadce9cb481744755922f97f742d6f2e1bee0999e82deba"),
"canonical_prefix_launch":(1056,"43d79dc1738687b44d05a4694ada747554722e9ada5dd2d6d89ce659bb180143"),
"matching_prefix_launch":(1053,"0d2b5085c38ffa9546d8f8f5c915ec06b43b628e9f86acc184b5b8ab882ea0ce"),
"prefix_controller":(6105,"582598e95b8520f1c2486963aeab212c0404b6a634f6f579f3e5b22a3e1d9aff"),
"prefix_runner":(3857,"b3172407801f76bd378fc1c05911db1cb7ff671c219730f28c607ee6ab52237b"),
"operator":(16253,"0fe3b4112d9a72e25ba119b653c317701bdac4c6c4bb95196f3225d56149a922"),
"operator_entry":(8135,"f3ed58d0041279da271da45a5fbd3b72d95b07ea940437bd85ddfed5578c9b24"),
"operator_records":(13248,"e7346a85bc5a7b87bb109a72536c3227739ffb1a0518c5795acda6d57d27995d"),
"target_source_handoff":(7638,"43f70f6baeaf25f3a2530a0fb829acb84106da6a6fa8fec4016c1828e0e5aa5f"),
"target_source_final_report":(9731,"74b63ec9f111ec318ccd281032e03b62904c7e0bfc4e1bf70d3b0e4a18a91a48")}
ANCHOR=b'\nreference_code=read(q["fixed_reference_controller"]).decode();comparer_code=read(q["strict_comparer"]).decode()\n'
TAIL=dict(bytes=9567,sha256="fca398ce467827a70d2b856e45bd51cd2f27b82192eb85919c0f834837208de5")
FROZEN_CURRENT=json.loads("{\"schema\":\"r54.c8fd.original3043.exact-target.v1\",\"pinned_main\":\"ca3d16e57d63428af40847d411b5047fe1c87838\",\"composition\":{\"bytes\":22939,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-candidate-source-v5b/SOURCE_INDEX.json\",\"sha256\":\"c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a\"},\"canonical_source_index\":{\"bytes\":41463,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/CANONICAL_SOURCE_INDEX.json\",\"sha256\":\"e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672\"},\"origin_source_index\":{\"bytes\":41460,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/ORIGIN_SOURCE_INDEX.json\",\"sha256\":\"0dd9e43aae796df57d0469b4817ad83385351ab8da82d34f75885e708214273e\"},\"member_path_map\":{\"bytes\":96385,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/MEMBER_PATH_MAP.json\",\"sha256\":\"60ccb3bdcd74ff4d55f79be3ac76faa6f442eaebb7916162557a890020f6a22d\"},\"limits\":{\"blocks\":2560,\"blocks_per_function\":256,\"functions\":256,\"image_bytes\":16777216,\"instructions\":8192,\"link_bytes\":33554432,\"object_bytes\":1048576,\"objects\":64,\"parameters\":16,\"results\":3,\"source_bytes\":1048576,\"stack_bytes\":8388608,\"stack_path_bytes\":8384512,\"stack_reserve_bytes\":4096},\"native\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-supervised65-actual-v2/cold/heptatorch\",\"bytes\":16773120,\"sha256\":\"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef\"},\"counts\":{\"functions\":4470,\"blocks\":44361,\"instructions\":211340,\"external_calls\":26478,\"unit_count\":64},\"client_roots\":{\"matching\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/candidate/client14\",\"canonical\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/candidate/canonical-client14\"},\"cold_builds\":[{\"native\":{\"bytes\":16773120,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-cold-v4/native/heptatorch\",\"sha256\":\"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef\"},\"report\":{\"bytes\":109077,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-cold-v4/native/build.json\",\"sha256\":\"c958e7c2c8780429c99aecb705535ddc22ffb7922df9522654f755e761a53254\"}},{\"native\":{\"bytes\":16773120,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-cold-v5/native/heptatorch\",\"sha256\":\"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef\"},\"report\":{\"bytes\":109082,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-cold-v5/native/build.json\",\"sha256\":\"40842f42517ef407a5d14a594917d1c35d9e189bf4ecdcd58db885da400fc3ca\"}}],\"source_success\":{\"handoff\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-actual-v5/HANDOFF.json\",\"bytes\":7638,\"sha256\":\"43f70f6baeaf25f3a2530a0fb829acb84106da6a6fa8fec4016c1828e0e5aa5f\"},\"final_report\":{\"bytes\":9731,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-actual-v5/FINAL_REPORT.json\",\"sha256\":\"74b63ec9f111ec318ccd281032e03b62904c7e0bfc4e1bf70d3b0e4a18a91a48\"},\"parent_report\":{\"bytes\":27336,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-proposal-v5/REPORT.json\",\"sha256\":\"12890bf2c4f3ff3b505fca90a121541efce4e0f399348dcca27de1fad74b69ef\"},\"qualification\":\"PASS_ORIGINAL64_14_CURRENT4470_CLIENT_OWNER_ADJOINT_ALL_QUERY\",\"status\":\"PASS_ACTUAL_CURRENT_C8FD_COMPLETE_SOURCE_AND_ORIGINAL_POPULATIONS\",\"outer_job\":\"1a2c41a6756-49c7-1b083\",\"actual_cold\":null,\"actual_native\":null}}")
CURRENT_BINDING_STATUS="PASS_CURRENT_C8FD_COMPLETE_SOURCE_COLD_CLIENT_BINDING_ONLY"
CURRENT_COLD_STATUS="PASS_CURRENT_C8FD_COMPLETE_SOURCE_ORIGINAL65_BINDING_ONLY"
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=Path(e["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute nonsymlink input")
 with p.open("rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular single-link input")
  physical=lambda x:tuple(getattr(x,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns"))
  before=physical(s);b=f.read();need(before==physical(os.fstat(f.fileno()))==physical(p.stat()),"stable full input")
 need(pin(b)==ident(e),"whole pinned input: "+str(p));WATCH[str(p)]=e;return b
def put(path,x):
 p=Path(path);b=x if isinstance(x,bytes)else enc(x);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete output readback");return dict(path=str(p),**pin(b))
def definitions(b):
 lines=b.decode().splitlines(keepends=True)
 return{n.name:"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def inverse(before,changes,after):
 cur=before.decode()
 for e in changes:
  need(cur.count(e["before"])==e["count"],"forward occurrence");cur=cur.replace(e["before"],e["after"],e["count"])
 need(cur.encode()==after,"whole forward identity")
 for e in reversed(changes):
  need(cur.count(e["after"])==e["count"],"inverse occurrence");cur=cur.replace(e["after"],e["before"],e["count"])
 need(cur.encode()==before,"whole inverse identity")
def projection(original_raw,actual_raw,q,actual_pin):
 original=json.loads(original_raw);actual=json.loads(actual_raw)
 after={k:copy.deepcopy(v)for k,v in q.items()if k!="current_request_projection"}
 need(set(q)==set(original)|ADDED,"exact original request fields")
 changes=[]
 for k,v in original.items():
  if after[k]!=v:
   need(k in ALLOWED,"unchanged original field: "+k);changes.append(dict(key=k,before=v,after=after[k]))
 added={k:after[k]for k in sorted(ADDED-{"current_request_projection"})}
 forward=copy.deepcopy(original)
 for e in changes:
  need(forward[e["key"]]==e["before"],"original forward before");forward[e["key"]]=e["after"]
 for k,v in added.items():
  need(k not in forward,"distinct added key");forward[k]=v
 need(forward==after,"whole original forward")
 back=copy.deepcopy(forward)
 for k,v in added.items():need(back.pop(k)==v,"added-field inverse")
 for e in reversed(changes):
  need(back[e["key"]]==e["after"],"original inverse after");back[e["key"]]=e["before"]
 need(back==original,"whole original inverse")
 before544={k:v for k,v in actual.items()if k!="current_request_projection"}
 need(set(before544)==set(after),"actual544 exact keys")
 changes544=[]
 for k,v in before544.items():
  if after[k]!=v:
   need(k in ACTUAL_ALLOWED,"unchanged actual544 field: "+k);changes544.append(dict(key=k,before=v,after=after[k]))
 f544=copy.deepcopy(before544)
 for e in changes544:
  need(f544[e["key"]]==e["before"],"actual544 forward");f544[e["key"]]=e["after"]
 need(f544==after,"whole actual544 forward")
 for e in reversed(changes544):
  need(f544[e["key"]]==e["after"],"actual544 inverse");f544[e["key"]]=e["before"]
 need(f544==before544,"whole actual544 inverse")
 return dict(schema="r47.cast-autograd.independent-new-request-inverse.v1",before=pin(original_raw),
  whole_before_utf8=original_raw.decode(),after_without_projection_pin=after,
  whole_after_without_projection_pin_utf8=enc(after).decode(),field_changes=changes,added_fields=added,
  actual_544_request=actual_pin,actual_544_field_changes=changes544,excluded_self_reference="current_request_projection",
  full_field_forward_inverse=True,historical_execution_qualification_transferred=False,
  historical_proofs_restored=False,original_keys_unchanged_except=sorted(ALLOWED))
def object_inverse(before_raw,after,allowed):
 before=json.loads(before_raw);changed=sorted(k for k in set(before)|set(after)if k not in before or k not in after or before[k]!=after[k])
 need(set(changed)<=set(allowed),"only declared launch metadata changes")
 edits=[dict(key=k,before_present=k in before,before=before.get(k),after_present=k in after,after=after.get(k))for k in changed]
 forward=copy.deepcopy(before)
 for e in edits:
  if e["after_present"]:forward[e["key"]]=e["after"]
  else:forward.pop(e["key"])
 need(forward==after,"complete launch object forward")
 for e in reversed(edits):
  if e["before_present"]:forward[e["key"]]=e["before"]
  else:forward.pop(e["key"])
 need(forward==before,"complete launch object inverse")
 return dict(schema="r54.c8fd.original3043.complete-launch-object-inverse.v1",before=pin(before_raw),after=pin(enc(after)),
  whole_before_utf8=before_raw.decode(),whole_after_utf8=enc(after).decode(),field_changes=edits,
  complete_forward_and_reverse=True,original_resource_limits_unchanged=True,executed=False)
def execution_declaration(c,raw,kind,q,qp,lp,launch,out):
 native_inverse=put(out/kind/"COMPLETE_LAUNCH_FORWARD_INVERSE.json",object_inverse(raw[kind+"_launch"],launch,{"stdin","idempotency_key","host"}))
 prefix=json.loads(raw[kind+"_prefix_launch"]);prefix["request"]=qp
 prefix["output"]=str(out.parent/"prefix-actual"/kind);prefix["prefix_output"]=str(out.parent/"prefix-proof"/kind)
 need(prefix["controller"]==c["prefix_controller"]and prefix["interpreter"]==q["current_source_contract"]["python_execution_mapping"]["physical"],"exact unchanged original prefix controller and interpreter")
 need(prefix["timeout_seconds"]==600 and prefix["address_space_limit_bytes"]==4294967296 and prefix["cgroup_limit_claimed"]is False,"original complete prefix600s/4GiB-AS contract")
 prefix_inverse=put(out/kind/"COMPLETE_PREFIX_LAUNCH_INVERSE.json",object_inverse(raw[kind+"_prefix_launch"],prefix,{"request","output","prefix_output"}))
 prefix_pin=put(out/kind/"PREFIX_LAUNCH.json",prefix)
 operator_dir=Path(c["operator"]["path"]).parent
 need(c["operator_entry"]["path"]==str(operator_dir/"LOCAL_TASK_STAGE_ENTRY.py")and c["operator_records"]["path"]==str(operator_dir/"OPERATOR_RECORDS.py"),"original complete operator sibling code")
 common=["/usr/bin/python3","-I","-S","-B",c["operator"]["path"],"--launch",lp["path"],"--launch-sha256",lp["sha256"],
  "--controller",c["controller"]["path"],"--controller-sha256",c["controller"]["sha256"],"--task-kind","native3043",
  "--unit","heptatorch-r47-c8fd-original3043-"+kind+"-v1.service"]
 declaration=dict(schema="r54.c8fd.original3043.execution-declaration.v1",host="ai395",kind=kind,current_frozen_target=FROZEN_CURRENT,
  native_launched=False,numerical_qualification=None,all3043_original_serial_worker_unchanged=True,
  native_request=qp,native_launch=lp,native_launch_inverse=native_inverse,prefix_launch=prefix_pin,prefix_launch_inverse=prefix_inverse,
  prefix_command=["/usr/bin/python3","-I","-S","-B",c["prefix_runner"]["path"],prefix_pin["path"],prefix_pin["sha256"]],
  operator_prepare_command=common+["--output",str(out.parent/"operator-prepare"/kind)],
  operator_execute_command=common+["--output",str(out.parent/"operator-actual"/kind),"--execute"],
  prerequisites=["complete qualified preparation REPORT and terminal watched-input recheck","this role entire original prefix exit0 and PASS_COMPLETE_ORIGINAL3043_PREFIX_ONLY",
   "this role original operator prepare completed with unchanged1200s/4GiB cgroup contract","root-owned unique heavy-process window"],
  original_native_resources=dict(timeout_seconds=1200,memory_max_bytes=4294967296,nice=0,cpu_quota_percent=None),
  original_prefix_resources=dict(timeout_seconds=600,address_space_limit_bytes=4294967296,cgroup_limit_claimed=False),
  original_operator= {k:c[k]for k in("operator","operator_entry","operator_records")},
  no_qualification_transferred_between_roles=True,no_automatic_execution=True)
 return put(out/kind/"EXECUTION_DECLARATION.json",declaration)
def current_target_custody(c,raw):
 for key,expected in(
  ("target_index",FROZEN_CURRENT["canonical_source_index"]),
  ("target_composition",FROZEN_CURRENT["composition"]),
  ("target_origin",FROZEN_CURRENT["origin_source_index"]),
  ("target_member_map",FROZEN_CURRENT["member_path_map"]),
  ("target_native",FROZEN_CURRENT["native"]),
  ("target_cold_v4",FROZEN_CURRENT["cold_builds"][0]["report"]),
  ("target_cold_v5",FROZEN_CURRENT["cold_builds"][1]["report"]),
  ("target_source_handoff",FROZEN_CURRENT["source_success"]["handoff"]),
  ("target_source_final_report",FROZEN_CURRENT["source_success"]["final_report"])):
  need(c[key]==expected,"exact frozen current target row: "+key)
 ix=json.loads(raw["target_index"]);origin=json.loads(raw["target_origin"])
 composition=json.loads(raw["target_composition"]);mapping=json.loads(raw["target_member_map"])
 need(ix["original_index"]==c["target_origin"]and ix["parent_index"]==origin["original_index"]==origin["parent_index"]==c["target_composition"],"exact canonical-to-origin-to-c8fd index chain")
 need(ix["limits"]==origin["limits"]==composition["limits"]==FROZEN_CURRENT["limits"],"all original fourteen limits unchanged")
 need({k:ix[k]for k in FROZEN_CURRENT["counts"]}=={k:origin[k]for k in FROZEN_CURRENT["counts"]}==FROZEN_CURRENT["counts"],"exact full current source counts")
 need(ix["full_SOURCE_admission"]is None and origin["full_SOURCE_admission"]is None and composition["original_SOURCE_gate_qualified"]is False,"static index and composition are not actual SOURCE admission")
 need(mapping["original_source_index"]==mapping["original_index_bytes"]==c["target_index"]and mapping["original_origin_index"]==mapping["original_origin_index_bytes"]==c["target_origin"],"complete canonical/origin map identities")
 need(mapping["member_counts"]==dict(source82=82,client14=14,canonical_client14=14)and len(mapping["members"])==110,"all110 current map rows")
 members={}
 for group,directory,count in(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14)):
  need(len(ix[group])==count and ix[group]==origin[group],"entire current canonical/origin member group")
  for name,row in ix[group].items():
   need(composition["files"][directory+"/"+name]==ident(row),"exact c8fd physical member identity")
   need((group,name)not in members,"unique current110 member")
   members[(group,name)]=row;read(row)
 need(len(composition["files"])==len(members)==110,"closed full c8fd file population")
 seen=set()
 for row in mapping["members"]:
  key=(row["group"],row["name"]);need(key in members and key not in seen,"closed one-to-one current map")
  need(row["original"]==row["desktop"]==members[key]and row["original_put_fsync_and_full_readback"]is True and row["whole_utf8_roundtrip"]is True,"exact current path and whole bytes")
  seen.add(key)
 need(seen==set(members),"all110 mapped exactly once")
 builds=[json.loads(raw["target_cold_v4"]),json.loads(raw["target_cold_v5"])]
 for build in builds:
  need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["all_inputs_unchanged"]is True and build["objects_reused"]is False,"original complete independent cold record only")
  need(len(build["inputs"])==70 and len(build["units"])==64 and len(build["processes"])==65,"all original70/64/65 records")
  need(build["limits"]==FROZEN_CURRENT["limits"]and build["units_planned"]==64 and build["link_exit"]==0,"original fourteen build limits and complete64+link")
  need(dict(bytes=build["native_bytes"],sha256=build["native_sha256"])==ident(c["target_native"]),"exact a49 image in both cold records")
  need(all(p["started"]is True and p["exit_code"]==0 and p["stdout_EOF"]is True and p["stderr_EOF"]is True and p["stderr_bytes"]==0 for p in build["processes"]),"all65 original terminal records")
  need({k:build[k]for k in("functions","blocks","instructions")}=={k:FROZEN_CURRENT["counts"][k]for k in("functions","blocks","instructions")},"full current build counts")
 need([(r["name"],r["source_sha256"],r["object_bytes"],r["object_sha256"])for r in builds[0]["units"]]==[(r["name"],r["source_sha256"],r["object_bytes"],r["object_sha256"])for r in builds[1]["units"]],"both original builds and all64 complete object identities agree")
 need(builds[0]["inputs"]==builds[1]["inputs"]and builds[0]["stack"]==builds[1]["stack"],"same original70 inputs and full stack result")
 sh=json.loads(raw["target_source_handoff"]);sr=json.loads(raw["target_source_final_report"])
 need(sh["report"]==c["target_source_final_report"]and sr["report"]==FROZEN_CURRENT["source_success"]["parent_report"],"exact actually completed current SOURCE report chain")
 for result in(sh,sr):
  need(result["status"]==FROZEN_CURRENT["source_success"]["status"]and result["full_SOURCE_admission"]==FROZEN_CURRENT["source_success"]["qualification"],"exact actual current SOURCE success identity")
  need(result["source_index"]==c["target_index"]and result["original_index"]==c["target_origin"]and result["member_path_map"]==c["target_member_map"],"same exact current canonical/origin/map in actual SOURCE")
  need(result["full_original_semantic_core_reexecuted"]is True and result["pending_historical_semantic_groups"]==[],"all complete original SOURCE populations actually finished")
 need(sr["counts"]==FROZEN_CURRENT["counts"]and sr["prior_qualification_transferred"]is False,"exact current4470 actual SOURCE counts")
 need(sh["actual_cold"]is None and sh["actual_native"]is None and sr["native_executed"]is False,"actual SOURCE never grants cold or native admission")
 # This custody check retains actual SOURCE evidence and grants no machine-operator or numerical qualification.
def custody(c):
 raw={}
 for k,(size,digest)in IDS.items():
  need(ident(c[k])==dict(bytes=size,sha256=digest),"fixed original identity: "+k);raw[k]=read(c[k])
 current_target_custody(c,raw)
 old,cur=raw["published_controller"],raw["controller"]
 defs=definitions(old);need(len(defs)==13 and definitions(cur)==defs,"all thirteen original complete definitions")
 need(old.count(ANCHOR)==cur.count(ANCHOR)==1,"unique numerical tail")
 ot=old[old.index(ANCHOR)+1:];ct=cur[cur.index(ANCHOR)+1:]
 need(ot==ct and pin(ct)==TAIL,"unchanged whole numerical/Owner tail")
 inv=json.loads(raw["controller_inverse"])
 need(inv["whole_before_utf8"].encode()==old and inv["whole_after_utf8"].encode()==cur,"complete inverse endpoints")
 inverse(old,inv["edits"],cur)
 actual=inv["actual_544_execution"]
 need(actual["records"]["request"]["frozen_copy"]==c["actual544_request"],"exact actual544 request")
 ac=read(actual["records"]["controller"]["frozen_copy"])
 need(pin(ac)==dict(bytes=24741,sha256="f9864de3db5761a89838bf8f2909bde965a77069a288b58c1585d6db1db7e0f7"),"whole actual544 controller")
 inverse(ac,inv["actual_544_to_current_edits"],cur)
 bases={k:json.loads(raw[k])for k in("canonical","matching")}
 changed={k for k in bases["canonical"]if bases["canonical"][k]!=bases["matching"][k]}
 need(changed=={"client_kind","client_root","current_request_projection","output"},"only original role distinctions")
 for kind,q in bases.items():
  need(q["client_kind"]==kind and q["worker"]==c["controller"],"exact role and original worker")
  need(q["current_control_projection"]==c["controller_inverse"],"same complete controller inverse")
  need(q["original_case_controller"]==c["published_controller"]and q["original_case_request"]==c["published_request"],"whole original controller and request")
  need(q["new_execution_contract"]==inv["contract"],"original new-execution contract")
  need(q["new_execution_contract"]["selected_population"]==q["new_execution_contract"]["reference_population"]==3043,"full original population")
  projection(raw["published_request"],raw["actual544_request"],q,c["actual544_request"])
 return raw,bases
def qualified(c,ep):
 e=json.loads(read(ep))
 need(e["schema"]=="r47.current47.full3043.complete-endpoint.v1","explicit current endpoint")
 need(e["ready"]is True and e["full_SOURCE_admission"]is True,"actual complete SOURCE required")
 need(e["historical_qualification_transferred"]is False,"no inherited qualification")
 need(e["current_frozen_target"]==FROZEN_CURRENT,"complete explicit current endpoint target")
 need(e["source_index"]==c["target_index"]and e["native"]==c["target_native"],"only exact e04b canonical source and a49 native")
 need(e["client_roots"]==FROZEN_CURRENT["client_roots"],"exact current two client roots")
 need(e["binding_status"]==CURRENT_BINDING_STATUS and e["cold_status"]==CURRENT_COLD_STATUS,"current SOURCE/cold status; never old endpoint status")
 bq=json.loads(read(e["binding_request"]))
 m=types.ModuleType("_current47_full3043_binding");m.__file__=e["binding"]["path"]
 exec(compile(read(e["binding"]),m.__file__,"exec"),m.__dict__)
 ix,fact=m.verify(read,bq)
 for k in("source_index","cold_report","native"):need(bq[k]==e[k],"exact admitted endpoint: "+k)
 need(ix==json.loads(read(e["source_index"])),"whole current source index")
 target=json.loads(read(c["target_index"]))
 for group,count in(("source82",82),("client14",14),("canonical_client14",14)):
  need(len(ix[group])==len(target[group])==count and set(ix[group])==set(target[group]),"exact current110 member set")
  for name in target[group]:need(ident(ix[group][name])==ident(target[group][name]),"exact current110 member identity")
 need(fact["all65_record_bytes_checked"]is True and fact["all_stack_paths_recomputed"]is True,"complete actual65 and stack")
 clients=fact["complete_current_clients"]
 need(clients["all28_whole_files_checked"]is True and clients["separate_post_cold_overlay"]is False,"same complete clients")
 need(clients["source_index"]==clients["cold_source_index"]==e["source_index"],"same SOURCE/cold index")
 need(fact["status"]==e["binding_status"],"actual binding status")
 need(fact["complete_source_and_cold"]["status"]=="PASS_RECORDED_CUMULATIVE_SOURCE_AND_ACTUAL65_ONLY","actual complete SOURCE/original65 contract")
 complete=fact["complete_source_and_cold"];source=complete["source"]
 need(complete["source_index"]==c["target_index"]and complete["native"]==c["target_native"],"same current source and native inside the entire binding fact")
 need(complete["original14_limits_unchanged"]is True,"full original fourteen limits in current authority")
 need(source["current_endpoint"]==dict(source_index=c["target_index"],original_index=c["target_origin"],member_path_map=c["target_member_map"]),"current SOURCE fact binds complete canonical/origin/map")
 need(source["counts"]==FROZEN_CURRENT["counts"]and source["limits"]==FROZEN_CURRENT["limits"],"current complete SOURCE physical counts and original limits")
 need(source["actual_source_report"]==c["target_source_final_report"]and source["actual_source_handoff"]==c["target_source_handoff"]and source["source_report"]==FROZEN_CURRENT["source_success"]["parent_report"],"the new completed SOURCE, never a prior successful endpoint")
 need(source["full_SOURCE_admission"]==complete["full_SOURCE_admission"]=="PASS_ORIGINAL64_14_CURRENT4470_CLIENT_OWNER_ADJOINT_ALL_QUERY"and source["all_current110_SOURCE_and_cold_input_bytes_equal"]is True,"actual exact current SOURCE admission and all110 cold members")
 sc=json.loads(read(bq["source_cold_endpoint"]))
 need(sc["source_index"]==e["source_index"],"actual SOURCE/cold current index")
 cold=json.loads(read(e["cold_report"]))
 need(cold["status"]==e["cold_status"]and cold["source_index"]==e["source_index"]and cold["native"]==e["native"],"actual cold report")
 for kind,group in(("canonical","canonical_client14"),("matching","client14")):
  root=Path(e["client_roots"][kind])
  for rel,row in ix[group].items():need(row["path"]==str(root/rel),"exact client root");read(row)
 for row in ix["source82"].values():read(row)
 read(e["native"])
 return e,sc,fact
def main():
 p=argparse.ArgumentParser();p.add_argument("--control-inputs",required=True);p.add_argument("--self-check",action="store_true");p.add_argument("--endpoint")
 args=p.parse_args();need(args.self_check!=bool(args.endpoint),"select self-check or complete endpoint")
 cb=Path(args.control_inputs).read_bytes();c=json.loads(cb);raw,bases=custody(c)
 result=dict(schema="r47.current47.original3043-request-preparation.v1",original_controller=c["controller"],
  whole_original_tail=TAIL,unchanged_original_definitions=13,selected_cases=3043,batches_per_client=24,
  native_children_per_client=48,original_release_before_strict_diff=True,timeout_seconds=1200,
  memory_max_bytes=4294967296,original_observations_comparison_owner_and_population_unchanged=True,
  numerical_executed=False,full_SOURCE_admission=None,ready=False,current_frozen_target=FROZEN_CURRENT)
 if args.self_check:
  out=Path(c["self_check_output"]);out.mkdir(parents=True,exist_ok=False)
  result.update(status="PASS_ORIGINAL3043_CUSTODY_AND_REQUEST_PROJECTIONS_ONLY",complete_forward_inverse_roles=["canonical","matching"])
 else:
  path=Path(args.endpoint);eb=path.read_bytes();ep=dict(path=str(path),**pin(eb));e,sc,fact=qualified(c,ep)
  out=Path(c["prepared_output"]);out.mkdir(parents=True,exist_ok=False);roles={}
  for kind in("canonical","matching"):
   q=copy.deepcopy(bases[kind])
   for k in("binding","binding_request","source_index","cold_report","native"):q[k]=e[k]
   q["cold_authority"]=sc["cold_authority"];q["client_root"]=e["client_roots"][kind];q["output"]=str(Path(c["native_output"])/kind)
   q["current_source_contract"]["binding_status"]=e["binding_status"];q["current_source_contract"]["cold_status"]=e["cold_status"]
   need(q["current_source_contract"]["ready"]is True,"qualified request ready")
   proof=projection(raw["published_request"],raw["actual544_request"],q,c["actual544_request"])
   pp=put(out/kind/"COMPLETE_REQUEST_FORWARD_INVERSE.json",proof);q["current_request_projection"]=pp
   qb=enc(q);qp=put(out/kind/"REQUEST.json",qb)
   launch=dict(host="ai395",executable=q["current_source_contract"]["python_execution_mapping"]["physical"]["path"],
    args=["-I","-S","-B",q["worker"]["path"]],stdin=qb.decode(),cwd="/home/qq/HeptaTorch-work",
    env={"PYTHONHASHSEED":"0"},timeout_seconds=1200,memory_max_bytes=4294967296,nice=0,
    cpu_quota_percent=None,idempotency_key="r54-c8fd-original3043-"+e["source_index"]["sha256"][:16]+"-"+kind+"-v1")
   lp=put(out/kind/"LAUNCH.json",launch)
   declaration=execution_declaration(c,raw,kind,q,qp,lp,launch,out)
   roles[kind]=dict(request=qp,inverse=pp,launch=lp,execution_declaration=declaration)
  result.update(status="PASS_CURRENT_COMPLETE_SOURCE_COLD_BOUND_ORIGINAL3043_PREPARATION_ONLY",
   ready=True,full_SOURCE_admission=True,endpoint=ep,actual_binding=fact,roles=roles)
 for row in list(WATCH.values()):read(row)
 result["watched_inputs"]=WATCH;result["control_inputs"]=put(out/"CONTROL_INPUTS.raw.json",cb)
 rp=put(out/"REPORT.json",result)
 print(json.dumps(dict(status=result["status"],report=rp,ready=result["ready"],numerical_executed=False),sort_keys=True),flush=True)
if __name__=="__main__":main()
