#!/usr/bin/env python3
"""Pure source/build/reference admission for the independent1467 masked_select image."""
import hashlib,importlib.util,itertools,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
Q=B/"HeptaTorch/tools/current_runtime/tensor_masked_select_v2"
REF=B/"masked-select160-fixed-reference-v1"
REFQ=B/"HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1"
D=B/"tensor-masked-select1467-draft-v1/native-build-v1"
SOURCE="3295b4f7796b5a537b5fbecf8f8f30988959c8b6cba42fab8c4b7f401f8a836b"
NATIVE="a63349702708e5b0f8fb19ead103c80dc5cdfb20b917f0ce9d98757e6f010dd9"
BUILD="fccc94a80a808a34347c4f7f33d3ce20b7027932ec98efeabb687a65d8f592e0"
SOURCE_CONTRACT="d6a8ca20df4d71aa2bae8da9c906ddce154d2d0df1ec92ab769fa3675d5c8efe"
COMPOSE="159c74c94f8ed6151666e65685796cfc09581e556f2c2f9f3d8f4dc1734cabcc"
AUTH=B/"tensor-masked-select1467-draft-v1/source-v2/actual-authority-raw-v1.json"
AUTH_SHA="9dc831d6958a038201c042300ee1474abfee73ad240e8f3f6614d9f6727d2638"
SOURCE_JOB="1a26cddb95a-10ced-105bb"
SOURCE_STDOUT_BYTES=3406
COLD_AUTH=B/"tensor-masked-select1467-draft-v1/native-build-v1/actual-authority-raw-v1.json"
COLD_AUTH_SHA="19c0830bb6d1533f749c79e59b53999ca1fd9958c7d2bdde264d3da5eec14c59"
SOURCE_REPORT=B/"tensor-masked-select1467-draft-v1/source-v2/report.json"
SOURCE_REPORT_SHA="c503f4624adcbcfa992bc37531898a57087ebb439b3f6f420853ca58109efda9"
COLD_JOB="1a26cf3b16f-10ced-106c9"
COLD_STDOUT_BYTES=809
COLD_CONTROLLER_REPORT_SHA="5e74f02592f802046e8543412cbe70930b0cafd2b9031947cf57e2dc692b40ce"
NATIVE_BYTES=6160384
STACK_MAXIMUM_PATH_BYTES=172576
STACK_REQUIRED_BYTES=176672
PREVIOUS_CONTRACT="75d1eda82ae38a8e224660090ca3c6b739957acde0864eea3429da968922bd87"
OBS_SHA="b55ff9d2bea9081d4dc9337c9704a02de5170493b6f30d7f808d85cf79f43254"
OBS_BYTES=207896186
REF_REPORT="836c0c31f8223421eee003276fcecdb3f9f0418e5d64ee089bc9dd55fc78d5bb"
REF_AUTH="4e267b60d26322bec7f9713c16ba0cbd1f901774c7a0e421098c241fddf75f91"
REF_AUTH_PATH=B/"continuation-inputs/scope-masked-select160-fixed20640-reference10342-actual-authority-raw-v1.json"
REF_CONTRACT="82036704ec47d12d99b1d86f7feb50d9e1bc8e3df183f615ff7ac65538f81b04"
CASES_SHA="8c21a58252beecb253c4aaaf981d2518bddeaf6a38f5cbd8b0bdb5617fbf88c4"
CASE_DIGEST="0a6a378c58660a3cbe6b53d99bfa9aa076463156e4034d9aa2c1be87369aff12"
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

def verify_previous_framework(c,ledger):
    d=json.loads(read(HERE/"masked-select-successor-derivation.json",
        c["local_inputs"]["masked-select-successor-derivation.json"]["sha256"],ledger))
    need(d["schema"]=="heptatorch.masked-select160.complete-qualification-inverse.v1"
         and d["previous_contract_sha256"]==PREVIOUS_CONTRACT,
         "entire actual preceding count158 observer source")
    prior=HERE.parent/"rankn_i64_count_nonzero_qualification_v1"
    previous_raw=read(HERE/"before-160/source-contract.json",PREVIOUS_CONTRACT,ledger)
    need(previous_raw==read(prior/"source-contract.json",PREVIOUS_CONTRACT,ledger),
         "whole actual preceding contract")
    previous=json.loads(previous_raw)
    need(set(d["files"])<=set(previous["local_inputs"]),"each changed file has a whole predecessor")
    for name,row in d["files"].items():
        current=read(HERE/name,row["derived_sha256"],ledger)
        original=read(HERE/row["origin"],row["original_sha256"],ledger)
        restored=current.decode()
        for edit in reversed(row["edits"]):
            need(restored.count(edit["after"])==edit["count"],"complete inverse occurrence: "+name)
            restored=restored.replace(edit["after"],edit["before"],edit["count"])
        need(restored.encode()==original,"entire preceding module recovered: "+name)
        forward=original.decode()
        for edit in row["edits"]:
            need(forward.count(edit["before"])==edit["count"],"complete forward occurrence: "+name)
            forward=forward.replace(edit["before"],edit["after"],edit["count"])
        need(forward.encode()==current,"entire derived module reproduced: "+name)
    for name,row in previous["local_inputs"].items():
        chosen=d["files"][name]["origin"]if name in d["files"]else name
        raw=read(HERE/chosen,row["sha256"],ledger)
        need(raw==read(prior/name,row["sha256"],ledger)and len(raw)==row["bytes"]
             and stat.S_IMODE((HERE/chosen).stat().st_mode)==d["previous_modes"][name]
             and stat.S_IMODE((prior/name).stat().st_mode)==d["previous_modes"][name],
             "every original count158 source file and complete mode: "+name)
    need(len(previous["local_inputs"])+1==d["previous_complete_files"]==148,
         "exact preceding complete file population")
    original=module(prior/"admit.py","masked160_complete_original_count158_admission",
        "ccd935c6defdcda499b12fecc32b32c1be0740184d5b6a3691c094b7efaf6909",ledger)
    prior_contract,prior_ledger=original.verify_local(PREVIOUS_CONTRACT)
    whole=original.verify_previous_framework(prior_contract,prior_ledger)
    for path,row in prior_ledger.items():
        need(path not in ledger or ledger[path]==row,"entire original checker input identity")
        ledger[path]=row
    return whole

def verify_local(expected_contract_sha256):
    ledger={};raw=read(HERE/"source-contract.json",expected_contract_sha256,ledger);c=json.loads(raw)
    need(c["schema"]=="heptatorch.masked-select1467.native-qualification-contract.v1",
         "qualification source schema")
    actual={p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
    need(actual==set(c["local_inputs"])|{"source-contract.json"},"complete local source census")
    for name,row in c["local_inputs"].items():
        data=read(HERE/name,row["sha256"],ledger)
        need(len(data)==row["bytes"]and stat.S_IMODE((HERE/name).stat().st_mode)==row["mode"],
             "local source complete size and mode")
    need(c["candidate"]==dict(source_sha256=SOURCE,source_contract_sha256=SOURCE_CONTRACT,functions=1467,
         units=28,build_sha256=BUILD,native_sha256=NATIVE),"entire independent candidate identity")
    need(c["cases"]==20640 and c["groups"]==860 and c["cases_per_group"]==24
         and c["successful_reference_cases"]==15540 and c["rejected_reference_cases"]==5100
         and c["batch_success_outputs_max"]==24,"full frozen denominator and independent input grouping")
    need(c["reference_observations_sha256"]==OBS_SHA and c["native_qualification_transferred"]is False
         and c["original_full_reference_unchanged"]is True,"independent fixed-reference contract")
    need(c["reference_exception_to_abi"]=={
         "non_Bool_mask":{"cases":120,"error_type":"RuntimeError","status":7},
         "incompatible_broadcast":{"cases":4980,"error_type":"RuntimeError","status":2}}
         and c["protocol_refusals"]==66 and c["late_failure_transactions"]==8
         and c["protocol_late_failures_included_in_total"]is True
         and c["session_timeout_seconds"]==120 and c["proposed_native_outer_timeout_seconds"]==7200,
         "frozen exception/protocol mapping and original deadlines")
    need(c["output_mutation_observations"]==c["detached_mutation_aliases"]==15540
         and c["input_empty_alias_version_witnesses"]==31080 and c["input_public_references"]==41046
         and c["reference_empty_output_cases"]==7400 and c["all17_fields_for_both_inputs_output_and_aliases"]is True
         and c["descriptor_slots_per_success"]==4 and c["maximum_input_descriptors_per_group"]==48
         and c["maximum_committed_descriptor_bound_per_group"]==144,
         "all original observations and exact bounded descriptor allocation accounting")
    need(c["raw_bool_characterization"]==dict(cases=54,nonBool=30,Bool=24,
         canonical_Bool_old_matches=6,old_mismatches_retained=18,
         reference_expectations_modified=False),"all original raw-Bool cases and known old differences preserved")
    verify_previous_framework(c,ledger)
    return c,ledger
def admit(expected_contract_sha256):
    c,ledger=verify_local(expected_contract_sha256)
    source=json.loads(read(AUTH,AUTH_SHA,ledger));cold=json.loads(read(COLD_AUTH,COLD_AUTH_SHA,ledger))
    for record,job in((source,SOURCE_JOB),(cold,COLD_JOB)):
        need(record["job_id"]==job and len(record["output_pages_raw"])==1,"exact original one-page source/cold authority")
        launched=unwrap(record["launch_raw"])
        need(launched["job"]["id"]==job,"actual original launch identity")
    source_print=authority(source["terminal_raw"],source["output_pages_raw"][0],SOURCE_JOB,SOURCE_STDOUT_BYTES)
    cold_print=authority(cold["terminal_raw"],cold["output_pages_raw"][0],COLD_JOB,COLD_STDOUT_BYTES)
    sr=json.loads(read(SOURCE_REPORT,SOURCE_REPORT_SHA,ledger))
    br=json.loads(read(D/"build.json",BUILD,ledger))
    need(source_print==sr,"complete actual source result emitted by actual job")
    need(sr["status"]=="PASS_MASKED_SELECT160_COMPLETE_SOURCE_ANCESTOR_INVERSES_STRICT_PARSER_PARTITION_ONLY"
         and sr["functions"]==1467 and sr["source_sha256"]==SOURCE and sr["source_contract_sha256"]==SOURCE_CONTRACT
         and sr["source_bytes"]==4786676 and sr["partition_units"]==28 and sr["production_files"]==31
         and sr["source_identity_refusals"]==72 and sr["source_variants"]==36
         and sr["inherited1457_variants"]==40 and sr["inherited1457_identity_refusals"]==80
         and sr["inherited1445_variants"]==20 and sr["inherited1445_identity_refusals"]==40
         and sr["inherited1445_original_refusal_constructions"]==12
         and sr["inherited1445_combined_core_constructions"]==8
         and sr["complete_parser_diagnostic_roundtrips"]==78
         and sr["own_complete_parser_diagnostic_roundtrips"]==37
         and sr["inherited1457_complete_parser_diagnostic_roundtrips"]==41
         and sr["maximum_block_arguments"]==16 and sr["source_inputs"]==249
         and sr["whole1445_inverse"]is True and sr["whole1457_inverse"]is True
         and sr["whole158_inverse"]is True and sr["whole159_inverse"]is True
         and sr["parent_source_sha256"]=="b4f2174954bd943ad3cbede39a5caa516a794eb810dea760a3681712bcfc64c5"
         and sr["unchanged_parent_functions"]==1456 and sr["project_sha256"]==COMPOSE
         and sr["public_entry_unchanged"]is True and sr["HIA_interpreted"]is False
         and sr["compiler_executed"]is False and sr["native_executed"]is False and sr["Torch_executed"]is False,
         "actual complete source, Bool-byte repair, all ancestral source controls and partition evidence")
    cold_summary=json.loads(read(D/"own-controller-report.json",COLD_CONTROLLER_REPORT_SHA,ledger))
    need(cold_print==cold_summary and cold_summary["status"]=="PASS_OWN_MASKED_SELECT1467_COLD_BUILD_ONLY"
         and cold_summary["source_sha256"]==SOURCE and cold_summary["build_sha256"]==BUILD
         and cold_summary["native_sha256"]==NATIVE and cold_summary["native_bytes"]==br["native_bytes"]
         and cold_summary["functions"]==1467 and cold_summary["units"]==28 and cold_summary["tool_processes"]==29
         and cold_summary["Tensor_executed"]is False and cold_summary["objects_reused"]is False,
         "actual full own cold controller result binds this independent image")
    build_print=json.loads(unwrap(cold["output_pages_raw"][0])["stdout"]["text"].splitlines()[0])
    need(all(br[key]==value for key,value in build_print.items()if key!="runtime_qualified")
         and build_print["runtime_qualified"]is False,"actual first builder line and complete build report")
    sc=json.loads(read(Q/"source-contract.json",SOURCE_CONTRACT,ledger))
    need(sc["source_sha256"]==SOURCE and sc["functions"]==1467
         and sc["complete_parent_inverse_required"]is True
         and sc["original_inactive1467_complete_inverse_required"]is True
         and sc["schema"]=="heptatorch.tensor-masked-select160.source-contract.v1",
         "exact complete production contract")
    need({p.relative_to(Q).as_posix()for p in Q.rglob("*")if p.is_file()}==set(sc["local_inputs"])|{"source-contract.json"}
         and len(sc["local_inputs"])+1==31,"exact31 complete production-source file census")
    for name,pin in sc["local_inputs"].items():
        read(Q/name,pin,ledger)
        need(stat.S_IMODE((Q/name).stat().st_mode)==sc["local_modes"][name],"all actual production-source modes")
    candidate=read(D/"runtime.hepta",SOURCE,ledger)
    need(len(candidate)==sc["source_bytes"]==4786676,"complete aggregate length")
    composer=module(Q/"project.py","masked160_exact_source_project",COMPOSE,ledger)
    proof=composer.verify_source(candidate)
    need(proof["source_sha256"]==SOURCE and proof["functions"]==1467 and proof["complete_parent_inverse"]is True
         and proof["parent_source_sha256"]==sc["parent_source_sha256"]
         and proof["complete_previous_dispatcher_alias"]is True and proof["complete_public_entry_unchanged"]is True
         and proof["complete_response_emitter_inverse"]is True
         and proof["changed_parent_functions"]==["command"] and proof["unchanged_parent_functions"]==1456,
         "fresh full source verification and unchanged public transaction entry")
    parent=proof["parent_proof"];common=parent["parent_proof"]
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
    need(binding["functions"]==1467 and binding["objects"]==28 and binding["native_sha256"]==NATIVE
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
    profile=dict(source_sha256=SOURCE,functions=1467,native_sha256=NATIVE,source_contract_sha256=SOURCE_CONTRACT,
      build_sha256=BUILD,independent_cold_builds=1,source_proof=proof,build=binding,source_authority_sha256=AUTH_SHA,cold_authority_sha256=COLD_AUTH_SHA,
      complete_previous_qualification_contract_sha256=PREVIOUS_CONTRACT)
    return profile,ledger,c

def reference_binding(c,ledger):
    rr=json.loads(read(REF/"report.json",REF_REPORT,ledger))
    a=json.loads(read(REF_AUTH_PATH,REF_AUTH,ledger))
    need(a["schema"]=="heptatorch.original-H-authority.v1"and a["job_id"]=="1a26cb02249-10ced-10342"
         and len(a["output_pages_raw"])==1 and unwrap(a["launch_raw"])["job"]["id"]==a["job_id"],
         "exact original external reference authority and launch")
    emitted=authority(a["terminal_raw"],a["output_pages_raw"][0],"1a26cb02249-10ced-10342",7934)
    need(emitted==rr and rr["status"]=="PASS_FIXED_REFERENCE_ONLY" and rr["cases"]==20640
         and rr["cases_sha256"]==CASE_DIGEST and rr["source_contract_sha256"]==REF_CONTRACT,
         "original actual successful reference report and complete output")
    need(rr["counts"]["success"]==15540 and rr["counts"]["rejected"]==5100
         and rr["counts"]["observed"]==20640,"complete real success/refusal populations")
    need(rr["custody"]["installed_before_members"]==rr["custody"]["installed_after_members"]==12567
         and len(rr["custody"]["original_eleven_checks"])==11
         and all(v is True for v in rr["custody"]["original_eleven_checks"].values()),"original11+12567 reference custody")
    rc=json.loads(read(REFQ/"reference-contract.json",REF_CONTRACT,ledger))
    for name,pin in rc["local_inputs"].items():read(REFQ/name,pin,ledger)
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
    recipes=module(HERE/"cases.py","masked160_original_recipes",CASES_SHA,ledger)
    fixed=recipes.rows()
    need(len(fixed)==20640 and recipes.digest(fixed)==CASE_DIGEST and recipes.census(fixed)==rc["matrix"]==rr["matrix"],
         "all original input order and complete finite matrix")
    return dict(report_sha256=REF_REPORT,observations_sha256=OBS_SHA,observations_bytes=OBS_BYTES,
      actual_authority_sha256=REF_AUTH,reference_contract_sha256=REF_CONTRACT,counts=rr["counts"],matrix=rr["matrix"],
      custody=rr["custody"],reference_files=c["reference_files"]),recipes,fixed
def reference_exception(row):
    need(row["status"]=="REJECTED" and row["error_type"]=="RuntimeError"
         and isinstance(row["message"],str),"whole actual masked_select RuntimeError")
    spec=row["spec"]
    need(spec["operation"]=="masked_select" and set(spec)=={"index","operation","category","input","mask","relation"},
         "exact two-input masked_select spec")
    if spec["mask"]["dtype"]!=1:return 7
    left=spec["input"]["shape"];right=spec["mask"]["shape"];rank=max(len(left),len(right))
    left=[1]*(rank-len(left))+left;right=[1]*(rank-len(right))+right
    need(any(a!=b and a!=1 and b!=1 for a,b in zip(left,right)),
         "fixed Bool-mask refusal has an incompatible broadcast dimension")
    return 2

def reference_snapshots(row):
    for pair in (row["before"],row["input_after"]):
        yield pair["input"];yield pair["mask"]
    if row["status"]=="REJECTED":return
    for name in ("output","output_alias_before_mutation","output_after_mutation",
                 "output_alias_after_mutation","output_survivor"):
        yield row[name]
    for name in ("inputs_after_output_mutation","inputs_after_output_release"):
        yield row[name]["input"];yield row[name]["mask"]
    for witness in row["input_version_witnesses"]:
        yield witness["alias_before"];yield witness["alias_after"]
        yield witness["inputs_after"]["input"];yield witness["inputs_after"]["mask"]
    yield row["inputs_after_all_witness_releases"]["input"]
    yield row["inputs_after_all_witness_releases"]["mask"]

def reference_row(row):
    need(type(row)is dict and row["status"]in("SUCCESS","REJECTED"),"exact actual reference row")
    spec=row["spec"]
    need(type(spec)is dict and set(spec)=={"index","operation","category","input","mask","relation"}
         and spec["operation"]=="masked_select" and type(spec["index"])is int and 0<=spec["index"]<20640,
         "complete frozen input specification")
    relation=spec["relation"]
    need(relation in("independent","same_tensor","detached_alias"),"exact original input relation")
    need(row["before"]==row["input_after"] and set(row["before"])=={"input","mask"},
         "both original complete inputs unchanged by selection or refusal")
    identity=row["input_relationship"]
    need(set(identity)=={"same_tensor","same_storage","input_version","mask_version"}
         and type(identity["same_tensor"])is bool and type(identity["same_storage"])is bool,
         "complete observable input relation")
    need(identity["same_tensor"]==(relation=="same_tensor")
         and identity["same_storage"]==(relation!="independent")
         and identity["input_version"]==row["before"]["input"]["version"]
         and identity["mask_version"]==row["before"]["mask"]["version"],
         "actual Tensor/Storage identity and two initial Versions")
    common={"spec","status","before","input_relationship","input_after"}
    if row["status"]=="REJECTED":
        need(set(row)==common|{"error_type","message"},"exact rejected observation schema")
        reference_exception(row)
    else:
        expected_fields=common|{"output","output_relationship","output_alias_before_mutation",
          "output_alias_relationship","fill_returns_same_alias","output_after_mutation",
          "output_alias_after_mutation","inputs_after_output_mutation","release_order",
          "output_survivor","inputs_after_output_release","input_version_witnesses",
          "inputs_after_all_witness_releases"}
        need(set(row)==expected_fields,"every actual result, alias, Version and release observation")
        output=row["output"];alias=row["output_alias_before_mutation"]
        need(row["output_relationship"]==dict(same_tensor_input=False,same_tensor_mask=False,
             same_storage_input=False,same_storage_mask=False),"fresh Tensor and Storage against both inputs")
        need(row["output_alias_relationship"]==dict(same_tensor=False,same_storage=True)
             and row["fill_returns_same_alias"]is True and alias==output,
             "actual detached result alias with identical complete before snapshot")
        need(output["shape"]==[output["numel"]] and output["strides"]==[1]
             and output["storage_offset"]==0 and output["version"]==0
             and output["dtype"]==row["before"]["input"]["dtype"],
             "actual fresh rank1 result including every empty result")
        after=row["output_after_mutation"]
        need(after==row["output_alias_after_mutation"] and after["version"]==output["version"]+1
             and set(after)==set(output),"one actual shared result Version increment")
        for key in output:
            if key not in("version","physical_hex","logical_hex"):
                need(after[key]==output[key],"result mutation retains original metadata "+key)
        need(row["inputs_after_output_mutation"]==row["inputs_after_output_release"]==row["before"],
             "mutation and both output releases leave both complete inputs unchanged")
        need(row["release_order"]==("alias_then_output"if spec["index"]%2 else"output_then_alias")
             and row["output_survivor"]==after,"fixed interleaved release and complete surviving result")
        witnesses=row["input_version_witnesses"]
        need(type(witnesses)is list and len(witnesses)==2,"both independent input Version witnesses")
        previous=row["before"]
        for role,w in zip(("input","mask"),witnesses):
            need(set(w)=={"target","alias_before","alias_after","fill_returns_same_tensor","inputs_after","relationship_after"}
                 and w["target"]==role and w["fill_returns_same_tensor"]is True,
                 "complete ordered original empty-alias witness")
            old=w["alias_before"];new=w["alias_after"]
            need(set(old)==set(new) and old["shape"]==[0] and old["strides"]==[1]
                 and old["numel"]==0 and old["storage_offset"]==0 and old["logical_hex"]==""
                 and old["dtype"]==previous[role]["dtype"]
                 and old["element_width"]==previous[role]["element_width"]
                 and old["storage_bytes"]==previous[role]["storage_bytes"]
                 and old["physical_hex"]==previous[role]["physical_hex"]
                 and old["version"]==previous[role]["version"]
                 and new["version"]==old["version"]+1,"actual empty alias shares target storage and Version")
            for key in old:
                if key!="version":need(new[key]==old[key],"empty fill changes only its Version "+key)
            current=w["inputs_after"]
            need(set(current)=={"input","mask"},"both inputs observed after each Version mutation")
            for observed_role in("input","mask"):
                increment=int(observed_role==role or identity["same_storage"])
                need(current[observed_role]["version"]==previous[observed_role]["version"]+increment,
                     "actual independent or shared input Version increment")
                for key in previous[observed_role]:
                    if key!="version":
                        need(current[observed_role][key]==previous[observed_role][key],
                             "empty witness leaves every other input observation unchanged "+key)
            need(w["relationship_after"]==dict(same_tensor=identity["same_tensor"],same_storage=identity["same_storage"],
                 input_version=current["input"]["version"],mask_version=current["mask"]["version"]),
                 "actual post-mutation input relationship")
            previous=current
        need(row["inputs_after_all_witness_releases"]==previous,
             "all original input state remains after both temporary aliases are released")
    widths={"torch.float32":4,"torch.bool":1,"torch.int64":8,"torch.float64":8,"torch.float16":2,"torch.bfloat16":2}
    fields={"shape","strides","numel","storage_offset","storage_bytes","version","requires_grad","is_leaf","grad_fn",
            "physical_hex","logical_hex","contiguous","channels_last","dtype","element_width","is_view","base_is_none"}
    for cap in reference_snapshots(row):
        need(type(cap)is dict and set(cap)==fields and cap["dtype"]in widths,"every complete17-field snapshot")
        width=widths[cap["dtype"]]
        need(cap["element_width"]==width and cap["storage_offset"]%width==0
             and len(bytes.fromhex(cap["physical_hex"]))==cap["storage_bytes"]
             and len(bytes.fromhex(cap["logical_hex"]))==cap["numel"]*width,
             "complete physical and logical bytes with actual dtype width")
        need(cap["requires_grad"]==0 and cap["is_leaf"]is True and cap["grad_fn"]is None
             and cap["is_view"]is False and cap["base_is_none"]is True,"complete actual detached/noAD identity")

def reference_groups(expected):
    path=REF/"observations.jsonl";before=path.lstat();h=hashlib.sha256();size=0;index=0;group=[]
    errors={};statuses={2:0,7:0}
    with path.open("rb")as stream:
        for raw in stream:
            h.update(raw);size+=len(raw);need(raw.endswith(b"\n"),"complete reference record terminator")
            row=json.loads(raw)
            need(index<len(expected)and row["spec"]==expected[index],"original case exactly once and in original order")
            reference_row(row)
            if row["status"]=="REJECTED":
                errors[row["error_type"]]=errors.get(row["error_type"],0)+1
                statuses[reference_exception(row)]+=1
            group.append(row);index+=1
            if len(group)==24:yield group;group=[]
    need(index==len(expected)==20640 and size==OBS_BYTES and h.hexdigest()==OBS_SHA
         and metadata(before)==metadata(path.lstat()),"complete actual reference count/SHA/stable bytes")
    need(errors=={"RuntimeError":5100}and statuses=={2:4980,7:120},
         "all original incompatible-shape and non-Bool-mask refusals kept separately")
    if group:yield group
def finish_inputs(ledger):
    for path,row in ledger.items():need(file_digest(path,row["sha256"],row["bytes"])==row,"all bound bytes and physical metadata unchanged")
