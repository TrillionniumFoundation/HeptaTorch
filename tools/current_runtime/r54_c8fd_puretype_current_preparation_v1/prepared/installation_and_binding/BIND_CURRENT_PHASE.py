"""Bind only recorded current R54 inputs for each original complete ScalarType stage.
No processes, filesystem writes, registry edits or evidence-selected code execution.
"""
import ast,copy,hashlib,json,re
from pathlib import PurePosixPath
FIXED=json.loads("{\"root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1\",\"profile\":{\"schema\":\"heptatorch.puretype.current-r54-c8fd.cold-pair-profile.v1\",\"base_commit\":\"34ca28b9d5be7ce445fbf466d45e002a59b67664\",\"repository\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/repository\",\"paired\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/puretype-native-r54-v1/paired\",\"composition_index\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-candidate-source-v5b/SOURCE_INDEX.json\",\"bytes\":22939,\"sha256\":\"c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a\"},\"portable_index\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/repository/runtime/current110_r54/SOURCE_INDEX.json\",\"bytes\":20161,\"sha256\":\"9b2a4d776a78ba49fe08eb9631ec8b2390783b649d23430894d2155a59ae7c4b\"},\"source\":{\"bytes\":15712633,\"sha256\":\"8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395\"},\"native\":{\"bytes\":16773120,\"sha256\":\"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef\"},\"functions\":4470,\"first\":{\"root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-cold-v4\",\"candidate\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-candidate-source-v5b/candidate\",\"build\":{\"bytes\":109077,\"sha256\":\"c958e7c2c8780429c99aecb705535ddc22ffb7922df9522654f755e761a53254\"}},\"second\":{\"root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-cold-v5\",\"candidate\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-candidate-source-v5b/candidate\",\"build\":{\"bytes\":109082,\"sha256\":\"40842f42517ef407a5d14a594917d1c35d9e189bf4ecdcd58db885da400fc3ca\"}},\"controls\":{\"tests/integrated_compat_r53_v1/common.py\":{\"bytes\":7829,\"sha256\":\"2898490c9c252f2311f504ed287255f018418349e72898fac61c4c7c5ddad392\"},\"tests/integrated_compat_r53_v1/verify.py\":{\"bytes\":15075,\"sha256\":\"cd767a69e8642248ed84c65fb18d67445b5b6890670aa170f11e47570d24379f\"},\"tests/integrated_compat_r53_v1/FROZEN_INPUTS.json\":{\"bytes\":4465,\"sha256\":\"035fa90fb485d4301b05b3492f0e06288a0ff46b28758ad9a7dfa3cc2f4a396e\"},\"tests/integrated_compat_r53_v1/FIXED_PLANS.json\":{\"bytes\":52729,\"sha256\":\"2db1b68d1d2a1721bd0163475d140b1f6eee1181cb1c21d51bc2766e0b04048c\"}},\"builder\":{\"bytes\":18797,\"sha256\":\"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46\"},\"stack_reader\":{\"bytes\":4962,\"sha256\":\"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92\"},\"qualification\":{\"full_contract\":false,\"registry_changed\":false,\"original_SOURCE\":false,\"whole_pytorch\":false,\"old_R53_native_qualification_transferred\":false},\"canonical_index\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/CANONICAL_SOURCE_INDEX.json\",\"bytes\":41463,\"sha256\":\"e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672\"},\"origin_index\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/ORIGIN_SOURCE_INDEX.json\",\"bytes\":41460,\"sha256\":\"0dd9e43aae796df57d0469b4817ad83385351ab8da82d34f75885e708214273e\"},\"member_path_map\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/MEMBER_PATH_MAP.json\",\"bytes\":96385,\"sha256\":\"60ccb3bdcd74ff4d55f79be3ac76faa6f442eaebb7916162557a890020f6a22d\"},\"type_source_relation\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/SOURCE_RELATION.json\",\"bytes\":196803,\"sha256\":\"4217f0ebe28f1d44e414d1a4e90115a53a8399d28b6b8ee172342325e39bea29\"},\"supervised_native\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-supervised65-actual-v2/cold/heptatorch\",\"bytes\":16773120,\"sha256\":\"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef\"},\"toolchain\":{\"stack-linker-session\":{\"path\":\"/home/qq/heptatorch-work/9104446caa89/r51-fresh/toolchain/stack-linker-session\",\"bytes\":450560,\"sha256\":\"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68\"},\"stack-module-compiler\":{\"path\":\"/home/qq/heptatorch-work/9104446caa89/r51-fresh/toolchain/stack-module-compiler\",\"bytes\":729088,\"sha256\":\"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f\"}}},\"assets\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/R54_PURETYPE_NATIVE_ASSETS.json\",\"bytes\":4061222,\"sha256\":\"0a4294b9df0807839eb87c068b0724ed1108a88f828f8a4d1d61efc17abf2317\"},\"copy_files\":[{\"source\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-candidate-source-v5b/candidate/source82/tools/current_runtime/source/runtime.hepta\",\"bytes\":15712633,\"sha256\":\"8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395\"},\"destination\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/puretype-native-r54-v1/paired/composed/aggregate.hepta\"},{\"source\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-supervised65-actual-v2/cold/heptatorch\",\"bytes\":16773120,\"sha256\":\"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef\"},\"destination\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/puretype-native-r54-v1/paired/native-first/heptatorch\"}],\"templates\":{\"native_request\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/puretype-bind-controls-v1/NATIVE_REQUEST.unbound.json\",\"bytes\":32673,\"sha256\":\"97bc26ae2ac145e3b32d1a4aee4551cc7ec9be76a723c68cabd0759147942480\"},\"native_launch\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/puretype-bind-controls-v1/NATIVE_LAUNCH.unbound.json\",\"bytes\":34838,\"sha256\":\"921cbf5efd29f37d2fbfd891d82b0ff2bb98fa24960be2d547fb0dbf4cf6b3a9\"},\"capture_request\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/puretype-bind-controls-v1/CAPTURE_REQUEST.unbound.json\",\"bytes\":23837,\"sha256\":\"fc772c3ffdb74caadd3a43fc26e5e3f2c442ee838185bb39711b21741010d2b6\"},\"capture_launch\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/puretype-bind-controls-v1/CAPTURE_LAUNCH.unbound.json\",\"bytes\":27181,\"sha256\":\"b2a2c2be01c207e703b61fae7e7ddf0e8642294cef1f6ea7220f0918769235aa\"},\"verifier\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/puretype-bind-controls-v1/VERIFIER_CURRENT.unbound.py\",\"bytes\":128068,\"sha256\":\"63cf5656333951d87d857030d2ba3317c13874eb80e724a51c6506295dd9008b\"},\"verifier_inverse\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/puretype-bind-controls-v1/VERIFIER_CURRENT_WHOLE_INVERSE.json\",\"bytes\":304526,\"sha256\":\"84d99547f4a00275290dd504fb93bc9d3fe6e2a20a3c292c34f2733b8931e6ac\"},\"contract_request\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/puretype-bind-controls-v1/FULL_CONTRACT_REQUEST.unbound.json\",\"bytes\":1714,\"sha256\":\"929382eab1235f052dc6437fc8b1ab7ac1e54b10c1bf0e2f5277825247fa7461\"},\"contract_launch\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/puretype-bind-controls-v1/FULL_CONTRACT_LAUNCH.unbound.json\",\"bytes\":580899,\"sha256\":\"31b4331abaa2c08f903de3115b00d869072827367b9fc0c5a2515ce19d5124f2\"}},\"reference\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/reference-input/reference.zip\",\"bytes\":11629329,\"sha256\":\"6ca6140625b359e96c0f87061a7bde9a71668e863113cdfe1069f08fae227ef0\"},\"native_root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/puretype-r54-observation-v1\",\"capture_root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/current-r54-contract-root-v1\",\"materialization_report\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/MATERIALIZATION_REPORT.json\",\"expected_qualified_manifest\":{\"bytes\":18755,\"sha256\":\"ecd8dd2f6e47a1dec269905aafcfc32b3645ec00ab82b1ed7b9b5f8e5802aae6\"}}")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(rows):
 value={}
 for k,v in rows:need(k not in value,"duplicate JSON key");value[k]=v
 return value
def parse(raw):return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError("nonfinite "+x)))
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def identity(row):return{k:row[k]for k in("path","bytes","sha256")}
def metadata_inverse(before,after,fields):
 a,b=parse(before),parse(after);restored=copy.deepcopy(b)
 need(set(b)==set(a)and len(set(fields))==len(fields),"same metadata keys")
 for name in fields:restored[name]=a[name]
 need(restored==a and all(a[k]!=b[k]for k in fields),"only declared fields changed")
 return dict(before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),fields=fields,whole_forward_equal=True,whole_reverse_equal=True)
def constant(raw,name):
 text=raw.decode();nodes=[n for n in ast.parse(text).body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id==name]
 need(len(nodes)==1,"one source-owned constant")
 node=nodes[0];value=node.value
 need(isinstance(value,ast.Call)and isinstance(value.func,ast.Attribute)and isinstance(value.func.value,ast.Name)and value.func.value.id=="json"and value.func.attr=="loads"and len(value.args)==1 and isinstance(value.args[0],ast.Constant)and type(value.args[0].value)is str,"literal source-owned JSON")
 return ast.get_source_segment(text,node),parse(value.args[0].value)
def derive(read,q):
 need(type(q)is dict and set(q)=={"schema","ready","phase","report","terminal","summary"}and q["schema"]=="r54.c8fd.puretype-bind-actual-inputs.v1","closed phase request")
 need(q["ready"]is True and q["phase"]in("native","capture","contract"),"unbound ScalarType binding request rejected before input reads")
 seen={};outputs={}
 def take(row):
  need(type(row)is dict and set(row)=={"path","bytes","sha256"}and type(row["bytes"])is int and row["bytes"]>=0 and re.fullmatch("[0-9a-f]{64}",row["sha256"])is not None,"exact complete byte row")
  path=PurePosixPath(row["path"]);need(path.is_absolute()and str(path)==row["path"]and ".."not in path.parts,"ordinary fixed input path")
  raw=read(row);need(type(raw)is bytes and pin(raw)=={k:row[k]for k in("bytes","sha256")},"whole pinned bytes")
  need(row["path"]not in seen or seen[row["path"]]==row,"stable input identity");seen[row["path"]]=dict(row);return raw
 def template(name):return take(FIXED["templates"][name])
 def emit(name,raw):
  need(name not in outputs and PurePosixPath(name).name==name,"unique relative output")
  outputs[name]=dict(name=name,**pin(raw),whole_utf8=raw.decode())
  return{key:outputs[name][key]for key in("name","bytes","sha256")}
 profile=FIXED["profile"];phase=q["phase"]
 need(type(q["report"])is dict,"actual report required")
 expected={"native":FIXED["materialization_report"],"capture":FIXED["native_root"]+"/actual/report.json","contract":FIXED["capture_root"]+"/CAPTURE_REPORT.json"}[phase]
 need(q["report"]["path"]==expected,"exact current phase report path")
 report_raw=take(q["report"]);report=parse(report_raw)
 if phase=="native":
  need(q["terminal"]is None and q["summary"]is None and report["status"]=="PASS_EXACT_CURRENT_CONTROL_MATERIALIZATION_ONLY"and report["root"]==FIXED["root"],"actual create-only installation required")
  assets=parse(take(FIXED["assets"]));need(len(assets["files"])==99,"all99 original/current native source controls")
  for row in assets["files"]:take(identity(row))
  for row in FIXED["copy_files"]:
   raw=take(row["source"]);target=dict(path=row["destination"],**pin(raw))
   need(take(target)==raw,"both complete paired copies equal their actual current sources")
  before=template("native_request");request=parse(before)
  need(request["ready"]is False,"original unbound native request")
  request["ready"]=True;after=enc(request)
  emit("NATIVE_REQUEST.ready.json",after)
  emit("NATIVE_REQUEST_READY_INVERSE.json",enc(metadata_inverse(before,after,["ready"])))
  before=template("native_launch");launch=parse(before)
  need(launch["stdin"].encode()==template("native_request")and launch["timeout_seconds"]==1800 and launch["memory_max_bytes"]==4294967296,"original1800/4GiB native outer boundary")
  launch["stdin"]=after.decode();emit("NATIVE_LAUNCH.ready.json",enc(launch))
  emit("NATIVE_LAUNCH_READY_INVERSE.json",enc(metadata_inverse(before,enc(launch),["stdin"])))
 elif phase=="capture":
  need(report["status"]=="PASS_COMPLETE_NATIVE_TYPE_OBSERVATIONS_AND_ORIGINAL_LIVE_FAMILY_CONTROLS"and report["error"]is None and report["source"]==profile["source"]and report["native"]==profile["native"]and report["functions"]==4470,"actual current complete observer result")
  expected_counts=dict(matrix_observations=4608,family_controls=2,frames=4961,complete_Owner_endpoints=9922,repeated_semantics=108,protocol_boundaries=117,frame_boundaries=12,foreign_interleaved_refusals=4)
  need(all(report[k]==v for k,v in expected_counts.items()),"all original observed populations")
  need(report["native_executed"]is True and report["Torch_executed"]is False and report["strict_Torch_qualified"]is False,"native-only stage boundary")
  need(q["terminal"]["path"]==FIXED["native_root"]+"/process/terminal.json"and q["summary"]["path"]==FIXED["native_root"]+"/suite-summary.json","exact new supervisor records")
  terminal=parse(take(q["terminal"]));summary=parse(take(q["summary"]))
  need(terminal["started"]is True and terminal["exit_code"]==0 and terminal["timeout_seconds"]==1500 and terminal["stdout_EOF"]is True and terminal["stderr_EOF"]is True and terminal["stderr_bytes"]==0 and not any(terminal.get(k)for k in("timed_out","error","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"original1500 complete successful native supervisor")
  need(terminal["argv"]==["/usr/bin/python3","-I","-S","-B",FIXED["root"]+"/observer-current-v1/native.py","--config",FIXED["native_root"]+"/config.json","--output",FIXED["native_root"]+"/actual"],"exact original observer command")
  need(summary["status"]=="PASS_ACTUAL_NATIVE_PURETYPE_4608_AND_CONTROLS"and summary["process"]==terminal and summary["report"]==pin(report_raw),"same whole native summary and terminal")
  for stream in("stdout","stderr"):
   take(dict(path=FIXED["native_root"]+"/process/runner."+stream,bytes=terminal[stream+"_bytes"],sha256=terminal[stream+"_sha256"]))
  take(FIXED["reference"])
  before=template("capture_request");request=parse(before);need(request["ready"]is False and request["execution"]is None,"unbound current capture")
  request.update(ready=True,execution=q["report"]);after=enc(request)
  emit("CAPTURE_REQUEST.ready.json",after);emit("CAPTURE_REQUEST_READY_INVERSE.json",enc(metadata_inverse(before,after,["ready","execution"])))
  before=template("capture_launch");launch=parse(before)
  need(launch["stdin"].encode()==template("capture_request")and launch["timeout_seconds"]==65 and launch["memory_max_bytes"]==536870912,"original30CPU/60alarm/65outer512MiB capture boundary")
  launch["stdin"]=after.decode();emit("CAPTURE_LAUNCH.ready.json",enc(launch));emit("CAPTURE_LAUNCH_READY_INVERSE.json",enc(metadata_inverse(before,enc(launch),["stdin"])))
 else:
  need(q["terminal"]is None and q["summary"]is None and report["schema"]=="heptatorch.r54.c8fd.puretype.complete-evidence-capture.v1"and report["status"]=="PASS_COMPLETE_EVIDENCE_CAPTURE_ONLY","actual current complete capture")
  need(report["source"]==profile["source"]and report["native"]==profile["native"]and report["full_contract_qualified"]is False and report["registry_changed"]is False and report["new_native_execution"]is False and report["complete_final_reread"]is True,"capture is not qualification")
  roles=report["roles"];need(set(roles)=={"native_image","execution","reference","build","readback"},"all five complete original roles")
  names=dict(native_image="native.heptatorch",execution="execution.json",reference="reference.zip",build="build.zip",readback="readback.zip")
  pins={}
  for role in names:
   row=identity(roles[role]);need(row["path"]==FIXED["capture_root"]+"/evidence/"+names[role],"fixed complete role locator")
   pins[role]=pin(take(row))
  need(pins["native_image"]==profile["native"]and pins["reference"]=={k:FIXED["reference"][k]for k in("bytes","sha256")},"current image and unchanged complete actual reference")
  need({k:report["manifest"][k]for k in("bytes","sha256")}==FIXED["expected_qualified_manifest"],"only complete64 object/image metadata augmentation")
  take(identity(report["manifest"]))
  for path,w in report["all_inputs"].items():take(dict(path=path,**w))
  original=template("verifier");current=original;proof=parse(template("verifier_inverse"))
  need(proof["after"]["whole_utf8"].encode()==original,"entire frozen current verifier endpoint")
  edits=[]
  for name in("LOCKS","Q_LOCK"):
   before,value=constant(current,name)
   if name=="LOCKS":
    need(value["build"]is value["execution"]is value["readback"]is None and value["source"]==profile["source"]and value["native"]==profile["native"],"no prebound current execution")
    value.update(build=pins["build"],execution=pins["execution"],readback=pins["readback"])
   else:need(value["native_report"]is None,"no old native report");value["native_report"]=pins["execution"]
   after=name+"=json.loads("+json.dumps(json.dumps(value,separators=(",",":")))+")"
   a,b=before.encode(),after.encode();need(current.count(a)==1,"one exact source-owned binding constant")
   at=current.index(a);new=current[:at]+b+current[at+len(a):]
   edits.append(dict(before=before,after=after,offset=at,whole_before=pin(current),whole_after=pin(new),reason="Bind only complete newly captured current evidence bytes; all algorithms and populations unchanged."))
   current=new
  restored=current
  for edit in reversed(edits):
   at=edit["offset"];b=edit["after"].encode()
   need(restored[at:at+len(b)]==b,"whole reverse binding span");restored=restored[:at]+edit["before"].encode()+restored[at+len(b):]
   need(pin(restored)==edit["whole_before"],"whole reverse binding pin")
  need(restored==original,"entire unbound verifier reconstructed")
  proof["edits"].extend(edits);proof["after"]=dict(**pin(current),whole_utf8=current.decode())
  emit("VERIFIER_CURRENT.ready.py",current);emit("VERIFIER_CURRENT_READY_WHOLE_INVERSE.json",enc(proof))
  before=template("contract_request");request=parse(before)
  need(request["ready"]is False and all(request["pins"][k]is None for k in("build","execution","readback")),"unbound original complete gate")
  request.update(ready=True,pins=pins);after=enc(request)
  emit("FULL_CONTRACT_REQUEST.ready.json",after);emit("FULL_CONTRACT_REQUEST_READY_INVERSE.json",enc(metadata_inverse(before,after,["ready","pins"])))
  before=template("contract_launch");launch=parse(before);payload=parse(launch["stdin"])
  need(payload["ready"]is False and set(payload["files"])=={"acceptance_contracts.py","request-inputs.json","run.py","verifier.py","whole-source-inverses.json"}and launch["timeout_seconds"]==2100 and launch["memory_max_bytes"]==2147483648,"original1800/2100/2GiB full gate")
  need(payload["files"]["verifier.py"].encode()==original and payload["files"]["request-inputs.json"].encode()==template("contract_request"),"whole previous launch payloads")
  payload["ready"]=True;payload["files"].update({"verifier.py":current.decode(),"request-inputs.json":after.decode(),"whole-source-inverses.json":enc(proof).decode()})
  payload["pins"]={name:pin(text.encode())for name,text in payload["files"].items()}
  launch["stdin"]=enc(payload).decode();emit("FULL_CONTRACT_LAUNCH.ready.json",enc(launch));emit("FULL_CONTRACT_LAUNCH_READY_INVERSE.json",enc(metadata_inverse(before,enc(launch),["stdin"])))
 for path in sorted(seen):take(seen[path])
 proof=dict(schema="r54.c8fd.puretype-bound-current-phase.v1",status="PREPARED_CURRENT_PHASE_NOT_EXECUTED",phase=phase,current_source=profile["source"],current_native=profile["native"],actual_report=q["report"],complete_input_rows=[seen[p]for p in sorted(seen)],every_input_reread=True,output_rows=[{k:v[k]for k in("name","bytes","sha256")}for v in outputs.values()],new_native_execution=False,new_contract_admission=False,old_R53_qualification_transferred=False,global_registry_modified=False,full_contract_qualified=None)
 emit("CURRENT_PHASE_BINDING_PROOF.json",enc(proof))
 return dict(schema="r54.c8fd.puretype-phase-payloads.v1",files=[outputs[n]for n in sorted(outputs)],proof=proof)
