#!/usr/bin/env python3
"""Complete1486 source/cold and unchanged fixed48 reference admission; no inherited numerical credit."""
import hashlib,importlib.util,itertools,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
ADMISSION_BOUND=True
FUNCTIONS=1486
Q=B/"HeptaTorch/tools/current_runtime/tensor_where_source_v1"
PREVIOUS_Q=B/"HeptaTorch/tools/current_runtime/tensor_masked_scatter_qualification_v2"
PREVIOUS_CONTRACT="fba90c7791e18291d984d1cd73346eb36428ad64f5e1f83428726d48433de796"
D=B/"tensor-where1486-draft-v1/native-build-v1"
S=B/"tensor-where1486-draft-v1/source-v1"
REF=B/"where162-fixed48-reference-v1"
SOURCE="d61679e8d0868bcc8395011ceef5cf0fbf2dbfef15a199aafe669a26e3cd771a"
NATIVE="0a1700ee40498fb81cb759922f43f82df4012349aea5bf2a598cb87d942e46b5"
BUILD="c52b67d48819b93366097cf5b109cff22561a7a31c33081c806d6697e8528efe"
SOURCE_CONTRACT="8d534fba73bdca1205e353b04005e0a08e234a4dbbd4205c0d56e9632735e52a"
COMPOSE="df724ac1e3836ca7bc4e1dd07e900e0bcc46ff337b22d68ae76a3e272534b715"
AUTH=HERE/"evidence/source13330-original-H.json"
AUTH_SHA="1c912d12e39f333f8e01c41b4f461daeb3cfe737ebfcd8df92a8c057dd42d0fb"
SOURCE_JOB="1a26f17283f-10ced-13330"
SOURCE_STDOUT_BYTES=120339
SOURCE_REQUEST_SHA="fc9a0b1b09f9cc00abd1a6791aa3727e86d3c5cfd5a451eb8e2258c289ce6210"
SOURCE_REPORT=S/"report.json"
SOURCE_REPORT_SHA="49beaba1ba8fbdc01321f3f71f675f1fde4a0deddd884dfa82c6752699dc9177"
COLD_AUTH=HERE/"evidence/cold136a4-original-H.json"
COLD_AUTH_SHA="ef5f922fe1abcb516d4fd202878dff42c57d6fd5c570cc706c7ac689c95af678"
COLD_JOB="1a26f46a7f4-10ced-136a4"
COLD_STDOUT_BYTES=893
COLD_REQUEST_SHA="fdc8f9ed452cd77f978408460145b21a12860ec0228e1d9f142bb9e52af9e7ad"
COLD_CONTROLLER_REPORT_SHA="32741a0e7a5fe16a0dcefaab44e8396dab71f685caa42d4225726da00e8898b9"
COLD_CONTROLLER_STATUS="PASS_OWN_WHERE1486_COLD_BUILD_ONLY"
NATIVE_BYTES=6242304
STACK_MAXIMUM_PATH_BYTES=174528
STACK_REQUIRED_BYTES=178624
OBS_SHA="948a2c6f7b190b8431ee4a2edee86589360caf9d4cfe9cc16dc45feb61d76ea4"
OBS_BYTES=918723
REF_REPORT="5788f47f018f447401704f6d7ff216bc5cb200c6b359e958f3a097f40890f445"
CASES_SHA="bd7fbb4a49e908a14f4143e3931540ace36a4f341b30ff532260f92453caa90b"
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

def verify_previous_framework(c,ledger):
    d=json.loads(read(HERE/"where-successor-derivation.json",c["local_inputs"]["where-successor-derivation.json"]["sha256"],ledger))
    need(d["schema"]=="heptatorch.where48.complete195-source-inverse.v1"
         and d["previous_contract_sha256"]==PREVIOUS_CONTRACT and d["previous_complete_files"]==195,
         "entire source predecessor; no parent native qualification is inherited")
    original_raw=read(HERE/"before-where48/source-contract.json",PREVIOUS_CONTRACT,ledger)
    need(original_raw==read(PREVIOUS_Q/"source-contract.json",PREVIOUS_CONTRACT,ledger),"complete actual195 predecessor contract")
    previous=json.loads(original_raw)
    need(len(previous["local_inputs"])==194 and set(d["files"])<=set(previous["local_inputs"]),"entire original195 source census")
    for name,row in d["files"].items():
        before=read(HERE/row["origin"],row["original_sha256"],ledger)
        after=read(HERE/name,row["derived_sha256"],ledger)
        f=before.decode();r=after.decode()
        for edit in row["edits"]:
            need(f.count(edit["before"])==edit["count"],"complete195 forward occurrence "+name)
            f=f.replace(edit["before"],edit["after"],edit["count"])
        for edit in reversed(row["edits"]):
            need(r.count(edit["after"])==edit["count"],"complete195 inverse occurrence "+name)
            r=r.replace(edit["after"],edit["before"],edit["count"])
        need(f.encode()==after and r.encode()==before,"both whole source endpoints "+name)
    old=dict(previous["local_inputs"])
    old["source-contract.json"]=dict(bytes=len(original_raw),sha256=PREVIOUS_CONTRACT,mode=420)
    for name,row in old.items():
        origin=("before-where48/source-contract.json"if name=="source-contract.json"
          else d["files"][name]["origin"]if name in d["files"]else name)
        raw=read(HERE/origin,row["sha256"],ledger)
        need(raw==read(PREVIOUS_Q/name,row["sha256"],ledger)and len(raw)==row["bytes"]
             and stat.S_IMODE((HERE/origin).stat().st_mode)==stat.S_IMODE((PREVIOUS_Q/name).stat().st_mode)==row["mode"],
             "all195 original source bytes and physical modes retained: "+name)
    original=module(PREVIOUS_Q/"admit.py","where48_complete195_original_admission",
        "bc3a933417ce38b20a7c5ed14686a301276682f181f78f674898c042dcea6538",ledger)
    old_contract,old_ledger=original.verify_local(PREVIOUS_CONTRACT)
    need(old_contract==previous,"whole original source admission returns the exact bound predecessor")
    for path,row in old_ledger.items():
        need(path not in ledger or ledger[path]==row,"no physical predecessor input rebound")
        ledger[path]=row
    return dict(previous_contract_sha256=PREVIOUS_CONTRACT,complete_source_files=195,
      entire_parent_source_admission=True,native_qualification_transferred=False)

def verify_local(expected_contract_sha256):
    ledger={};raw=read(HERE/"source-contract.json",expected_contract_sha256,ledger);c=json.loads(raw)
    need(c["schema"]=="heptatorch.where1486.fixed48-qualification-contract.v1","independent finite48 source contract")
    actual={p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
    need(actual==set(c["local_inputs"])|{"source-contract.json"},"complete new source census; no ignored extra files")
    for name,row in c["local_inputs"].items():
        data=read(HERE/name,row["sha256"],ledger)
        need(len(data)==row["bytes"]and stat.S_IMODE((HERE/name).stat().st_mode)==row["mode"],"complete local size/mode "+name)
    need(c["candidate"]==dict(source_sha256=SOURCE,source_contract_sha256=SOURCE_CONTRACT,
         functions=1486,units=28,build_sha256=BUILD,native_sha256=NATIVE),"whole independently built where identity")
    need(c["fixed_reference"]==dict(cases=48,successful=45,operator_rejected=2,constructor_rejected=1,
         observations_bytes=OBS_BYTES,observations_sha256=OBS_SHA,report_sha256=REF_REPORT,snapshots=1587),
         "all original48 reference observations including unsupported scope")
    need(c["native_scope"]==dict(same_dtype_numerical_cases=43,matching_broadcast_refusals=2,
         unsupported_promotion_refusals=2,reference_only_constructor_cases=1,
         executed_case_processes=47,protocol_processes=1,native_processes=48,
         planned_snapshot_comparisons=1885,all48_upstream_compatible=False,
         full_upstream_contract_qualified=False),"scope is explicit, finite, and cannot relabel upstream success")
    need(c["protocol_refusals"]==83 and c["late_failure_transactions"]==8
         and c["protocol_late_failures_included_in_total"]is True
         and c["session_timeout_seconds"]==120 and c["proposed_native_outer_timeout_seconds"]==7200
         and c["batch_success_outputs_max"]==1,"exact original budgets and one original triple per child")
    need(c["native_qualification_transferred"]is False and c["original_full_reference_unchanged"]is True
         and c["all17_fields_for_three_inputs_output_aliases_and_survivors"]is True,
         "complete observable predicates retained; no inherited numeric qualification")
    need(c["mutation_proxy"]==dict(rank=1,dimension_limit=262144,fixed_output_numel_maximum=130,
         fresh_dense_full_Storage_required=True,C_layout_required=False,physical_address_bijection_required=True,
         original_rankN_output_and_alias_retained=True,full_8word_Storage_and_Version_checks=True,
         refcounts=[2,3,2],Version_counters=[0,1],aliases=43,releases=43,mutations=43,
         snapshot_comparisons=172,input_witness_checks=86,lifetime_audits=43,extra_frames=129,
         extra_Owner_observations=473,counts_planned_until_actual=True),"exact dense proxy and original lifecycle scope")
    need(c["previous_qualification_contract_sha256"]==PREVIOUS_CONTRACT
         and c["previous_complete_source_files"]==195,"entire fixed source predecessor")
    verify_previous_framework(c,ledger)
    return c,ledger
def admit(expected_contract_sha256):
    need(ADMISSION_BOUND is True,"own actual SOURCE/cold pins and reviewed exact qualification request required")
    c,ledger=verify_local(expected_contract_sha256)
    source=json.loads(read(AUTH,AUTH_SHA,ledger));cold=json.loads(read(COLD_AUTH,COLD_AUTH_SHA,ledger))
    for record,job,request_sha,pages in((source,SOURCE_JOB,SOURCE_REQUEST_SHA,8),(cold,COLD_JOB,COLD_REQUEST_SHA,1)):
        need(set(record)=={"schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"}
             and record["schema"]=="heptatorch.original-H-authority.v1"and record["job_id"]==job
             and len(record["output_pages_raw"])==pages and digest(record["request"])==request_sha,
             "entire original source/cold request, authority schema and output denominator")
        launched=unwrap(record["launch_raw"])
        need(launched["job"]["id"]==job and launched["reused"]is False
             and launched["launch"]["ok"]is True and launched["job"]["launch_state"]=="launched",
             "actual first positive source/cold launch")
        for key in("args","cwd","executable","host","idempotency_key"):
            need(launched["job"][key]==record["request"][key],"entire original launch field "+key)
        need(launched["job"]["env_keys"]==sorted(record["request"]["env"]),"all original environment names")
    need(source["request"]==c["actual_source_request"]and cold["request"]==c["actual_cold_request"],"both whole frozen original requests")
    source_print=authority_pages(source["terminal_raw"],source["output_pages_raw"],SOURCE_JOB,SOURCE_STDOUT_BYTES)
    cold_print=authority(cold["terminal_raw"],cold["output_pages_raw"][0],COLD_JOB,COLD_STDOUT_BYTES)
    source_raw=read(SOURCE_REPORT,SOURCE_REPORT_SHA,ledger)
    need(source_raw==read(HERE/"evidence/source13330-report.json",SOURCE_REPORT_SHA,ledger),"entire actual physical SOURCE report")
    sr=json.loads(source_raw);br=json.loads(read(D/"build.json",BUILD,ledger))
    need(source_print==sr,"all SOURCE result fields equal the complete original stdout report")
    need(sr["status"]=="PASS_WHERE162_COMPLETE_SOURCE_ANCESTOR_INVERSES_STRICT_PARSER_PARTITION_ONLY"
         and sr["functions"]==1486 and sr["source_sha256"]==SOURCE and sr["source_bytes"]==4868484
         and sr["source_contract_sha256"]==SOURCE_CONTRACT and sr["production_files"]==74
         and sr["partition_units"]==28 and sr["source_inputs"]==426
         and sr["source_variants"]==36 and sr["source_identity_refusals"]==72
         and sr["complete_parser_diagnostic_roundtrips"]==164 and sr["own_complete_parser_diagnostic_roundtrips"]==37
         and sr["reference_record_refusals"]==32 and sr["semantic_mutant_kills_claimed"]is False
         and sr["whole1475_inverse"]is True and sr["whole1467_and1457_and1445_and_components_via_unchanged_parent"]is True
         and sr["all_original127_complete_diagnostics_retained"]is True
         and sr["all_original_controls_modules_unchanged"]is True and sr["complete_parent_report_contents_retained"]is True
         and sr["compiler_executed"]is False and sr["native_executed"]is False and sr["Torch_executed"]is False
         and sr["HIA_interpreted"]is False and sr["native_qualification_transferred"]is False,
         "original SOURCE-only statement, complete ancestors and all original counts retained")
    cold_summary=json.loads(read(D/"own-controller-report.json",COLD_CONTROLLER_REPORT_SHA,ledger))
    need(cold_print==cold_summary and cold_summary["status"]==COLD_CONTROLLER_STATUS
         and cold_summary["source_sha256"]==SOURCE and cold_summary["build_sha256"]==BUILD
         and cold_summary["native_sha256"]==NATIVE and cold_summary["native_bytes"]==br["native_bytes"]==NATIVE_BYTES
         and cold_summary["functions"]==1486 and cold_summary["units"]==28 and cold_summary["tool_processes"]==29
         and cold_summary["Tensor_executed"]is False and cold_summary["Torch_executed"]is False
         and cold_summary["objects_reused"]is False,"complete independent cold result")
    build_print=json.loads(unwrap(cold["output_pages_raw"][0])["stdout"]["text"].splitlines()[0])
    need(all(br[key]==value for key,value in build_print.items()if key!="runtime_qualified")
         and build_print["runtime_qualified"]is False,"whole first cold builder line")
    sc=json.loads(read(Q/"source-contract.json",SOURCE_CONTRACT,ledger))
    need(sc["schema"]=="heptatorch.tensor-where162.source-contract.v1"and sc["source_sha256"]==SOURCE
         and sc["source_bytes"]==4868484 and sc["functions"]==1486
         and sc["parent_source_sha256"]=="a79cd671067a8dfcb6f8b5623e7a9c44eb58cd11ef03bd50e40d259cd7a27b1a"
         and sc["semantic_reference_frozen"]is True,"whole current production contract")
    need({p.relative_to(Q).as_posix()for p in Q.rglob("*")if p.is_file()}==set(sc["local_inputs"])|{"source-contract.json"}
         and set(sc["local_inputs"])==set(sc["local_modes"])and len(sc["local_inputs"])+1==74,
         "complete74 source census and mode mapping")
    for name,pin in sc["local_inputs"].items():
        read(Q/name,pin,ledger)
        need(stat.S_IMODE((Q/name).stat().st_mode)==sc["local_modes"][name],"all original production-source modes")
    candidate=read(D/"runtime.hepta",SOURCE,ledger);need(len(candidate)==4868484,"whole actual aggregate bytes")
    composer=module(Q/"project.py","where48_exact_source_project",COMPOSE,ledger)
    where_proof=composer.verify_source(candidate,bind=lambda p,h=None:read(p,h,ledger))
    need(where_proof["functions"]==1486 and where_proof["source_sha256"]==SOURCE
         and where_proof["source_bytes"]==4868484 and where_proof["complete_parent_inverse"]is True
         and where_proof["complete_public_entry_unchanged"]is True and where_proof["complete_previous_dispatcher_alias"]is True
         and where_proof["unchanged_parent_functions"]==1474 and where_proof["changed_parent_functions"]==["command"]
         and len(where_proof["added_functions"])==11 and len(where_proof["inputs"])==426,
         "entire1486 candidate reverses to exact1475; unchanged public transaction entry")
    proof=where_proof["parent_proof"]
    need(proof["source_sha256"]=="a79cd671067a8dfcb6f8b5623e7a9c44eb58cd11ef03bd50e40d259cd7a27b1a"
         and proof["functions"]==1475 and proof["complete_parent_inverse"]is True
         and proof["complete_previous_dispatcher_alias"]is True and proof["complete_public_entry_unchanged"]is True
         and proof["complete_response_emitter_inverse"]is True and proof["changed_parent_functions"]==["command"]
         and proof["unchanged_parent_functions"]==1466 and proof["complete_inactive161_inverse"]is True
         and proof["complete_failed_source_v2_inverse"]is True
         and proof["all1475_complete_bodies_unchanged_by_separator_revision"]is True
         and proof["separator_removed_bytes"]==8,"all original complete1475 source-history predicates")
    masked160=proof["parent_proof"]
    need(masked160["source_sha256"]=="3295b4f7796b5a537b5fbecf8f8f30988959c8b6cba42fab8c4b7f401f8a836b"
         and masked160["functions"]==1467 and masked160["complete_parent_inverse"]is True
         and masked160["complete_previous_dispatcher_alias"]is True and masked160["complete_public_entry_unchanged"]is True
         and masked160["complete_response_emitter_inverse"]is True
         and masked160["changed_parent_functions"]==["command"]and masked160["unchanged_parent_functions"]==1456,
         "entire1467 ancestor and its exact public transaction boundary")
    parent=masked160["parent_proof"];common=parent["parent_proof"]
    need(parent["source_sha256"]=="b4f2174954bd943ad3cbede39a5caa516a794eb810dea760a3681712bcfc64c5"
         and parent["functions"]==1457 and common["source_sha256"]=="a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08"
         and common["complete_original1433_projection"]is True and common["complete_original1411_projection"]is True
         and parent["component_proofs"]["158"]["complete1445_parent_proof"]==common
         and parent["component_proofs"]["159"]["parent_proof"]==common,"both complete1451 components recover the same1445")
    arena_record=json.loads(read(HERE/"arena-source-manifest.json",c["local_inputs"]["arena-source-manifest.json"]["sha256"],ledger))
    original_arena_source=read(arena_record["source"]["path"],arena_record["source"]["sha256"],ledger)
    original1431_path=B/"rankn-i64-cumsum-draft-v1/source-v1/aggregate.hepta"
    original1431=read(original1431_path,"64fc2b62ff5d0057be6b5718b62fc72faad097876ad5f41fcdd6adb34823034a",ledger)
    need(where_proof["inputs"][str(original1431_path)]["sha256"]==sha(original1431),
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
    where_proof["complete_descriptor_arena_closure_unchanged"]=dict(functions=len(arena_record["files"]),
        parent_source_sha256=arena_record["source"]["sha256"],actual_source_sha256=SOURCE)
    for path,row in where_proof["inputs"].items():
        data=read(path,row["sha256"],ledger);need(len(data)==row["bytes"],"every complete transitive source input")
    binder=module(HERE/"build_binding.py","count158_complete_build",c["local_inputs"]["build_binding.py"]["sha256"],ledger)
    binding=binder.bind_build(D/"build.json",D/"heptatorch")
    need(binding["functions"]==1486 and binding["objects"]==28 and binding["native_sha256"]==NATIVE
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
    profile=dict(source_sha256=SOURCE,functions=1486,native_sha256=NATIVE,source_contract_sha256=SOURCE_CONTRACT,
      build_sha256=BUILD,independent_cold_builds=1,source_proof=where_proof,build=binding,source_authority_sha256=AUTH_SHA,cold_authority_sha256=COLD_AUTH_SHA,
      complete_previous_qualification_contract_sha256=PREVIOUS_CONTRACT)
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
