#!/usr/bin/env python3
"""Read-only exact1457 source/build admission; unchanged complete original operation predicates."""
import hashlib,importlib.util,itertools,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_zero_operations1457_v1"
REF=B/"rankn-i64-nonzero-fixed-reference-v1"
REFQ=B/"HeptaTorch/tools/current_runtime/rankn_i64_nonzero_reference_v1"
D=B/"rankn-i64-zero-operations1457-draft-v1/native-build-v1"
SOURCE="b4f2174954bd943ad3cbede39a5caa516a794eb810dea760a3681712bcfc64c5"
NATIVE="d04effe8f59f6cb36a02b4a285751cf375ff5f267a5fedfb653a862a557b0837"
BUILD="f1045d5380068f985fa8229a47e841608a68aa3d75e0e297da523e7d86d59486"
SOURCE_CONTRACT="9c1198b77467f24695904fd4d6d301838148d5e9f3730501c2d9fb58eaf458e7"
COMPOSE="27a28cf2207734877a3f118349d21c7dbd13113b27aee3168a98f22bd6ec1de4"
AUTH=B/"continuation-inputs/zero1457-source-ffd2-original-H-authority-v1.json"
AUTH_SHA="53e2c38ab335184c5f1905b064715d7b028565c4d97044e961798e17674869ce"
COLD_AUTH=B/"continuation-inputs/zero1457-owncold-10151-original-H-authority-v1.json"
COLD_AUTH_SHA="c3bf6a15b9b52e66cc57d917b4f00bc1f7520576e8c47857be30011a02b19ae7"
SOURCE_REPORT=B/"rankn-i64-zero-operations1457-draft-v1/source-v1/report.json"
SOURCE_REPORT_SHA="b4f0bc8def1e7f0360ea3d896f14b21250080528f022d344680d21a73132068a"
PREVIOUS_CONTRACT="132f3ba491b868b7d1f5730dc299bd007127992eca98d52c15bd367ddc9e5929"
PREVIOUS_ROOT=B/"HeptaTorch/tools/current_runtime/rankn_i64_nonzero_qualification_v1"
PREVIOUS_ADMIT="51ffe98074de2d5ebf2188f399ee9419b8324b05ab7d97b383d6b8ecd265266c"
SOURCE_JOB="1a26c797a3e-10ced-ffd2"
SOURCE_STDOUT_BYTES=3463
COMBINED_COLD_JOB="1a26c87e53c-10ced-10151"
COMBINED_COLD_STDOUT_BYTES=800
COMBINED_COLD_REPORT="5736372fed5d18c0cfd03904c8d35f1d063063d3fa80f923f943ffd56fc5e07e"
COMPONENT="159"
SOURCE_REQUEST=json.loads("{\"args\":[\"-I\",\"-S\",\"-B\",\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-runtime-zero1457-complete-source-v1.py\"],\"cpu_quota_percent\":200,\"cwd\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch\",\"env\":{\"PYTHONDONTWRITEBYTECODE\":\"1\",\"PYTHONHASHSEED\":\"0\"},\"executable\":\"/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/python-base/bin/python3.12\",\"host\":\"ai395\",\"idempotency_key\":\"runtime-validation-zero1457-complete-source-v1\",\"memory_max_bytes\":4294967296,\"timeout_seconds\":600}")
COLD_REQUEST=json.loads("{\"args\":[\"-I\",\"-S\",\"-B\",\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-runtime-zero1457-own-cold-v1.py\"],\"cpu_quota_percent\":100,\"cwd\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch\",\"env\":{},\"executable\":\"/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/python-base/bin/python3.12\",\"host\":\"ai395\",\"idempotency_key\":\"runtime-validation-zero1457-unique-own-cold-v1\",\"memory_max_bytes\":17179869184,\"timeout_seconds\":3600}")
OBS_SHA="9b5b6f1ed9a20b5de212eea02be0b460b1fdc08aeff87f708b9cd77981a755cc"
OBS_BYTES=71662347
REF_REPORT="04596cb8dce07efd25a428c6922bec9a07c0ea27add40f6473e2ce237369a8ba"
REF_AUTH_PATH=B/"continuation-inputs/nonzero159-fixed6756-reference-fcb0-original-H-authority-v1.json"
REF_AUTH="79ab6ed9d94c654b01abdb6ad1f09f02cff5d370679c17a3878a920a211ba0d1"
REF_CONTRACT="150b06b76c98faaff78f79bd79edf4bd775fb18195665b674b8b6bcc856e0068"
CASES_SHA="d61b080ae46b3aefaee646494495982e8067dda8cfdd54ddc2ee0d246d81cd9a"
CASE_DIGEST="afe9e5551e95278779160e75c71315accc323bf4a6d0be0db25cc1857dc840cd"
CENSUS=B/"rankn-i64-nonzero159-observation-census-v1"
CENSUS_REPORT="c79a250bf7ee813cf26f184c57484b1be00ed8f93930aa3c183423fd86b03903"
CENSUS_AUTH_PATH=B/"continuation-inputs/nonzero159-observation-census-fcc4-original-H-authority-v1.json"
CENSUS_AUTH="4f39e909cd6ee82dd1c835fe9b38a2e97f91bd7a8eb7f050ae3599774961dd41"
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

def merge_ledger(target,source):
    for path,row in source.items():
        need(path not in target or target[path]==row,"whole unchanged physical input identity")
        target[path]=row

def previous_module(ledger):
    return module(PREVIOUS_ROOT/"admit.py","combined1457_previous_"+COMPONENT,PREVIOUS_ADMIT,ledger)

def verify_previous_framework(c,ledger):
    d=json.loads(read(HERE/"integrated1457-qualification-derivation.json",
        c["local_inputs"]["integrated1457-qualification-derivation.json"]["sha256"],ledger))
    need(d["schema"]=="heptatorch.zero1457.complete-operation-qualification-inverse.v1"
         and d["previous_contract_sha256"]==PREVIOUS_CONTRACT and d["opcode"]==int(COMPONENT),
         "entire actual preceding operation observer identity")
    previous_raw=read(HERE/"before-1457/source-contract.json",PREVIOUS_CONTRACT,ledger)
    need(previous_raw==read(PREVIOUS_ROOT/"source-contract.json",PREVIOUS_CONTRACT,ledger),
         "whole actual previous contract bytes")
    previous=json.loads(previous_raw)
    need(set(d["files"])<=set(previous["local_inputs"]),"every changed file has a complete physical predecessor")
    for name,row in d["files"].items():
        text=read(HERE/name,row["derived_sha256"],ledger).decode()
        original=read(HERE/row["origin"],row["original_sha256"],ledger)
        restored=text
        for edit in reversed(row["edits"]):
            need(restored.count(edit["after"])==edit["count"],"whole inverse occurrence: "+name)
            restored=restored.replace(edit["after"],edit["before"])
        need(restored.encode()==original,"whole original operation module restored: "+name)
        forward=original.decode()
        for edit in row["edits"]:
            need(forward.count(edit["before"])==edit["count"],"whole forward occurrence: "+name)
            forward=forward.replace(edit["before"],edit["after"])
        need(forward==text,"whole combined operation module reproduced: "+name)
    for name,row in previous["local_inputs"].items():
        chosen=d["files"][name]["origin"]if name in d["files"]else name
        raw=read(HERE/chosen,row["sha256"],ledger)
        need(raw==read(PREVIOUS_ROOT/name,row["sha256"],ledger)and len(raw)==row["bytes"]
             and stat.S_IMODE((HERE/chosen).stat().st_mode)==d["previous_modes"][name]
             and stat.S_IMODE((PREVIOUS_ROOT/name).stat().st_mode)==d["previous_modes"][name],
             "every original operation source byte and physical mode: "+name)
    need(len(previous["local_inputs"])+1==d["previous_complete_files"]==162,
         "complete original operation source population")
    original=previous_module(ledger)
    prior_contract,prior_ledger=original.verify_local(PREVIOUS_CONTRACT)
    whole=original.verify_previous_framework(prior_contract,prior_ledger)
    merge_ledger(ledger,prior_ledger)
    return whole

def verify_local(expected_contract_sha256):
    ledger={};raw=read(HERE/"source-contract.json",expected_contract_sha256,ledger);c=json.loads(raw)
    need(c["schema"]=="heptatorch.rankn-i64-nonzero159-on1457.native-qualification-contract.v1","qualification source schema")
    actual={p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
    need(actual==set(c["local_inputs"])|{"source-contract.json"},"complete local source census")
    for name,row in c["local_inputs"].items():
        data=read(HERE/name,row["sha256"],ledger)
        need(len(data)==row["bytes"] and stat.S_IMODE((HERE/name).stat().st_mode)==c["local_modes"][name],
             "local source complete size and original physical mode")
    need(c["candidate"]==dict(source_sha256=SOURCE,source_contract_sha256=SOURCE_CONTRACT,functions=1457,
         units=28,build_sha256=BUILD,native_sha256=NATIVE),"entire fixed candidate identity")
    need(c["cases"]==6756 and c["geometries"]==6756 and c["successful_reference_cases"]==6756
         and c["rejected_reference_cases"]==0 and c["batch_success_outputs_max"]==24,"full frozen denominator")
    need(c["reference_observations_sha256"]==OBS_SHA and c["native_qualification_transferred"]is False,
         "independent fixed-reference contract")
    need(c["reference_exception_to_abi"]=={} and c["unclassified_reference_exception_hardstop"]is True
         and c["protocol_refusals"]==59 and c["late_failure_transactions"]==8
         and c["late_failures_included_in_protocol_refusals"]is True
         and c["session_timeout_seconds"]==120 and c["proposed_native_outer_timeout_seconds"]==7200,
         "actual no-refusal reference population, exact protocol59 including8 late, original deadlines")
    need(c["opcode"]==159 and c["as_tuple"]is False and c["postresult_mutation_qualified"]is False
         and c["complete_snapshot_fields"]==17 and c["OOM_qualified"]is False,"explicit qualified scope")
    verify_previous_framework(c,ledger)
    return c,ledger
def recover_original1437(candidate,project,ledger):
    need(sha(candidate)==SOURCE,"complete current1457 source identity before original1437 recovery")
    component=project.recover_component(candidate,"159",bind=lambda path,pin=None:read(path,pin,ledger))
    previous=previous_module(ledger)
    need(component==read(previous.D/"runtime.hepta",previous.SOURCE,ledger),
         "complete actual159 component before inherited ancestry")
    old_project=module(previous.Q/"project.py","combined1457_component159_project",previous.COMPOSE,ledger)
    original1437,p1437,ancestry=previous.recover_original1437(component,old_project,ledger)
    return original1437,p1437,dict(complete1457_to159_inverse=True,
        combined_source_sha256=SOURCE,component_source_sha256=previous.SOURCE,original159_ancestry=ancestry)

def admit(expected_contract_sha256):
    c,ledger=verify_local(expected_contract_sha256)
    # Execute every original read-only admission predicate on the exact recovered component.
    # No old native execution or numerical result is used to qualify the new linked image.
    previous=previous_module(ledger)
    previous_profile,previous_ledger,previous_contract=previous.admit(PREVIOUS_CONTRACT)
    merge_ledger(ledger,previous_ledger)
    need(previous_profile["source_contract_sha256"]==previous.SOURCE_CONTRACT
         and previous_profile["source_sha256"]==previous.SOURCE
         and previous_profile["native_sha256"]==previous.NATIVE
         and previous_profile["build_sha256"]==previous.BUILD
         and previous_profile["functions"]==1451,"complete original read-only source/build admission")
    source=json.loads(read(AUTH,AUTH_SHA,ledger));cold=json.loads(read(COLD_AUTH,COLD_AUTH_SHA,ledger))
    for record,job,request in((source,SOURCE_JOB,SOURCE_REQUEST),(cold,COMBINED_COLD_JOB,COLD_REQUEST)):
        need(set(record)=={"schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"}
             and record["schema"]=="heptatorch.original-H-authority.v1"
             and record["job_id"]==job and record["request"]==request
             and len(record["output_pages_raw"])==1,"whole actual source/cold request and raw authority")
        launched=unwrap(record["launch_raw"])
        need(launched["job"]["id"]==job and launched["job"]["launch_state"]=="launched"
             and launched["job"]["host"]==request["host"]
             and launched["job"]["executable"]==request["executable"]
             and launched["job"]["args"]==request["args"]
             and launched["job"]["cwd"]==request["cwd"]
             and launched["job"]["idempotency_key"]==request["idempotency_key"]
             and set(launched["job"]["env_keys"])==set(request["env"]),
             "actual original launch identity and exact approved command")
    source_print=authority(source["terminal_raw"],source["output_pages_raw"][0],SOURCE_JOB,SOURCE_STDOUT_BYTES)
    cold_print=authority(cold["terminal_raw"],cold["output_pages_raw"][0],COMBINED_COLD_JOB,COMBINED_COLD_STDOUT_BYTES)
    sr=json.loads(read(SOURCE_REPORT,SOURCE_REPORT_SHA,ledger))
    br=json.loads(read(D/"build.json",BUILD,ledger))
    need(source_print==sr,"complete actual source report equals every emitted field")
    need(sr["status"]=="PASS_COMBINED158_159_COMPLETE_SOURCE_THREE_WHOLE_INVERSES_STRICT_PARSER_AND_PARTITION_ONLY"
         and sr["functions"]==1457 and sr["source_sha256"]==SOURCE and sr["source_bytes"]==4751736
         and sr["partition_units"]==28 and sr["source_variants"]==40 and sr["source_identity_refusals"]==80
         and sr["inherited1445_variants"]==20 and sr["inherited1445_identity_refusals"]==40
         and sr["inherited1445_original_refusal_constructions"]==12
         and sr["inherited1445_combined_core_constructions"]==8
         and sr["complete_parser_diagnostic_roundtrips"]==41 and sr["maximum_block_arguments"]==16
         and sr["production_files"]==32 and sr["source_inputs"]==212
         and sr["whole1445_inverse"]is True and sr["whole158_inverse"]is True and sr["whole159_inverse"]is True
         and sr["unchanged_parent_functions"]==1444 and sr["all12_component_bodies_unchanged"]is True
         and sr["public_entry_unchanged"]is True,"actual complete source/SSA/partition and every inherited refusal")
    need(all(sr[key]is False for key in("compiler_executed","native_executed","Torch_executed","HIA_interpreted",
         "reference_executed","native_qualification_transferred","combined_output_layout_or_version_qualified",
         "combined_runtime_qualified")),"source-only scope remains explicit")
    cold_summary=json.loads(read(D/"own-controller-report.json",COMBINED_COLD_REPORT,ledger))
    need(cold_print==cold_summary and cold_summary["status"]=="PASS_OWN_ZERO1457_COLD_BUILD_ONLY"
         and cold_summary["source_sha256"]==SOURCE and cold_summary["source_bytes"]==4751736
         and cold_summary["build_sha256"]==BUILD and cold_summary["native_sha256"]==NATIVE
         and cold_summary["native_bytes"]==br["native_bytes"]==6127616
         and cold_summary["functions"]==1457 and cold_summary["units"]==28 and cold_summary["tool_processes"]==29
         and cold_summary["Tensor_executed"]is False and cold_summary["Torch_executed"]is False
         and cold_summary["full_upstream_contract_qualified"]is False and cold_summary["objects_reused"]is False,
         "actual own complete cold result binds this new combined image")
    build_print=json.loads(unwrap(cold["output_pages_raw"][0])["stdout"]["text"].splitlines()[0])
    need(all(br[key]==value for key,value in build_print.items()if key!="runtime_qualified")
         and build_print["runtime_qualified"]is False,"actual first builder line and complete build report")
    sc=json.loads(read(Q/"source-contract.json",SOURCE_CONTRACT,ledger))
    need(sc["schema"]=="heptatorch.rankn-i64-zero-operations1457.source-contract.v1"
         and sc["source_sha256"]==SOURCE and sc["source_bytes"]==4751736 and sc["functions"]==1457
         and sc["parent_source_sha256"]=="a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08"
         and sc["parent_functions"]==1445 and sc["unchanged_parent_functions"]==1444
         and sc["complete_parent_inverse_required"]is True and sc["complete_component158_inverse_required"]is True
         and sc["complete_component159_inverse_required"]is True and sc["all12_component_bodies_unchanged"]is True
         and sc["complete_public_entry_unchanged"]is True and sc["opcodes"]==[158,159]
         and sc["native_qualification_transferred"]is False and sc["combined_runtime_qualified"]is False,
         "exact complete integrated production contract")
    need({p.relative_to(Q).as_posix()for p in Q.rglob("*")if p.is_file()}==set(sc["local_inputs"])|{"source-contract.json"}
         and len(sc["local_inputs"])+1==32,"all32 actual production source files")
    for name,pin in sc["local_inputs"].items():
        read(Q/name,pin,ledger)
        need(stat.S_IMODE((Q/name).stat().st_mode)==sc["local_modes"][name],"all complete production physical modes")
    candidate=read(D/"runtime.hepta",SOURCE,ledger)
    need(len(candidate)==sc["source_bytes"]==4751736,"complete integrated aggregate length")
    composer=module(Q/"project.py","combined1457_exact_source_project_"+COMPONENT,COMPOSE,ledger)
    proof=composer.verify_source(candidate,bind=lambda path,pin=None:read(path,pin,ledger))
    need(proof["source_sha256"]==SOURCE and proof["source_bytes"]==4751736 and proof["functions"]==1457
         and proof["complete_parent_inverse"]is True and proof["complete_component158_inverse"]is True
         and proof["complete_component159_inverse"]is True and proof["all12_component_bodies_unchanged"]is True
         and proof["complete_public_entry_unchanged"]is True and proof["both_previous_command_aliases_complete"]is True
         and proof["parent_source_sha256"]==sc["parent_source_sha256"] and proof["parent_functions"]==1445
         and proof["unchanged_parent_functions"]==1444 and proof["changed_parent_functions"]==["command"]
         and proof["added_functions"]==sc["added_functions"]and len(proof["added_functions"])==12
         and proof["native_qualification_transferred"]is False and proof["combined_runtime_qualified"]is False,
         "fresh three whole source inverses and exact complete original bodies")
    component=composer.recover_component(candidate,COMPONENT,bind=lambda path,pin=None:read(path,pin,ledger))
    need(component==read(previous.D/"runtime.hepta",previous.SOURCE,ledger)
         and sha(component)==sc["component_source_sha256"][COMPONENT]
         and previous.SOURCE_CONTRACT==sc["component_contract_sha256"][COMPONENT],
         "whole recovered operation candidate equals the actual original admitted candidate")
    inherited=dict(previous_profile["source_proof"])
    extra={"complete_descriptor_arena_closure_unchanged"}|{"complete_original1437_ancestry"}
    need(set(inherited)==set(proof["component_proofs"][COMPONENT])|extra,
         "all complete original component proof fields and explicit arena ancestry")
    original_augmentations={key:inherited.pop(key)for key in extra}
    need(inherited==proof["component_proofs"][COMPONENT],
         "every complete original component proof value retained in the combined source")
    arena_record=json.loads(read(HERE/"arena-source-manifest.json",
        c["local_inputs"]["arena-source-manifest.json"]["sha256"],ledger))
    original_arena_source=read(arena_record["source"]["path"],arena_record["source"]["sha256"],ledger)
    actual_bodies=composer.functions(candidate);old_bodies=composer.functions(original_arena_source)
    for name,row in arena_record["files"].items():
        captured=read(HERE/row["file"],row["sha256"],ledger)
        need(captured==old_bodies[name]==actual_bodies[name],"whole unchanged actual arena body "+name)
    proof["complete_descriptor_arena_closure_unchanged"]=dict(functions=len(arena_record["files"]),
        parent_source_sha256=arena_record["source"]["sha256"],actual_source_sha256=SOURCE)
    proof["complete_original_operation_admission"]=dict(qualification_contract_sha256=PREVIOUS_CONTRACT,
        original_admit_sha256=PREVIOUS_ADMIT,original_source_sha256=previous.SOURCE,
        original_source_contract_sha256=previous.SOURCE_CONTRACT,
        complete_original_component_proof_equal=True,all_original_readonly_admission_predicates_executed=True,
        original_extra_source_proofs=original_augmentations,native_qualification_transferred=False)
    for path,row in proof["inputs"].items():
        data=read(path,row["sha256"],ledger);need(len(data)==row["bytes"],"all complete transitive source bytes")
    binder=module(HERE/"build_binding.py","combined1457_complete_build_"+COMPONENT,
        c["local_inputs"]["build_binding.py"]["sha256"],ledger)
    binding=binder.bind_build(D/"build.json",D/"heptatorch")
    need(binding["functions"]==1457 and binding["objects"]==28 and binding["native_sha256"]==NATIVE
         and binding["source_sha256"]==SOURCE and binding["report_sha256"]==BUILD,
         "full actual independent combined linked image")
    need(read(D/"heptatorch",NATIVE,ledger).startswith(b"\x7fELF")and br["native_bytes"]==6127616,
         "whole actual ELF bytes")
    for path,row in br["inputs"].items():
        data=read(path,row["sha256"],ledger);need(len(data)==row["bytes"],"all actual compiler inputs unchanged")
    limits={"blocks":2560,"blocks_per_function":256,"functions":256,"instructions":8192,"link_bytes":8388608,
      "object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,
      "stack_path_bytes":8384512,"stack_reserve_bytes":4096}
    need(br["limits"]==sc["unit_limits"]==sr["fixed_limits"]==limits
         and br["stack"]["maximum_path_bytes"]==171600 and br["stack"]["required_stack_bytes"]==175696
         and br["stack"]["reserved_helper_and_startup_bytes"]==4096,"all original compiler/linker/stack limits")
    for unit in br["units"]:
        name=unit["name"]
        read(D/(name+".hepta"),unit["source_sha256"],ledger)
        read(D/(name+".o"),unit["object_sha256"],ledger)
        need(read(D/(name+".stderr"),ledger=ledger)==b"","complete empty compiler stderr")
    read(D/"manifest.json",br["manifest_sha256"],ledger)
    processes={p["name"]:p for p in br["processes"]}
    read(D/"link.request.bin",processes["link"]["input_sha256"],ledger)
    need(read(D/"link.stderr",ledger=ledger)==b"","complete empty link stderr")
    for role,name in(("compiler","stack-module-compiler"),("linker","stack-linker-session")):
        read(D/"toolchain"/name,br[role+"_sha256"],ledger)
    profile=dict(source_sha256=SOURCE,functions=1457,native_sha256=NATIVE,source_contract_sha256=SOURCE_CONTRACT,
      build_sha256=BUILD,independent_cold_builds=1,source_proof=proof,build=binding,source_authority_sha256=AUTH_SHA,
      cold_authority_sha256=COLD_AUTH_SHA,complete_previous_qualification_contract_sha256=PREVIOUS_CONTRACT,
      previous_native_qualification_transferred=False)
    return profile,ledger,c

def reference_binding(c,ledger):
    rr=json.loads(read(REF/"report.json",REF_REPORT,ledger))
    a=json.loads(read(REF_AUTH_PATH,REF_AUTH,ledger))
    need(a["schema"]=="heptatorch.original-H-authority.v1"and a["job_id"]=="1a26bfb5db6-10ced-fcb0"
         and len(a["output_pages_raw"])==1 and unwrap(a["launch_raw"])["job"]["id"]==a["job_id"],
         "exact original external reference authority and launch")
    emitted=authority(a["terminal_raw"],a["output_pages_raw"][0],"1a26bfb5db6-10ced-fcb0",4042)
    need(emitted==rr and rr["status"]=="PASS_FIXED_REFERENCE_ONLY" and rr["cases"]==6756
         and rr["cases_sha256"]==CASE_DIGEST and rr["source_contract_sha256"]==REF_CONTRACT,
         "original actual successful reference report and complete output")
    need(rr["counts"]["success"]==6756 and rr["counts"]["rejected"]==0
         and rr["counts"]["observed"]==6756,"complete real success/refusal populations")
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
    recipes=module(HERE/"cases.py","nonzero159_original_recipes",CASES_SHA,ledger)
    fixed=recipes.rows()
    need(len(fixed)==6756 and recipes.digest(fixed)==CASE_DIGEST and recipes.census(fixed)==rc["matrix"]==rr["matrix"],
         "all original input order and complete finite matrix")
    measured=observation_census_binding(c,ledger)
    return dict(measured_output_census=measured,report_sha256=REF_REPORT,observations_sha256=OBS_SHA,observations_bytes=OBS_BYTES,
      actual_authority_sha256=REF_AUTH,reference_contract_sha256=REF_CONTRACT,counts=rr["counts"],matrix=rr["matrix"],
      custody=rr["custody"],reference_files=c["reference_files"]),recipes,fixed
def reference_groups(expected):
    path=REF/"observations.jsonl";before=path.lstat();h=hashlib.sha256();size=0;index=0;group=[];geometry=None
    with path.open("rb") as stream:
        for raw in stream:
            h.update(raw);size+=len(raw);need(raw.endswith(b"\n"),"complete reference record terminator")
            row=json.loads(raw);need(index<len(expected) and row["spec"]==expected[index],"original complete reference case in exact order")
            need(row["status"]=="SUCCESS" and row["before"]==row["input_after"],
                 "all6756 actual nonzero successes with unchanged input; any unclassified exception stops")
            need("output"in row and type(row["same_tensor"])is bool and type(row["same_storage"])is bool,
                 "actual result and complete identities")
            current=row["spec"]["geometry"]["index"]
            if geometry is not None and current!=geometry:
                need(current==geometry+1 and len(group)==1,"all6756 consecutive independent geometries")
                yield group;group=[]
            geometry=current;group.append(row);index+=1
    need(index==len(expected)==6756 and size==OBS_BYTES and h.hexdigest()==OBS_SHA
         and metadata(before)==metadata(path.lstat()),"complete actual reference stream, count, full SHA and stable bytes")
    if group:
        need(len(group)==1,"one fixed nonzero case per input geometry")
        yield group
def observation_census_binding(c,ledger):
    raw=read(CENSUS/"report.json",CENSUS_REPORT,ledger);report=json.loads(raw)
    record=json.loads(read(CENSUS_AUTH_PATH,CENSUS_AUTH,ledger))
    need(record["schema"]=="heptatorch.original-H-authority.v1" and record["job_id"]=="1a26bff43b2-10ced-fcc4"
         and len(record["output_pages_raw"])==1 and unwrap(record["launch_raw"])["job"]["id"]==record["job_id"],
         "exact independent whole-observation census authority")
    emitted=authority(record["terminal_raw"],record["output_pages_raw"][0],record["job_id"],404)
    need(emitted["status"]==report["status"]=="PASS_WHOLE_OBSERVATION_CENSUS_ONLY"
         and emitted["report_sha256"]==sha(raw)==CENSUS_REPORT
         and emitted["counts"]==report["counts"]==dict(observed=6756,success=6756,rejected=0,
              by_operation={"nonzero":dict(success=6756,rejected=0)})
         and emitted["cases"]==report["cases"]==6756 and emitted["geometries"]==report["geometries"]==6756
         and emitted["initial_versions"]==report["initial_versions"]=={"0":6756},
         "complete actual census report and emitted identity")
    need(report["all17_fields_checked"]is True and report["all_original_output_values_preserved"]is True
         and report["whole_input_unchanged"]is True and report["numerical_expected_values_recomputed"]is False
         and report["candidate_executed"]is False and report["native_executed"]is False
         and report["HIA_interpreted"]is False and report["Torch_executed"]is False,
         "observed full stream analyzed without candidate or numerical recomputation")
    need(report["bindings"]["observations"]["sha256"]==OBS_SHA
         and report["bindings"]["observations"]["bytes"]==OBS_BYTES
         and report["bindings"]["contract"]["sha256"]==REF_CONTRACT
         and report["bindings"]["reference_report"]["sha256"]==REF_REPORT
         and report["bindings"]["raw_authority"]["sha256"]==REF_AUTH,
         "same whole frozen reference and complete actual authority")
    need(sum(row["cases"]for row in report["measured_output_geometries"])==6756,
         "all observed output geometry classes accounted")
    return dict(report_sha256=CENSUS_REPORT,actual_authority_sha256=CENSUS_AUTH,
        cases=6756,geometries=6756,classes=report["classes"],initial_versions=report["initial_versions"],
        measured_output_geometries=report["measured_output_geometries"],
        candidate_numerical_qualification_transferred=False)

def finish_inputs(ledger):
    for path,row in ledger.items():need(file_digest(path,row["sha256"],row["bytes"])==row,"all bound bytes and physical metadata unchanged")
