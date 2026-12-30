"""Collect complete genuine SOURCE rows for the fixed read-only SOURCE/original65 binder.
This only reads immutable files. It never runs SOURCE, the shared static verifier,
machine reconstruction, a compiler or native code, and it never writes a result.
A failed or incomplete SOURCE terminates before a ready contract is returned.
"""
import ast,copy,hashlib,json,sys,types
from pathlib import Path
BINDING=dict(bytes=56755,sha256="b588e2df42dd459f341db1c6f9a1c357967354c76408401011bcede85d8b84c5")
TEMPLATES=dict(bytes=11191,sha256="ee7f80f6de267224ccead6bb145546c3c37c23fabfaa4256cc9e44e74e746367")
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def pairs(items):
 result={}
 for k,v in items:need(k not in result,"unique complete JSON key");result[k]=v
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def encode(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def collect(read,q):
 need(q["schema"]=="r47.page-cursor.actual-source-binding-row-collection.v1"
      and set(q)=={"schema","binding","templates","source_control_manifest","actual_source_handoff"},"complete collection inputs")
 need(callable(read)and ident(q["binding"])==BINDING and ident(q["templates"])==TEMPLATES,"fixed complete binder and still-unbound templates")
 need(type(q["source_control_manifest"])is dict and type(q["actual_source_handoff"])is dict,"actual complete stage and successful terminal handoff rows are required")
 raw=read(q["binding"]);need(type(raw)is bytes and pin(raw)==BINDING,"whole actual fixed binder")
 ast.parse(raw);B=types.ModuleType("_complete_source_binding_row_collection");B.__file__=q["binding"]["path"]
 sys.modules[B.__name__]=B;exec(compile(raw,B.__file__,"exec"),B.__dict__)
 E=B.Evidence(read);need(E.complete(q["binding"])==raw,"stable complete binder")
 template=E.record(q["templates"])
 need(template["status"]=="PREPARED_NOT_EXECUTED"and template["request_template"]["ready"]is False
      and template["request_template"]["source_contract"]is None and template["source_contract_template"]["ready"]is False,"original templates remain unbound")
 SC=copy.deepcopy(template["source_contract_template"])
 root=Path(q["source_control_manifest"]["path"]).parent
 manifest,files=B.closure(E,q["source_control_manifest"],root,{
  "SOURCE_CURRENT.py":B.SOURCE,"RUN_SOURCE_CURRENT.py":B.RUNNER,
  "ORIGINAL_SOURCE_SUPERVISOR.py":B.SUPERVISOR,"LOCAL_STAGE_ENTRY.py":B.OBSERVER,"AI_SOURCE_IO.py":B.AI_IO,"IO_BINDINGS.json":B.AI_SETTINGS,**B.AI_MODEL_CONTROLS,**B.AI_UNIT_CONTROLS})
 need(set(files)==({"SOURCE_CURRENT.py","RUN_SOURCE_CURRENT.py","ORIGINAL_SOURCE_SUPERVISOR.py",
                  "LOCAL_STAGE_ENTRY.py","CURRENT_INPUTS.json","RUN_SOURCE_INPUTS.json","AI_SOURCE_IO.py","IO_BINDINGS.json"}|set(B.AI_MODEL_CONTROLS)|set(B.AI_UNIT_CONTROLS)),"all twenty-three exact stage members and whole manifest")
 runner=B.module(E.complete,files["RUN_SOURCE_CURRENT.py"],"_recorded_AI_source_row_collector",B.RUNNER)
 AIIO=runner.bind_ai_io(E.fread,root,files["IO_BINDINGS.json"]["path"])
 E.bind_ai_io(AIIO)
 current=E.record(files["CURRENT_INPUTS.json"]);outer_request=E.record(files["RUN_SOURCE_INPUTS.json"])
 need(current["schema"]=="r54.c8fd.source-inputs.v1"
      and current["source"]==files["SOURCE_CURRENT.py"]and current["current_endpoint"]==SC["current_endpoint"]
      and current["resource"]==B.RESOURCE,"same actual complete SOURCE input endpoint")
 stage=outer_request["stage"];proposal=Path(outer_request["proposal_output"]);actual=Path(outer_request["actual_output"])
 need(outer_request["io_bindings"]==files["IO_BINDINGS.json"]==AIIO.settings_row
      and proposal==AIIO.output_roots[0]and actual==AIIO.output_roots[1],"complete same explicit actual IO output roles")
 need(proposal.is_absolute()and actual.is_absolute()and proposal!=actual
      and stage["name"]=="r54-c8fd-source-v5"and stage["unit"]==B.UNIT
      and stage["script"]=="SOURCE_CURRENT.py"and stage["timeout_seconds"]==180 and stage["memory_max_bytes"]==2147483648
      and stage["command"][:5]==["/usr/bin/python3","-I","-S","-B",files["SOURCE_CURRENT.py"]["path"]],"actual SOURCE invocation and original resource")
 need(q["actual_source_handoff"]["path"]==str(actual/"HANDOFF.json"),"exact actual outer terminal handoff")
 oh=E.record(q["actual_source_handoff"])
 need(oh["schema"]=="r54.c8fd.actual-complete-source-handoff.v1"
      and oh["status"]==B.OUTER_STATUS,"failed or incomplete actual SOURCE cannot produce a ready contract")
 need(oh["report"]["path"]==str(actual/"FINAL_REPORT.json")and oh["artifacts"]["path"]==str(actual/"ALL_ARTIFACTS.json"),"exact actual outer artifact roles")
 outer=E.record(oh["report"]);artifacts=E.record(oh["artifacts"])
 need(outer["schema"]=="r54.c8fd.actual-complete-source.v1"
      and outer["status"]==oh["status"]and outer["actual_receipt"]==oh["actual_receipt"],"entire successful outer report and actual receipt")
 need(outer["report"]["path"]==str(proposal/"REPORT.json")and outer["candidate_handoff"]["path"]==str(proposal/"HANDOFF.json")
      and outer["actual_local_source_index"]["path"]==str(proposal/"ACTUAL_LOCAL_SOURCE_INDEX.json"),"exact complete SOURCE output roles")
 R=E.record(outer["report"]);source_handoff=E.record(outer["candidate_handoff"]);I=E.record(outer["actual_local_source_index"])
 need(R["schema"]=="r54.c8fd.complete-source.v1"
      and source_handoff["schema"]=="r54.c8fd.complete-source-handoff.v1"
      and I["schema"]=="r54.c8fd.actual-local-source-index.v1"
      and R["status"]==source_handoff["status"]==I["status"]==B.STATUS,"every whole actual SOURCE terminal result")
 for value in(R,source_handoff,I,outer,oh):
  need({k:value[k]for k in SC["current_endpoint"]}==SC["current_endpoint"]and value["full_SOURCE_admission"]==B.QUAL,"one complete current qualified SOURCE endpoint")
 need(R["actual_local_source_index"]==source_handoff["actual_local_source_index"]==outer["actual_local_source_index"]
      and source_handoff["report"]==outer["report"]and R["resource"]==B.RESOURCE
      and I["actual_source"]is True and I["actual_structure"]is True and I["counts"]==B.COUNTS,"complete actual qualified local SOURCE identity")
 for value in(R,source_handoff,I,oh):need(value["actual_cold"]is None and value["actual_native"]is None,"SOURCE does not inherit cold or numerical qualification")
 ai_binding=R["explicit_ai_io_binding"]
 need(type(ai_binding)is dict and set(ai_binding)=={"settings","complete_readback","query_binding"}
      and ai_binding["settings"]==files["IO_BINDINGS.json"]
      and all(value["explicit_ai_io_binding"]==ai_binding for value in(source_handoff,I,outer,oh))
      and ai_binding["complete_readback"]["path"]==str(proposal/"AI_COMPLETE_INPUT_READBACK.json")
      and ai_binding["query_binding"]["path"]==str(proposal/"AI_QUERY_IO.json"),"all complete actual AI binding roles agree")
 need(R["proofs"]["AI_COMPLETE_INPUT_READBACK.json"]==ai_binding["complete_readback"]
      and R["proofs"]["AI_QUERY_IO.json"]==ai_binding["query_binding"],"exact two actual added IO proof identities")
 E.complete(ai_binding["complete_readback"]);E.complete(ai_binding["query_binding"])
 model_binding=E.record(R["original_model_record_binding"])
 need(model_binding["explicit_model_record_controls"]==AIIO.settings["model_relocation"],
      "same six whole model-relocation controls in the actual SOURCE result")
 for name in("readonly_recheck_report","actual_original300_entity_proof","complete_original_result_relocation_relation","output_locator_inverse"):
  E.complete(model_binding[name])
 archive=model_binding["original_record_archive_verification"]
 need(archive["stdout"]["path"]==str(proposal/"ORIGINAL_RECORD_ARCHIVE_VERIFIER.stdout.log"),
      "one exact independently retained original archive stdout role")
 for name in("verifier","archive_handoff","stdout"):E.complete(archive[name])
 need(AIIO.verify_original_archive_stdout(archive)==archive,
      "entire original archive stdout and all fields independently verified without executing the archive verifier")
 for value in(R,outer):
  need(value["full_original_semantic_core_reexecuted"]is True and value["pending_historical_semantic_groups"]==[]
       and value["HIA_interpreter_executed"]is True and value["model_replayed"]is True,"all original model groups recorded complete")
  for key in("compiler_executed","native_executed","Torch_executed","prior_qualification_transferred"):need(value[key]is False,"no later or inherited recorded qualification")
 SC.update(source_controls=str(root),source_control_manifest=q["source_control_manifest"],
  source_controller=files["SOURCE_CURRENT.py"],source_outer_runner=files["RUN_SOURCE_CURRENT.py"],
  source_outer_inputs=files["RUN_SOURCE_INPUTS.json"],source_supervisor=files["ORIGINAL_SOURCE_SUPERVISOR.py"],
  current_input_manifest=files["CURRENT_INPUTS.json"],ai_io_helper=files["AI_SOURCE_IO.py"],ai_io_settings=files["IO_BINDINGS.json"],
  source_report=outer["report"],static_handoff=outer["candidate_handoff"],
  actual_local_source_index=outer["actual_local_source_index"],actual_source_report=oh["report"],
  actual_source_handoff=q["actual_source_handoff"],actual_source_artifacts=oh["artifacts"],
  source_authority=dict(receipt=outer["actual_receipt"],observer=files["LOCAL_STAGE_ENTRY.py"]))
 SC["source_expected"].update(controller=SC["source_controller"],command=stage["command"],cwd=str(root))
 need(R["current_input_manifest"]==SC["current_input_manifest"],"exact actual SOURCE current input manifest")
 original_operator_raw=E.complete(SC["original_operator_records"])
 current_operator_raw=E.complete(SC["operator_records"])
 before_operator=b'  "--property=RuntimeMaxSec="+str(timeout),"--property=Nice=0","--property=KillMode=control-group",\n'
 after_operator=b'  "--property=RuntimeMaxSec="+str(timeout),"--property=Nice=0","--property=CPUWeight=100","--property=KillMode=control-group",\n'
 need(pin(original_operator_raw)==B.ORIGINAL_OPERATOR and pin(current_operator_raw)==B.OPERATOR
      and original_operator_raw.count(before_operator)==1
      and original_operator_raw.replace(before_operator,after_operator)==current_operator_raw
      and current_operator_raw.count(after_operator)==1
      and current_operator_raw.replace(after_operator,before_operator)==original_operator_raw,"complete original SOURCE authority plus the one explicit default CPU controller token")
 OR=B.module(E.complete,SC["operator_records"],"_explicit_cpu_source_row_authority",B.OPERATOR)
 authority=OR.verify(E.complete,SC["source_authority"],SC["source_expected"])
 need(authority["original_task_passed"]is True and authority["actual_exit_code"]==0
      and authority["task_kind"]=="source"and authority["actual_unit"]==B.UNIT and authority["complete_raw_records_read"]is True,"original actual SOURCE authority fully verified")
 receipt=E.record(SC["source_authority"]["receipt"]);stdout=E.complete(receipt["stdout"]);lines=[parse(line)for line in stdout.splitlines()]
 need(lines and lines[-1]==dict(status=B.STATUS,handoff=SC["static_handoff"])
      and [line["structure_phase"]for line in lines[:-1]]==R["phases"],"actual complete phase stream and exact terminal SOURCE handoff")
 need(R["controller"]["path"]==str(proposal/"SOURCE.py")and ident(R["controller"])==B.SOURCE
      and E.complete(R["controller"])==E.complete(SC["source_controller"]),"complete recorded SOURCE controller equals actually executed controller")
 expected=[SC["actual_source_report"],outer["complete_current_boundary_review"],SC["source_authority"]["receipt"]]
 expected.extend(receipt[k]for k in("request","launch","unit_before","unit_after","observed_cgroup","stdout","stderr"))
 expected_by_name={}
 for entry in expected:
  name=Path(entry["path"]).relative_to(actual).as_posix()
  need(name not in expected_by_name,"one whole outer artifact role");expected_by_name[name]=B.full(entry)
 need(artifacts["files"]==expected_by_name and artifacts["count"]==len(expected_by_name)==10
      and artifacts["bytes"]==sum(x["bytes"]for x in expected_by_name.values()),"complete exact actual outer artifact inventory")
 for entry in expected_by_name.values():E.complete(entry)
 # This transition means the exact genuine SOURCE inputs are ready for the full
 # verifier. It does not replace that verifier or its complete CT/MB computation.
 SC["ready"]=True;B.require_actual_source(SC)
 final_rows=E.final();contract_raw=encode(SC)
 fact=dict(schema="r47.page-cursor.genuine-source-binding-row-collection-fact.v1",
  status="READY_FOR_FULL_SOURCE_AND_ORIGINAL65_READONLY_VERIFICATION",
  actual_SOURCE_authority=authority,complete_read_rows=final_rows,complete_read_count=len(final_rows),read_calls=E.calls,
  exact_source_contract_bytes=pin(contract_raw),source_contract_ready_for_verification=True,
  complete_binding_executed=False,current_static_reconstruction_executed=False,machine_reconstruction_executed=False,
  explicit_ai_io_binding=ai_binding,whole_actual_AI_proof_rows_collected=True,complete_AI_readback_recomputed_by_collector=False,
  original_model_record_binding=R["original_model_record_binding"],complete_model_entity_proof_rows_collected=True,
  model_entity_relations_recomputed_by_collector=False,
  original_record_archive_verification=archive,complete_original_archive_stdout_collected_and_checked=True,
  semantic_models_executed=False,compiler_executed=False,native_executed=False,
  bytes_written=False,additional_process_started=False,full_SOURCE_admission=None,full3043_qualification=None)
 return dict(source_contract=SC,source_contract_raw=contract_raw,source_contract_identity=pin(contract_raw),
  request_without_published_contract=dict(schema="r47.page-cursor.complete-source-original65-binding.v1",ready=False,source_contract=None),fact=fact)
