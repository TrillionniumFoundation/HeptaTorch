#!/usr/bin/env python3
"""Full1475 source/cold/reference admission; new native qualification is never inherited."""
import hashlib,importlib.util,itertools,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
# Inactive independent derivation from the complete published160 admission.
# The local after-v3 draft was not included in checkpointf2dc. This version is
# fully derived here from that immutable old module, with complete inverses.
# Actual11e66/1215d identities are bound; every physical assertion runs before any candidate session.
ADMISSION_BOUND=True
FUNCTIONS=1475
Q=B/"HeptaTorch/tools/current_runtime/tensor_masked_scatter_v4"
REF=B/"masked-scatter161-fixed-reference-v1"
REFQ=B/"HeptaTorch/tools/current_runtime/tensor_masked_scatter_reference_v1"
D=B/"tensor-masked-scatter1475-draft-v1/native-build-v4"
SOURCE="a79cd671067a8dfcb6f8b5623e7a9c44eb58cd11ef03bd50e40d259cd7a27b1a"
NATIVE='b9c7bb426d132b72589b9b7367a2dbcf482aebc28c4d90576d61e6c20f65988c'
BUILD='7e74d4627bd05d6d0087cf80eb69626b3cc596c94f86d4cc29be2c38d3d4cb8b'
SOURCE_CONTRACT="53855b6c0b12280248de7cd6c3cfe094287bdcecd671467f756b54a6a783880f"
COMPOSE="df1bf09a3eff4ead7e97d71056ef0b68c90ae8005f9e871676157c3b3e69728d"
AUTH=B/"tensor-masked-scatter1475-draft-v1/source-v4/actual-authority-raw-v1.json"
AUTH_SHA="49c2d8d76665eefc480ca47df2b9135a5c4f1f35ff45368b61a2d514f8d7d4e6"
SOURCE_JOB="1a26e1f3018-10ced-11e66"
SOURCE_STDOUT_BYTES=100970
COLD_AUTH=B/"tensor-masked-scatter1475-draft-v1/native-build-v4/actual-authority-raw-v1.json"
COLD_AUTH_SHA='7f9e4976bf540a76991a832863e8a3a6454b2399d36e16dc6cccf57d81d6ac3d'
SOURCE_REPORT=B/"tensor-masked-scatter1475-draft-v1/source-v4/report.json"
SOURCE_REPORT_SHA="26bc76286f9c1b6cb482b97d223633d729f69f1ac26d9f27f37c574f82e65049"
COLD_JOB='1a26e3f544e-10ced-1215d'
COLD_STDOUT_BYTES=902
COLD_CONTROLLER_REPORT_SHA='719ffbbd0bb91990838a8ed4082caa22d283b6534e5fb6cb3ab3bb70f00ff11d'
COLD_CONTROLLER_STATUS='PASS_OWN_MASKED_SCATTER1475_COLD_BUILD_ONLY'
NATIVE_BYTES=6201344
STACK_MAXIMUM_PATH_BYTES=173552
STACK_REQUIRED_BYTES=177648
PREVIOUS_CONTRACT="d85b30481ba9f3d47e34b69092b653d8d9886685f5764019e113595ec5c79d39"
PROXY_SCOPE={'schema': 'heptatorch.masked161.legal-mutation-proxy-observer.v1', 'previous_qualification_contract_sha256': 'd85b30481ba9f3d47e34b69092b653d8d9886685f5764019e113595ec5c79d39', 'first_failed_native_job': '1a26ea8d4a6-10ced-12bda', 'first_failure_status': 7, 'failed_frame_after_Owner_available': False, 'failed_native_qualification_transferred': False, 'original_full_rank_output_and_alias_retained': True, 'original_release_order_unchanged': True, 'original1260168_snapshot_comparisons_retained': True, 'proxy_rank': 1, 'proxy_dimension_limit': 262144, 'fixed_matrix_output_numel_upper_bound': 258, 'proxy_aliases': 30464, 'proxy_releases': 30464, 'proxy_mutations': 30464, 'proxy_snapshot_comparisons': 121856, 'proxy_input_witness_checks': 60928, 'proxy_lifetime_audits': 1507, 'proxy_frames': 4521, 'proxy_owner_observations': 16577, 'extra_Storage_and_Version_refs_per_output': 1, 'no_new_Storage_or_Version': True, 'one_proxy_per_original_success': True, 'proxy_source_refusal_controls': 115, 'all_counts_planned_until_own_new_native_and_pure': True}
OBS_SHA="8cedd2ba320d2a11ce609ee0b27332557b56f248c9add2b0e61dc576a69fe27a"
OBS_BYTES=747375996
REF_REPORT="2a70ae13aeecef52e86ce78b421d400de98656a15aeddc672095a4f795c7e731"
REF_AUTH="eaf74dd1b304ffa0dcd66f6a17ce6cc27309624b96e3df2e1e18719a0a43b29b"
REF_AUTH_PATH=B/"continuation-inputs/runtime-masked-scatter161-fixed38472-reference-v1-actual-authority.json"
REF_CONTRACT="2413cdcf3235995ecd86f0a998ba995245fa732b0aa7efe6a56ed529ec4a4f21"
CASES_SHA="cd1ac22597f5b6835de00df518f86eedaf1e82a4f2169ed2790eb6385514f1bd"
CASE_DIGEST="27d2a9416ca75078719d6ef28aa54f067c96dc0a9ce19031cfb96a8720fd660b"
REFERENCE_VALIDATOR_SHA="829d24e40252d7d79ea38e43f0c446bc41d014a18392a576aca9437c1921f673"
REFERENCE_VALIDATOR_ORIGINAL=B/"continuation-inputs/inspect-runtime-masked-scatter161-fixed38472-observations-v1.py"
REFERENCE_MESSAGES_SHA="e0aadd785609695b406460c7021395a237eca9dd1a7b2157e7714ffa081565f8"
REFERENCE_MESSAGES_ORIGINAL=B/"masked-scatter161-observation-census-v1/all-original-message-classes.json"
ROLES=("self","mask","source")
REFERENCE_VALIDATOR=None
REFERENCE_CATALOG=None
ERROR_MESSAGES=None
REFERENCE_BINDINGS={'{"mask":{"kind":"detached","of":"self"},"self":{"kind":"new"},"source":{"kind":"detached","of":"self"}}': 364, '{"mask":{"kind":"detached","of":"self"},"self":{"kind":"new"},"source":{"kind":"new"}}': 586, '{"mask":{"kind":"new"},"self":{"kind":"new"},"source":{"kind":"detached","of":"mask"}}': 316, '{"mask":{"kind":"new"},"self":{"kind":"new"},"source":{"kind":"detached","of":"self"}}': 1896, '{"mask":{"kind":"new"},"self":{"kind":"new"},"source":{"kind":"new"}}': 32232, '{"mask":{"kind":"new"},"self":{"kind":"new"},"source":{"kind":"same","of":"mask"}}': 316, '{"mask":{"kind":"new"},"self":{"kind":"new"},"source":{"kind":"same","of":"self"}}': 1896, '{"mask":{"kind":"same","of":"self"},"self":{"kind":"new"},"source":{"kind":"new"}}': 550, '{"mask":{"kind":"same","of":"self"},"self":{"kind":"new"},"source":{"kind":"same","of":"self"}}': 316}
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def digest(value):return sha(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode())
def metadata(s):return (s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
def read(path,pin=None,ledger=None):
    path=Path(path);before=path.lstat();need(stat.S_ISREG(before.st_mode),"regular complete input "+str(path))
    raw=path.read_bytes();after=path.lstat()
    need(metadata(before)==metadata(after) and len(raw)==after.st_size,"stable complete file "+str(path))
    value=sha(raw);need(pin is None or value==pin,"exact file SHA "+str(path))
    item=dict(bytes=len(raw),sha256=value,mode=stat.S_IMODE(after.st_mode),physical_metadata=list(metadata(after)))
    if ledger is not None:
        need(str(path)not in ledger or ledger[str(path)]==item,"input identity not rebound")
        ledger[str(path)]=item
    return raw
def file_digest(path,pin=None,expected_bytes=None):
    path=Path(path);before=path.lstat();need(stat.S_ISREG(before.st_mode),"regular large input")
    h=hashlib.sha256();size=0
    with path.open("rb") as stream:
        for raw in iter(lambda:stream.read(1<<20),b""):h.update(raw);size+=len(raw)
    after=path.lstat();need(metadata(before)==metadata(after) and size==before.st_size,"whole stable large file")
    need(pin is None or h.hexdigest()==pin,"whole large input SHA")
    need(expected_bytes is None or size==expected_bytes,"whole large input length")
    return dict(bytes=size,sha256=h.hexdigest(),mode=stat.S_IMODE(after.st_mode),physical_metadata=list(metadata(after)))
def module(path,name,pin=None,ledger=None):
    raw=read(path,pin,ledger);spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec);sys.modules[name]=result
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__);return result
def unwrap(value):
    if isinstance(value,str):return json.loads(value)
    need(isinstance(value,dict)and not value.get("isError"),"successful complete raw H response")
    blocks=[x["text"]for x in value.get("content",[])if x.get("type")=="text"]
    need(len(blocks)==1,"one complete raw H text");return json.loads(blocks[0])
def authority(terminal,output,job,stdout_bytes):
    t=unwrap(terminal);o=unwrap(output)
    need(t["job_id"]==o["job_id"]==job and t["state"]=="succeeded" and t["exit_code"]==0,"exact actual successful job identity")
    need(t["output_complete"]is True and t["output_durable"]is True and t["terminal_publication_confirmed"]is True
         and t["timed_out"]is False and t["cancelled"]is False,"actual durable successful terminal")
    for key,count in(("stdout",stdout_bytes),("stderr",0)):
        q=o[key];raw=bytes.fromhex(q["bytes_hex"])
        need(q["offset"]==0 and q["next_offset"]==q["size"]==len(raw)==count and q["eof"]is True
             and raw==q["text"].encode(),"whole raw stream and EOF")
        need(t["log_bytes"][key]==dict(seen=count,stored=count) and t["log_synced"][key]is True
             and t["log_truncated"][key]is False and t["log_errors"][key]is None,"whole terminal stream receipt")
    return json.loads(o["stdout"]["text"].splitlines()[-1])

def authority_pages(terminal,outputs,job,stdout_bytes):
    """Strict complete pagination of original H streams; original authority stays unchanged."""
    t=unwrap(terminal)
    need(type(outputs)is list and len(outputs)>0,"nonempty original page list")
    need(t["job_id"]==job and t["state"]=="succeeded" and t["exit_code"]==0,
         "exact actual successful job identity")
    need(t["output_complete"]is True and t["output_durable"]is True
         and t["terminal_publication_confirmed"]is True
         and t["timed_out"]is False and t["cancelled"]is False,"actual durable successful terminal")
    positions={"stdout":0,"stderr":0};finished={"stdout":False,"stderr":False}
    parts={"stdout":[],"stderr":[]}
    for page_index,original in enumerate(outputs):
        o=unwrap(original)
        need(o["job_id"]==job,"every original output page has the same actual job")
        need(not all(finished.values()),"no extra page after complete dual EOF")
        for key,count in (("stdout",stdout_bytes),("stderr",0)):
            q=o[key]
            need(type(q)is dict and set(q)=={"offset","next_offset","size","eof","text","bytes_hex"},
                 "complete original stream page schema")
            need(type(q["offset"])is int and type(q["next_offset"])is int
                 and type(q["size"])is int and type(q["eof"])is bool
                 and type(q["text"])is str and type(q["bytes_hex"])is str,"exact stream field types")
            raw=bytes.fromhex(q["bytes_hex"])
            need(q["offset"]==positions[key] and q["next_offset"]==positions[key]+len(raw)
                 and q["size"]==count and 0<=q["offset"]<=q["next_offset"]<=count
                 and raw==q["text"].encode(),"whole original raw bytes, continuous offsets and total stream size")
            need(q["eof"]is(q["next_offset"]==count),"EOF exactly matches entire stream boundary")
            if finished[key]:
                need(q["offset"]==count and not raw and q["eof"]is True,
                     "already completed stream stays empty while the other stream advances")
            else:
                need(raw or count==0,"unfinished stream cannot make zero progress")
            parts[key].append(raw);positions[key]=q["next_offset"];finished[key]=q["eof"]
    need(all(finished.values()),"complete dual EOF, never partial terminal output")
    complete={}
    for key,count in (("stdout",stdout_bytes),("stderr",0)):
        raw=b"".join(parts[key])
        need(len(raw)==positions[key]==count,"whole original stream byte count")
        need(t["log_bytes"][key]==dict(seen=count,stored=count)and t["log_synced"][key]is True
             and t["log_truncated"][key]is False and t["log_errors"][key]is None,
             "whole terminal stream receipt")
        complete[key]=raw
    need(complete["stdout"].endswith(b"\n"),"complete original final report line")
    return json.loads(complete["stdout"].splitlines()[-1])

def verify_previous_framework(c,ledger):
    # Recover and re-admit every byte and physical mode of the failed native
    # observer. Its numeric failure is retained; only its source lineage is used.
    parent_pin=PREVIOUS_CONTRACT
    prior=HERE.parent/"tensor_masked_scatter_qualification_v1"
    d=json.loads(read(HERE/"mutation-proxy-successor-derivation.json",
        c["local_inputs"]["mutation-proxy-successor-derivation.json"]["sha256"],ledger))
    need(d["schema"]=="heptatorch.masked161.complete-mutation-proxy-inverse.v1"
         and d["previous_contract_sha256"]==parent_pin
         and d["previous_complete_files"]==180 and c["previous_complete_source_files"]==180
         and c["previous_qualification_contract_sha256"]==parent_pin,
         "whole immediate180-file predecessor, without numeric credit")
    previous_raw=read(HERE/"before-proxy-v1/source-contract.json",parent_pin,ledger)
    need(previous_raw==read(prior/"source-contract.json",parent_pin,ledger),
         "whole physically bound failed observer contract")
    previous=json.loads(previous_raw)
    need(set(d["files"])<=set(previous["local_inputs"])and len(previous["local_inputs"])==179,
         "exact original179 local inputs and one contract")
    for name,row in d["files"].items():
        current=read(HERE/name,row["derived_sha256"],ledger)
        original=read(HERE/row["origin"],row["original_sha256"],ledger)
        restored=current.decode()
        for edit in reversed(row["edits"]):
            need(restored.count(edit["after"])==edit["count"],"whole proxy inverse occurrence: "+name)
            restored=restored.replace(edit["after"],edit["before"],edit["count"])
        need(restored.encode()==original,"entire failed-observer predecessor recovered: "+name)
        forward=original.decode()
        for edit in row["edits"]:
            need(forward.count(edit["before"])==edit["count"],"whole proxy forward occurrence: "+name)
            forward=forward.replace(edit["before"],edit["after"],edit["count"])
        need(forward.encode()==current,"entire explicit proxy successor reproduced: "+name)
    all_previous=dict(previous["local_inputs"])
    all_previous["source-contract.json"]=dict(bytes=len(previous_raw),sha256=parent_pin,mode=420)
    for name,row in all_previous.items():
        chosen="before-proxy-v1/source-contract.json"if name=="source-contract.json"else d["files"][name]["origin"]if name in d["files"]else name
        raw=read(HERE/chosen,row["sha256"],ledger)
        need(raw==read(prior/name,row["sha256"],ledger)and len(raw)==row["bytes"]
             and stat.S_IMODE((HERE/chosen).stat().st_mode)==row["mode"]
             and stat.S_IMODE((prior/name).stat().st_mode)==row["mode"],
             "all180 complete predecessor source bytes and actual modes: "+name)
    history=json.loads(read(HERE/"history/native12bda-authority.json",
        "9749d09bf860ff8f65feb8e481c5d6b503101f7c6e50aa9e94e470732fb9c09e",ledger))
    failure=json.loads(read(HERE/"history/native12bda-failure.json",
        "c74869bb135fe9f6dea8a89776f82f3e7a8f53eb1cad39eaae6ff943d3a43653",ledger))
    terminal=unwrap(history["terminal_raw"])
    need(history["job_id"]==terminal["job_id"]=="1a26ea8d4a6-10ced-12bda"
         and terminal["state"]=="failed"and terminal["exit_code"]==1
         and failure["stage"]=="inputs-0348/case-008370"
         and failure["counts"]["cases"]==8370 and failure["counts"]["success"]==4524
         and failure["counts"]["output_mutations"]==4518,
         "first status7 observer failure retained as failed, not complete native or rollback qualification")
    original=module(prior/"admit.py","masked161_complete_original_failed_observer_admission",
        "8f4345ce01be8f14ad606f78de25b783454ed453d9708496c93cb946a3c98801",ledger)
    prior_contract,prior_ledger=original.verify_local(parent_pin)
    whole=original.verify_previous_framework(prior_contract,prior_ledger)
    for path,row in prior_ledger.items():
        need(path not in ledger or ledger[path]==row,"entire original admission input identity")
        ledger[path]=row
    return whole

def verify_local(expected_contract_sha256):
    ledger={};raw=read(HERE/"source-contract.json",expected_contract_sha256,ledger);c=json.loads(raw)
    need(c["schema"]=="heptatorch.masked-scatter1475.native-qualification-contract.v2",
         "qualification source schema")
    actual={p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
    need(actual==set(c["local_inputs"])|{"source-contract.json"},"complete local source census")
    for name,row in c["local_inputs"].items():
        data=read(HERE/name,row["sha256"],ledger)
        need(len(data)==row["bytes"]and stat.S_IMODE((HERE/name).stat().st_mode)==row["mode"],
             "local source complete size and mode")
    need(c["candidate"]==dict(source_sha256=SOURCE,source_contract_sha256=SOURCE_CONTRACT,functions=1475,
         units=28,build_sha256=BUILD,native_sha256=NATIVE),"entire independent candidate identity")
    need(c["cases"]==38472 and c["groups"]==1603 and c["cases_per_group"]==24
         and c["successful_reference_cases"]==30464 and c["rejected_reference_cases"]==8008
         and c["batch_success_outputs_max"]==24,"full frozen denominator and independent input grouping")
    need(c["reference_observations_sha256"]==OBS_SHA and c["native_qualification_transferred"]is False
         and c["original_full_reference_unchanged"]is True,"independent fixed-reference contract")
    need(c["reference_exception_to_abi"]=={
         "broadcast":{"cases":4980,"error_type":"RuntimeError","status":2},
         "source_short":{"cases":2664,"error_type":"RuntimeError","status":2},
         "source_dtype":{"cases":240,"error_type":"RuntimeError","status":2},
         "mask_dtype":{"cases":120,"error_type":"RuntimeError","status":7},
         "canonical_stride_overflow":{"cases":4,"error_type":"RuntimeError","status":2}}
         and c["protocol_refusals"]==85 and c["late_failure_transactions"]==8
         and c["protocol_late_failures_included_in_total"]is True
         and c["session_timeout_seconds"]==120 and c["proposed_native_outer_timeout_seconds"]==7200,
         "frozen exception/protocol mapping and original deadlines")
    need(c["output_mutation_observations"]==c["detached_mutation_aliases"]==30464
         and c["input_empty_alias_version_witnesses"]==91392 and c["input_public_references"]==112022
         and c["reference_empty_output_cases"]==4376
         and c["all17_fields_for_three_inputs_output_aliases_and_survivors"]is True
         and c["descriptor_slots_per_success"]==6 and c["maximum_input_descriptors_per_group"]==72
         and c["maximum_committed_descriptor_bound_per_group"]==216,
         "all original observations and exact bounded descriptor allocation accounting")
    need(c["raw_bool_characterization"]==dict(cases=3136,outer_gap_inner_contiguous_cases=56,
         canonical_output_cases=3136,all_initial_output_versions_zero=True,
         reference_expectations_modified=False)
         and c["historical_masked160_raw_bool_characterization"]==dict(cases=54,nonBool=30,Bool=24,
         canonical_Bool_old_matches=6,old_mismatches_retained=18,reference_expectations_modified=False),
         "complete observed raw-Bool matrix and preserved masked160 history are separate")
    need(c["reference_snapshot_denominator"]==1114288
         and c["planned_native_snapshot_comparisons"]==1382024
         and c["planned_native_snapshots_are_actual_results"]is False
         and c["reference_release_order"]==dict(alias_then_output=15232,output_then_alias=15232)
         and c["reference_bindings"]==REFERENCE_BINDINGS,
         "actual reference and planned repeated native snapshot populations are distinct")
    need(c["mutation_proxy"]==PROXY_SCOPE and c["source_negative_controls"]==700,
         "complete legal proxy lifecycle domain and all original585 plus115 new source refusals")
    verify_previous_framework(c,ledger)
    return c,ledger
def admit(expected_contract_sha256):
    need(ADMISSION_BOUND is True,"inactive draft requires actual own SOURCE/cold binding and exact review")
    c,ledger=verify_local(expected_contract_sha256)
    source=json.loads(read(AUTH,AUTH_SHA,ledger));cold=json.loads(read(COLD_AUTH,COLD_AUTH_SHA,ledger))
    for record,job in((source,SOURCE_JOB),(cold,COLD_JOB)):
        need(record["schema"]=="heptatorch.original-H-authority.v1" and record["job_id"]==job
             and len(record["output_pages_raw"])==(7 if job==SOURCE_JOB else 1),"exact original source/cold authority")
        launched=unwrap(record["launch_raw"])
        need(launched["job"]["id"]==job,"actual original launch identity")
    need(source["request"]==c["actual_source_request"] and cold["request"]==c["actual_cold_request"],
         "entire original source and cold requests equal frozen requests")
    source_print=authority_pages(source["terminal_raw"],source["output_pages_raw"],SOURCE_JOB,SOURCE_STDOUT_BYTES)
    cold_print=authority(cold["terminal_raw"],cold["output_pages_raw"][0],COLD_JOB,COLD_STDOUT_BYTES)
    sr=json.loads(read(SOURCE_REPORT,SOURCE_REPORT_SHA,ledger))
    br=json.loads(read(D/"build.json",BUILD,ledger))
    need(source_print==sr,"complete actual source result emitted by actual job")
    need(sr["status"]=="PASS_MASKED_SCATTER161_COMPLETE_SOURCE_ANCESTOR_INVERSES_STRICT_PARSER_PARTITION_ONLY"
         and sr["functions"]==1475 and sr["source_sha256"]==SOURCE and sr["source_contract_sha256"]==SOURCE_CONTRACT
         and sr["source_bytes"]==4826361 and sr["partition_units"]==28 and sr["production_files"]==80
         and sr["source_identity_refusals"]==96 and sr["source_variants"]==48
         and sr["inherited1467_variants"]==36 and sr["inherited1467_identity_refusals"]==72
         and sr["inherited1457_variants"]==40 and sr["inherited1457_identity_refusals"]==80
         and sr["inherited1445_variants"]==20 and sr["inherited1445_identity_refusals"]==40
         and sr["inherited1445_original_refusal_constructions"]==12
         and sr["inherited1445_combined_core_constructions"]==8
         and sr["complete_parser_diagnostic_roundtrips"]==127
         and sr["own_complete_parser_diagnostic_roundtrips"]==49
         and sr["inherited1467_complete_parser_diagnostic_roundtrips"]==37
         and sr["inherited1457_complete_parser_diagnostic_roundtrips"]==41
         and sr["maximum_block_arguments"]==16 and sr["source_inputs"]==344
         and sr["whole1445_inverse"]is True and sr["whole1457_inverse"]is True
         and sr["whole1467_inverse"]is True and sr["whole_inactive161_inverse"]is True
         and sr["whole_failed_source_v2_inverse"]is True and sr["separator_removed_bytes"]==8
         and sr["all1475_complete_bodies_unchanged_by_separator_revision"]is True
         and sr["all_original127_complete_diagnostics_retained"]is True
         and sr["all_original_aggregate_duplicate_files_retained"]is True
         and sr["all_original_controls_modules_unchanged"]is True
         and sr["complete_parent_report_contents_retained"]is True
         and sr["whole158_inverse"]is True and sr["whole159_inverse"]is True
         and sr["parent_source_sha256"]=="3295b4f7796b5a537b5fbecf8f8f30988959c8b6cba42fab8c4b7f401f8a836b"
         and sr["unchanged_parent_functions"]==1466 and sr["project_sha256"]==COMPOSE
         and sr["public_entry_unchanged"]is True and sr["HIA_interpreted"]is False
         and sr["compiler_executed"]is False and sr["native_executed"]is False and sr["Torch_executed"]is False,
         "actual complete source, semantic/separator histories, all ancestral controls and partition evidence")
    cold_summary=json.loads(read(D/"own-controller-report.json",COLD_CONTROLLER_REPORT_SHA,ledger))
    need(cold_print==cold_summary and cold_summary["status"]==COLD_CONTROLLER_STATUS
         and cold_summary["source_sha256"]==SOURCE and cold_summary["build_sha256"]==BUILD
         and cold_summary["native_sha256"]==NATIVE and cold_summary["native_bytes"]==br["native_bytes"]
         and cold_summary["functions"]==1475 and cold_summary["units"]==28 and cold_summary["tool_processes"]==29
         and cold_summary["Tensor_executed"]is False and cold_summary["objects_reused"]is False,
         "actual full own cold controller result binds this independent image")
    build_print=json.loads(unwrap(cold["output_pages_raw"][0])["stdout"]["text"].splitlines()[0])
    need(all(br[key]==value for key,value in build_print.items()if key!="runtime_qualified")
         and build_print["runtime_qualified"]is False,"actual first builder line and complete build report")
    sc=json.loads(read(Q/"source-contract.json",SOURCE_CONTRACT,ledger))
    need(sc["source_sha256"]==SOURCE and sc["functions"]==1475
         and sc["complete_parent_inverse_required"]is True
         and sc["complete_inactive161_source_inverse_required"]is True
         and sc["source_separator_revision"]["full_failed_source_inverse_required"]is True
         and sc["source_evidence_revision"]["all_original_controls_and_127_complete_diagnostics_required"]is True
         and sc["schema"]=="heptatorch.tensor-masked-scatter161.source-contract.v1",
         "exact complete production contract")
    need({p.relative_to(Q).as_posix()for p in Q.rglob("*")if p.is_file()}==set(sc["local_inputs"])|{"source-contract.json"}
         and len(sc["local_inputs"])+1==80,"exact80 complete production-source file census")
    for name,pin in sc["local_inputs"].items():
        read(Q/name,pin,ledger)
        need(stat.S_IMODE((Q/name).stat().st_mode)==sc["local_modes"][name],"all actual production-source modes")
    candidate=read(D/"runtime.hepta",SOURCE,ledger)
    need(len(candidate)==sc["source_bytes"]==4826361,"complete aggregate length")
    composer=module(Q/"project.py","masked161_exact_source_project",COMPOSE,ledger)
    proof=composer.verify_source(candidate)
    need(proof["source_sha256"]==SOURCE and proof["functions"]==1475 and proof["complete_parent_inverse"]is True
         and proof["parent_source_sha256"]==sc["parent_source_sha256"]
         and proof["complete_previous_dispatcher_alias"]is True and proof["complete_public_entry_unchanged"]is True
         and proof["complete_response_emitter_inverse"]is True
         and proof["changed_parent_functions"]==["command"] and proof["unchanged_parent_functions"]==1466
         and proof["complete_inactive161_inverse"]is True and proof["complete_failed_source_v2_inverse"]is True
         and proof["all1475_complete_bodies_unchanged_by_separator_revision"]is True
         and proof["separator_removed_bytes"]==8,
         "fresh full source verification and unchanged public transaction entry")
    masked160=proof["parent_proof"]
    need(masked160["source_sha256"]=="3295b4f7796b5a537b5fbecf8f8f30988959c8b6cba42fab8c4b7f401f8a836b"
         and masked160["functions"]==1467 and masked160["complete_parent_inverse"]is True
         and masked160["complete_previous_dispatcher_alias"]is True and masked160["complete_public_entry_unchanged"]is True
         and masked160["complete_response_emitter_inverse"]is True
         and masked160["changed_parent_functions"]==["command"] and masked160["unchanged_parent_functions"]==1456,
         "complete unchanged1467 ancestor retains full1457 and common1445 source proofs")
    parent=masked160["parent_proof"];common=parent["parent_proof"]
    need(parent["source_sha256"]=="b4f2174954bd943ad3cbede39a5caa516a794eb810dea760a3681712bcfc64c5"
         and parent["functions"]==1457
         and common["source_sha256"]=="a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08"
         and common["complete_original1433_projection"]is True
         and common["complete_original1411_projection"]is True
         and parent["component_proofs"]["158"]["complete1445_parent_proof"]==common
         and parent["component_proofs"]["159"]["parent_proof"]==common,
         "both complete1451 components recover exactly the same1445 common core")
    arena_record=json.loads(read(HERE/"arena-source-manifest.json",c["local_inputs"]["arena-source-manifest.json"]["sha256"],ledger))
    original_arena_source=read(arena_record["source"]["path"],arena_record["source"]["sha256"],ledger)
    original1431_path=B/"rankn-i64-cumsum-draft-v1/source-v1/aggregate.hepta"
    original1431=read(original1431_path,"64fc2b62ff5d0057be6b5718b62fc72faad097876ad5f41fcdd6adb34823034a",ledger)
    need(proof["inputs"][str(original1431_path)]["sha256"]==sha(original1431),
         "common1431 complete source is an actual input of the whole1451 ancestry")
    original1431_project=module(B/"HeptaTorch/tools/current_runtime/rankn_i64_cumsum_v1/compose.py",
        "count158_original1431_source_composer","f9cf90bad2d3f9949ec5473da296582210b4fb4d515d952d5487947b8c9e2241",ledger)
    original1425=original1431_project.recover_parent(original1431);p1425=original1431_project.parent_module()
    original1419=p1425.recover_parent(original1425);p1419=p1425.parent_module()
    need(sha(original1425)=="16ac9c87bd63ff7e464b0b56a10d455fa241e8cb5c49cc2ee012d935cf490661"
         and sha(original1419)=="7d7526ee525d9b328f3fa4fcc0bbf0877f626875310438cec4cb48c58e6c5910"
         and original_arena_source==p1419.recover_parent(original1419),
         "actual arena parent equals whole common1431-to1425-to1419-to1409 inverse bound in1451")
    actual_bodies=composer.functions(candidate);old_bodies=composer.functions(original_arena_source)
    for name,row in arena_record["files"].items():
        captured=read(HERE/row["file"],row["sha256"],ledger)
        need(captured==old_bodies[name]==actual_bodies[name],"whole unchanged actual arena call body "+name)
    proof["complete_descriptor_arena_closure_unchanged"]=dict(functions=len(arena_record["files"]),
        parent_source_sha256=arena_record["source"]["sha256"],actual_source_sha256=SOURCE)
    for path,row in proof["inputs"].items():
        data=read(path,row["sha256"],ledger);need(len(data)==row["bytes"],"every complete transitive source input")
    binder=module(HERE/"build_binding.py","count158_complete_build",c["local_inputs"]["build_binding.py"]["sha256"],ledger)
    binding=binder.bind_build(D/"build.json",D/"heptatorch")
    need(binding["functions"]==1475 and binding["objects"]==28 and binding["native_sha256"]==NATIVE
         and binding["source_sha256"]==SOURCE and binding["report_sha256"]==BUILD,"full actual linked-image binding")
    need(read(D/"heptatorch",NATIVE,ledger).startswith(b"\x7fELF") and br["native_bytes"]==NATIVE_BYTES,"complete actual native ELF")
    for path,row in br["inputs"].items():
        data=read(path,row["sha256"],ledger);need(len(data)==row["bytes"],"all actual compiler inputs unchanged")
    limits={"blocks":2560,"blocks_per_function":256,"functions":256,"instructions":8192,"link_bytes":8388608,
      "object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,
      "stack_path_bytes":8384512,"stack_reserve_bytes":4096}
    need(br["limits"]==limits and br["stack"]["maximum_path_bytes"]==STACK_MAXIMUM_PATH_BYTES
         and br["stack"]["required_stack_bytes"]==STACK_REQUIRED_BYTES and br["stack"]["reserved_helper_and_startup_bytes"]==4096,
         "original complete compiler/linker/stack budgets")
    for unit in br["units"]:
        name=unit["name"]
        read(D/(name+".hepta"),unit["source_sha256"],ledger)
        read(D/(name+".o"),unit["object_sha256"],ledger)
        need(read(D/(name+".stderr"),ledger=ledger)==b"","empty complete compiler stderr")
    read(D/"manifest.json",br["manifest_sha256"],ledger)
    processes={p["name"]:p for p in br["processes"]}
    read(D/"link.request.bin",processes["link"]["input_sha256"],ledger)
    need(read(D/"link.stderr",ledger=ledger)==b"","empty complete linker stderr")
    for role,name in(("compiler","stack-module-compiler"),("linker","stack-linker-session")):
        read(D/"toolchain"/name,br[role+"_sha256"],ledger)
    profile=dict(source_sha256=SOURCE,functions=1475,native_sha256=NATIVE,source_contract_sha256=SOURCE_CONTRACT,
      build_sha256=BUILD,independent_cold_builds=1,source_proof=proof,build=binding,source_authority_sha256=AUTH_SHA,cold_authority_sha256=COLD_AUTH_SHA,
      complete_previous_qualification_contract_sha256=PREVIOUS_CONTRACT)
    return profile,ledger,c

def reference_binding(c,ledger):
    global REFERENCE_VALIDATOR,REFERENCE_CATALOG,ERROR_MESSAGES
    rr=json.loads(read(REF/"report.json",REF_REPORT,ledger))
    a=json.loads(read(REF_AUTH_PATH,REF_AUTH,ledger))
    need(a["schema"]=="heptatorch.original-H-authority.v1"and a["job_id"]=="1a26de4f299-10ced-11a16"
         and len(a["output_pages_raw"])==1 and unwrap(a["launch_raw"])["job"]["id"]==a["job_id"],
         "exact original external reference authority and launch")
    need(a["request"]==c["actual_reference_request"],"entire frozen actual Oracle request, not only argument shape")
    emitted=authority(a["terminal_raw"],a["output_pages_raw"][0],"1a26de4f299-10ced-11a16",7120)
    need(emitted==rr and rr["status"]=="PASS_FIXED_REFERENCE_ONLY" and rr["cases"]==38472
         and rr["cases_sha256"]==CASE_DIGEST and rr["source_contract_sha256"]==REF_CONTRACT,
         "original actual successful reference report and complete output")
    need(rr["counts"]["success"]==30464 and rr["counts"]["rejected"]==8008
         and rr["counts"]["observed"]==rr["counts"]["operator_invocations"]==38472
         and rr["counts"]["constructor_refusals"]==0 and rr["counts"]["operator_refusals"]==8008
         and rr["counts"]["reference_snapshots"]==1114288
         and rr["counts"]["by_stage"]=={"operator":38472}
         and rr["counts"]["error_types"]=={"operator:RuntimeError":8008},
         "complete real populations and all construction/operator stages kept separate")
    need(rr["observations"]==dict(bytes=OBS_BYTES,sha256=OBS_SHA)
         and rr["candidate_executed"]is False and rr["native_executed"]is False,
         "actual complete observation stream and no candidate qualification transferred")
    need(rr["custody"]["installed_before_members"]==rr["custody"]["installed_after_members"]==12567
         and len(rr["custody"]["original_eleven_checks"])==11
         and all(v is True for v in rr["custody"]["original_eleven_checks"].values()),"original11+12567 reference custody")
    rc=json.loads(read(REFQ/"reference-contract.json",REF_CONTRACT,ledger))
    for name,pin in rc["local_inputs"].items():read(REFQ/name,pin,ledger)
    need(len(rc["local_inputs"])==33,"all33 original frozen reference source files")
    need(read(HERE/"cases.py",CASES_SHA,ledger)==read(REFQ/"cases.py",CASES_SHA,ledger),"unchanged complete premeasurement recipes")
    actual={p.relative_to(REF).as_posix()for p in REF.rglob("*")if p.is_file()}
    need(actual==set(c["reference_files"]),"complete fixed-reference file census")
    for name,row in c["reference_files"].items():
        current=file_digest(REF/name,row["sha256"],row["bytes"])
        need(current["mode"]==row["mode"],"reference physical file mode retained")
        key=str(REF/name);need(key not in ledger or ledger[key]==current,"same reference file identity")
        ledger[key]=current
    need(c["reference_files"]["observations.jsonl"]["sha256"]==OBS_SHA
         and c["reference_files"]["observations.jsonl"]["bytes"]==OBS_BYTES,"whole original reference stream")
    source_inputs=json.loads(read(REF/"source-input-manifest.json",c["reference_files"]["source-input-manifest.json"]["sha256"],ledger))
    need(len(source_inputs)==46,"all46 captured original source inputs")
    for path,row in source_inputs.items():
        captured=read(REF/row["snapshot"],row["sha256"],ledger)
        need(len(captured)==row["bytes"] and captured==read(path,row["sha256"],ledger)
             and stat.S_IMODE(Path(path).stat().st_mode)==row["mode"],"complete actual reference source custody")
    capsule=json.loads(read(REF/"reference-capsule/reference-inputs.json",c["reference_files"]["reference-capsule/reference-inputs.json"]["sha256"],ledger))
    need(capsule["observed"]["version"]=="2.15.0+cpu"
         and capsule["observed"]["git_commit"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and capsule["checks"]==rr["custody"]["original_eleven_checks"]
         and capsule["full_installation_provenance_verified"]is True,"exact actual wheel and original11checks")
    eq=capsule["original_provenance"]["release_source_equivalence"]
    need(eq["inventory_commit"]=="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
         and eq["wheel_build_commit"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and eq["wheel_build_is_direct_parent_of_inventory_commit"]is True,"explicit wheel/inventory distinction")
    for name,row in capsule["inputs"].items():
        seen=file_digest(REF/"reference-capsule/reference-inputs"/name,row["sha256"],row["bytes"])
        need(str(REF/"reference-capsule/reference-inputs"/name)in ledger,"all original captured official inputs counted")
    recipes=module(HERE/"cases.py","masked161_original_recipes",CASES_SHA,ledger)
    fixed=recipes.rows()
    need(len(fixed)==38472 and recipes.digest(fixed)==CASE_DIGEST and recipes.census(fixed)==rc["matrix"]==rr["matrix"],
         "all original input order and complete finite matrix")
    validator_raw=read(HERE/"origins/full38472-census.py",REFERENCE_VALIDATOR_SHA,ledger)
    need(len(validator_raw)==34241 and validator_raw==read(REFERENCE_VALIDATOR_ORIGINAL,REFERENCE_VALIDATOR_SHA,ledger),
         "entire actual read-only census source retained unchanged; only row helpers will be called")
    REFERENCE_VALIDATOR=module(HERE/"origins/full38472-census.py","masked161_complete_original_snapshot_validation",REFERENCE_VALIDATOR_SHA,ledger)
    catalog_raw=read(HERE/"fixed-reference-messages.json",REFERENCE_MESSAGES_SHA,ledger)
    need(catalog_raw==read(REFERENCE_MESSAGES_ORIGINAL,REFERENCE_MESSAGES_SHA,ledger),"every original actual refusal message byte")
    REFERENCE_CATALOG=json.loads(catalog_raw)
    need(set(REFERENCE_CATALOG)=={"category_counts","messages"}
         and REFERENCE_CATALOG["category_counts"]=={"broadcast":4980,"source_short":2664,"source_dtype":240,"mask_dtype":120,"canonical_stride_overflow":4}
         and len(REFERENCE_CATALOG["messages"])==112
         and sum(x["cases"]for x in REFERENCE_CATALOG["messages"])==8008,"all112 original classes and8008 messages")
    ERROR_MESSAGES={x["message"]:x["category"]for x in REFERENCE_CATALOG["messages"]}
    need(len(ERROR_MESSAGES)==112,"no original message class merged or normalized")
    return dict(report_sha256=REF_REPORT,observations_sha256=OBS_SHA,observations_bytes=OBS_BYTES,
      actual_authority_sha256=REF_AUTH,reference_contract_sha256=REF_CONTRACT,counts=rr["counts"],matrix=rr["matrix"],
      custody=rr["custody"],reference_files=c["reference_files"],original_census_helper_sha256=REFERENCE_VALIDATOR_SHA,
      complete_original_messages_sha256=REFERENCE_MESSAGES_SHA,reference_snapshot_count=1114288,
      actual_native_snapshot_count_is_separate=True),recipes,fixed
def reference_exception(row):
    need(ERROR_MESSAGES is not None,"complete original refusal catalog bound before use")
    need(row["status"]=="REJECTED" and row["stage"]=="operator" and row["error_type"]=="RuntimeError"
         and isinstance(row["message"],str),"complete original actual masked_scatter operator exception")
    spec=row["spec"];need(spec["operation"]=="masked_scatter","exact rejected operator")
    need(row["message"]in ERROR_MESSAGES,"unknown actual exception stops qualification")
    category=ERROR_MESSAGES[row["message"]]
    if category=="mask_dtype":
        need(spec["mask"]["dtype"]!=1,"original mask dtype refusal has an actual non-Bool mask")
        return 7
    need(spec["mask"]["dtype"]==1,"remaining original exceptions have a real Bool mask")
    if category=="source_dtype":
        need(spec["self"]["dtype"]!=spec["source"]["dtype"],"actual original self/source dtype mismatch")
        return 2
    need(spec["self"]["dtype"]==spec["source"]["dtype"],"remaining original exceptions have matching input dtypes")
    need(category in("broadcast","source_short","canonical_stride_overflow"),"complete measured exception mapping")
    if category=="broadcast":
        left=spec["self"]["shape"];right=spec["mask"]["shape"];rank=max(len(left),len(right))
        left=[1]*(rank-len(left))+left;right=[1]*(rank-len(right))+right
        need(any(a!=b and a!=1 and b!=1 for a,b in zip(left,right)),"actual incompatible broadcast dimension")
    elif category=="source_short":
        need(row["message"]=="Number of elements of source < number of ones in mask",
             "original short-source message is retained without normalizing it")
    else:
        need(spec["category"]=="huge_empty_stride_boundary" and row["message"]=="Stride calculation overflowed",
             "actual canonical-stride overflow fixture and original message")
    return 2

def reference_snapshots(row):
    for triple in (row["before"],row["input_after"]):
        for role in ROLES:yield triple[role]
    if row["status"]=="REJECTED":return
    for name in ("output","output_alias_before_mutation","output_after_mutation",
                 "output_alias_after_mutation","output_survivor"):
        yield row[name]
    for name in ("inputs_after_output_mutation","inputs_after_output_release"):
        for role in ROLES:yield row[name][role]
    for witness in row["input_version_witnesses"]:
        yield witness["alias_before"];yield witness["alias_after"]
        for role in ROLES:yield witness["inputs_after"][role]
    for role in ROLES:yield row["inputs_after_all_witness_releases"][role]

def reference_row(row):
    need(REFERENCE_VALIDATOR is not None and ERROR_MESSAGES is not None,"complete frozen reference helper/catalog bound")
    need(type(row)is dict and row["status"]in("SUCCESS","REJECTED"),"exact actual reference row")
    spec=row["spec"]
    need(type(spec)is dict and set(spec)=={"index","operation","category","self","mask","source","bindings","construction","details"}
         and spec["operation"]=="masked_scatter" and type(spec["index"])is int and 0<=spec["index"]<38472,
         "complete original frozen three-input specification")
    need(row["stage"]=="operator","every actual fixture constructed successfully; construction errors cannot be reclassified")
    need(set(spec["bindings"])==set(spec["construction"])==set(ROLES),"all three actual constructor and alias declarations")
    # Complete actual census module: exact row fields, all three pairwise
    # identities, original byte-offset projection, output lifetimes and the
    # three empty-input Version witnesses. No new expected values are computed.
    REFERENCE_VALIDATOR.validate_row(row,spec)
    need(all(row["before"][role]["version"]==0 for role in ROLES),"actual initial input Versions remain zero")
    if row["status"]=="REJECTED":
        reference_exception(row)
    else:
        output=row["output"]
        need(output["version"]==0 and output["storage_offset"]==0
             and output["dtype"]==row["before"]["self"]["dtype"]
             and output["storage_bytes"]==output["numel"]*output["element_width"],
             "actual initial fresh output Version/dtype/extent, including empty output")
        need(spec["mask"]["dtype"]==1 and spec["self"]["dtype"]==spec["source"]["dtype"],
             "actual successful Bool mask and matching self/source dtype")
    count=0;seen=set()
    for cap in reference_snapshots(row):
        REFERENCE_VALIDATOR.validate_snapshot(cap,seen)
        need(cap["requires_grad"]==0 and cap["is_leaf"]is True and cap["grad_fn"]is None
             and cap["is_view"]is False and cap["base_is_none"]is True,
             "every original detached noAD identity among all17 fields")
        count+=1
    need(count==(35 if row["status"]=="SUCCESS"else 6),"all35 success or6 rejected snapshots retained")
    return count

def reference_groups(expected):
    need(REFERENCE_CATALOG is not None,"whole original refusal catalog bound")
    path=REF/"observations.jsonl";before=path.lstat();h=hashlib.sha256();size=0;index=0;group=[]
    errors={};statuses={2:0,7:0};messages={};categories={};snapshots=0;successes=0
    orders={"alias_then_output":0,"output_then_alias":0}
    with path.open("rb")as stream:
        for raw in stream:
            h.update(raw);size+=len(raw);need(raw.endswith(b"\n"),"complete reference record terminator")
            row=json.loads(raw)
            need(index<len(expected)and row["spec"]==expected[index],"original case exactly once and in original order")
            snapshots+=reference_row(row)
            if row["status"]=="REJECTED":
                errors[row["error_type"]]=errors.get(row["error_type"],0)+1
                statuses[reference_exception(row)]+=1
                message=row["message"];messages[message]=messages.get(message,0)+1
                category=ERROR_MESSAGES[message];categories[category]=categories.get(category,0)+1
            else:
                successes+=1;orders[row["release_order"]]+=1
            group.append(row);index+=1
            if len(group)==24:yield group;group=[]
    need(not group and index==len(expected)==38472 and size==OBS_BYTES and h.hexdigest()==OBS_SHA
         and metadata(before)==metadata(path.lstat()),"complete actual reference count/SHA/stable bytes")
    need(successes==30464 and snapshots==1114288 and errors=={"RuntimeError":8008}
         and statuses=={2:7888,7:120},"complete actual success/refusal and snapshot populations")
    need(messages=={row["message"]:row["cases"]for row in REFERENCE_CATALOG["messages"]}
         and categories==REFERENCE_CATALOG["category_counts"],"all112 exact original messages and8008 instances")
    need(orders=={"alias_then_output":15232,"output_then_alias":15232},
         "both actual release orders derived from all8008 original refusal indices, not assumed symmetry")
def finish_inputs(ledger):
    for path,row in ledger.items():need(file_digest(path,row["sha256"],row["bytes"])==row,"all bound bytes and physical metadata unchanged")
