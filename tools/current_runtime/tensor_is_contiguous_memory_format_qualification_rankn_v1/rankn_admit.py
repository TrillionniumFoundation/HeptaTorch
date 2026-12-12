"""Strict same-source composition and physical cold admission; no compiler/native execution."""
from pathlib import Path
import hashlib,json,struct,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch"
PARENT="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79"
BUILDER="66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def tool_object(value):
 need(isinstance(value,dict),"actual tool object")
 rows=[r for r in value.get("content",[])if r.get("type")=="text"]
 need(len(rows)==1 and value.get("isError")is False,"one exact successful tool response")
 return json.loads(rows[0]["text"])
def receipt(read,spec,source,native=None):
 if "raw_authority_path"in spec:
  a=json.loads(read(Path(spec["raw_authority_path"]),spec["raw_authority_sha256"]))
  st=tool_object(a[spec["terminal_key"]]);out=tool_object(a[spec["output_key"]])
 else:
  st=json.loads(read(Path(spec["terminal_path"]),spec["terminal_sha256"]));out=json.loads(read(Path(spec["output_path"]),spec["output_sha256"]))
 need(st["job_id"]==out["job_id"]==spec["job_id"]and st["state"]=="succeeded"and st["exit_code"]==0 and st["terminal_publication_confirmed"]is True and st["output_complete"]is True and st["output_durable"]is True and st["timed_out"]is False and st["cancelled"]is False,"actual independent source/build authoritative success")
 for k in("stdout","stderr"):
  row=out[k];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["eof"]is True and row["next_offset"]==row["size"]==len(raw)and raw==row["text"].encode(),"complete original authority output")
  need(st["log_bytes"][k]["stored"]==st["log_bytes"][k]["seen"]==len(raw)and st["log_synced"][k]is True and st["log_truncated"][k]is False and st["log_errors"][k]is None,"complete durable source/build output")
 need(out["stderr"]["size"]==0,"source/build stderr empty")
 emitted=[]
 for line in out["stdout"]["text"].splitlines():
  try:v=json.loads(line)
  except (ValueError,TypeError):continue
  if isinstance(v,dict):emitted.append(v)
 need(any(all(v.get(k)==x for k,x in spec["emitted_fields"].items())for v in emitted),"exact declared source/build report announcement")
 need(spec["emitted_fields"]and (source in spec["emitted_fields"].values()or spec.get("report_sha256")in spec["emitted_fields"].values()),"announcement binds actual source or complete report")
 if native is not None:need(any(v.get("native_sha256")==native for v in emitted),"actual build announces exact native image")
 if "report_path"in spec:
  report=json.loads(read(Path(spec["report_path"]),spec["report_sha256"]))
  need(report["source_sha256"]==source,"complete source/build report binds exact candidate")
 return spec["job_id"]
def admit(read,module,O,c):
 need(c["schema"]=="heptatorch.contiguous145.rankn1347-candidate-binding.v1"and c["model_qualification_transferred"]is False,"explicit independent rankN candidate binding")
 rankn_candidate=c;rankn_directory=Path(c["source_directory"]);rankn_source=read(rankn_directory/"aggregate.hepta",c["source_sha256"])
 rankn_contract=json.loads(read(rankn_directory/"source-contract.json",c["source_contract_sha256"]))
 need(rankn_contract["schema"]=="heptatorch.rankn-geometry.source-contract.v1"and rankn_contract["source_sha256"]==c["source_sha256"]and rankn_contract["functions"]==c["functions"]==1347 and rankn_contract["native_executed"]is False and rankn_contract["native_qualification_transferred"]is False,"whole exact new rankN source-only contract")
 need(rankn_contract["previous_functions"]==1317 and rankn_contract["previous_source_sha256"]=="f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79"and rankn_contract["previous_project_sha256"]=="1eb2a4ba3cf9bd12b00b0b62d81024a056dcf3d732981059b11d7a6f6e733a26"and rankn_contract["previous_contract_sha256"]=="69c21c550daea48992031e55479f1cb931b426a302b93ec226a253ea35e0503a","whole immediate1317 predecessor identity")
 need(rankn_contract["local_inputs"]["project.py"]==c["project_sha256"]and rankn_contract["opcode"]==147 and rankn_contract["rank_max"]==64,"exact pinned rankN implementation and declared scope")
 for name,h in rankn_contract["local_inputs"].items():read(rankn_directory/name,h)
 rankn_project=module(rankn_directory/"project.py",c["project_sha256"],"contiguous145_actual_rankn_project")
 rankn_project.verify_inputs();rankn_proof=rankn_project.verify_source(rankn_source,read)
 need(rankn_proof["source_sha256"]==c["source_sha256"]and rankn_proof["functions"]==1347 and rankn_proof["native_qualification_transferred"]is False and rankn_proof["whole_previous_parent_byte_inverse"]is True and rankn_proof["all1308_other_previous_functions_unchanged"]is True,"actual whole rankN source proof")
 rankn_previous=rankn_project.recover_previous(rankn_source);rankn_previous_directory=B/"is-set-to1317-draft-v1/source-v1"
 need(rankn_previous==read(rankn_previous_directory/"aggregate.hepta",rankn_contract["previous_source_sha256"]),"entire rankN source byte inverse to frozen1317")
 c=dict(c,schema="heptatorch.contiguous145.is-set-to1317-candidate-binding.v1",source_directory=str(rankn_previous_directory),source_sha256=rankn_contract["previous_source_sha256"],functions=1317,project_sha256=rankn_contract["previous_project_sha256"],source_contract_sha256=rankn_contract["previous_contract_sha256"])
 need(c["schema"]=="heptatorch.contiguous145.is-set-to1317-candidate-binding.v1"and c["model_qualification_transferred"]is False,"explicit new candidate binding")
 S=Path(c["source_directory"]);source=read(S/"aggregate.hepta",c["source_sha256"])
 contract=json.loads(read(S/"source-contract.json",c["source_contract_sha256"]))
 need(contract["schema"]=="heptatorch.is-set-to1317.source-contract.v1"and contract["source_sha256"]==c["source_sha256"]and contract["functions"]==c["functions"]==1317 and contract["native_executed"]is False and contract["native_qualification_transferred"]is False,"complete same-source is-set-to extension contract")
 need(contract["previous_functions"]==1313 and contract["previous_source_sha256"]=="95b74ae1bf719b74bbfd4255ce4801382589382a7d447cf5bac48647d40d9cce"and contract["previous_project_sha256"]=="21d96b98fb8b520114415e0b81504d8b43076aaaecac02fe2af1c6b1f44a42bb"and contract["previous_contract_sha256"]=="4334726dbf4fe585890db6965ac1ff4fe685a3189c9111b4f2f100bdc2abe8a3","whole immediate1313 composition identities")
 need(contract["local_inputs"]["project.py"]==c["project_sha256"],"project whole bytes bound by complete contract")
 for name,h in contract["local_inputs"].items():read(S/name,h)
 previous_directory=B/"integrated-memory-formats1313-draft-v1/source-v1"
 previous_contract=json.loads(read(previous_directory/"source-contract.json",contract["previous_contract_sha256"]))
 need(previous_contract["schema"]=="heptatorch.combined-memory-formats.source-contract.v1"and previous_contract["source_sha256"]==contract["previous_source_sha256"]and previous_contract["functions"]==1313 and previous_contract["native_executed"]is False and previous_contract["native_qualification_transferred"]is False,"complete unchanged original1313 composition contract")
 need(previous_contract["local_inputs"]["project.py"]==contract["previous_project_sha256"],"whole original composition project bound")
 for name,h in previous_contract["local_inputs"].items():read(previous_directory/name,h)
 for row in previous_contract["source_inputs"]:
  need(len(read(Path(row["path"]),row["sha256"]))==row["bytes"],"complete original composition source input")
 project=module(S/"project.py",c["project_sha256"],"contiguous145_actual_composition_project")
 project.verify_inputs();proof=project.verify_source(source,read)
 need(isinstance(proof,dict)and proof["source_sha256"]==c["source_sha256"]and proof["functions"]==c["functions"]and proof["native_qualification_transferred"]is False,"whole actual project source proof")
 previous=project.recover_previous(source)
 need(previous==read(previous_directory/"aggregate.hepta",contract["previous_source_sha256"])and proof["previous_source_sha256"]==contract["previous_source_sha256"]and proof["previous_functions"]==1313 and proof["whole_previous_parent_byte_inverse"]is True and proof["all1312_other_previous_functions_unchanged"]is True,"entire actual1317 source inverse to unchanged1313 composition")
 parent=project.recover_parent(source);typed=project.recover_typed_parent(source)
 need(parent==read(B/"integrated-retaintrue-math1300-draft-v1/source-v1/aggregate.hepta",PARENT),"entire original3b parent recovered")
 config=json.loads(read(previous_directory/"composition-inputs.json",previous_contract["config_sha256"]))
 need(typed==read(Path(config["typed_detach"]["path"]),config["typed_detach"]["sha256"]),"whole actual typed-detach prerequisite")
 expected_components={143:"57f7a4258627e27c4f78bcd15e3cc86068da43cace452e430206cfa35b08ec69",144:"a2138b50cf5c30aaf1277fdbf441fc0f94f813518c9d38313f04d737685e8744",145:"3e89578bee678e8558d4cf57bbc2ab732ddded3953047dc5f37eebc54a984625"}
 need({x["opcode"]:x["sha256"]for x in config["layout_components"]}==expected_components,"all three exact independent mathematical components")
 ancestor=module(B/"continuation-inputs/derive-retaintrue-math1300-source-v1.py","5def558403a43a50f7dccbf58fc8d961a1788381212089068565a01dcd88b951","contiguous145_original_full_ancestry")
 ancestry=ancestor.verify_complete_ancestry(parent,read)
 need(ancestry["old_qualification_transferred"]is False,"no ancestor native qualification")
 need(source==rankn_previous and proof["source_sha256"]==rankn_contract["previous_source_sha256"],"complete original1317 source predicates executed on actual recovered bytes")
 c=rankn_candidate;source=rankn_source;proof=dict(rankn_proof,complete_previous1317_source_proof=proof)
 need(c["source_receipts"],"actual source authority required")
 source_jobs=[receipt(read,r,c["source_sha256"])for r in c["source_receipts"]]
 build=module(Path(c["builder_path"]),BUILDER,"contiguous145_original_fixed_builder")
 partition=Path(c["partition_directory"]);manifest_raw=read(partition/"manifest.json",c["manifest_sha256"]);manifest=json.loads(manifest_raw)
 full,units,summary=build.check_sources(manifest,partition,read)
 need(full==source and summary["source_sha256"]==c["source_sha256"]and summary["functions"]==c["functions"]and summary["units_planned"]==c["units"],"all actual full physical units/parser/ABI")
 cold=Path(c["cold_directory"]);br=json.loads(read(cold/"build.json",c["build_sha256"]))
 need(br["status"]=="PASS_NATIVE_BUILD_ONLY"and br["source_sha256"]==c["source_sha256"]and br["functions"]==c["functions"]and br["units_planned"]==len(units)==c["units"]and len(br["units"])==len(units)and len(br["processes"])==len(units)+1,"all actual independent cold products")
 need(br["native_sha256"]==c["native_sha256"]and br["compiler_sha256"]==build.COMPILER and br["linker_sha256"]==build.LINKER and br["stack_inspector_sha256"]==build.INSPECTOR and br["limits"]==build.LIMITS,"fixed real compiler/linker/stack/all original limits")
 need(br["all_inputs_unchanged"]is True and br["objects_reused"]is False and br["runtime_qualified"]is False and br["result_executable_executed"]is False and br["link_exit"]==0,"actual build does not transfer any runtime qualification")
 need(read(cold/"manifest.json",br["manifest_sha256"])==manifest_raw and read(cold/"runtime.hepta",c["source_sha256"])==source,"exact actual compiler manifest/runtime snapshots")
 inspector=module(R/"tools/stack_budget/inspect_stack.py",build.INSPECTOR,"contiguous145_original_stack_inspector")
 objects=[];views=[]
 for i,((entry,raw,parsed),row,process)in enumerate(zip(units,br["units"],br["processes"][:-1])):
  name=entry["name"];need(row["name"]==process["name"]==name and row["source_sha256"]==process["input_sha256"]==sha(raw),"all actual compiler input identities")
  need(read(cold/(name+".hepta"),sha(raw))==raw,"complete physical cold source unit")
  obj=read(cold/(name+".o"),row["object_sha256"]);need(len(obj)==row["object_bytes"]==process["stdout_bytes"]and sha(obj)==process["stdout_sha256"]and len(obj)<=build.LIMITS["object_bytes"]and obj[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",obj,16)[0]==1,"complete exact original relocatable product")
  err=read(cold/(name+".stderr"),process["stderr_sha256"]);need(err==b""and process["stderr_bytes"]==0 and process["exit_code"]==0 and process["stdout_EOF"]is True and process["stderr_EOF"]is True,"whole compiler process and full empty error stream")
  need(row["functions"]==parsed["functions"]and row["blocks"]==parsed["blocks"]and row["instructions"]==parsed["instructions"]and row["compiler_exit"]==0 and row["compiler_stderr_bytes"]==0,"complete unchanged unit summaries")
  views.append(inspector.inspect(raw,obj));objects.append(obj)
 budget=inspector.longest(views);need({k:v for k,v in budget.items()if k!="per_function_path_bytes"}==br["stack"]and budget["maximum_path_bytes"]<=build.LIMITS["stack_path_bytes"],"original stack proof recomputed on all actual objects")
 request=b"HIACGS01"+struct.pack("<3Q",len(objects),4,0)+b"step"+b"".join(struct.pack("<Q",len(obj))+obj for obj in objects)
 need(len(request)<=build.LIMITS["link_bytes"]and read(cold/"link.request.bin",sha(request))==request,"complete original linker request reconstructed")
 image=read(cold/"heptatorch",c["native_sha256"]);process=br["processes"][-1]
 need(process["name"]=="link"and process["input_sha256"]==sha(request)and process["input_bytes"]==len(request)and process["stdout_sha256"]==sha(image)and process["stdout_bytes"]==len(image)==br["native_bytes"]and process["exit_code"]==0 and process["stdout_EOF"]is True and process["stderr_EOF"]is True,"actual complete linker process")
 need(read(cold/"link.stderr",process["stderr_sha256"])==b""and process["stderr_bytes"]==0 and image[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",image,16)[0]==2 and len(image)<=build.LIMITS["link_bytes"],"entire original ELF and clean EOF")
 for path,row in br["inputs"].items():need(len(read(Path(path),row["sha256"]))==row["bytes"],"all original physical build inputs")
 read(cold/"toolchain/stack-module-compiler",build.COMPILER);read(cold/"toolchain/stack-linker-session",build.LINKER)
 cold_job=receipt(read,c["cold_receipt"],c["source_sha256"],c["native_sha256"])
 return dict(source_sha256=c["source_sha256"],functions=c["functions"],native_sha256=c["native_sha256"],native_path=str(cold/"heptatorch"),build_sha256=c["build_sha256"],project_sha256=c["project_sha256"],source_contract_sha256=c["source_contract_sha256"],
  whole_actual_source_inverse_verified=True,source_inverse=proof,previous1317_source_sha256=sha(rankn_previous),previous1313_source_sha256=sha(previous),typed_parent_sha256=sha(typed),original1300_sha256=sha(parent),whole_parent_ancestry_stages=ancestry["stages"],original_stack=br["stack"],partition_summary=summary,source_jobs=source_jobs,cold_job=cold_job,independent_cold_builds=1,native_qualification_transferred=False)
