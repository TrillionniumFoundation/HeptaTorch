#!/usr/bin/env python3
"""Pure source/build/reference admission for the exact1437 native image."""
import hashlib,importlib.util,itertools,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_cumprod_v1"
REF=B/"rankn-i64-cumprod-fixed-reference-v1"
REFQ=B/"HeptaTorch/tools/current_runtime/rankn_i64_cumprod_reference_v1"
D=B/"rankn-i64-cumprod-draft-v1/native-build-v1"
SOURCE="8a70a54369e2e41e2b74ca2ee1965032b0a2eeb89534f17e4114ec65792a20c9"
NATIVE="7346e758ec26695ebe6f2f25a7b6da536398aa088bad4cef4a0b627067df9d49"
BUILD="d88397db1ade55138e51674bd36032b3af69b247e0dd5d3a1f60be16f94cd70d"
SOURCE_CONTRACT="e132669b26a72a7ec49d1489cafd3ca114531b9e2894f3d125ee58c30778c468"
COMPOSE="d1e0505117707ec24804e81b185cf073e785d0c9c5d134d98ed79ebaebd3777d"
AUTH=B/"rankn-i64-cumprod-draft-v1/source-v1/actual-authority-raw-v1.json"
AUTH_SHA="cc08b5821a59cc57f577a7d129da4dfba8964d5214966c8c838498ec0b26bacb"
COLD_AUTH=B/"rankn-i64-cumprod-draft-v1/native-build-v1/actual-authority-raw-v1.json"
COLD_AUTH_SHA="c33146e7657ad49b8ea735274a7cf58a023b077b34f3954650319d17713bee85"
SOURCE_REPORT=B/"rankn-i64-cumprod-draft-v1/source-v1/report.json"
SOURCE_REPORT_SHA="c5a186d7e5a42e91aedc49318c80135901dc5bf19d97826c78f7e588514d61f3"
PREVIOUS_CONTRACT="1a059a84f6105a6a6861cc7a428ebb23286c92b274e783a592d574b8612dff25"
OBS_SHA="6d0732291b4cd7baebbeafe78196bbcefc1d4c039251f396a9f039b4a4617087"
OBS_BYTES=124717557
REF_REPORT="af01fb78f355541be056a3ec58f4413ec60d3e124698d9fd8dc7823beea3218d"
REF_AUTH="4bce3b6ddca78b51658a8ab0e80a83b44e8354a54d27275ea414c5ff28f1ba9f"
REF_CONTRACT="59eb29e29d486ca177c0d805b81ce75e46d030d4f0e9a0408643b36ac648b92c"
CASES_SHA="36ce1aef2c419e5fa9d35414846239d2808bb1c03789ac379245e95d8945e820"
CASE_DIGEST="478214f1c42265269c755f244bfdd05690ce846808f9a666951a38f376ae3244"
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
    d=json.loads(read(HERE/"cumprod-successor-derivation.json",c["local_inputs"]["cumprod-successor-derivation.json"]["sha256"],ledger))
    need(d["schema"]=="heptatorch.cumprod156.complete-qualification-inverse.v1"
         and d["previous_contract_sha256"]==PREVIOUS_CONTRACT,"entire actual preceding155 observer source")
    prior=HERE.parent/"rankn_i64_cumsum_qualification_v1"
    previous_raw=read(HERE/"before-156/source-contract.json",PREVIOUS_CONTRACT,ledger)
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
             "every original155 source file and complete mode: "+name)
    need(len(previous["local_inputs"])+1==d["previous_complete_files"],"exact preceding file population")
    original=module(prior/"admit.py","cumprod156_complete_original155_admission",
        "61be420b2c0e02faddf4422e4d1cfdd974ee358fe3a71b2024edd34bde44fd1a",ledger)
    prior_contract,prior_ledger=original.verify_local(PREVIOUS_CONTRACT)
    whole=original.verify_previous_framework(prior_contract,prior_ledger)
    for path,row in prior_ledger.items():
        need(path not in ledger or ledger[path]==row,"entire original checker input identity")
        ledger[path]=row
    return whole

def verify_local(expected_contract_sha256):
    ledger={};raw=read(HERE/"source-contract.json",expected_contract_sha256,ledger);c=json.loads(raw)
    need(c["schema"]=="heptatorch.rankn-i64-cumprod1437.native-qualification-contract.v1","qualification source schema")
    actual={p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
    need(actual==set(c["local_inputs"])|{"source-contract.json"},"complete local source census")
    for name,row in c["local_inputs"].items():
        data=read(HERE/name,row["sha256"],ledger);need(len(data)==row["bytes"],"local source complete size")
    need(c["candidate"]==dict(source_sha256=SOURCE,source_contract_sha256=SOURCE_CONTRACT,functions=1437,
         units=27,build_sha256=BUILD,native_sha256=NATIVE),"entire fixed candidate identity")
    need(c["cases"]==21422 and c["geometries"]==1666 and c["successful_reference_cases"]==14758
         and c["rejected_reference_cases"]==6664 and c["batch_success_outputs_max"]==24,"full frozen denominator")
    need(c["reference_observations_sha256"]==OBS_SHA and c["native_qualification_transferred"]is False,
         "independent fixed-reference contract")
    need(c["reference_exception_to_abi"]=={"IndexError":{"cases":6664,"status":2,"domain":"explicit out-of-range signed axis"}}
         and c["protocol_refusals"]==140 and c["late_failure_transactions"]==8
         and c["session_timeout_seconds"]==120 and c["proposed_native_outer_timeout_seconds"]==7200,
         "frozen exception/overload mapping and original deadlines")
    verify_previous_framework(c,ledger)
    return c,ledger
def admit(expected_contract_sha256):
    c,ledger=verify_local(expected_contract_sha256)
    source=json.loads(read(AUTH,AUTH_SHA,ledger));cold=json.loads(read(COLD_AUTH,COLD_AUTH_SHA,ledger))
    for record,job in((source,"1a26a131c7e-10ced-e8ea"),(cold,"1a26a2ad9dd-10ced-eb3d")):
        need(record["job_id"]==job and len(record["output_pages_raw"])==1,"exact original one-page source/cold authority")
        launched=unwrap(record["launch_raw"])
        need(launched["job"]["id"]==job,"actual original launch identity")
    source_print=authority(source["terminal_raw"],source["output_pages_raw"][0],"1a26a131c7e-10ced-e8ea",893)
    cold_print=authority(cold["terminal_raw"],cold["output_pages_raw"][0],"1a26a2ad9dd-10ced-eb3d",803)
    sr=json.loads(read(SOURCE_REPORT,SOURCE_REPORT_SHA,ledger))
    br=json.loads(read(D/"build.json",BUILD,ledger))
    need(source_print==sr,"complete actual source result emitted by actual job")
    need(sr["status"]=="PASS_COMPLETE_1437_SOURCE_INVERSE_AND_PARTITION_ONLY" and sr["functions"]==1437
         and sr["source_sha256"]==SOURCE and sr["source_contract_sha256"]==SOURCE_CONTRACT
         and sr["units_planned"]==27 and sr["source_refusals"]==20 and sr["source_variants"]==10
         and sr["all_source_bytes_and_modes_unchanged"]is True
         and sr["parent_source_sha256"]=="64fc2b62ff5d0057be6b5718b62fc72faad097876ad5f41fcdd6adb34823034a"
         and sr["unchanged_complete_parent_bodies"]==1430 and sr["composer_sha256"]==COMPOSE,
         "actual complete source inverse and partition evidence")
    cold_summary=json.loads(read(D/"own-controller-report.json","05d18e81ce6c331ba83621e71f3cf9668f3c4904e3e9eb3299682860c5e0b8f9",ledger))
    need(cold_print==cold_summary and cold_summary["status"]=="PASS_OWN_CUMPROD1437_COLD_BUILD_ONLY"
         and cold_summary["source_sha256"]==SOURCE and cold_summary["build_sha256"]==BUILD
         and cold_summary["native_sha256"]==NATIVE and cold_summary["native_bytes"]==br["native_bytes"]
         and cold_summary["functions"]==1437 and cold_summary["units"]==27 and cold_summary["tool_processes"]==28
         and cold_summary["Tensor_executed"]is False and cold_summary["objects_reused"]is False,
         "actual full own cold controller result binds this independent image")
    build_print=json.loads(unwrap(cold["output_pages_raw"][0])["stdout"]["text"].splitlines()[0])
    need(all(br[key]==value for key,value in build_print.items()if key!="runtime_qualified")
         and build_print["runtime_qualified"]is False,"actual first builder line and complete build report")
    sc=json.loads(read(Q/"source-contract.json",SOURCE_CONTRACT,ledger))
    need(sc["source_sha256"]==SOURCE and sc["functions"]==1437 and sc["complete_parent_inverse"]is True,
         "exact complete production contract")
    for name,pin in sc["local_inputs"].items():read(Q/name,pin,ledger)
    candidate=read(D/"runtime.hepta",SOURCE,ledger)
    need(len(candidate)==sc["source_bytes"]==4668751,"complete aggregate length")
    composer=module(Q/"compose.py","cumprod156_exact_source_composer",COMPOSE,ledger)
    proof=composer.verify_source(candidate)
    need(proof["source_sha256"]==SOURCE and proof["functions"]==1437 and proof["complete_parent_inverse"]
         and proof["parent_source_sha256"]==sc["parent_source_sha256"]
         and proof["original147_through155_bodies_unchanged"]is True,"fresh full source verification and old domain closure")
    arena_record=json.loads(read(HERE/"arena-source-manifest.json",c["local_inputs"]["arena-source-manifest.json"]["sha256"],ledger))
    original_arena_source=read(arena_record["source"]["path"],arena_record["source"]["sha256"],ledger)
    original1431=composer.recover_parent(candidate);p1431=composer.parent_module()
    original1425=p1431.recover_parent(original1431);p1425=p1431.parent_module()
    original1419=p1425.recover_parent(original1425);p1419=p1425.parent_module()
    need(sha(original1431)=="64fc2b62ff5d0057be6b5718b62fc72faad097876ad5f41fcdd6adb34823034a"
         and sha(original1425)=="16ac9c87bd63ff7e464b0b56a10d455fa241e8cb5c49cc2ee012d935cf490661"
         and sha(original1419)=="7d7526ee525d9b328f3fa4fcc0bbf0877f626875310438cec4cb48c58e6c5910"
         and original_arena_source==p1419.recover_parent(original1419),
         "actual arena parent equals complete1437-to1431-to1425-to1419-to1409 inverse")
    actual_bodies=composer.functions(candidate);old_bodies=composer.functions(original_arena_source)
    for name,row in arena_record["files"].items():
        captured=read(HERE/row["file"],row["sha256"],ledger)
        need(captured==old_bodies[name]==actual_bodies[name],"whole unchanged actual arena call body "+name)
    proof["complete_descriptor_arena_closure_unchanged"]=dict(functions=len(arena_record["files"]),
        parent_source_sha256=arena_record["source"]["sha256"],actual_source_sha256=SOURCE)
    for path,row in proof["inputs"].items():
        data=read(path,row["sha256"],ledger);need(len(data)==row["bytes"],"every complete transitive source input")
    binder=module(HERE/"build_binding.py","cumprod156_complete_build",c["local_inputs"]["build_binding.py"]["sha256"],ledger)
    binding=binder.bind_build(D/"build.json",D/"heptatorch")
    need(binding["functions"]==1437 and binding["objects"]==27 and binding["native_sha256"]==NATIVE
         and binding["source_sha256"]==SOURCE and binding["report_sha256"]==BUILD,"full actual linked-image binding")
    need(read(D/"heptatorch",NATIVE,ledger).startswith(b"\x7fELF") and br["native_bytes"]==6041600,"complete actual native ELF")
    for path,row in br["inputs"].items():
        data=read(path,row["sha256"],ledger);need(len(data)==row["bytes"],"all actual compiler inputs unchanged")
    limits={"blocks":2560,"blocks_per_function":256,"functions":256,"instructions":8192,"link_bytes":8388608,
      "object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,
      "stack_path_bytes":8384512,"stack_reserve_bytes":4096}
    need(br["limits"]==limits and br["stack"]["maximum_path_bytes"]==169392
         and br["stack"]["required_stack_bytes"]==173488 and br["stack"]["reserved_helper_and_startup_bytes"]==4096,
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
    profile=dict(source_sha256=SOURCE,functions=1437,native_sha256=NATIVE,source_contract_sha256=SOURCE_CONTRACT,
      build_sha256=BUILD,independent_cold_builds=1,source_proof=proof,build=binding,source_authority_sha256=AUTH_SHA,cold_authority_sha256=COLD_AUTH_SHA,
      complete_previous_qualification_contract_sha256=PREVIOUS_CONTRACT)
    return profile,ledger,c

def reference_binding(c,ledger):
    rr=json.loads(read(REF/"report.json",REF_REPORT,ledger))
    a=json.loads(read(REF/"actual-authority-raw-v1.json",REF_AUTH,ledger))
    need(a["schema"]=="heptatorch.original-H-authority.v1"and a["job_id"]=="1a26a0a9e0d-10ced-e7f6"
         and len(a["output_pages_raw"])==1 and unwrap(a["launch_raw"])["job"]["id"]==a["job_id"],
         "exact original external reference authority and launch")
    emitted=authority(a["terminal_raw"],a["output_pages_raw"][0],"1a26a0a9e0d-10ced-e7f6",4529)
    need(emitted==rr and rr["status"]=="PASS_FIXED_REFERENCE_ONLY" and rr["cases"]==21422
         and rr["cases_sha256"]==CASE_DIGEST and rr["source_contract_sha256"]==REF_CONTRACT,
         "original actual successful reference report and complete output")
    need(rr["counts"]["success"]==14758 and rr["counts"]["rejected"]==6664
         and rr["counts"]["observed"]==21422,"complete real success/refusal populations")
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
    recipes=module(HERE/"cases.py","cumprod156_original_recipes",CASES_SHA,ledger)
    fixed=recipes.rows()
    need(len(fixed)==21422 and recipes.digest(fixed)==CASE_DIGEST and recipes.census(fixed)==rc["matrix"]==rr["matrix"],
         "all original input order and complete finite matrix")
    return dict(report_sha256=REF_REPORT,observations_sha256=OBS_SHA,observations_bytes=OBS_BYTES,
      actual_authority_sha256=REF_AUTH,reference_contract_sha256=REF_CONTRACT,counts=rr["counts"],matrix=rr["matrix"],
      custody=rr["custody"],reference_files=c["reference_files"]),recipes,fixed
def reference_groups(expected):
    path=REF/"observations.jsonl";before=path.lstat();h=hashlib.sha256();size=0;index=0;group=[];geometry=None;errors={"IndexError":0}
    with path.open("rb") as stream:
        for raw in stream:
            h.update(raw);size+=len(raw);need(raw.endswith(b"\n"),"complete reference record terminator")
            row=json.loads(raw);need(index<len(expected) and row["spec"]==expected[index],"original complete reference case in exact order")
            need(row["status"]in("SUCCESS","REJECTED") and row["before"]==row["input_after"],"original reference status and immutable input")
            if row["status"]=="REJECTED":
                need(row["error_type"]=="IndexError" and isinstance(row["message"],str),"original exception type/message")
                spec=row["spec"];dimension=spec["dim"];value=dimension["value"];extent=max(spec["geometry"]["rank"],1)
                need(spec["operation"]=="cumprod" and "keepdim"not in spec
                     and dimension["kind"]=="int" and type(value)is int
                     and -(1<<63)<=value<(1<<63) and(value < -extent or value >= extent),
                     "fixed required out-of-range signed-axis IndexError")
                errors[row["error_type"]]+=1
            else:need("output"in row and type(row["same_tensor"])is bool and type(row["same_storage"])is bool,"actual result and identities")
            current=row["spec"]["geometry"]["index"]
            if geometry is not None and current!=geometry:
                need(current==geometry+1,"all1666 consecutive geometries");yield group;group=[]
            geometry=current;group.append(row);index+=1
    need(index==len(expected)==21422 and size==OBS_BYTES and h.hexdigest()==OBS_SHA
         and metadata(before)==metadata(path.lstat()),"complete actual reference stream, count, full SHA and stable bytes")
    need(errors=={"IndexError":6664},"all original required-axis refusal population")
    if group:yield group
def finish_inputs(ledger):
    for path,row in ledger.items():need(file_digest(path,row["sha256"],row["bytes"])==row,"all bound bytes and physical metadata unchanged")
