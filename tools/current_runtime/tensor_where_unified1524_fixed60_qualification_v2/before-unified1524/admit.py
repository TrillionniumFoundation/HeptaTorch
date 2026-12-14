#!/usr/bin/env python3
"""Exact own1493 admission layered on the entire235 predecessor; fixed48 numerical execution remains separate."""
import hashlib,importlib.util,itertools,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
ADMISSION_BOUND=True
FUNCTIONS=1493
Q=B/"HeptaTorch/tools/current_runtime/tensor_rankn_fill_source_v1"
PREVIOUS_Q=B/"HeptaTorch/tools/current_runtime/tensor_where_promotion_fixed48_qualification_v2"
PREVIOUS_CONTRACT='f1ff22fb3465c235850cea3758d7d42695f0b4a72e461768ca5de0e213a1c76a'
PREVIOUS_ADMIT_SHA='8ee440102b4135fc3ffdde5e5e10bf566927bd1b64aed3b5b3d984a39dff847e'
D=B/"tensor-rankn-fill1493-draft-v1/native-build-v1"
S=B/"tensor-rankn-fill1493-draft-v1/source-v1"
REF=B/"where162-fixed48-reference-v1"
SOURCE='69caa8db34ff3719730d3cc7a748e6dc9aa1964a4820b0ca764d6b3b4c64d93c'
NATIVE='144944237dbf54b72f8787ba42a1e3030c5c4a9dd20a157765aee24bffded03d'
BUILD='93d4175c88c410ab391a00aff0f877fe9c926e8e812bd1a674c1882bb8a337bc'
SOURCE_CONTRACT='f26d5d8663794fb842cb905235b62826f4a89766f3ed50fc4316e47ba75e1929'
COMPOSE='3eb8056a6207e01654333265ac3bc6f1a89822a144cb10eb0f120cb2357db2e6'
AUTH=HERE/"evidence/source148c7-original-H.json"
AUTH_SHA='2df45582c571f9cddd08dfc8db8601841430a223170a2b156a5bbc720a2efa4b'
SOURCE_JOB='1a270b4b5d1-10ced-148c7'
SOURCE_STDOUT_BYTES=25474
SOURCE_REQUEST_SHA='2fb565c6fb6e6312ab931841727c0388dac2dd2dbb449792703f93d4fc848e1f'
SOURCE_REPORT=S/"report.json"
SOURCE_REPORT_SHA='4ebd41014f8c4d4623ba749dccf2902f85832937dfa43d333d63a9931233e1d1'
PARENT_PROOF_SHA='9e0d99738523e59d73a6b58939be9e3b952adbcb7e32f5b2f0c7f8b9ec4e2b33'
COLD_AUTH=HERE/"evidence/own1493-cold-original-H.json"
COLD_AUTH_SHA='49702218f0b43f235ce851c61aede4dced1a33f6c1253f112abee8d8c81b46b2'
COLD_JOB='1a27116731d-10ced-14d54'
COLD_STDOUT_BYTES=891
COLD_REQUEST_SHA='c916edd076df33be50afdab4b8b32c707a9a3331da2ea6451bc144021df6728b'
COLD_CONTROLLER_REPORT_SHA='a2d6bec7a448515f68f7a17009c727bee8ae8a3331bdb603f138eff1a55d9326'
COLD_CONTROLLER_STATUS="PASS_OWN_FILL163_COLD_BUILD_ONLY"
NATIVE_BYTES=6258688
STACK_MAXIMUM_PATH_BYTES=175504
STACK_REQUIRED_BYTES=179600
ROOT_SOURCE_SHA='52230a1ebd33426d57b9a1ff03e552224e0c72d390b1e429fe8333e8cd4288f7'
ROOT_COLD_SHA='1f1cdd225b9917908a61f1c67954871651039d8c4de7419cea72b6fe830a26f0'
OBS_SHA='948a2c6f7b190b8431ee4a2edee86589360caf9d4cfe9cc16dc45feb61d76ea4'
OBS_BYTES=918723
REF_REPORT='5788f47f018f447401704f6d7ff216bc5cb200c6b359e958f3a097f40890f445'
CASES_SHA='7de1ba0d8d91f451dbf22c22cd59686b768d71ba560727076d37052003bed442'
cases=None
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

def merge_ledger(ledger,other):
    for path,row in other.items():
        need(path not in ledger or ledger[path]==row,"no complete predecessor input identity rebound")
        ledger[path]=row

def verify_previous_framework(c,ledger):
    d=json.loads(read(HERE/"unified1493-successor-derivation.json",
        c["local_inputs"]["unified1493-successor-derivation.json"]["sha256"],ledger))
    need(d["schema"]=="heptatorch.where1493.complete235-source-inverse.v1"
         and d["previous_contract_sha256"]==PREVIOUS_CONTRACT and d["previous_complete_files"]==235,
         "whole actual235 predecessor and exact independent successor")
    old_raw=read(HERE/"before-unified1493/source-contract.json",PREVIOUS_CONTRACT,ledger)
    need(old_raw==read(PREVIOUS_Q/"source-contract.json",PREVIOUS_CONTRACT,ledger),
         "entire physical original235 contract")
    previous=json.loads(old_raw)
    need(len(previous["local_inputs"])+1==235 and set(d["files"])<=set(previous["local_inputs"]),
         "whole previous source census")
    for name,row in d["files"].items():
        before=read(HERE/row["origin"],row["original_sha256"],ledger)
        after=read(HERE/name,row["derived_sha256"],ledger)
        forward=before.decode();inverse=after.decode()
        for edit in row["edits"]:
            need(forward.count(edit["before"])==edit["count"],"whole235 forward occurrence "+name)
            forward=forward.replace(edit["before"],edit["after"],edit["count"])
        for edit in reversed(row["edits"]):
            need(inverse.count(edit["after"])==edit["count"],"whole235 inverse occurrence "+name)
            inverse=inverse.replace(edit["after"],edit["before"],edit["count"])
        need(forward.encode()==after and inverse.encode()==before,"both entire source endpoints "+name)
    originals=dict(previous["local_inputs"])
    originals["source-contract.json"]=dict(bytes=len(old_raw),sha256=PREVIOUS_CONTRACT,mode=420)
    for name,row in originals.items():
        origin=("before-unified1493/source-contract.json"if name=="source-contract.json"
                else d["files"][name]["origin"]if name in d["files"]else name)
        raw=read(HERE/origin,row["sha256"],ledger)
        need(raw==read(PREVIOUS_Q/name,row["sha256"],ledger)and len(raw)==row["bytes"]
             and stat.S_IMODE((HERE/origin).stat().st_mode)==stat.S_IMODE((PREVIOUS_Q/name).stat().st_mode)==row["mode"],
             "all235 original complete bytes and modes retained: "+name)
    previous_admit=module(PREVIOUS_Q/"admit.py","where1493_original235_admission",PREVIOUS_ADMIT_SHA,ledger)
    previous_contract,previous_ledger=previous_admit.verify_local(PREVIOUS_CONTRACT)
    need(previous_contract==previous,"original235 admission returns its complete exact contract")
    merge_ledger(ledger,previous_ledger)
    return dict(previous_contract_sha256=PREVIOUS_CONTRACT,complete_source_files=235,
      entire_parent_source_admission=True,native_qualification_transferred=False)

def verify_local(expected_contract_sha256):
    ledger={};raw=read(HERE/"source-contract.json",expected_contract_sha256,ledger);c=json.loads(raw)
    need(c["schema"]=="heptatorch.where1493.fixed48-qualification-contract.v1","independent finite48 source contract")
    actual={p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
    need(actual==set(c["local_inputs"])|{"source-contract.json"},"complete new source census; no ignored extra files")
    for name,row in c["local_inputs"].items():
        data=read(HERE/name,row["sha256"],ledger)
        need(len(data)==row["bytes"]and stat.S_IMODE((HERE/name).stat().st_mode)==row["mode"],"complete local size/mode "+name)
    need(c["candidate"]==dict(source_sha256=SOURCE,source_contract_sha256=SOURCE_CONTRACT,
         functions=1493,units=28,build_sha256=BUILD,native_sha256=NATIVE),"whole independently built where identity")
    need(c["fixed_reference"]==dict(cases=48,successful=45,operator_rejected=2,constructor_rejected=1,
         observations_bytes=OBS_BYTES,observations_sha256=OBS_SHA,report_sha256=REF_REPORT,snapshots=1587),
         "all original48 reference observations including unsupported scope")
    need(c["native_scope"]==dict(same_dtype_numerical_cases=43,promotion_numerical_cases=2,numerical_cases=45,matching_broadcast_refusals=2,
         unsupported_promotion_refusals=0,reference_only_constructor_cases=1,
         executed_case_processes=47,protocol_processes=1,native_processes=48,
         planned_snapshot_comparisons=1953,all48_upstream_compatible=False,
         full_upstream_contract_qualified=False),"scope is explicit, finite, and cannot relabel upstream success")
    need(c["protocol_refusals"]==82 and c["protocol_acceptances"]==1 and c["protocol_commands"]==83 and c["late_failure_transactions"]==8
         and c["protocol_late_failures_included_in_total"]is True
         and c["session_timeout_seconds"]==120 and c["proposed_native_outer_timeout_seconds"]==7200
         and c["batch_success_outputs_max"]==1,"exact original budgets and one original triple per child")
    need(c["native_qualification_transferred"]is False and c["original_full_reference_unchanged"]is True
         and c["all17_fields_for_three_inputs_output_aliases_and_survivors"]is True,
         "complete observable predicates retained; no inherited numeric qualification")
    need(c["mutation_proxy"]==dict(rank=1,dimension_limit=262144,fixed_output_numel_maximum=130,
         fresh_dense_full_Storage_required=True,C_layout_required=False,physical_address_bijection_required=True,
         original_rankN_output_and_alias_retained=True,full_8word_Storage_and_Version_checks=True,
         refcounts=[2,3,2],Version_counters=[0,1],aliases=45,releases=45,mutations=45,
         snapshot_comparisons=180,input_witness_checks=90,lifetime_audits=45,extra_frames=135,
         extra_Owner_observations=495,counts_planned_until_actual=True),"exact dense proxy and original lifecycle scope")
    need(c["previous_qualification_contract_sha256"]==PREVIOUS_CONTRACT
         and c["previous_complete_source_files"]==235,"entire fixed source predecessor")
    verify_previous_framework(c,ledger)
    return c,ledger
def admit(expected_contract_sha256):
    need(ADMISSION_BOUND is True,"actual own1493 SOURCE/cold and reviewed new qualifier required")
    c,ledger=verify_local(expected_contract_sha256)
    previous=module(PREVIOUS_Q/"admit.py","where1493_complete_previous235_admission",PREVIOUS_ADMIT_SHA,ledger)
    previous_profile,previous_ledger,previous_contract=previous.admit(PREVIOUS_CONTRACT)
    need(previous_contract==json.loads(read(PREVIOUS_Q/"source-contract.json",PREVIOUS_CONTRACT,ledger)),
         "full unmodified predecessor admission result")
    merge_ledger(ledger,previous_ledger)
    source=json.loads(read(AUTH,AUTH_SHA,ledger));cold=json.loads(read(COLD_AUTH,COLD_AUTH_SHA,ledger))
    for record,job,request_sha,pages in((source,SOURCE_JOB,SOURCE_REQUEST_SHA,2),(cold,COLD_JOB,COLD_REQUEST_SHA,1)):
        need(set(record)=={"schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"}
             and record["schema"]=="heptatorch.original-H-authority.v1"and record["job_id"]==job
             and len(record["output_pages_raw"])==pages and digest(record["request"])==request_sha,
             "exact complete current original SOURCE/cold authority")
        launched=unwrap(record["launch_raw"])
        need(launched["job"]["id"]==job and launched["reused"]is False
             and launched["launch"]["ok"]is True and launched["job"]["launch_state"]=="launched",
             "actual first current SOURCE/cold launch")
        for key in("args","cwd","executable","host","idempotency_key"):
            need(launched["job"][key]==record["request"][key],"whole launch field "+key)
        need(launched["job"]["env_keys"]==sorted(record["request"]["env"]),"whole original environment")
    need(source["request"]==c["actual_source_request"]and cold["request"]==c["actual_cold_request"],
         "entire exact current original requests")
    source_print=authority_pages(source["terminal_raw"],source["output_pages_raw"],SOURCE_JOB,SOURCE_STDOUT_BYTES)
    cold_print=authority(cold["terminal_raw"],cold["output_pages_raw"][0],COLD_JOB,COLD_STDOUT_BYTES)
    source_raw=read(SOURCE_REPORT,SOURCE_REPORT_SHA,ledger)
    need(source_raw==read(HERE/"evidence/source148c7-report.json",SOURCE_REPORT_SHA,ledger),
         "whole actual physical SOURCE report equals retained original")
    sr=json.loads(source_raw);br=json.loads(read(D/"build.json",BUILD,ledger))
    need(source_print==sr,"all emitted current SOURCE fields equal complete physical report")
    need(sr["status"]=="PASS_FILL1493_COMPLETE_PARENT_INVERSE_FIXED_PARSER_PARTITION_SOURCE_IDENTITIES_ONLY"
         and sr["functions"]==1493 and sr["source_sha256"]==SOURCE and sr["source_bytes"]==4886611
         and sr["source_contract_sha256"]==SOURCE_CONTRACT and sr["production_files"]==225
         and sr["partition_units"]==28 and sr["source_inputs"]==809
         and sr["source_variants"]==32 and sr["source_identity_refusals"]==64
         and sr["new_complete_parser_diagnostic_roundtrips"]==33
         and sr["historical_complete_parser_diagnostic_roundtrips"]==180
         and sr["historical_controls_reexecuted"]is False and sr["semantic_mutant_kills_claimed"]is False
         and sr["complete_parent_inverse"]is True and sr["complete_parent_public_source_proof_equal"]is True
         and sr["parent_functions"]==1487 and sr["unchanged_parent_functions"]==1486
         and sr["original_parent_source_inputs"]==583 and sr["maximum_block_arguments"]==16,
         "own1493 exact SOURCE denominators and unchanged full parent")
    for flag in("compiler_executed","native_executed","Torch_executed","HIA_interpreted",
                "native_qualification_transferred","full_upstream_contract_qualified","semantic_reference_frozen"):
        need(sr[flag]is False,"SOURCE-only original field "+flag)
    need(sr["fill163_fixed48_observations_pending"]is True,
         "historical fill163 semantic boundary is not promoted by where admission")
    physical_proof=json.loads(read(S/"source-proof.json",sr["source_proof_sha256"],ledger))
    physical_parent=json.loads(read(S/"parent-proof.json",PARENT_PROOF_SHA,ledger))
    inventory=json.loads(read(S/"input-inventory.json",sr["input_inventory_sha256"],ledger))
    need(len(inventory)==1068,"complete own SOURCE final input ledger")
    # Preserve the complete actual1068 SOURCE inventory as one original body.
    # The exact809 source-proof inputs below are the runtime admission domain;
    # historical parser diagnostic output bodies are not executed or rerun.
    sc=json.loads(read(Q/"source-contract.json",SOURCE_CONTRACT,ledger))
    need(sc["schema"]=="heptatorch.tensor-rankn-fill163.source-contract.v1"
         and sc["source_sha256"]==SOURCE and sc["source_bytes"]==4886611 and sc["functions"]==1493
         and sc["parent_source_sha256"]==previous.SOURCE and sc["parent_source_bytes"]==4873464
         and sc["parent_functions"]==1487 and sc["parent_contract_sha256"]==previous.SOURCE_CONTRACT
         and sc["historical_parent_complete_parser_diagnostics"]==180
         and sc["new_complete_parser_diagnostic_roundtrips"]==33
         and sc["source_identity_variants"]==32 and sc["source_identity_refusals"]==64
         and sc["historical_parent_controls_reexecuted"]is False and sc["semantic_reference_frozen"]is False
         and sc["fill163_fixed48_observations_pending"]is True,
         "complete actual own1493 production-source contract")
    for flag in("native_qualification_transferred","native_executed","compiler_executed",
                "reference_executed","HIA_interpreted","full_upstream_contract_qualified"):
        need(sc[flag]is False,"whole original production source boundary "+flag)
    need({p.relative_to(Q).as_posix()for p in Q.rglob("*")if p.is_file()}==set(sc["local_inputs"])|{"source-contract.json"}
         and set(sc["local_inputs"])==set(sc["local_modes"])and len(sc["local_inputs"])+1==225,
         "all225 original source files without ignored files")
    for name,pin in sc["local_inputs"].items():
        read(Q/name,pin,ledger)
        need(stat.S_IMODE((Q/name).stat().st_mode)==sc["local_modes"][name],"all exact source modes")
    candidate=read(D/"runtime.hepta",SOURCE,ledger)
    need(len(candidate)==4886611 and candidate==read(S/"aggregate.hepta",SOURCE,ledger),
         "whole compiled own1493 aggregate equals original SOURCE")
    composer=module(Q/"project.py","where1493_exact_unified_source",COMPOSE,ledger)
    unified=composer.verify_source(candidate,bind=lambda p,h=None:read(p,h,ledger))
    need(unified==physical_proof,"whole newly reconstructed own1493 proof equals actual original SOURCE proof")
    need(unified["functions"]==1493 and unified["source_sha256"]==SOURCE and unified["source_bytes"]==4886611
         and unified["complete_parent_inverse"]is True and unified["complete_public_entry_unchanged"]is True
         and unified["complete_previous_dispatcher_alias"]is True
         and unified["complete_old_fill_address_Version_helpers_unchanged"]is True
         and unified["parent_functions"]==1487 and unified["unchanged_parent_functions"]==1486
         and unified["changed_parent_functions"]==["command"]and len(unified["added_functions"])==6
         and unified["parent_source_sha256"]==previous.SOURCE and len(unified["inputs"])==809,
         "entire1493 inverse and unchanged full1487 non-dispatcher bodies")
    inherited=dict(previous_profile["source_proof"])
    arena=inherited.pop("complete_descriptor_arena_closure_unchanged")
    need(unified["parent_proof"]==inherited==physical_parent["parent_proof"]
         and physical_parent["all_old_qualifications_transferred"]is False
         and type(physical_parent["newly_reexecuted_parent_controls"])is int
         and physical_parent["newly_reexecuted_parent_controls"]==0,
         "all previous1487 SOURCE proof fields and complete ancestry retained")
    old_candidate=read(previous.D/"runtime.hepta",previous.SOURCE,ledger)
    old_bodies=composer.functions(old_candidate);new_bodies=composer.functions(candidate)
    need(len(old_bodies)==1487 and len(new_bodies)==1493
         and list(new_bodies)==list(old_bodies)+unified["added_functions"]
         and [n for n in old_bodies if old_bodies[n]!=new_bodies[n]]==["command"],
         "all1486 previous non-dispatcher whole bodies are unchanged")
    renamed=new_bodies["rankn_fill_previous_command"]
    need(renamed.count(b"fn rankn_fill_previous_command(")==1
         and renamed.replace(b"fn rankn_fill_previous_command(",b"fn command(",1)==old_bodies["command"],
         "entire previous dispatcher under exactly one name change")
    need(arena["functions"]==44 and arena["actual_source_sha256"]==previous.SOURCE,
         "all44 original arena closure bodies had exact prior source admission")
    unified["complete_descriptor_arena_closure_unchanged"]={**arena,"actual_source_sha256":SOURCE}
    for path,row in unified["inputs"].items():
        raw=read(path,row["sha256"],ledger)
        need(len(raw)==row["bytes"]and path in inventory
             and inventory[path]["bytes"]==row["bytes"]and inventory[path]["sha256"]==row["sha256"]
             and ledger[path]["mode"]==inventory[path]["mode"],
             "every current transitive source input equals its actual original inventory row")
    cold_summary=json.loads(read(D/"own-controller-report.json",COLD_CONTROLLER_REPORT_SHA,ledger))
    need(cold_print==cold_summary and cold_summary["status"]==COLD_CONTROLLER_STATUS
         and cold_summary["source_sha256"]==SOURCE and cold_summary["source_bytes"]==4886611
         and cold_summary["build_sha256"]==BUILD and cold_summary["native_sha256"]==NATIVE
         and cold_summary["native_bytes"]==br["native_bytes"]==NATIVE_BYTES
         and cold_summary["functions"]==1493 and len(br["units"])==28
         and cold_summary["tool_processes"]==29 and cold_summary["objects_reused"]is False
         and cold_summary["Tensor_executed"]is False and cold_summary["Torch_executed"]is False
         and cold_summary["full_upstream_contract_qualified"]is False,
         "own1493 original cold result only, never inherited numerical qualification")
    build_print=json.loads(unwrap(cold["output_pages_raw"][0])["stdout"]["text"].splitlines()[0])
    need(all(br[key]==value for key,value in build_print.items()if key!="runtime_qualified")
         and build_print["runtime_qualified"]is False,"whole original first builder line")
    binder=module(HERE/"build_binding.py","where1493_complete_build",c["local_inputs"]["build_binding.py"]["sha256"],ledger)
    binding=binder.bind_build(D/"build.json",D/"heptatorch")
    need(binding["functions"]==1493 and binding["objects"]==28 and binding["native_sha256"]==NATIVE
         and binding["source_sha256"]==SOURCE and binding["report_sha256"]==BUILD,
         "own actual linked1493 image and every object/process")
    need(read(D/"heptatorch",NATIVE,ledger).startswith(b"\x7fELF")and br["native_bytes"]==NATIVE_BYTES,
         "whole current actual native ELF")
    need(len(br["inputs"])==34,"all original current build inputs")
    for path,row in br["inputs"].items():
        data=read(path,row["sha256"],ledger);need(len(data)==row["bytes"],"every original compiler input")
    limits={"blocks":2560,"blocks_per_function":256,"functions":256,"instructions":8192,"link_bytes":8388608,
      "object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,
      "stack_path_bytes":8384512,"stack_reserve_bytes":4096}
    need(br["limits"]==limits and br["stack"]["maximum_path_bytes"]==STACK_MAXIMUM_PATH_BYTES
         and br["stack"]["required_stack_bytes"]==STACK_REQUIRED_BYTES
         and br["stack"]["reserved_helper_and_startup_bytes"]==4096,"unchanged original compiler/stack limits")
    for unit in br["units"]:
        name=unit["name"]
        read(D/(name+".hepta"),unit["source_sha256"],ledger)
        read(D/(name+".o"),unit["object_sha256"],ledger)
        need(read(D/(name+".stderr"),ledger=ledger)==b"","whole empty compiler stderr")
    read(D/"manifest.json",br["manifest_sha256"],ledger)
    processes={p["name"]:p for p in br["processes"]}
    read(D/"link.request.bin",processes["link"]["input_sha256"],ledger)
    need(read(D/"link.stderr",ledger=ledger)==b"","whole empty link stderr")
    for role,name in(("compiler","stack-module-compiler"),("linker","stack-linker-session")):
        read(D/"toolchain"/name,br[role+"_sha256"],ledger)
    for role,expected in(("source",ROOT_SOURCE_SHA),("cold",ROOT_COLD_SHA)):
        read(HERE/("evidence/own1493-"+role+"-root-review.json"),expected,ledger)
    profile=dict(source_sha256=SOURCE,functions=1493,native_sha256=NATIVE,source_contract_sha256=SOURCE_CONTRACT,
      build_sha256=BUILD,independent_cold_builds=1,source_proof=unified,build=binding,
      source_authority_sha256=AUTH_SHA,cold_authority_sha256=COLD_AUTH_SHA,
      complete_previous_qualification_contract_sha256=PREVIOUS_CONTRACT,
      entire_previous_admission_profile=previous_profile,
      where48_same_reference_and_all_observable_checks=True,
      where1487_native_qualification_transferred=False,fill163_numerical_qualification_claimed=False)
    return profile,ledger,c

def reference_binding(c,ledger):
    global cases
    cases=module(HERE/"cases.py","where48_original_reversible_projection",CASES_SHA,ledger)
    raw=read(REF/"observations.jsonl",OBS_SHA,ledger);need(len(raw)==OBS_BYTES,"entire unchanged original48 observation stream")
    # The actual production project just rechecked the complete original
    # authority/report/custody/positive checker. No original32 negative record
    # controls or Oracle execution is repeated here.
    bound=cases.bind(raw,verify_observation=False)
    expected_plan=json.loads(read(HERE/"fixed48-scope-plan.json",c["local_inputs"]["fixed48-scope-plan.json"]["sha256"],ledger))
    need(bound["plan"]==expected_plan["plan"]and bound["entries"]==expected_plan["entries"],"all48 original/projection/scope bindings")
    original_report=json.loads(read(REF/"report.json",REF_REPORT,ledger))
    need(original_report["counts"]=={"observed":48,"success":45,"rejected":3,
         "by_operation":{"where.self":{"success":45,"rejected":3}},"by_stage":{"construction:condition":1,"operator":47}},
         "upstream45 successes/3 refusals remain unchanged")
    return dict(schema="heptatorch.where48.fixed-reference-binding.v1",observations_sha256=OBS_SHA,
      observations_bytes=OBS_BYTES,report_sha256=REF_REPORT,counts=original_report["counts"],
      scope_plan=bound["plan"],all48_original_rows_retained=True,all48_upstream_compatible=False,
      full_upstream_contract_qualified=False,native_qualification_transferred=False),bound
# The complete original reference_exception function is preserved in before-where48/admit.py.
# Fixed48 row schema and ordering are checked by the exact cases.py projection instead.

# The complete original reference_snapshots function is preserved in before-where48/admit.py.
# Fixed48 row schema and ordering are checked by the exact cases.py projection instead.

# The complete original reference_row function is preserved in before-where48/admit.py.
# Fixed48 row schema and ordering are checked by the exact cases.py projection instead.

# The complete original reference_groups function is preserved in before-where48/admit.py.
# Fixed48 row schema and ordering are checked by the exact cases.py projection instead.
def finish_inputs(ledger):
    for path,row in ledger.items():need(file_digest(path,row["sha256"],row["bytes"])==row,"all bound bytes and physical metadata unchanged")
