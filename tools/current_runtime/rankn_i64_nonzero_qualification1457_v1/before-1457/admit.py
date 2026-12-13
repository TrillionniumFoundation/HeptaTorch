#!/usr/bin/env python3
"""Pure whole-source/build/reference admission for the independent nonzero159 image."""
import hashlib,importlib.util,itertools,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_nonzero_v1"
REF=B/"rankn-i64-nonzero-fixed-reference-v1"
REFQ=B/"HeptaTorch/tools/current_runtime/rankn_i64_nonzero_reference_v1"
D=B/"rankn-i64-nonzero159-draft-v1/native-build-v1"
SOURCE="8043877cc15a6e3e9dfe47b2205370722f87e928f206fa658b3631120d2db04d"
NATIVE="5fe7348be109c0f8c54cf5ae6449ec5b1a430211730cdfde4705e642f2dd148e"
BUILD="1221e932a2f152c5b5073c7d211616b1e20d202e3e5c2793f3dbb4dd1dedf395"
SOURCE_CONTRACT="f2351adf1dbbc5ecbfa54555fa4b70ff7ab51eec006ff619b021fee146a7cd09"
COMPOSE="e112ee6112077c233fdae31cfa80fab88adbe50c5cec0e2a6e456f2f44537614"
AUTH=B/"continuation-inputs/nonzero159-source-fc41-original-H-authority-v1.json"
AUTH_SHA="2659519967565d2c00bd0d70c36c97e11379224fff3ccf3360650befcfabecbb"
COLD_AUTH=B/"continuation-inputs/nonzero159-own-cold-fc7f-original-H-authority-v1.json"
COLD_AUTH_SHA="b2e0efcda00f58b69c0647cf6ae55c2e1fbd40f939ff82f145d6e98d772ca728"
SOURCE_REPORT=B/"rankn-i64-nonzero159-draft-v1/source-v1/report.json"
SOURCE_REPORT_SHA="e10ff89f09a72ea4da659328814811ac2af0e2ae8c579fdf36ada8b939b8ecac"
PREVIOUS_CONTRACT="e13c364409c8be62dfc7445bf02bc4419af805f16eb7dd0f370ded15bc428f4d"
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

def verify_previous_framework(c,ledger):
    d=json.loads(read(HERE/"nonzero-successor-derivation.json",c["local_inputs"]["nonzero-successor-derivation.json"]["sha256"],ledger))
    need(d["schema"]=="heptatorch.nonzero159.complete-qualification-inverse.v1"
         and d["previous_contract_sha256"]==PREVIOUS_CONTRACT,"entire actual preceding156 observer source")
    prior=HERE.parent/"rankn_i64_cumprod_qualification_v1"
    previous_raw=read(HERE/"before-159/source-contract.json",PREVIOUS_CONTRACT,ledger)
    need(previous_raw==read(prior/"source-contract.json",PREVIOUS_CONTRACT,ledger),"whole actual preceding contract")
    previous=json.loads(previous_raw)
    need(set(d["files"])<=set(previous["local_inputs"]),"each changed file has a whole predecessor")
    for name,row in d["files"].items():
        text=read(HERE/name,row["derived_sha256"],ledger).decode()
        original=read(HERE/row["origin"],row["original_sha256"],ledger)
        restored=text
        for edit in reversed(row["edits"]):
            need(restored.count(edit["after"])==edit["count"],"complete inverse occurrence: "+name)
            restored=restored.replace(edit["after"],edit["before"])
        need(restored.encode()==original,"entire preceding module recovered: "+name)
        forward=original.decode()
        for edit in row["edits"]:
            need(forward.count(edit["before"])==edit["count"],"complete forward occurrence: "+name)
            forward=forward.replace(edit["before"],edit["after"])
        need(forward==text,"entire derived module reproduced: "+name)
    for name,row in previous["local_inputs"].items():
        chosen=d["files"][name]["origin"]if name in d["files"]else name
        raw=read(HERE/chosen,row["sha256"],ledger)
        need(raw==read(prior/name,row["sha256"],ledger)and len(raw)==row["bytes"]
             and stat.S_IMODE((HERE/chosen).stat().st_mode)==d["previous_modes"][name]
             and stat.S_IMODE((prior/name).stat().st_mode)==d["previous_modes"][name],
             "every original156 source file and complete mode: "+name)
    need(len(previous["local_inputs"])+1==d["previous_complete_files"],"exact preceding file population")
    original=module(prior/"admit.py","nonzero159_complete_original156_admission",
        "7b68ab3bd817cf6daa079e919da669cd3dac9522eda316077be71dfc4702c2d1",ledger)
    prior_contract,prior_ledger=original.verify_local(PREVIOUS_CONTRACT)
    whole=original.verify_previous_framework(prior_contract,prior_ledger)
    for path,row in prior_ledger.items():
        need(path not in ledger or ledger[path]==row,"entire original checker input identity")
        ledger[path]=row
    return whole
def verify_local(expected_contract_sha256):
    ledger={};raw=read(HERE/"source-contract.json",expected_contract_sha256,ledger);c=json.loads(raw)
    need(c["schema"]=="heptatorch.rankn-i64-nonzero159.native-qualification-contract.v1","qualification source schema")
    actual={p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
    need(actual==set(c["local_inputs"])|{"source-contract.json"},"complete local source census")
    for name,row in c["local_inputs"].items():
        data=read(HERE/name,row["sha256"],ledger)
        need(len(data)==row["bytes"] and stat.S_IMODE((HERE/name).stat().st_mode)==c["local_modes"][name],
             "local source complete size and original physical mode")
    need(c["candidate"]==dict(source_sha256=SOURCE,source_contract_sha256=SOURCE_CONTRACT,functions=1451,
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
    """Recover every whole159/1445/1443 layer before the original1437 verifier."""
    bind=lambda path,pin=None:read(path,pin,ledger)
    original1445=project.recover_parent(candidate,bind=bind)
    need(sha(original1445)=="a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08",
         "complete159-to1445 byte inverse")
    p1445=module(B/"HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_copy1445_v1/project.py",
        "nonzero159_actual1445_source","558291721faf16e7a3624dd7f79f44bd96c4aa53406cd263cf456fde1d6d4707",ledger)
    original1443=p1445.recover_parent(original1445,bind=bind)
    need(sha(original1443)=="fc9e8c678e01c83ed104b486931b0ca2ba7dfb0ee5c4e1709171857ced452af0",
         "complete1445-to1443 byte inverse")
    p1443=module(B/"HeptaTorch/tools/current_runtime/rankn_i64_cumextrema_v2/compose.py",
        "nonzero159_actual1443_source","2837a02f90a2c39cc215f18d79b00456e1268eee972a7fb0f91eaaccb3cfa968",ledger)
    original1437=p1443.recover_parent(original1443,bind=bind)
    need(sha(original1437)=="8a70a54369e2e41e2b74ca2ee1965032b0a2eeb89534f17e4114ec65792a20c9",
         "complete1443-to1437 byte inverse")
    p1437=p1443.parent_module(bind=bind);original_proof=p1437.verify_source(original1437)
    need(original_proof["source_sha256"]==sha(original1437)and original_proof["functions"]==1437
         and original_proof["complete_parent_inverse"]is True,"complete original1437 verifier actually executes")
    for path,row in original_proof["inputs"].items():
        data=read(path,row["sha256"],ledger);need(len(data)==row["bytes"],"all original1437 transitive source input bytes")
    return original1437,p1437,dict(complete159_to1445_inverse=True,complete1445_to1443_inverse=True,
        complete1443_to1437_inverse=True,whole_original1437_proof=original_proof,
        native_qualification_transferred=False)

def admit(expected_contract_sha256):
    c,ledger=verify_local(expected_contract_sha256)
    source=json.loads(read(AUTH,AUTH_SHA,ledger));cold=json.loads(read(COLD_AUTH,COLD_AUTH_SHA,ledger))
    for record,job in((source,"1a26bdef71f-10ced-fc41"),(cold,"1a26bf160fc-10ced-fc7f")):
        need(record["job_id"]==job and len(record["output_pages_raw"])==1,"exact original one-page source/cold authority")
        launched=unwrap(record["launch_raw"])
        need(launched["job"]["id"]==job,"actual original launch identity")
    source_print=authority(source["terminal_raw"],source["output_pages_raw"][0],"1a26bdef71f-10ced-fc41",2547)
    cold_print=authority(cold["terminal_raw"],cold["output_pages_raw"][0],"1a26bf160fc-10ced-fc7f",807)
    sr=json.loads(read(SOURCE_REPORT,SOURCE_REPORT_SHA,ledger))
    br=json.loads(read(D/"build.json",BUILD,ledger))
    need(source_print==sr,"complete actual source result emitted by actual job")
    need(sr["status"]=="PASS_NONZERO159_COMPLETE_SOURCE_WHOLE1445_INVERSE_STRICT_PARSER_AND_PARTITION_ONLY"
         and sr["functions"]==1451 and sr["source_sha256"]==SOURCE and sr["source_contract_sha256"]==SOURCE_CONTRACT
         and sr["source_bytes"]==4723265 and sr["partition_units"]==28 and sr["source_identity_refusals"]==40
         and sr["source_variants"]==20 and sr["inherited1445_identity_refusals"]==40
         and sr["inherited1445_variants"]==20 and sr["complete_parser_diagnostic_roundtrips"]==21
         and sr["inherited1445_original_refusal_constructions"]==12 and sr["inherited1445_combined_core_constructions"]==8
         and sr["whole1445_inverse"]is True and sr["maximum_block_arguments"]==16
         and sr["parent_source_sha256"]=="a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08"
         and sr["unchanged_parent_functions"]==1444 and sr["project_sha256"]==COMPOSE
         and sr["native_executed"]is False and sr["compiler_executed"]is False
         and sr["reference_executed"]is False and sr["HIA_interpreted"]is False,
         "actual complete source inverse, all source controls and original partition evidence")
    cold_summary=json.loads(read(D/"own-controller-report.json","652a85ae7329c079030421f90a191e4c8896707fcd0a1e483bc5b475a652abbf",ledger))
    need(cold_print==cold_summary and cold_summary["status"]=="PASS_OWN_NONZERO159_1451_COLD_BUILD_ONLY"
         and cold_summary["source_sha256"]==SOURCE and cold_summary["build_sha256"]==BUILD
         and cold_summary["native_sha256"]==NATIVE and cold_summary["native_bytes"]==br["native_bytes"]
         and cold_summary["functions"]==1451 and cold_summary["units"]==28 and cold_summary["tool_processes"]==29
         and cold_summary["Tensor_executed"]is False and cold_summary["objects_reused"]is False,
         "actual full own cold controller result binds this independent image")
    build_print=json.loads(unwrap(cold["output_pages_raw"][0])["stdout"]["text"].splitlines()[0])
    need(all(br[key]==value for key,value in build_print.items()if key!="runtime_qualified")
         and build_print["runtime_qualified"]is False,"actual first builder line and complete build report")
    sc=json.loads(read(Q/"source-contract.json",SOURCE_CONTRACT,ledger))
    need(sc["source_sha256"]==SOURCE and sc["functions"]==1451 and sc["complete_parent_inverse_required"]is True
         and sc["parent_source_sha256"]=="a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08",
         "exact complete production contract")
    for name,pin in sc["local_inputs"].items():
        read(Q/name,pin,ledger)
        need(stat.S_IMODE((Q/name).stat().st_mode)==sc["local_modes"][name],"complete production source mode")
    candidate=read(D/"runtime.hepta",SOURCE,ledger)
    need(len(candidate)==sc["source_bytes"]==4723265,"complete aggregate length")
    composer=module(Q/"project.py","nonzero159_exact_source_project",COMPOSE,ledger)
    proof=composer.verify_source(candidate,bind=lambda path,pin=None:read(path,pin,ledger))
    need(proof["source_sha256"]==SOURCE and proof["functions"]==1451 and proof["complete_parent_inverse"]
         and proof["parent_source_sha256"]==sc["parent_source_sha256"]
         and proof["unchanged_parent_functions"]==1444 and proof["independent158_dispatch_census_verified"]is True
         and proof["native_qualification_transferred"]is False,"fresh whole159/1445 source verification")
    original1437,p1437,ancestry=recover_original1437(candidate,composer,ledger)
    proof["complete_original1437_ancestry"]=ancestry
    arena_record=json.loads(read(HERE/"arena-source-manifest.json",c["local_inputs"]["arena-source-manifest.json"]["sha256"],ledger))
    original_arena_source=read(arena_record["source"]["path"],arena_record["source"]["sha256"],ledger)
    original1431=p1437.recover_parent(original1437);p1431=p1437.parent_module()
    original1425=p1431.recover_parent(original1431);p1425=p1431.parent_module()
    original1419=p1425.recover_parent(original1425);p1419=p1425.parent_module()
    need(sha(original1431)=="64fc2b62ff5d0057be6b5718b62fc72faad097876ad5f41fcdd6adb34823034a"
         and sha(original1425)=="16ac9c87bd63ff7e464b0b56a10d455fa241e8cb5c49cc2ee012d935cf490661"
         and sha(original1419)=="7d7526ee525d9b328f3fa4fcc0bbf0877f626875310438cec4cb48c58e6c5910"
         and original_arena_source==p1419.recover_parent(original1419),
         "actual arena parent equals complete159-to1445-to1443-to1437-to1431-to1425-to1419-to1409 inverse")
    actual_bodies=composer.functions(candidate);old_bodies=composer.functions(original_arena_source)
    for name,row in arena_record["files"].items():
        captured=read(HERE/row["file"],row["sha256"],ledger)
        need(captured==old_bodies[name]==actual_bodies[name],"whole unchanged actual arena call body "+name)
    proof["complete_descriptor_arena_closure_unchanged"]=dict(functions=len(arena_record["files"]),
        parent_source_sha256=arena_record["source"]["sha256"],actual_source_sha256=SOURCE)
    for path,row in proof["inputs"].items():
        data=read(path,row["sha256"],ledger);need(len(data)==row["bytes"],"every complete transitive source input")
    binder=module(HERE/"build_binding.py","nonzero159_complete_build",c["local_inputs"]["build_binding.py"]["sha256"],ledger)
    binding=binder.bind_build(D/"build.json",D/"heptatorch")
    need(binding["functions"]==1451 and binding["objects"]==28 and binding["native_sha256"]==NATIVE
         and binding["source_sha256"]==SOURCE and binding["report_sha256"]==BUILD,"full actual linked-image binding")
    need(read(D/"heptatorch",NATIVE,ledger).startswith(b"\x7fELF") and br["native_bytes"]==6098944,"complete actual native ELF")
    for path,row in br["inputs"].items():
        data=read(path,row["sha256"],ledger);need(len(data)==row["bytes"],"all actual compiler inputs unchanged")
    limits={"blocks":2560,"blocks_per_function":256,"functions":256,"instructions":8192,"link_bytes":8388608,
      "object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,
      "stack_path_bytes":8384512,"stack_reserve_bytes":4096}
    need(br["limits"]==limits and br["stack"]["maximum_path_bytes"]==171344
         and br["stack"]["required_stack_bytes"]==175440 and br["stack"]["reserved_helper_and_startup_bytes"]==4096,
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
    profile=dict(source_sha256=SOURCE,functions=1451,native_sha256=NATIVE,source_contract_sha256=SOURCE_CONTRACT,
      build_sha256=BUILD,independent_cold_builds=1,source_proof=proof,build=binding,source_authority_sha256=AUTH_SHA,cold_authority_sha256=COLD_AUTH_SHA,
      complete_previous_qualification_contract_sha256=PREVIOUS_CONTRACT)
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
