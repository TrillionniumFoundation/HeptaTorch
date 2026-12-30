"""Freeze a minimal exact-base unified110 materializer; no H process or ref mutation."""
import ast,base64,copy,hashlib,json,types,zlib
from pathlib import Path
P=Path(__file__).resolve().parent
O=Path("/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1")
I=O/"integration"
N=Path("/tmp/heptatorch-numeric-copy-phase64-v1/candidate")
D=P/"source110-v1"
H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(name,b):
 p=D/name;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:p.write_bytes(b)
 assert p.read_bytes()==b
def jsonfile(name):return json.loads((P/"inputs"/name).read_bytes())
def assigned(source,name):
 for n in ast.parse(source).body:
  if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets):return ast.get_source_segment(source,n)
 raise AssertionError(name)
def main():
 before=(I/"MATERIALIZE_SOURCE110.v2.py").read_bytes()
 assert pin(before)==dict(bytes=39823,sha256="5e4e68f8c2f1d6f882a73ba001749259a90799a84a09341703e8fa0ace48208f")
 oldpacket_raw=(I/"PACKET.json").read_bytes();oldpacket=json.loads(oldpacket_raw);oldq=oldpacket["request"]
 old=jsonfile("NUMERIC_SOURCE_INDEX.actual.json");origin=jsonfile("NUMERIC_ORIGIN_INDEX.actual.json")
 oldmap=jsonfile("NUMERIC_MEMBER_MAP.actual.json");prior=jsonfile("NUMERIC_MATERIALIZATION_REPORT.actual.json")
 patchraw=(P/"client-bridge-v1/NUMERIC_TO_UNIFIED_WHOLE_INVERSE.json").read_bytes();patch=json.loads(patchraw)
 assert pin(patchraw)==dict(bytes=418734,sha256="b04d45b299cec16f1ab25856403308d07cf3cd19c8daeacf36caa17c86a849d3")
 manifest_old=(O/"MATCHING_CLIENT_CANDIDATE.v2.json").read_bytes()
 assert pin(manifest_old)==dict(bytes=6115,sha256="a596abdf71816b504a67a1442c7769fe844cbd3fd130b77103df7cd9ec80353b")
 manifest=json.loads(manifest_old)
 manifest.update(schema="r54.unified-matching-copy-phase64.client-candidate.v1",source_archive=None,source_index=pin((P/"inputs/NUMERIC_SOURCE_INDEX.actual.json").read_bytes()))
 manifest["original_files"]=[dict(path=n,**{k:r[k]for k in("bytes","sha256")})for n,r in sorted(old["client14"].items())]
 manifest["candidate_files"]=[dict(path=n,**(patch["candidate"]if n=="heptatorch/_tensor.py"else{k:r[k]for k in("bytes","sha256")}))for n,r in sorted(old["client14"].items())]
 manifestraw=enc(manifest)
 q=copy.deepcopy(oldq)
 q.update(schema="r54.unified-matching-copy-phase64.complete110-materialization-request.v1",
  output=H+"/r54-unified-matching-copy-phase64-source110-v1",
  staging=H+"/r54-unified-matching-copy-phase64-source110-v1.staging",
  source_index=oldmap["source_index"],origin_index=oldmap["origin_index"],
  member_map=prior["member_path_map"],patch_inverse=pin(patchraw),patch_manifest=pin(manifestraw),
  original_tensor=patch["original"],candidate_tensor=patch["candidate"],index_keys=sorted(old),
  limits=old["limits"],counts={k:old[k]for k in oldq["counts"]},
  parent_materialization=dict(path=H+"/r54-smallint-copy-phase64-source-v2/REPORT.json",**pin((P/"inputs/NUMERIC_MATERIALIZATION_REPORT.actual.json").read_bytes())),
  parent_source_relation=prior["derivation"],
  native=dict(path=H+"/r54-smallint-copy-phase64-supervised65-actual-v1/cold/heptatorch",bytes=16773120,sha256="a124e74ce721726eecc800a92857529f5876d44f2dccd92e1b7634392947734b"))
 assert q["original3043"]==oldq["original3043"]and q["limits"]==oldq["limits"]
 packet=dict(request=q,patch_inverse_utf8=patchraw.decode(),patch_manifest_utf8=manifestraw.decode())
 packetraw=enc(packet);assert len(packetraw)<1048576
 data={}
 for key,name in (("source_index","NUMERIC_SOURCE_INDEX.actual.json"),("origin_index","NUMERIC_ORIGIN_INDEX.actual.json"),("member_map","NUMERIC_MEMBER_MAP.actual.json"),("parent_materialization","NUMERIC_MATERIALIZATION_REPORT.actual.json"),("parent_source_relation","NUMERIC_SOURCE_RELATION.actual.json")):
  raw=(P/"inputs"/name).read_bytes();assert pin(raw)=={k:q[key][k]for k in("bytes","sha256")};data[q[key]["path"]]=raw
 for group,folder,count in (("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14)):
  assert len(old[group])==count
  for name,row in old[group].items():
   raw=(N/folder/name).read_bytes();assert pin(raw)=={k:row[k]for k in("bytes","sha256")};data[row["path"]]=raw
 assert len(data)==115 and sum(map(len,data.values()))==33766890
 source=before.decode();edits=[]
 def edit(label,a,b):
  nonlocal source
  assert a!=b and source.count(a)==1,label
  current=source.encode();at=len(source[:source.index(a)].encode());source=source.replace(a,b,1)
  edits.append(dict(label=label,before=a,after=b,offset=at,whole_before=pin(current),whole_after=pin(source.encode())))
 derive=next(ast.get_source_segment(source,n)for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)and n.name=="derive")
 newderive=derive.replace('old_map["original_source_index"]==q["source_index"]','old_map["source_index"]==q["source_index"]').replace('old_map["original_origin_index"]==q["origin_index"]','old_map["origin_index"]==q["origin_index"]')
 assert newderive!=derive
 anchor=' old=parse(old_raw);origin=parse(origin_raw);old_map=parse(old_map_raw)'
 addition=''' old=parse(old_raw);origin=parse(origin_raw);old_map=parse(old_map_raw)
 parent_raw=take(q["parent_materialization"]);numeric_raw=take(q["parent_source_relation"])
 parent=parse(parent_raw);numeric=parse(numeric_raw)
 need(parent["schema"]=="r54.copy-entry-phase64.complete110-materialization-proof.v1"
      and parent["status"]=="PASS_COMPLETE110_SOURCE_PREPARATION_ONLY"
      and parent["all_outputs_whole_readback"]is True and parent["source_members"]==110
      and parent["changed_members"]==6 and parent["unchanged_members"]==104
      and parent["whole_reads"]==228 and len(parent["whole_input_rows"])==114
      and len(parent["runtime_input_readback"])==342,"entire actual numeric-parent materialization record")
 need(parent["source_index"]==q["source_index"]and parent["origin_index"]==q["origin_index"]
      and parent["member_path_map"]==q["member_map"]and parent["derivation"]==q["parent_source_relation"],
      "all four complete actual numeric-parent metadata bindings")
 need(parent["full_SOURCE_admission"]is None and parent["full_PyTorch_qualification"]is None
      and parent["models_executed"]is False and parent["source_compiler_linker_native_executed"]is False,
      "numeric materialization is not a complete SOURCE or native qualification")
 need(numeric["schema"]=="r54.copy-entry-phase64.complete110-source-relation.v1"
      and numeric["status"]=="PASS_COMPLETE110_SOURCE_RELATION_ONLY"
      and numeric["all104_unchanged"]is True and numeric["all110_reverse_equal"]is True
      and numeric["full_SOURCE_admission"]is None and numeric["native_executed"]is False,
      "complete original numeric source relation without qualification transfer")
 need(numeric["members"]==old_map["members"]and len(numeric["members"])==110
      and old_map["changed_members"]==6 and old_map["unchanged_members"]==104
      and old_map["whole_derivation"]==q["parent_source_relation"],"entire numeric110 map and relation")
 members={(x["group"],x["name"]):x for x in numeric["members"]}
 need(len(members)==110 and sum(x["byte_equal"]is True for x in members.values())==104,
      "complete nonduplicated parent member population")
 for group,directory,count in GROUPS:
  need(len(old[group])==count,"complete original numeric group")
  for name,entry in old[group].items():
   need(members[(group,name)]["after"]==entry
        and parent["output_rows"]["candidate/"+directory+"/"+name]==entry,
        "all110 current numeric bytes are bound by both actual prior records")
 need(parent["after_counts"]=={k:q["counts"][k]for k in("functions","blocks","instructions")}
      and all(numeric["current_summary"][k]==q["counts"][k]for k in("functions","blocks","instructions"))
      and numeric["current_summary"]["units_planned"]==q["counts"]["unit_count"]==64
      and numeric["complete64_external_call_occurrences"]=={"before":26480,"after":q["counts"]["external_calls"]},
      "exact changed physical count tuple retained, with no limit increase")'''
 assert newderive.count(anchor)==1;newderive=newderive.replace(anchor,addition,1)
 assert newderive.count("32993978")==1 and newderive.count("32996973")==1
 newderive=newderive.replace("32993978","32991461").replace("32996973","32994456")
 newderive=newderive.replace("r54.matching-inspection.","r54.unified-matching-copy-phase64.")
 oldfact='original_endpoint={k:q[k]for k in("source_index","origin_index","member_map")},members=relation'
 newfact='original_endpoint={k:q[k]for k in("source_index","origin_index","member_map")},parent_numeric_materialization=q["parent_materialization"],parent_numeric_source_relation=q["parent_source_relation"],native_target_is_prior_reference_only=True,members=relation'
 assert newderive.count(oldfact)==1;newderive=newderive.replace(oldfact,newfact,1)
 edit("explicit unified derive with complete numeric parent",derive,newderive)
 edit("complete actual input-count label","all113 inputs contain exact110 original members","all115 inputs contain exact110 original members")
 edit("fresh unqualified handoff schema","r54.matching-inspection.complete110-materialization-handoff.v1","r54.unified-matching-copy-phase64.complete110-materialization-handoff.v1")
 edit("frozen unified request",assigned(source,"FROZEN"),"FROZEN=json.loads("+repr(json.dumps(q,separators=(",",":")))+")")
 edit("entire unified stdin packet",assigned(source,"PACKET_PIN"),"PACKET_PIN="+repr(pin(packetraw)))
 m=types.ModuleType("_unified110_prepared");exec(compile(source,"MATERIALIZE_UNIFIED_SOURCE110.v1.py","exec"),m.__dict__)
 guard={};exec(compile((O/"ORIGINAL_NO_EFFECTS.py").read_bytes(),"original_no_effects","exec"),guard);effects=guard["NoEffects"]()
 with effects:files,proof=m.derive(lambda row:data[row["path"]],packet)
 assert effects.events==[]and effects.stdout.getvalue()==effects.stderr.getvalue()==""
 assert len(files)==120 and proof["whole_reads"]==230 and len(proof["whole_input_rows"])==115 and len(proof["python_syntax_rows"])==43
 expected={n:pin(b)for n,b in sorted(files.items())}
 edit("entire exact unified120 outputs",assigned(source,"EXPECTED_OUTPUTS"),"EXPECTED_OUTPUTS=json.loads("+repr(json.dumps(expected,separators=(",",":")))+")")
 after=source.encode();ast.parse(after);compile(after,"MATERIALIZE_UNIFIED_SOURCE110.v1.py","exec")
 inverse=dict(schema="r54.unified-source110.complete-controller-inverse.v1",before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=source),edits=edits,whole_forward_equal=True,whole_reverse_equal=True)
 assert m.inverse(inverse,after)==dict(before=pin(before),after=pin(after),edits=len(edits))
 olddefs={n.name:ast.get_source_segment(before.decode(),n)for n in ast.parse(before).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 newdefs={n.name:ast.get_source_segment(source,n)for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 unchanged=[n for n in olddefs if n not in("derive","main")]
 assert len(unchanged)==17 and all(olddefs[n]==newdefs[n]for n in unchanged)
 oldlaunch_raw=(I/"MATERIALIZATION_EXECUTION_ARGS.v2.json").read_bytes();launch=json.loads(oldlaunch_raw)
 launch.update(args=["-I","-S","-B","-c",source],stdin=packetraw.decode(),idempotency_key="r54-unified-matching-copy-phase64-source110-materialize-v1")
 assert (launch["host"],launch["timeout_seconds"],launch["memory_max_bytes"],launch["nice"])==("ai395",35,268435456,19)
 launchraw=enc(launch);launchinverse=enc(m.metadata_inverse(oldlaunch_raw,launchraw))
 z=zlib.compress(launchinverse,9);assert zlib.decompress(z)==launchinverse
 envelope=enc(dict(schema="r54.unified-source110.complete-launch-inverse-envelope.v1",encoding="base64+zlib",compressed=pin(z),decoded=pin(launchinverse),data_base64=base64.b64encode(z).decode(),whole_decoded_inverse_verified=True,original_resources_unchanged=True))
 for name,raw in files.items():
  if not name.startswith("candidate/"):put("expected/"+name,raw)
 for name,raw in(("REQUEST.json",enc(q)),("PACKET.json",packetraw),("CLIENT_MANIFEST.json",manifestraw),("EXPECTED_OUTPUTS.json",enc(expected)),("DERIVATION_PROOF.local.json",enc(proof)),("MATERIALIZE_UNIFIED_SOURCE110.v1.py",after),("SOURCE_CONTROLLER_WHOLE_INVERSE.json",enc(inverse)),("REQUEST_WHOLE_METADATA_INVERSE.json",enc(m.metadata_inverse(enc(oldq),enc(q)))),("CLIENT_MANIFEST_WHOLE_METADATA_INVERSE.json",enc(m.metadata_inverse(manifest_old,manifestraw))),("MATERIALIZATION_EXECUTION_ARGS.json",launchraw),("LAUNCH_WHOLE_INVERSE.zlib_base64.json",envelope)):
  put(name,raw)
 summary=dict(schema="r54.unified-source110.local-full-preparation.v1",status="PASS_COMPLETE_LOCAL_DERIVE_WITH_ORIGINAL_NOEFFECTS",
  source=pin(after),packet=pin(packetraw),launch=pin(launchraw),controller_inverse_steps=len(edits),
  unchanged_functions_and_classes=unchanged,whole_fixed_inputs=115,fixed_input_bytes=33766890,
  complete_derive_reads=230,expected_actual_runtime_reads=345,complete_outputs=120,
  source_members=110,unchanged_numeric_members=109,AST=43,original14_limits=q["limits"],
  physical_counts=q["counts"],candidate_tensor=q["candidate_tensor"],new_endpoint={k:proof[k]for k in("source_index","origin_index","member_path_map")},
  local_NoEffects_events=effects.events,H_operations=0,full_SOURCE_admission=None,cold_qualification=None,original32_qualification=None,original3043_qualification=None)
 put("LOCAL_PREPARATION_REPORT.json",enc(summary))
 print(json.dumps(summary,sort_keys=True))
if __name__=="__main__":main()

