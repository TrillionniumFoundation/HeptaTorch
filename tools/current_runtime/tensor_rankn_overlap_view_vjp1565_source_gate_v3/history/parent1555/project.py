#!/usr/bin/env python3
"""Complete1555 composition with unchanged actual1542 ancestor and readonly lookup inverse."""
from pathlib import Path
import hashlib,json,re,stat,types
HERE=Path(__file__).resolve().parent
PATTERN=re.compile(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n.*?^end\n",re.M|re.S)
CONFIG=json.loads('{"added":["rankn_typed_view_vjp_available","rankn_typed_view_vjp_base_contiguous","rankn_typed_view_vjp_same_shape","rankn_typed_view_vjp_view_span","rankn_typed_view_vjp_nonoverlap","rankn_typed_view_vjp_admit","rankn_typed_view_vjp_output","rankn_typed_view_vjp_fill","rankn_typed_view_vjp_tensor","rankn_typed_view_vjp_emit_response","rankn_typed_view_vjp_command","rankn_typed_view_vjp_previous_command","rankn_typed_view_vjp_lookup"],"atoms":{"command.after.hepta":{"bytes":1057,"git_blob_sha1":"e2eafae0649f9f69cae01267cfacd9cf28e644a8","sha256":"34c3387513a77a6051d2e9ad04aca9237c86189ed4d7c0afc5f431585564e95b"},"command.before.hepta":{"bytes":1041,"git_blob_sha1":"60cce0e5de030d89bac28cca7fc93981723ed51f","sha256":"36cb6ee65c3f1203eef552e0348ea8a8206e89edfc7886a55221a2cf9622e201"},"rankn_typed_view_vjp_admit.hepta":{"bytes":5629,"git_blob_sha1":"b3c1b1d7869d73377c643a99931d346401004f14","sha256":"141d041718312ccc03741c36362cb23163f9ee25c516a1b5bd86c2f15564881f"},"rankn_typed_view_vjp_available.hepta":{"bytes":1595,"git_blob_sha1":"e3c9e4294e3b76c72d6446f62f0111d8700e7213","sha256":"1fa624cfc87296418c1618ceb24ce5f7f1708114e477834e32a21607290f31c7"},"rankn_typed_view_vjp_base_contiguous.hepta":{"bytes":1753,"git_blob_sha1":"ce210925e3a2af14fcebda75751f864cb9b084ee","sha256":"79b3704f61ca778b983defe025b238fd79b804f2a933762b3d006b443d0e69f9"},"rankn_typed_view_vjp_command.hepta":{"bytes":3423,"git_blob_sha1":"e57b539b6fce741d7f3c4ab3d12b2f96f4e7745b","sha256":"854a40d1518d41ae7940a38c710fed88baa966828ebb9b0a1acb763b349e7f36"},"rankn_typed_view_vjp_emit_response.hepta":{"bytes":889,"git_blob_sha1":"79c3295415b96f4902743e67950271433a44a7c4","sha256":"917c5a9458a06cd6bfd2ee76a305b5618eec5db2ec1f77e2af53c8971f3334ae"},"rankn_typed_view_vjp_fill.hepta":{"bytes":3864,"git_blob_sha1":"2b18df881d88a25e919a3c2dd32ef754490ee3a4","sha256":"329aca53ebf28631050f59cadcb2f890592f58c66a799b484f44a5a80f2dfc86"},"rankn_typed_view_vjp_lookup.hepta":{"bytes":744,"git_blob_sha1":"551071c51a60eea448e2a36d6d04ab5ca810efcf","sha256":"7f91edcbcefb568491aa9ffd3f23945a284c36cb0c18f430ee8d1a934b4a94fa"},"rankn_typed_view_vjp_nonoverlap.hepta":{"bytes":4204,"git_blob_sha1":"43fe0287880402bed9f466b8a1e8dd27cdc60cd5","sha256":"a385b19932ad68db6dfa60930fed6011cad34c7c092fab9cc174793de8aa952f"},"rankn_typed_view_vjp_output.hepta":{"bytes":3427,"git_blob_sha1":"09c024efb29cf7604c167ecd6ed29a344929aca5","sha256":"d212fbf64884bed1aa04b480664c1786bbead4f147fb6dbd30a440ef0d11ebb7"},"rankn_typed_view_vjp_previous_command.hepta":{"bytes":1071,"git_blob_sha1":"e8a823bc8d5f26baa94cf5c42dc923bd99930e44","sha256":"97455e0565b96f3382a1530d215b0ae699db7e24cc6de4c35c1685d5cd70cbc5"},"rankn_typed_view_vjp_same_shape.hepta":{"bytes":1464,"git_blob_sha1":"4066a3a5a58aa2201abdfe0c21eff2f58c431c8e","sha256":"0da9d2f6e4e9ae8c8ef89b6de4d096c3682688bb5031effbef3a2428bf2ea0d8"},"rankn_typed_view_vjp_tensor.hepta":{"bytes":1251,"git_blob_sha1":"7e7bb792bf913054a9dae519daa4d6544aae65a4","sha256":"ee341e13625558886694914673d324408b95e127f82e842b022f3f4257899de9"},"rankn_typed_view_vjp_view_span.hepta":{"bytes":3717,"git_blob_sha1":"af0eaed7a20770cc556836e58387e358b8981c15","sha256":"f5c5bbd17e217fdb42ffe98fcaa91f42b8c2803235ea97d4955f9bb95e73578c"}},"candidate":{"bytes":5095294,"git_blob_sha1":"2266f170119869ce4e92df3c1c64c57b06e6a74f","sha256":"44145f8cca9d538aaa0c6772f94e184d564df6d45a0370a8ba3dbcd2b69b2a82"},"changed":["command"],"parent":{"bytes":5062247,"git_blob_sha1":"1db891a39d3af72982a1ee9b195e45561b480ee1","sha256":"329fe04842794bd90747d20506154481533aacf67e4947f9c5953b7591a6a6e1"},"parent_authority":{"bytes":220336,"git_blob_sha1":"0f00d4873ecdfd2a5e5fc832089ab1410aa02427","sha256":"70660c92cbd30b31f849b334e56b61c0d59af4243243ebd2cf75361d5cf5b8af"},"parent_contract_sha256":"661a6fa5229803474a3e7b0c30d66de2740ef950526822466d111eaeca555e3d","parent_job":"1a2727efeb8-10ced-15e7c","parent_namespace":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_rankn_adview1542_source_v1","parent_output":"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-adview1542-draft-v1/source-v1","parent_project_sha256":"dd547fe3697cd3c760bfb5104e4041402a31931ed898b9b4f9abe132e8e171eb","parent_request_key":"nativeops-adview1542-parent1584f-complete-source-v1","parent_root_closure":{"bytes":3046,"git_blob_sha1":"8054d980bfeef59c425444678cf6c35d213dacd1","sha256":"321dca4227d2c636d3ea46e126c4aef2c22ecc261021c0ddc5bfb820beb1b589"},"planned_namespace":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_typed_view_vjp1555_source_v1","planned_output":"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-typed-view-vjp1555-draft-v1/source-v1","previous_candidate":{"bytes":5094534,"git_blob_sha1":"8e6b33a5657c0aa67ff1119ee9655587c0308969","sha256":"996d8cc4625e629044a387f7417a15213e5954e91260e739f8629b1f6c7aaa8d"},"previous_derivation":{"bytes":613515,"git_blob_sha1":"b73ce8896810767780f89137dee6a820668ff5d3","sha256":"bd88cacdea34d7a33701b85ff49952623dadf7b8a41cbf15e2006f1ed59efdd9"},"return_map_originals":["rankn_adview_descriptor_valid","rankn_adview_lookup","rankn_adview_public_state_valid","rankn_adview_refresh","rankn_adview_view_valid","rankn_previous_public_node","terror"]}')
def need(value,message):
 if not value:raise ValueError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def read(path,pin=None):
 path=Path(path)
 for item in(path,*path.parents):need(not item.is_symlink(),"no source symlink")
 a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular complete source")
 raw=path.read_bytes();b=path.lstat()
 fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(fields(a)==fields(b)and len(raw)==a.st_size,"stable complete source")
 need(pin is None or sha(raw)==pin,"whole source SHA "+str(path));return raw

def functions(raw):
 need(type(raw)is bytes,"whole source is bytes")
 rows=list(PATTERN.finditer(raw));result={m[1].decode():m[0]for m in rows}
 need(len(result)==len(rows)==len(re.findall(rb"^fn ",raw,re.M)),"complete unique whole functions");return result

def module(raw,path,name):
 result=types.ModuleType(name);result.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__);return result

def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def identity(raw):
 return dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw))

def pinned_text(row):
 raw=row["text"].encode("utf-8")
 need(identity(raw)=={k:row[k]for k in("bytes","sha256","git_blob_sha1")},"complete recorded text identity")
 return raw

def closure(bodies,roots):
 seen=set();external=set();pending=list(roots)
 while pending:
  name=pending.pop()
  if name in seen:continue
  if name not in bodies:external.add(name);continue
  seen.add(name)
  pending.extend(x.decode()for x in re.findall(rb'\{"function"\s*:\s*"([^"]+)"\}',bodies[name]))
 return sorted(seen),sorted(external)

def compose_static(parent,atoms,derivation,previous_derivation,return_map):
 need(type(parent)is bytes and identity(parent)==CONFIG["parent"],"complete actual1542 parent")
 expected={n+".hepta"for n in CONFIG["added"]}|{"command.before.hepta","command.after.hepta"}
 need(set(atoms)==expected and len(atoms)==15,"all15 complete HIA atoms")
 for name,raw in atoms.items():need(identity(raw)==CONFIG["atoms"][name],"complete HIA atom "+name)
 old=functions(parent);need(len(old)==1542,"entire1542 denominator")
 before=atoms["command.before.hepta"];after=atoms["command.after.hepta"]
 need(old["command"]==before and parent.count(before)==1,"one whole original dispatcher")
 tail=b"".join(atoms[n+".hepta"]for n in CONFIG["added"])
 candidate=parent.replace(before,after,1)+tail
 need(identity(candidate)==CONFIG["candidate"],"whole exact frozen1555 candidate")
 new=functions(candidate)
 need(len(new)==1555 and list(new)==list(old)+CONFIG["added"],"exact1555 complete function order")
 need([n for n in old if old[n]!=new[n]]==["command"]and sum(old[n]==new[n]for n in old)==1541,"all1541 other parent functions unchanged")
 alias=new["rankn_typed_view_vjp_previous_command"]
 need(alias.replace(b"fn rankn_typed_view_vjp_previous_command(",b"fn command(",1)==old["command"],"entire prior wire165 delegation")
 restored=candidate[:-len(tail)]
 need(candidate.endswith(tail)and restored.count(after)==1 and restored.replace(after,before,1)==parent,"complete1555-to1542 byte inverse")
 need(derivation["parent"]==identity(parent)and derivation["candidate"]==identity(candidate)and derivation["functions"]==1555 and derivation["unchanged_original_functions"]==1541,"published full1555 derivation")
 need(derivation["added_functions"]==CONFIG["added"]and derivation["changed_originals"]==["command"]and derivation["complete_inverse_to1542"]and derivation["complete_inverse_to1554"],"published exact inverse scope")
 need(pinned_text(derivation["command_before"])==before and pinned_text(derivation["command_after"])==after,"whole original/final dispatcher records")
 need(set(derivation["added_bodies"])==set(CONFIG["added"]),"all13 published bodies")
 for name,row in derivation["added_bodies"].items():need(pinned_text(row)==new[name],"whole published body "+name)
 lookup=new["rankn_typed_view_vjp_lookup"]
 need(lookup==pinned_text(derivation["helper_after"])and old["rankn_adview_lookup"]==pinned_text(derivation["helper_before"]),"original and readonly lookup whole endpoints")
 need(lookup.count(b'"function":"rankn_adview_public_state_valid"')==1,"one readonly public-state predicate")
 inverse_lookup=lookup.replace(b"fn rankn_typed_view_vjp_lookup(",b"fn rankn_adview_lookup(",1).replace(b'"function":"rankn_adview_public_state_valid"',b'"function":"rankn_adview_refresh"',1)
 need(inverse_lookup==old["rankn_adview_lookup"],"complete readonly helper two-edit inverse")
 current_command=new["rankn_typed_view_vjp_command"];prior_command=pinned_text(derivation["previous_command_before"])
 need(current_command==pinned_text(derivation["previous_command_after"])and current_command.count(b'"function":"rankn_typed_view_vjp_lookup"')==2,"exact two readonly view/base lookup calls")
 need(current_command.replace(b'"function":"rankn_typed_view_vjp_lookup"',b'"function":"rankn_adview_lookup"')==prior_command,"whole1554 VJP command inverse")
 need(candidate.endswith(lookup)and candidate.count(current_command)==1,"unique successor tail and command")
 previous=candidate[:-len(lookup)].replace(current_command,prior_command,1)
 need(identity(previous)==CONFIG["previous_candidate"]==derivation["previous_candidate"],"whole original1554 recovered")
 prior=functions(previous)
 need(len(prior)==1554 and [n for n in prior if prior[n]!=new[n]]==["rankn_typed_view_vjp_command"]and sum(prior[n]==new[n]for n in prior)==1553,"all1553 other previous functions unchanged")
 need(previous_derivation["parent"]==dict(identity(parent),actual_git_blob=git(parent))and previous_derivation["candidate"]==identity(previous)and previous_derivation["added_functions"]==CONFIG["added"][:-1]and previous_derivation["complete_inverse"],"entire original1554 derivation")
 need(pinned_text(previous_derivation["command_before"])==before and pinned_text(previous_derivation["command_after"])==after,"whole original1554 dispatcher endpoints")
 prior_tail=b"".join(pinned_text(previous_derivation["added_bodies"][n])for n in CONFIG["added"][:-1])
 need(previous.endswith(prior_tail)and previous[:-len(prior_tail)].replace(after,before,1)==parent,"complete original1554-to1542 byte inverse")
 for name,row in previous_derivation["added_bodies"].items():need(pinned_text(row)==prior[name],"all12 complete old1554 bodies")
 originals=return_map["complete_originals"]
 need(set(originals)==set(CONFIG["return_map_originals"]),"seven complete original error-map functions")
 for name,row in originals.items():need(pinned_text(row)==old[name]==new[name],"whole unchanged error-map body "+name)
 need(return_map["new_helper"]==derivation["helper_after"]and return_map["no_domain_broadening"],"exact readonly error-map scope")
 for key,roots,field in [("operation_data_path_closure",["rankn_typed_view_vjp_tensor"],"bodies"),("complete_delegation_closure",CONFIG["added"],"body_pins")]:
  names,external=closure(new,roots);record=derivation[key]
  need(len(names)==record["functions"]and names==sorted(record[field])and external==record["external"],"complete recorded closure "+key)
  for name,row in record[field].items():
   need(identity(new[name])=={k:row[k]for k in("bytes","sha256","git_blob_sha1")},"entire closure function "+name)
   if field=="bodies":need(pinned_text(row)==new[name],"complete operation path text")
 def external_sites(bodies):return sorted((n,c.decode())for n,b in bodies.items()for c in re.findall(rb'\{"function"\s*:\s*"([^"]+)"\}',b)if c.decode()not in bodies)
 need(external_sites(old)==external_sites(new)and len(external_sites(new))==57,"all57 original external call sites")
 return candidate,dict(schema="heptatorch.typed-view-vjp1555.whole-source-proof.v1",qualification="SOURCE_TEXT_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1555,parent_source_sha256=sha(parent),parent_source_bytes=len(parent),parent_functions=1542,unchanged_parent_functions=1541,changed_parent_functions=["command"],added_functions=CONFIG["added"],complete_parent_inverse=True,complete1554_inverse=True,unchanged1554_functions=1553,complete_function_order_retained=True,readonly_lookup_complete_inverse=True,operation_data_path_closure_functions=derivation["operation_data_path_closure"]["functions"],complete_delegation_closure_functions=derivation["complete_delegation_closure"]["functions"],complete_delegation_external=derivation["complete_delegation_closure"]["external"],external_call_sites_unchanged=57,wire=166,compiler_executed=False,native_executed=False,reference_executed=False,HIA_interpreted=False,native_qualification_transferred=False,full_upstream_contract_qualified=False)

def verify_parent_actual(inputs):
 directory=HERE/"history/actual15e7c"
 raw_authority=inputs[directory/"authority.json"]
 need(identity(raw_authority)==CONFIG["parent_authority"],"complete actual15e7c authority identity")
 authority=json.loads(raw_authority);request=authority["request"]
 launch=json.loads(authority["launch_raw"]);terminal=json.loads(authority["terminal_raw"])
 need(set(authority)=={"schema","request","job_id","launch_raw","terminal_raw","output_pages_raw"}and authority["job_id"]==CONFIG["parent_job"],"whole original15e7c authority")
 need(request["idempotency_key"]==CONFIG["parent_request_key"]and request["timeout_seconds"]==600 and request["cpu_quota_percent"]==100 and request["memory_max_bytes"]==4294967296 and request["env"]=={},"original exact parent SOURCE request")
 need(request["args"][:4]==["-I","-S","-B","-c"]and len(request["args"])==6 and request["args"][4].encode()==inputs[HERE/"history/parent-tools/source-controller.py"]and sha(request["stdin"].encode())==request["args"][5]and request["stdin"].encode()==inputs[directory/"source-config.json"],"whole original controller and configuration")
 need(launch["reused"]is False and launch["job"]["id"]==authority["job_id"]and launch["job"]["launch_state"]=="launched"and launch["job"]["launch_error"]is None,"original first launched identity")
 for name in("args","executable","cwd","host","idempotency_key"):need(launch["job"][name]==request[name],"original launch field "+name)
 need(terminal["job_id"]==authority["job_id"]and terminal["state"]=="succeeded"and terminal["exit_code"]==0 and terminal["output_complete"]and terminal["output_durable"]and terminal["terminal_publication_confirmed"]and not terminal["timed_out"]and not terminal["cancelled"]and not terminal["automatic_retry"],"actual parent SOURCE terminal")
 streams={"stdout":bytearray(),"stderr":bytearray()};need(bool(authority["output_pages_raw"]),"original output pages present")
 for raw in authority["output_pages_raw"]:
  page=json.loads(raw);need(page["job_id"]==authority["job_id"],"same parent output job")
  for name,data in streams.items():
   row=page[name];chunk=bytes.fromhex(row["bytes_hex"])
   need(row["offset"]==len(data)and row["next_offset"]==len(data)+len(chunk)and row["size"]==len(chunk)and chunk==row["text"].encode(),"whole contiguous original parent stream")
   data.extend(chunk)
 for name,data in streams.items():
  need(page[name]["eof"]and terminal["log_bytes"][name]["seen"]==terminal["log_bytes"][name]["stored"]==len(data)and terminal["log_synced"][name]and not terminal["log_truncated"][name]and terminal["log_errors"][name]is None,"full original EOF and counters")
 need(len(streams["stdout"])==13278 and not streams["stderr"],"actual13278/0 unchanged")
 report=json.loads(inputs[directory/"report.json"])
 need(json.loads(streams["stdout"])==report and report["source_sha256"]==CONFIG["parent"]["sha256"]and report["source_bytes"]==CONFIG["parent"]["bytes"]and report["functions"]==1542,"whole actual parent report lossless equality")
 need(report["source_files"]==169 and report["source_local_inputs"]==168 and report["source_variants"]==28 and report["source_identity_refusals"]==56 and report["captured_identity_positive_checks"]==2 and report["typed_SSA_bodies"]==28 and report["partition_units"]==30 and report["all_inputs_unchanged"],"all actual169/28/56/2/28/30 denominators")
 need(report["source_contract_sha256"]==CONFIG["parent_contract_sha256"]and sha(inputs[directory/"source-build-contract.json"])==report["source_build_contract_sha256"],"actual original source/build contract")
 need(inputs[directory/"source-contract.json"]==inputs[HERE/"history/parent1542/source-contract.json"],"complete actual contract equals copied original169")
 expected=json.loads(inputs[directory/"package-source-manifest.json"])
 need(len(expected)==len({r["path"]for r in expected})==169,"all169 original physical source entries")
 for row in expected:
  raw=inputs[HERE/"history/parent1542"/row["path"]]
  need(row["source_path"]==CONFIG["parent_namespace"]+"/"+row["path"]and identity(raw)=={k:row[k]for k in("bytes","sha256","git_blob_sha1")}and row["mode"]==420,"whole original physical source "+row["path"])
 for relative,row in report["outputs"].items():
  if relative=="aggregate.hepta":raw=inputs[HERE/"origin/parent1542.hepta"]
  elif relative=="parent1524.hepta":raw=inputs[HERE/"history/parent1542/origin/parent1524.hepta"]
  else:raw=inputs[directory/relative]
  need(row["path"]==CONFIG["parent_output"]+"/"+relative and len(raw)==row["bytes"]and sha(raw)==row["sha256"],"complete physical parent output "+relative)
 for field in("compiler_executed","native_executed","Torch_executed","reference_executed","HIA_interpreted","old_qualification_transferred","full_HIA_SSA_and_semantics_claimed","full_upstream_contract_qualified"):
  need(report[field]is False,"parent SOURCE-only boundary "+field)
 need(report["parent_actual_SOURCE"]["source_variants"]==97 and report["parent_actual_SOURCE"]["identity_refusals"]==194 and report["parent_actual_SOURCE"]["typed_parser_roundtrips"]==71 and report["parent_actual_SOURCE"]["qualification_transferred"]is False,"original1524 complete retained controls, no numerical credit")
 controls=json.loads(inputs[directory/"source-controls.json"])
 need(controls["source_variants"]==28 and controls["source_identity_refusals"]==56 and controls["captured_positive_checks"]==2 and len(controls["controls"])==28 and sum(len(r["refusals"])for r in controls["controls"])==56,"entire actual parent control records")
 typed=json.loads(inputs[directory/"typed-ssa28.json"])
 need(typed["functions"]==1542 and len(typed["checked_bodies"])==28 and typed["unchanged_parent_bodies"]==1514,"all actual28 parent SSA bodies")
 root_raw=inputs[directory/"root-closure.json"];root=json.loads(root_raw)
 need(identity(root_raw)==CONFIG["parent_root_closure"]and root["standard_original_authority"]==identity(raw_authority)and root["whole_candidate"]==CONFIG["parent"],"actual independent root closure full binding")
 proof=root["proof"]
 need(proof["status"]=="PASS_ROOT_COMPLETE_SOURCE15E7C_PHYSICAL_OUTPUTS_AND_ORIGINALS"and proof["job_id"]==authority["job_id"]and proof["complete_body_count"]==14 and proof["independent_file_infos"]==16 and proof["source_files"]==169 and proof["whole_function_bodies_verified"]==1542 and proof["partition_units"]==30,"root complete original SOURCE scope")
 need(proof["whole_source_bodies_retransported_from_H"]is False and proof["prior_whole_Git_candidate_rechecked"]and proof["cold_native_reference_execution"]is False,"preserve parent whole-source binding and execution boundary")
 return dict(job_id=authority["job_id"],authority_sha256=sha(raw_authority),report_sha256=sha(inputs[directory/"report.json"]),root_closure_sha256=sha(root_raw),functions=1542,source_files=169,source_variants=28,identity_refusals=56,typed_SSA_bodies=28,partition_units=30,retained1524_source_variants=97,retained1524_identity_refusals=194,retained1524_typed_parser_roundtrips=71,full_source_reconstructed_and_checked=True,parent_whole_H_source_retransported=False,qualification_transferred=False)

def _collect(bind=None):
 captured={}
 def capture(path,pin=None):
  path=Path(path);raw=read(path,pin)
  if bind is not None:need(bind(path,pin)==raw,"complete caller binding")
  need(path not in captured or captured[path]==raw,"unchanged complete input");captured[path]=raw;return raw
 contract=json.loads(capture(HERE/"source-contract.json"))
 need(contract["schema"]=="heptatorch.typed-view-vjp1555.source-contract.v1"and contract["planned_namespace"]==CONFIG["planned_namespace"]and contract["planned_output"]==CONFIG["planned_output"],"isolated1555 SOURCE scope")
 need(contract["source_sha256"]==CONFIG["candidate"]["sha256"]and contract["source_bytes"]==CONFIG["candidate"]["bytes"]and contract["functions"]==1555 and contract["parent_functions"]==1542 and contract["unchanged_parent_functions"]==1541,"exact entire source contract")
 need(contract["changed_parent_functions"]==["command"]and contract["added_functions"]==CONFIG["added"],"exact changed/new function names")
 for flag in("compiler_executed","native_executed","reference_executed","HIA_interpreted","native_qualification_transferred","full_upstream_contract_qualified"):need(contract[flag]is False,"no execution credit "+flag)
 need(set(contract["local_inputs"])==set(contract["local_modes"]),"entire hash/mode denominator")
 for name,pin in contract["local_inputs"].items():
  rel=Path(name);need(not rel.is_absolute()and".."not in rel.parts and rel.as_posix()==name,"strict source path")
  capture(HERE/name,pin);need(stat.S_IMODE((HERE/name).lstat().st_mode)==contract["local_modes"][name],"exact source mode")
 need({p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}==set(contract["local_inputs"])|{"source-contract.json"},"entire independent source census")
 need(captured[Path(__file__)]==read(Path(__file__),contract["local_inputs"]["project.py"]),"whole current project self")
 parent=captured[HERE/"origin/parent1542.hepta"]
 directory=HERE/"history/parent1542";raw=captured[directory/"project.py"]
 need(sha(raw)==CONFIG["parent_project_sha256"]and sha(captured[directory/"source-contract.json"])==CONFIG["parent_contract_sha256"],"whole unchanged original project/contract")
 previous=module(raw,directory/"project.py","typed_vjp1555_original_successful1542_project")
 prior_contract=json.loads(captured[directory/"source-contract.json"])
 prior_names=set(prior_contract["local_inputs"])|{"source-contract.json"}
 need(set(prior_contract["local_inputs"])==set(prior_contract["local_modes"])and len(prior_names)==169,"complete original169 contract census")
 prior_inputs={directory/name:captured[directory/name]for name in prior_names}
 need({p.relative_to(directory).as_posix()for p in directory.rglob("*")if p.is_file()}==prior_names,"complete unchanged parent directory census")
 for name,pin in prior_contract["local_inputs"].items():
  need(sha(prior_inputs[directory/name])==pin and stat.S_IMODE((directory/name).lstat().st_mode)==prior_contract["local_modes"][name],"complete inherited source hash/mode")
 constructed,static_parent_proof=previous._construct(prior_inputs)
 need(constructed==parent and previous.verify_captured(parent,prior_inputs)==static_parent_proof,"unchanged complete original1542 constructor/predicate")
 parent_proof=json.loads(captured[HERE/"history/actual15e7c/source-proof.json"])
 need(set(parent_proof)==set(static_parent_proof)|{"parent_proof","parent_actual_SOURCE","inputs"}and all(parent_proof[k]==v for k,v in static_parent_proof.items()),"whole current parent predicate equals complete actual proof")
 expected_prior_inputs={CONFIG["parent_namespace"]+"/"+name:dict(bytes=len(prior_inputs[directory/name]),sha256=sha(prior_inputs[directory/name]))for name in prior_names}
 need(parent_proof["inputs"]==expected_prior_inputs,"every prior proof input rebound to its entire copied original")
 need(parent_proof["source_sha256"]==CONFIG["parent"]["sha256"]and parent_proof["functions"]==1542 and parent_proof["unchanged_parent_functions"]==1514 and parent_proof["complete_parent_inverse"],"all original1542 parent/ancestor gates")
 need(previous.recover_captured(parent,prior_inputs)==captured[directory/"origin/parent1524.hepta"],"complete original1524 inverse")
 actual=verify_parent_actual(captured)
 for path in list(captured):need(read(path,sha(captured[path]))==captured[path],"all entire inputs unchanged")
 return captured,parent_proof,actual
def verify_inputs(bind=None):return _collect(bind)[0]
def _construct(inputs):
 atoms={name:inputs[HERE/"frozen1555"/name]for name in CONFIG["atoms"]}
 previous_raw=inputs[HERE/"history/1554-whole-derivation.json"]
 need(identity(previous_raw)==CONFIG["previous_derivation"],"whole original1554 derivation identity")
 return compose_static(inputs[HERE/"origin/parent1542.hepta"],atoms,json.loads(inputs[HERE/"frozen1555/whole-derivation.json"]),json.loads(previous_raw),json.loads(inputs[HERE/"frozen1555/lookup-return-map.json"]))
def recover_captured(candidate,inputs):
 constructed,_=_construct(inputs);need(type(candidate)is bytes and candidate==constructed,"whole supplied1555 source before inverse")
 tail=b"".join(inputs[HERE/"frozen1555"/(n+".hepta")]for n in CONFIG["added"])
 need(candidate.endswith(tail),"entire13-function tail");raw=candidate[:-len(tail)]
 before=inputs[HERE/"frozen1555/command.before.hepta"];after=inputs[HERE/"frozen1555/command.after.hepta"]
 need(raw.count(after)==1,"unique whole dispatcher inverse");raw=raw.replace(after,before,1)
 need(raw==inputs[HERE/"origin/parent1542.hepta"],"whole1542 inverse");return raw
def recover_parent(candidate,bind=None):
 inputs,proof,actual=_collect(bind)
 return recover_captured(candidate,inputs)
def verify_captured(candidate,inputs):
 constructed,proof=_construct(inputs)
 need(type(candidate)is bytes and candidate==constructed,"complete supplied1555 exact source")
 return proof
def verify_source(candidate,bind=None):
 inputs,parent_proof,actual=_collect(bind);proof=verify_captured(candidate,inputs)
 proof["parent_proof"]=parent_proof;proof["parent_actual_SOURCE"]=actual
 proof["inputs"]={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in inputs.items()}
 return proof
def compose():
 inputs,parent_proof,actual=_collect();candidate,proof=_construct(inputs)
 proof["parent_proof"]=parent_proof;proof["parent_actual_SOURCE"]=actual
 proof["inputs"]={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in inputs.items()}
 return candidate,proof
