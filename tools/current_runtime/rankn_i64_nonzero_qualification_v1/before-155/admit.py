#!/usr/bin/env python3
"""Pure source/build/reference admission for the exact1425 native image."""
import hashlib,importlib.util,itertools,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_prod_v1"
REF=B/"rankn-i64-prod-reference-v1"
REFQ=B/"HeptaTorch/tools/current_runtime/rankn_i64_prod_reference_v1"
D=B/"rankn-i64-prod-draft-v1/native-build-v1"
SOURCE="16ac9c87bd63ff7e464b0b56a10d455fa241e8cb5c49cc2ee012d935cf490661"
NATIVE="adf92450f63eb816dcc9122870a5429190fb860e71aa4e9480e81d1532d5c4ce"
BUILD="e62718f7404fe172915d9968c353a91f2a6456c8af373f8c2440f84a95540f9a"
SOURCE_CONTRACT="4313bce6f34eb83bf908de433273c97c559c165ad682b506168509892bdb1974"
COMPOSE="de3276324cfd7246b30ea9cf00a843be511abfb68ab5b3e7f3220a30bbe9aadf"
AUTH=B/"continuation-inputs/rankn-i64-prod1425-source-v1-actual-authority.json"
AUTH_SHA="0104e7319cfe5ec6b52d48ed2e4b6e229173f6c5610d884874f31a3d58d598df"
COLD_AUTH=B/"continuation-inputs/rankn-i64-prod1425-cold-v1-actual-authority.json"
COLD_AUTH_SHA="b124f22584dae83f6ffc470686a95204268fb5f8ba3ba6b870d42288c8bccedb"
SOURCE_REPORT=B/"rankn-i64-prod-draft-v1/source-v1/report.json"
SOURCE_REPORT_SHA="8b331988bc8abb8120812b4334367f71849622e2ca31b07ed285e98542b174f0"
PREVIOUS_CONTRACT="87649f69a4e2e58b57722a88d6a2cb431d0a48b128b3bb715815b1513e5b1d4e"
OBS_SHA="9f019fa965b30395975e883a53c9831f8e7f5ec3faf0e80c41b93d528a168e80"
OBS_BYTES=128575472
REF_REPORT="07cd29de3aa8f3aebe74d1aa0cc5978d45393b21ccd6aa3dd58591bc4dee1272"
REF_AUTH="9ba2e3e5c545baf9ed9c00b67242f73148b9fb9f9cb9234cb151639e6fbbc60c"
REF_CONTRACT="efcfd43c8ca5682f2bd403efe108cc48e7973a46ae46312b7b43ad2ce0b10021"
CASES_SHA="e6c75f76559c1b84da676b2256833f079ac64c5d584804fb283ac36cfbd47414"
CASE_DIGEST="59dd3c2d34fbfcb7b019283869016fb83e856290e1f47ded5a02a529cdc8b2db"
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
    d=json.loads(read(HERE/"prod-successor-derivation.json",c["local_inputs"]["prod-successor-derivation.json"]["sha256"],ledger))
    need(d["schema"]=="heptatorch.prod154.complete-qualification-inverse.v1"
         and d["previous_contract_sha256"]==PREVIOUS_CONTRACT,"exact preceding complete101 observer source")
    previous=json.loads(read(HERE/"before-154/source-contract.json",PREVIOUS_CONTRACT,ledger))
    need(set(d["files"])<=set(previous["local_inputs"]),"derived files have complete actual predecessors")
    for name,row in d["files"].items():
        text=read(HERE/name,row["derived_sha256"],ledger).decode()
        original=read(HERE/row["origin"],row["original_sha256"],ledger)
        restored=text
        for edit in reversed(row["edits"]):
            need(restored.count(edit["after"])==edit["count"],"complete inverse occurrence: "+name)
            restored=restored.replace(edit["after"],edit["before"])
        need(restored.encode()==original,"entire actual preceding module recovered: "+name)
        forward=original.decode()
        for edit in row["edits"]:
            need(forward.count(edit["before"])==edit["count"],"complete forward occurrence: "+name)
            forward=forward.replace(edit["before"],edit["after"])
        need(forward==text,"entire derived module reproduced: "+name)
    prior=HERE.parent/"rankn_i64_argextrema_qualification_v1"
    need(read(prior/"source-contract.json",PREVIOUS_CONTRACT,ledger)==read(HERE/"before-154/source-contract.json",PREVIOUS_CONTRACT,ledger),
         "whole fixed original101 contract")
    for name,row in previous["local_inputs"].items():
        chosen=d["files"][name]["origin"]if name in d["files"]else name
        raw=read(HERE/chosen,row["sha256"],ledger)
        need(raw==read(prior/name,row["sha256"],ledger)and len(raw)==row["bytes"]
             and stat.S_IMODE((HERE/chosen).stat().st_mode)==d["previous_modes"][name]
             and stat.S_IMODE((prior/name).stat().st_mode)==d["previous_modes"][name],
             "entire previous101 source inventory and physical mode: "+name)
    need(len(previous["local_inputs"])==100,"all original101 production/source evidence files")
    original=module(prior/"admit.py","prod154_complete_original153_admission",
        "2f3748740be7f0ff79e4449e758018a7c053a3d350ebda2d1132238fb903538f",ledger)
    prior_contract,prior_ledger=original.verify_local(PREVIOUS_CONTRACT)
    whole=original.verify_previous_framework(prior_contract,prior_ledger)
    for path,row in prior_ledger.items():
        need(path not in ledger or ledger[path]==row,"complete original checker input identity")
        ledger[path]=row
    return whole

def verify_local(expected_contract_sha256):
    ledger={};raw=read(HERE/"source-contract.json",expected_contract_sha256,ledger);c=json.loads(raw)
    need(c["schema"]=="heptatorch.rankn-i64-prod1425.native-qualification-contract.v1","qualification source schema")
    actual={p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
    need(actual==set(c["local_inputs"])|{"source-contract.json"},"complete local source census")
    for name,row in c["local_inputs"].items():
        data=read(HERE/name,row["sha256"],ledger);need(len(data)==row["bytes"],"local source complete size")
    need(c["candidate"]==dict(source_sha256=SOURCE,source_contract_sha256=SOURCE_CONTRACT,functions=1425,
         units=27,build_sha256=BUILD,native_sha256=NATIVE),"entire fixed candidate identity")
    need(c["cases"]==43100 and c["geometries"]==1492 and c["successful_reference_cases"]==29672
         and c["rejected_reference_cases"]==13428 and c["batch_success_outputs_max"]==24,"full frozen denominator")
    need(c["reference_observations_sha256"]==OBS_SHA and c["native_qualification_transferred"]is False,
         "independent fixed-reference contract")
    need(c["reference_exception_to_abi"]=={"IndexError":{"cases":11936,"status":2,"domain":"explicit out-of-range signed axis"},
         "TypeError":{"cases":1492,"status":7,"domain":"whole input with keepdim=True"}}
         and c["protocol_refusals"]==154 and c["late_failure_transactions"]==8
         and c["session_timeout_seconds"]==120 and c["proposed_native_outer_timeout_seconds"]==7200,
         "frozen exception/overload mapping and original deadlines")
    verify_previous_framework(c,ledger)
    return c,ledger
def admit(expected_contract_sha256):
    c,ledger=verify_local(expected_contract_sha256)
    source=json.loads(read(AUTH,AUTH_SHA,ledger));cold=json.loads(read(COLD_AUTH,COLD_AUTH_SHA,ledger))
    for record,job in((source,"1a2699fca70-10ced-dda6"),(cold,"1a269a2451d-10ced-ddf7")):
        need(record["job_id"]==job and len(record["output_pages_raw"])==1,"exact original one-page source/cold authority")
        launched=unwrap(record["launch_raw"])
        need(launched["job"]["id"]==job,"actual original launch identity")
    source_print=authority(source["terminal_raw"],source["output_pages_raw"][0],"1a2699fca70-10ced-dda6",893)
    cold_print=authority(cold["terminal_raw"],cold["output_pages_raw"][0],"1a269a2451d-10ced-ddf7",275)
    sr=json.loads(read(SOURCE_REPORT,SOURCE_REPORT_SHA,ledger))
    br=json.loads(read(D/"build.json",BUILD,ledger))
    need(source_print==sr,"complete actual source result emitted by actual job")
    need(sr["status"]=="PASS_COMPLETE_1425_SOURCE_INVERSE_AND_PARTITION_ONLY" and sr["functions"]==1425
         and sr["source_sha256"]==SOURCE and sr["source_contract_sha256"]==SOURCE_CONTRACT
         and sr["units_planned"]==27 and sr["source_refusals"]==20 and sr["source_variants"]==10
         and sr["all_source_bytes_and_modes_unchanged"]is True
         and sr["parent_source_sha256"]=="7d7526ee525d9b328f3fa4fcc0bbf0877f626875310438cec4cb48c58e6c5910"
         and sr["unchanged_complete_parent_bodies"]==1418 and sr["composer_sha256"]==COMPOSE,
         "actual complete source inverse and partition evidence")
    need(all(br[key]==value for key,value in cold_print.items()),
         "actual cold summary exactly agrees with complete physical report")
    sc=json.loads(read(Q/"source-contract.json",SOURCE_CONTRACT,ledger))
    need(sc["source_sha256"]==SOURCE and sc["functions"]==1425 and sc["complete_parent_inverse"]is True,
         "exact complete production contract")
    for name,pin in sc["local_inputs"].items():read(Q/name,pin,ledger)
    candidate=read(D/"runtime.hepta",SOURCE,ledger)
    need(len(candidate)==sc["source_bytes"]==4631794,"complete aggregate length")
    composer=module(Q/"compose.py","prod154_exact_source_composer",COMPOSE,ledger)
    proof=composer.verify_source(candidate)
    need(proof["source_sha256"]==SOURCE and proof["functions"]==1425 and proof["complete_parent_inverse"]
         and proof["parent_source_sha256"]==sc["parent_source_sha256"]
         and proof["original147_through153_bodies_unchanged"]is True,"fresh full source verification and old domain closure")
    arena_record=json.loads(read(HERE/"arena-source-manifest.json",c["local_inputs"]["arena-source-manifest.json"]["sha256"],ledger))
    original_arena_source=read(arena_record["source"]["path"],arena_record["source"]["sha256"],ledger)
    original1419=composer.recover_parent(candidate)
    need(sha(original1419)=="7d7526ee525d9b328f3fa4fcc0bbf0877f626875310438cec4cb48c58e6c5910"
         and original_arena_source==composer.parent_module().recover_parent(original1419),
         "actual arena parent equals complete1425-to1419-to1409 inverse")
    actual_bodies=composer.functions(candidate);old_bodies=composer.functions(original_arena_source)
    for name,row in arena_record["files"].items():
        captured=read(HERE/row["file"],row["sha256"],ledger)
        need(captured==old_bodies[name]==actual_bodies[name],"whole unchanged actual arena call body "+name)
    proof["complete_descriptor_arena_closure_unchanged"]=dict(functions=len(arena_record["files"]),
        parent_source_sha256=arena_record["source"]["sha256"],actual_source_sha256=SOURCE)
    for path,row in proof["inputs"].items():
        data=read(path,row["sha256"],ledger);need(len(data)==row["bytes"],"every complete transitive source input")
    binder=module(HERE/"build_binding.py","prod154_complete_build",c["local_inputs"]["build_binding.py"]["sha256"],ledger)
    binding=binder.bind_build(D/"build.json",D/"heptatorch")
    need(binding["functions"]==1425 and binding["objects"]==27 and binding["native_sha256"]==NATIVE
         and binding["source_sha256"]==SOURCE and binding["report_sha256"]==BUILD,"full actual linked-image binding")
    need(read(D/"heptatorch",NATIVE,ledger).startswith(b"\x7fELF") and br["native_bytes"]==6000640,"complete actual native ELF")
    for path,row in br["inputs"].items():
        data=read(path,row["sha256"],ledger);need(len(data)==row["bytes"],"all actual compiler inputs unchanged")
    limits={"blocks":2560,"blocks_per_function":256,"functions":256,"instructions":8192,"link_bytes":8388608,
      "object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,
      "stack_path_bytes":8384512,"stack_reserve_bytes":4096}
    need(br["limits"]==limits and br["stack"]["maximum_path_bytes"]==167440
         and br["stack"]["required_stack_bytes"]==171536 and br["stack"]["reserved_helper_and_startup_bytes"]==4096,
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
    profile=dict(source_sha256=SOURCE,functions=1425,native_sha256=NATIVE,source_contract_sha256=SOURCE_CONTRACT,
      build_sha256=BUILD,independent_cold_builds=1,source_proof=proof,build=binding,source_authority_sha256=AUTH_SHA,cold_authority_sha256=COLD_AUTH_SHA,
      complete_previous_qualification_contract_sha256=PREVIOUS_CONTRACT)
    return profile,ledger,c

def reference_binding(c,ledger):
    rr=json.loads(read(REF/"report.json",REF_REPORT,ledger))
    a=json.loads(read(B/"continuation-inputs/rankn-i64-prod-reference-v1-actual-authority.json",REF_AUTH,ledger))
    need(a["schema"]=="heptatorch.original-H-authority.v1"and a["job_id"]=="1a269846c1b-10ced-da96"
         and len(a["output_pages_raw"])==1 and unwrap(a["launch_raw"])["job"]["id"]==a["job_id"],
         "exact original external reference authority and launch")
    emitted=authority(a["terminal_raw"],a["output_pages_raw"][0],"1a269846c1b-10ced-da96",5232)
    need(emitted==rr and rr["status"]=="PASS_FIXED_REFERENCE_ONLY" and rr["cases"]==43100
         and rr["cases_sha256"]==CASE_DIGEST and rr["source_contract_sha256"]==REF_CONTRACT,
         "original actual successful reference report and complete output")
    need(rr["counts"]["success"]==29672 and rr["counts"]["rejected"]==13428
         and rr["counts"]["observed"]==43100,"complete real success/refusal populations")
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
    source_inputs=json.loads(read(REF/"source-input-manifest.json","0d432d7eb6ba8467f5f9851011c24d63c8a49165b9e72039ce154deb6c3bd05f",ledger))
    for path,row in source_inputs.items():
        captured=read(REF/row["snapshot"],row["sha256"],ledger)
        need(len(captured)==row["bytes"] and captured==read(path,row["sha256"],ledger)
             and stat.S_IMODE(Path(path).stat().st_mode)==row["mode"],"complete actual reference source custody")
    capsule=json.loads(read(REF/"reference-capsule/reference-inputs.json","04374b905edfa675bf9cc45b2918999edfbd58845263c5cc60102be587baf86e",ledger))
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
    recipes=module(HERE/"cases.py","prod154_original_recipes",CASES_SHA,ledger)
    fixed=recipes.rows()
    need(len(fixed)==43100 and recipes.digest(fixed)==CASE_DIGEST and recipes.census(fixed)==rc["matrix"]==rr["matrix"],
         "all original input order and complete finite matrix")
    return dict(report_sha256=REF_REPORT,observations_sha256=OBS_SHA,observations_bytes=OBS_BYTES,
      actual_authority_sha256=REF_AUTH,reference_contract_sha256=REF_CONTRACT,counts=rr["counts"],matrix=rr["matrix"],
      custody=rr["custody"],reference_files=c["reference_files"]),recipes,fixed
def reference_groups(expected):
    path=REF/"observations.jsonl";before=path.lstat();h=hashlib.sha256();size=0;index=0;group=[];geometry=None;errors={"IndexError":0,"TypeError":0}
    with path.open("rb") as stream:
        for raw in stream:
            h.update(raw);size+=len(raw);need(raw.endswith(b"\n"),"complete reference record terminator")
            row=json.loads(raw);need(index<len(expected) and row["spec"]==expected[index],"original complete reference case in exact order")
            need(row["status"]in("SUCCESS","REJECTED") and row["before"]==row["input_after"],"original reference status and immutable input")
            if row["status"]=="REJECTED":
                need(row["error_type"]in errors and isinstance(row["message"],str),"original exception type/message")
                spec=row["spec"];dimension=spec["dim"]
                if row["error_type"]=="TypeError":
                    need(spec["operation"]=="prod"and dimension["kind"]=="none"and dimension["value"]is None
                         and spec["keepdim"]is True,"fixed unsupported whole-input keepdim overload")
                else:
                    value=dimension["value"];extent=max(spec["geometry"]["rank"],1)
                    need(dimension["kind"]=="int"and type(value)is int
                         and -(1<<63)<=value<(1<<63)and(value < -extent or value >= extent),
                         "fixed out-of-range signed-axis IndexError")
                errors[row["error_type"]]+=1
            else:need("output"in row and type(row["same_tensor"])is bool and type(row["same_storage"])is bool,"actual result and identities")
            current=row["spec"]["geometry"]["index"]
            if geometry is not None and current!=geometry:
                need(current==geometry+1,"all1492 consecutive geometries");yield group;group=[]
            geometry=current;group.append(row);index+=1
    need(index==len(expected)==43100 and size==OBS_BYTES and h.hexdigest()==OBS_SHA
         and metadata(before)==metadata(path.lstat()),"complete actual reference stream, count, full SHA and stable bytes")
    need(errors=={"IndexError":11936,"TypeError":1492},"all original two-class refusal populations")
    if group:yield group
def finish_inputs(ledger):
    for path,row in ledger.items():need(file_digest(path,row["sha256"],row["bytes"])==row,"all bound bytes and physical metadata unchanged")
