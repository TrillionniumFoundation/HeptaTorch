#!/usr/bin/env python3
"""Own1565 SOURCE composition; complete actual1555, full1556 and full1565 inverses; no Tensor/Torch."""
from pathlib import Path
import hashlib,json,re,stat,types
HERE=Path(__file__).resolve().parent
PATTERN=re.compile(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n.*?^end\n",re.M|re.S)
CONFIG=json.loads("{\"actual_ELF\":null,\"actual_SOURCE\":null,\"actual_cold\":null,\"actual_native\":null,\"added\":[\"rankn_typed_view_vjp_dtype_width\",\"rankn_overlap_view_vjp_positive_strides\",\"rankn_overlap_view_vjp_finite_word\",\"rankn_overlap_view_vjp_add_word\",\"rankn_overlap_view_vjp_admit\",\"rankn_overlap_view_vjp_fill\",\"rankn_overlap_view_vjp_tensor\",\"rankn_overlap_view_vjp_emit_response\",\"rankn_overlap_view_vjp_command\",\"rankn_overlap_view_vjp_previous_command\"],\"block_parameter_revision\":{\"bytes\":17498,\"git_blob_sha1\":\"5904fcf89246fe61e27d49ffed27a8e1ce75e9ae\",\"sha256\":\"c26f6067f7029a5fb95e18f2fb8f1376fdbdd864327142391601e3fc9d3215bf\"},\"block_parameter_root_review\":{\"bytes\":49476,\"git_blob_sha1\":\"ad35f0bd835f50e728ec17ac6e2208865e29ac4c\",\"sha256\":\"670304cb3ae3dea257ddca9c2577097685e3ac4c26cd83caff5b85b9fbee13e7\"},\"candidate\":{\"bytes\":5119719,\"git_blob_sha1\":\"cb27712233b401b9112c8e2c7c693a42720a7bef\",\"sha256\":\"a45c015230aa3b449795c17f3e44b4f54c0c5a365b53ecc214ab890252925661\"},\"changed\":[\"command\",\"f64_dtype_audit\",\"rankn_adview_header_valid\",\"rankn_typed_view_vjp_available\",\"rankn_typed_view_vjp_view_span\",\"rankn_typed_view_vjp_admit\",\"rankn_typed_view_vjp_output\",\"rankn_typed_view_vjp_fill\"],\"floating_added\":[\"rankn_typed_view_vjp_dtype_width\"],\"floating_changed\":[\"rankn_typed_view_vjp_available\",\"rankn_typed_view_vjp_view_span\",\"rankn_typed_view_vjp_admit\",\"rankn_typed_view_vjp_output\",\"rankn_typed_view_vjp_fill\",\"rankn_adview_header_valid\",\"f64_dtype_audit\"],\"floating_derivation\":{\"bytes\":79469,\"git_blob_sha1\":\"c108b583135e1719df59ad39abdd27470cd0d2ff\",\"sha256\":\"eca1467a8c0cbb6500254f186b236c9ee9406951dc670825a8e3c0f82a4bcbae\"},\"original1565\":{\"bytes\":5119652,\"git_blob_sha1\":\"6822fa96610d656705f99d36300dda49eb098e34\",\"sha256\":\"7fcb99d05c0a9349a0208e5c8b83741a1347e23d0f39644b8e138cf55bf76d2d\"},\"overlap_added\":[\"rankn_overlap_view_vjp_positive_strides\",\"rankn_overlap_view_vjp_finite_word\",\"rankn_overlap_view_vjp_add_word\",\"rankn_overlap_view_vjp_admit\",\"rankn_overlap_view_vjp_fill\",\"rankn_overlap_view_vjp_tensor\",\"rankn_overlap_view_vjp_emit_response\",\"rankn_overlap_view_vjp_command\",\"rankn_overlap_view_vjp_previous_command\"],\"overlap_derivation\":{\"bytes\":33964,\"git_blob_sha1\":\"0a9841fe3265649fa9b0b4fcb53e0b5d0dff41a4\",\"sha256\":\"1dbc50ecb2463aaea5ca69f6738860f4b38bd6f9d993558691984ae3229c9490\"},\"parent1556\":{\"bytes\":5097111,\"git_blob_sha1\":\"66dbebbfdcc9249ba9813c2ebf12c90fda391f65\",\"sha256\":\"447d9539edfb72349f3a8ed7f7c800881f844628f99ef4760b023b45bfbba4f7\"},\"parent_actual_source\":{\"bytes\":5095294,\"git_blob_sha1\":\"2266f170119869ce4e92df3c1c64c57b06e6a74f\",\"sha256\":\"44145f8cca9d538aaa0c6772f94e184d564df6d45a0370a8ba3dbcd2b69b2a82\"},\"parent_authority\":{\"bytes\":338681,\"git_blob_sha1\":\"d95ec704eb241d32a79c58e1bee916a51d39d188\",\"sha256\":\"f15c799454eb6ff075371ebea1ecbeef437a19d29e5b61b3fb02324108f55ea8\"},\"parent_contract_sha256\":\"fb0b7505861deb8a2b1ecb2f2e65610314e12a32b8860c82ef28988f4d2fa109\",\"parent_job\":\"1a2738b5e43-10ced-174c5\",\"parent_namespace\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_typed_view_vjp1555_source_v1\",\"parent_output\":\"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-typed-view-vjp1555-draft-v1/source-v1\",\"parent_project_sha256\":\"ce85115d2ca2d3e1e68a40c1c1c98999909bffaa67f06cc0bba7c60737247e07\",\"parent_report\":{\"bytes\":17067,\"git_blob_sha1\":\"0aa164a2cb3803fe40d6ba83e775758aee9ecbe5\",\"sha256\":\"b032b8be333eccf657206556b53f074fa305db73c375acf72cb49bff1a9c31cc\"},\"parent_request_key\":\"scope-typed-view-vjp1555-complete-source-v1\",\"parent_root_closure\":{\"bytes\":24368,\"git_blob_sha1\":\"259ce67a7040cd8b3e3f1d9dfa67d50e72457746\",\"sha256\":\"59ce21d90f0a2db8cf9855155208ac15150259366be287cab6504aa714f41100\"},\"planned_namespace\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_rankn_overlap_view_vjp1565_source_gate_v2\",\"planned_output\":\"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-overlap-view-vjp1565-draft-v1/source-v2\",\"schema\":\"heptatorch.overlap-view-vjp1565.source-composition.v2\",\"wire\":167}")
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

def compose_static(parent1555,floating,overlap,atoms,block_revision):
 need(identity(parent1555)==CONFIG["parent_actual_source"],"entire actual1555 source")
 before=functions(parent1555);need(len(before)==1555,"whole1555 function denominator")
 need(floating["parent"]==identity(parent1555)and floating["candidate"]==CONFIG["parent1556"],"complete frozen1556 endpoints")
 need(floating["changed_originals"]==CONFIG["floating_changed"]and floating["added_functions"]==CONFIG["floating_added"],"all7 changed and1 added floating bodies")
 need(len(CONFIG["floating_changed"])==7 and len(CONFIG["floating_added"])==1 and floating["unchanged_original_functions"]==1548 and floating["complete_inverse"],"complete frozen1556 scope")
 raw=parent1555
 for name in CONFIG["floating_changed"]:
  row=floating["changed_bodies"][name];old=pinned_text(row["before"]);new=pinned_text(row["after"])
  need(before[name]==old and raw.count(old)==1 and len(functions(new))==1 and name in functions(new),"whole floating replacement")
  raw=raw.replace(old,new,1)
 floating_tail=b"".join(pinned_text(floating["added_bodies"][name])for name in CONFIG["floating_added"])
 raw+=floating_tail
 need(identity(raw)==CONFIG["parent1556"],"exact whole1556 intermediate")
 parent1556=raw;middle=functions(parent1556)
 need(len(middle)==1556 and list(middle)==list(before)+CONFIG["floating_added"],"complete1556 body order")
 need([n for n in before if before[n]!=middle[n]]==[n for n in before if n in CONFIG["floating_changed"]]and sum(before[n]==middle[n]for n in before)==1548,"all1548 floating-unaffected bodies unchanged")
 recovered=parent1556[:-len(floating_tail)]
 need(parent1556.endswith(floating_tail),"whole floating append")
 for name in reversed(CONFIG["floating_changed"]):
  row=floating["changed_bodies"][name];new=pinned_text(row["after"]);old=pinned_text(row["before"])
  need(recovered.count(new)==1,"one entire floating reverse replacement");recovered=recovered.replace(new,old,1)
 need(recovered==parent1555,"whole1556-to-actual1555 inverse")
 need(overlap["parent"]==CONFIG["parent1556"]and overlap["candidate"]==CONFIG["original1565"]and overlap["functions"]==1565,"whole overlap derivation endpoints")
 need(overlap["changed_originals"]==["command"]and overlap["added_functions"]==CONFIG["overlap_added"]and len(CONFIG["overlap_added"])==9 and overlap["unchanged_parent_bodies"]==1555,"one overlap dispatcher and all9 new bodies")
 expected={n+".hepta"for n in CONFIG["overlap_added"]}|{"command.before.hepta","command.after.hepta"}
 need(set(atoms)==expected,"all11 complete overlap atoms")
 old=atoms["command.before.hepta"];new=atoms["command.after.hepta"]
 need(old==middle["command"]==overlap["command_before"].encode()and new==overlap["command_after"].encode()and parent1556.count(old)==1,"whole overlap dispatcher endpoints")
 tail=b"".join(atoms[name+".hepta"]for name in CONFIG["overlap_added"])
 candidate=parent1556.replace(old,new,1)+tail
 need(identity(candidate)==CONFIG["original1565"],"entire exact original1565 candidate, including retained parser blocker")
 final=functions(candidate)
 need(len(final)==1565 and list(final)==list(middle)+CONFIG["overlap_added"],"complete1565 body order")
 need([n for n in middle if middle[n]!=final[n]]==["command"]and sum(middle[n]==final[n]for n in middle)==1555,"all1555 old1565-parent bodies unchanged")
 need(final["rankn_overlap_view_vjp_previous_command"].replace(b"fn rankn_overlap_view_vjp_previous_command(",b"fn command(",1)==middle["command"],"entire prior dispatcher delegation")
 need(candidate.endswith(tail)and candidate[:-len(tail)].replace(new,old,1)==parent1556,"whole1565-to1556 inverse")
 for name in middle:
  if name.startswith("rankn_typed_view_vjp_"):need(final[name]==middle[name],"every complete original wire166 body unchanged")
 need(overlap["old_wire166_complete_body_unchanged"]is True,"published retained wire166 declaration")
 for row in overlap["complete_clone_derivations"]:
  prior=row["before"].encode("utf-8");current=row["after"].encode("utf-8")
  need(middle[row["parent_name"]]==prior and final[row["new_name"]]==current,"complete clone endpoints")
  if "edits"in row:
   forward=prior.decode()
   for edit in row["edits"]:
    need(forward.count(edit["before"])==1,"unique whole clone forward edit");forward=forward.replace(edit["before"],edit["after"],1)
   need(forward.encode()==current,"entire clone forward result")
   for edit in reversed(row["edits"]):
    need(forward.count(edit["after"])==1,"unique whole clone inverse edit");forward=forward.replace(edit["after"],edit["before"],1)
   need(forward.encode()==prior,"entire clone inverse result")
  else:
   lines=row["complete_ndiff"]
   need(isinstance(lines,list)and all(isinstance(line,str)and line[:2]in("  ","- ","+ ","? ")for line in lines),"complete ndiff records")
   need("".join(line[2:]for line in lines if line[:2]in("  ","- ")).encode()==prior and "".join(line[2:]for line in lines if line[:2]in("  ","+ ")).encode()==current,"entire ndiff old and new")
 original1565=candidate;original_bodies=final
 need(block_revision["parent"]==CONFIG["original1565"]and block_revision["candidate"]==CONFIG["candidate"]and block_revision["changed_function"]=="rankn_overlap_view_vjp_fill","complete fixed-block revision endpoints")
 need(block_revision["unchanged_parent_function_bodies"]==1564 and block_revision["fixed_parameter_limit_unchanged"]==16 and block_revision["wire166_unchanged"]and block_revision["wire167_command_unchanged"],"narrow block-parameter scope")
 old=pinned_text(block_revision["before"]);new=pinned_text(block_revision["after"])
 need(original_bodies["rankn_overlap_view_vjp_fill"]==old and len(functions(new))==1 and "rankn_overlap_view_vjp_fill"in functions(new),"whole fill before/after")
 transformed=old.decode()
 edits=block_revision["complete_unique_edits"];need(len(edits)==11,"all11 exact block-parameter edits")
 for edit in edits:
  need(transformed.count(edit["before"])==1,"one complete block forward edit");transformed=transformed.replace(edit["before"],edit["after"],1)
 need(transformed.encode()==new,"whole block-parameter forward")
 for edit in reversed(edits):
  need(transformed.count(edit["after"])==1,"one complete block reverse edit");transformed=transformed.replace(edit["after"],edit["before"],1)
 need(transformed.encode()==old and candidate.count(old)==1,"whole fill inverse")
 candidate=candidate.replace(old,new,1);final=functions(candidate)
 need(identity(candidate)==CONFIG["candidate"]and len(final)==1565 and list(final)==list(original_bodies),"complete corrected1565 body order and whole identity")
 need([n for n in original_bodies if original_bodies[n]!=final[n]]==["rankn_overlap_view_vjp_fill"]and sum(original_bodies[n]==final[n]for n in final)==1564,"all1564 other complete function bodies unchanged")
 need(candidate.count(new)==1 and candidate.replace(new,old,1)==original1565,"whole corrected1565-to-original1565 inverse")
 for name in middle:
  if name.startswith("rankn_typed_view_vjp_"):need(final[name]==middle[name],"all retained wire166 bodies after correction")
 need(final["command"]==original_bodies["command"],"wire167 command remains entire original dispatcher")
 changed=[n for n in before if before[n]!=final[n]];added=[n for n in final if n not in before]
 need(changed==CONFIG["changed"]and added==CONFIG["added"]and len(changed)==8 and len(added)==10 and sum(before[n]==final[n]for n in before)==1547,"all18 complete current identities against actual1555")
 operation,operation_external=closure(final,["rankn_overlap_view_vjp_tensor"])
 delegation,delegation_external=closure(final,CONFIG["overlap_added"])
 need(len(operation)==141 and len(operation_external)==2,"exact operation data path closure")
 need(len(delegation)==overlap["delegation_closure_defined_functions"]==1312 and len(delegation)+len(delegation_external)==overlap["delegation_closure_functions"]==1315 and delegation_external==sorted(overlap["external_support_functions"]),"separate complete delegated closure")
 def external_sites(bodies):return sorted((n,c.decode())for n,b in bodies.items()for c in re.findall(rb'\{"function"\s*:\s*"([^"]+)"\}',b)if c.decode()not in bodies)
 need(external_sites(before)==external_sites(middle)==external_sites(final),"all prior external support call sites retained")
 return candidate,dict(schema="heptatorch.overlap-view-vjp1565.whole-source-proof.v2",qualification="SOURCE_TEXT_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1565,parent_source_sha256=sha(parent1555),parent_source_bytes=len(parent1555),parent_functions=1555,unchanged_parent_functions=1547,changed_parent_functions=changed,added_functions=added,complete_parent_inverse=True,intermediate1556=identity(parent1556),floating_changed=CONFIG["floating_changed"],floating_added=CONFIG["floating_added"],unchanged1556_stage_parent_functions=1548,complete1556_to1555_inverse=True,overlap_added=CONFIG["overlap_added"],unchanged1556_parent_functions=1555,complete1565_to1556_inverse=True,original1565=identity(original1565),complete_block_parameter_inverse=True,block_parameter_changed_function="rankn_overlap_view_vjp_fill",block_parameter_unchanged_functions=1564,fixed_parameter_limit=16,wire166_complete_bodies_unchanged=True,complete_function_order_retained=True,operation_data_path_defined_functions=len(operation),operation_data_path_external=operation_external,complete_delegation_defined_functions=len(delegation),complete_delegation_external=delegation_external,operation_body_identities={n:identity(final[n])for n in operation},wire=167,compiler_executed=False,native_executed=False,reference_executed=False,HIA_interpreted=False,native_qualification_transferred=False,full_upstream_contract_qualified=False)

def verify_parent_actual(inputs):
 directory=HERE/"history/actual174c5"
 raw_authority=inputs[directory/"authority.json"]
 need(identity(raw_authority)==CONFIG["parent_authority"],"complete actual174c5 authority identity")
 authority=json.loads(raw_authority);request=authority["request"]
 launch=json.loads(authority["launch_raw"]);terminal=json.loads(authority["terminal_raw"])
 need(set(authority)=={"schema","request","job_id","launch_raw","terminal_raw","output_pages_raw"}and authority["job_id"]==CONFIG["parent_job"],"whole original174c5 six-field authority")
 need(request["idempotency_key"]==CONFIG["parent_request_key"]and request["timeout_seconds"]==600 and request["cpu_quota_percent"]==100 and request["memory_max_bytes"]==4294967296 and request["env"]=={},"original exact parent SOURCE resources")
 need(request["args"][:4]==["-I","-S","-B","-c"]and len(request["args"])==6 and request["args"][4].encode()==inputs[HERE/"history/parent-tools/source-controller.py"]and sha(request["stdin"].encode())==request["args"][5]and request["stdin"].encode()==inputs[directory/"source-config.json"],"whole original controller and configuration")
 need(launch["reused"]is False and launch["job"]["id"]==authority["job_id"]and launch["job"]["launch_state"]=="launched"and launch["job"]["launch_error"]is None,"original first launched identity")
 for name in("args","executable","cwd","host","idempotency_key"):need(launch["job"][name]==request[name],"original launch field "+name)
 need(terminal["job_id"]==authority["job_id"]and terminal["state"]=="succeeded"and terminal["exit_code"]==0 and terminal["output_complete"]and terminal["output_durable"]and terminal["terminal_publication_confirmed"]and not terminal["timed_out"]and not terminal["cancelled"]and not terminal["automatic_retry"],"actual parent SOURCE terminal")
 streams={"stdout":bytearray(),"stderr":bytearray()};need(bool(authority["output_pages_raw"]),"original output pages")
 for raw in authority["output_pages_raw"]:
  page=json.loads(raw);need(page["job_id"]==authority["job_id"],"same original output job")
  for name,data in streams.items():
   row=page[name];chunk=bytes.fromhex(row["bytes_hex"])
   total=terminal["log_bytes"][name]["stored"]
   need(type(row["size"])is int and row["size"]==total and row["offset"]==len(data)and row["next_offset"]==len(data)+len(chunk)<=total and chunk==row["text"].encode(),"whole contiguous stream with size equal total")
   need(row["eof"]is(row["next_offset"]==total),"exact page EOF")
   data.extend(chunk)
 for name,data in streams.items():
  need(page[name]["eof"]and terminal["log_bytes"][name]["seen"]==terminal["log_bytes"][name]["stored"]==len(data)and terminal["log_synced"][name]and not terminal["log_truncated"][name]and terminal["log_errors"][name]is None,"full original EOF counters and durability")
 need(len(streams["stdout"])==13853 and not streams["stderr"],"actual13853/0 unchanged")
 report_raw=inputs[directory/"report.json"];report=json.loads(report_raw)
 need(identity(report_raw)==CONFIG["parent_report"]and json.loads(streams["stdout"])==report,"complete actual report equals full emitted JSON")
 need(report["source_sha256"]==CONFIG["parent_actual_source"]["sha256"]and report["source_bytes"]==CONFIG["parent_actual_source"]["bytes"]and report["functions"]==1555,"actual whole1555 source")
 need(report["source_files"]==216 and report["source_local_inputs"]==215 and report["source_variants"]==14 and report["source_identity_refusals"]==28 and report["captured_identity_positive_checks"]==2 and report["typed_SSA_bodies"]==14 and report["partition_units"]==30 and report["all_inputs_unchanged"],"entire actual216/14/28/2/14/30 denominators")
 need(report["source_contract_sha256"]==CONFIG["parent_contract_sha256"]and sha(inputs[directory/"source-build-contract.json"])==report["source_build_contract_sha256"],"actual parent source and build contract")
 need(inputs[directory/"source-contract.json"]==inputs[HERE/"history/parent1555/source-contract.json"],"whole actual contract equals complete copied216")
 expected=json.loads(inputs[directory/"package-source-manifest.json"])
 need(len(expected)==len({r["path"]for r in expected})==216,"all216 original physical source entries")
 for row in expected:
  raw=inputs[HERE/"history/parent1555"/row["path"]]
  need(row["source_path"]==CONFIG["parent_namespace"]+"/"+row["path"]and identity(raw)=={k:row[k]for k in("bytes","sha256","git_blob_sha1")}and row["mode"]==420,"whole original source "+row["path"])
 for relative,row in report["outputs"].items():
  if relative=="aggregate.hepta":raw=inputs[HERE/"origin/parent1555.hepta"]
  elif relative=="parent1542.hepta":raw=inputs[HERE/"history/parent1555/origin/parent1542.hepta"]
  else:raw=inputs[directory/relative]
  need(row["path"]==CONFIG["parent_output"]+"/"+relative and len(raw)==row["bytes"]and sha(raw)==row["sha256"],"whole original physical output "+relative)
 for field in("compiler_executed","native_executed","Torch_executed","reference_executed","HIA_interpreted","old_qualification_transferred","full_HIA_SSA_and_semantics_claimed","full_upstream_contract_qualified"):
  need(report[field]is False,"actual SOURCE-only boundary "+field)
 parent_actual=report["parent_actual_SOURCE"]
 need(parent_actual["functions"]==1542 and parent_actual["source_variants"]==28 and parent_actual["identity_refusals"]==56 and parent_actual["typed_SSA_bodies"]==28 and parent_actual["retained1524_source_variants"]==97 and parent_actual["retained1524_identity_refusals"]==194 and parent_actual["retained1524_typed_parser_roundtrips"]==71 and parent_actual["qualification_transferred"]is False,"all retained1542 and1524 ancestor gates")
 controls=json.loads(inputs[directory/"source-controls.json"])
 need(controls["source_variants"]==14 and controls["source_identity_refusals"]==28 and controls["captured_positive_checks"]==2 and len(controls["controls"])==14 and sum(len(r["refusals"])for r in controls["controls"])==28,"all actual14/28 source controls")
 typed=json.loads(inputs[directory/"typed-ssa14.json"])
 need(typed["functions"]==1555 and len(typed["checked_bodies"])==14 and typed["unchanged_parent_bodies"]==1541,"all actual14 complete typed SSA records")
 root_raw=inputs[directory/"root-closure.json"];root=json.loads(root_raw)
 need(identity(root_raw)==CONFIG["parent_root_closure"]and root["original_authority"]==identity(raw_authority)and root["job_id"]==authority["job_id"]and root["status"]=="PASS_COMPLETE_SOURCE_METADATA_AND_ORIGINAL_H","whole independent parent root closure")
 check=root["root_revalidation"]["result"]
 need(check["status"]=="PASS_14_WHOLE_METADATA_AND16_INDEPENDENT_INFOS"and check["job_id"]==authority["job_id"]and check["metadata_files"]==14 and check["independent_file_infos"]==16 and check["frozen_source_package_files"]==216 and check["source_proof_current_inputs"]==216 and check["complete_actual_input_inventory_rows"]==447,"entire physical root denominators")
 need(check["source_frozen_aggregate_Git"]==CONFIG["parent_actual_source"]and check["functions"]==1555 and check["source_variants"]==14 and check["identity_refusals"]==28 and check["positive_checks"]==2 and check["SSA_bodies"]==14 and check["own_partition_units"]==30,"root exact source gate result")
 need(check["complete_actual_report_equals_original_stdout"]and check["complete_source_config_equals_original_stdin"]and check["aggregate_and_parent_independent_whole_infos_positive"]and check["aggregate_and_parent_physical_bodies_retransported"]is False and check["compiler_native_Torch_reference_executed"]is False,"preserve physical identity and execution boundary")
 return dict(job_id=authority["job_id"],authority_sha256=sha(raw_authority),report_sha256=sha(report_raw),root_closure_sha256=sha(root_raw),functions=1555,source_files=216,source_variants=14,identity_refusals=28,typed_SSA_bodies=14,partition_units=30,ancestor1542=parent_actual,full_source_reconstructed_and_checked=True,parent_whole_H_source_retransported=False,qualification_transferred=False)

def complete_census(root):
 found=set()
 for path in root.rglob("*"):
  row=path.lstat()
  if stat.S_ISREG(row.st_mode):
   need(row.st_nlink==1,"single-link complete source member");found.add(path.relative_to(root).as_posix())
  else:need(stat.S_ISDIR(row.st_mode),"no symlink or special source member")
 return found
def _collect(bind=None):
 captured={}
 def capture(path,pin=None):
  path=Path(path);raw=read(path,pin)
  if bind is not None:need(bind(path,pin)==raw,"complete caller binding")
  need(path not in captured or captured[path]==raw,"unchanged complete input");captured[path]=raw;return raw
 contract=json.loads(capture(HERE/"source-contract.json"))
 need(contract["schema"]=="heptatorch.overlap-view-vjp1565.source-contract.v1"and contract["planned_namespace"]==CONFIG["planned_namespace"]and contract["planned_output"]==CONFIG["planned_output"],"isolated own1565 SOURCE scope")
 need(contract["source_sha256"]==CONFIG["candidate"]["sha256"]and contract["source_bytes"]==CONFIG["candidate"]["bytes"]and contract["functions"]==1565 and contract["parent_functions"]==1555 and contract["unchanged_parent_functions"]==1547,"entire candidate contract")
 need(contract["changed_parent_functions"]==CONFIG["changed"]and contract["added_functions"]==CONFIG["added"],"complete18 final body scope")
 for flag in("compiler_executed","native_executed","reference_executed","HIA_interpreted","native_qualification_transferred","full_upstream_contract_qualified"):need(contract[flag]is False,"no execution credit "+flag)
 need(set(contract["local_inputs"])==set(contract["local_modes"]),"entire hash/mode denominator")
 for name,pin in contract["local_inputs"].items():
  rel=Path(name);need(not rel.is_absolute()and".."not in rel.parts and rel.as_posix()==name,"strict source relative path")
  capture(HERE/name,pin);need(stat.S_IMODE((HERE/name).lstat().st_mode)==contract["local_modes"][name],"exact source mode")
 need(complete_census(HERE)==set(contract["local_inputs"])|{"source-contract.json"},"entire source member census including special-file refusal")
 need(captured[Path(__file__)]==read(Path(__file__),contract["local_inputs"]["project.py"]),"whole current project self")
 directory=HERE/"history/parent1555";raw=captured[directory/"project.py"]
 need(sha(raw)==CONFIG["parent_project_sha256"]and sha(captured[directory/"source-contract.json"])==CONFIG["parent_contract_sha256"],"whole unchanged1555 project and contract")
 previous=module(raw,directory/"project.py","overlap1565_original_successful1555_project")
 prior_contract=json.loads(captured[directory/"source-contract.json"])
 prior_names=set(prior_contract["local_inputs"])|{"source-contract.json"}
 need(set(prior_contract["local_inputs"])==set(prior_contract["local_modes"])and len(prior_names)==216 and complete_census(directory)==prior_names,"entire216 original source namespace")
 prior_inputs={directory/name:captured[directory/name]for name in prior_names}
 for name,pin in prior_contract["local_inputs"].items():
  need(sha(prior_inputs[directory/name])==pin and stat.S_IMODE((directory/name).lstat().st_mode)==prior_contract["local_modes"][name],"complete inherited source hash/mode")
 original_inputs,ancestor_proof,ancestor_actual=previous._collect(capture)
 need(original_inputs==prior_inputs,"unchanged original full1555 collection and all ancestor checks")
 constructed,static_parent_proof=previous._construct(prior_inputs)
 parent=captured[HERE/"origin/parent1555.hepta"]
 need(constructed==parent and previous.verify_captured(parent,prior_inputs)==static_parent_proof,"unchanged entire original1555 constructor and predicate")
 parent_proof=json.loads(captured[HERE/"history/actual174c5/source-proof.json"])
 need(set(parent_proof)==set(static_parent_proof)|{"parent_proof","parent_actual_SOURCE","inputs"}and all(parent_proof[k]==v for k,v in static_parent_proof.items()),"whole reconstructed parent predicate equals complete actual174c5 proof")
 expected_prior_inputs={CONFIG["parent_namespace"]+"/"+name:dict(bytes=len(prior_inputs[directory/name]),sha256=sha(prior_inputs[directory/name]))for name in prior_names}
 need(parent_proof["inputs"]==expected_prior_inputs and parent_proof["parent_proof"]==ancestor_proof and parent_proof["parent_actual_SOURCE"]==ancestor_actual,"all216 original proof entries and whole inherited actual metadata")
 need(parent_proof["source_sha256"]==CONFIG["parent_actual_source"]["sha256"]and parent_proof["functions"]==1555 and parent_proof["unchanged_parent_functions"]==1541 and parent_proof["complete_parent_inverse"]and parent_proof["complete1554_inverse"],"all parent full inverse conditions")
 need(previous.recover_captured(parent,prior_inputs)==captured[directory/"origin/parent1542.hepta"],"whole original1542 inverse")
 actual=verify_parent_actual(captured)
 need(actual["ancestor1542"]==ancestor_actual,"all original174c5 ancestor fields")
 for path in list(captured):need(read(path,sha(captured[path]))==captured[path],"entire inputs unchanged")
 return captured,parent_proof,actual
def verify_inputs(bind=None):return _collect(bind)[0]
def _construct(inputs):
 floating_raw=inputs[HERE/"frozen1556/whole-derivation.json"];overlap_raw=inputs[HERE/"frozen1565/whole-derivation.json"]
 need(identity(floating_raw)==CONFIG["floating_derivation"]and identity(overlap_raw)==CONFIG["overlap_derivation"],"whole published stage derivations")
 names={n+".hepta"for n in CONFIG["overlap_added"]}|{"command.before.hepta","command.after.hepta"}
 atoms={name:inputs[HERE/"frozen1565"/name]for name in names}
 block_raw=inputs[HERE/"block-parameter-v2/whole-source-inverse.json"]
 need(identity(block_raw)==CONFIG["block_parameter_revision"],"whole actual block-parameter derivation")
 return compose_static(inputs[HERE/"origin/parent1555.hepta"],json.loads(floating_raw),json.loads(overlap_raw),atoms,json.loads(block_raw))
def recover_captured(candidate,inputs):
 constructed,_=_construct(inputs);need(type(candidate)is bytes and candidate==constructed,"whole supplied1565 source before inverse")
 revision=json.loads(inputs[HERE/"block-parameter-v2/whole-source-inverse.json"])
 original=pinned_text(revision["before"]);current=pinned_text(revision["after"])
 need(candidate.count(current)==1,"one complete block-parameter inverse");candidate=candidate.replace(current,original,1)
 need(identity(candidate)==CONFIG["original1565"],"whole original1565 before older inverses")
 tail=b"".join(inputs[HERE/"frozen1565"/(name+".hepta")]for name in CONFIG["overlap_added"])
 need(candidate.endswith(tail),"entire9-function overlap tail");raw=candidate[:-len(tail)]
 before=inputs[HERE/"frozen1565/command.before.hepta"];after=inputs[HERE/"frozen1565/command.after.hepta"]
 need(raw.count(after)==1,"one entire dispatcher inverse");raw=raw.replace(after,before,1)
 need(identity(raw)==CONFIG["parent1556"],"complete1556 intermediate inverse")
 derivation=json.loads(inputs[HERE/"frozen1556/whole-derivation.json"])
 floating_tail=b"".join(pinned_text(derivation["added_bodies"][name])for name in CONFIG["floating_added"])
 need(raw.endswith(floating_tail),"entire1-function floating tail");raw=raw[:-len(floating_tail)]
 for name in reversed(CONFIG["floating_changed"]):
  row=derivation["changed_bodies"][name];current=pinned_text(row["after"]);original=pinned_text(row["before"])
  need(raw.count(current)==1,"unique full floating inverse");raw=raw.replace(current,original,1)
 need(raw==inputs[HERE/"origin/parent1555.hepta"],"whole1555 final inverse");return raw
def recover_parent(candidate,bind=None):
 inputs,proof,actual=_collect(bind)
 return recover_captured(candidate,inputs)
def verify_captured(candidate,inputs):
 constructed,proof=_construct(inputs)
 need(type(candidate)is bytes and candidate==constructed,"complete supplied1565 source")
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
