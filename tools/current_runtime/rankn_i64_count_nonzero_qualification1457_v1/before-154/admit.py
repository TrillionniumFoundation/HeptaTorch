#!/usr/bin/env python3
"""Pure source/build/reference admission for the exact1419 native image."""
import hashlib,importlib.util,itertools,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_argextrema_v2"
REF=B/"rankn-i64-argextrema-reference-v1"
REFQ=B/"HeptaTorch/tools/current_runtime/rankn_i64_argextrema_reference_v1"
D=B/"rankn-i64-argextrema-draft-v2/native-build-v1"
SOURCE="7d7526ee525d9b328f3fa4fcc0bbf0877f626875310438cec4cb48c58e6c5910"
NATIVE="0ef1f1459f766336205a768b64249b33ec9f0933f9d29eab74fed956272d013e"
BUILD="b41c6b42a76c0a0846445b0e7f569aa32fbe3118fa7b7485ad0c7c186c6cd5d9"
SOURCE_CONTRACT="56729644ae598253e8fe5ea7b438c88a91c03e395fc0316d396c13a1ddac184a"
COMPOSE="61735d27c195874afc53ae5e6def4fdfc55866f55448775e6fd5022e98a500d9"
AUTH=B/"continuation-inputs/rankn-i64-argextrema1419-source-v2-actual-authority.json"
AUTH_SHA="03f49dc1c427d4b9846a42b53c238336a05e42ab176e9f2b7b3f6b386b8ac261"
COLD_AUTH=B/"continuation-inputs/rankn-i64-argextrema1419-cold-v1-actual-authority.json"
COLD_AUTH_SHA="b6fbf8e601e73c034d8162018ea1f69e7a9658b39328e84a881bb7b5e3f9c196"
SOURCE_REPORT=B/"rankn-i64-argextrema-draft-v2/source-v1/report.json"
SOURCE_REPORT_SHA="074462a85fcd0ac3d0c464151c76dd3af743783e90a4177115bbfddb72953cc8"
PREVIOUS_CONTRACT="a66fc0439ca9fbb26eaf0fe9f8ee2c39c2e4ff64d3409c475b2931f1ec486fef"
OBS_SHA="499ceeb2db8647f3c0995b028d076e866f2ae17782fd7e96dd74603551a8da1a"
OBS_BYTES=252411564
REF_REPORT="4daf3dc90c4381268633193eaea4825c8b50893f1c520cd28644598c475844f8"
REF_AUTH="6c4aad44e438bd9433354c7814dbd2390d392be78f2334c43968dd480e0d4475"
REF_CONTRACT="9a8923ff1a33ea1014f59a2c17854e2b051de1e7e0a89d6d14437e422a6f6e78"
CASES_SHA="95521d7ef674c05043289c7fff839cab2e76e2b91010a6c2ca59d5d274e7ba01"
CASE_DIGEST="ba2ccf45b68b5d1d2e77f444decb1cc95f3bcf80c5d47db53dc3d58e194f547a"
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
    d=json.loads(read(HERE/"successor-derivation.json",c["local_inputs"]["successor-derivation.json"]["sha256"],ledger))
    need(d["schema"]=="heptatorch.argextrema153.complete-qualification-inverse.v1"
         and d["previous_contract_sha256"]==PREVIOUS_CONTRACT,"exact preceding complete observer source")
    previous=json.loads(read(HERE/"before-153/source-contract.json",PREVIOUS_CONTRACT,ledger))
    need(set(d["files"])<=set(previous["local_inputs"]),"derived files have actual complete predecessors")
    for name,row in d["files"].items():
        text=read(HERE/name,row["derived_sha256"],ledger).decode()
        original=read(HERE/row["origin"],row["original_sha256"],ledger)
        restored=text
        for edit in reversed(row["edits"]):
            need(restored.count(edit["after"])==edit["count"],"complete inverse occurrence: "+name)
            restored=restored.replace(edit["after"],edit["before"])
        need(restored.encode()==original,"entire actual previous module recovered: "+name)
        forward=original.decode()
        for edit in row["edits"]:
            need(forward.count(edit["before"])==edit["count"],"complete forward occurrence: "+name)
            forward=forward.replace(edit["before"],edit["after"])
        need(forward==text,"entire derived module reproduced: "+name)
    whole={}
    for name,row in previous["local_inputs"].items():
        chosen=d["files"][name]["origin"]if name in d["files"]else name
        raw=read(HERE/chosen,row["sha256"],ledger)
        need(len(raw)==row["bytes"] and stat.S_IMODE((HERE/chosen).stat().st_mode)==d["previous_modes"][name],
             "complete previous87 source inventory and physical mode: "+name)
        whole[name]=raw
    need(len(previous["local_inputs"])==86,"all original87 production/source evidence files")
    return whole

def verify_local(expected_contract_sha256):
    ledger={};raw=read(HERE/"source-contract.json",expected_contract_sha256,ledger);c=json.loads(raw)
    need(c["schema"]=="heptatorch.rankn-i64-argextrema1419.native-qualification-contract.v1","qualification source schema")
    actual={p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
    need(actual==set(c["local_inputs"])|{"source-contract.json"},"complete local source census")
    for name,row in c["local_inputs"].items():
        data=read(HERE/name,row["sha256"],ledger);need(len(data)==row["bytes"],"local source complete size")
    need(c["candidate"]==dict(source_sha256=SOURCE,source_contract_sha256=SOURCE_CONTRACT,functions=1419,
         units=27,build_sha256=BUILD,native_sha256=NATIVE),"entire fixed candidate identity")
    need(c["cases"]==85072 and c["geometries"]==1462 and c["successful_reference_cases"]==56076
         and c["rejected_reference_cases"]==28996 and c["batch_success_outputs_max"]==24,"full frozen denominator")
    need(c["reference_observations_sha256"]==OBS_SHA and c["native_qualification_transferred"]is False,
         "independent fixed-reference contract")
    verify_previous_framework(c,ledger)
    return c,ledger
def admit(expected_contract_sha256):
    c,ledger=verify_local(expected_contract_sha256)
    source=json.loads(read(AUTH,AUTH_SHA,ledger));cold=json.loads(read(COLD_AUTH,COLD_AUTH_SHA,ledger))
    for record,job in((source,"1a269620f22-10ced-d7b2"),(cold,"1a2696302a3-10ced-d7c6")):
        need(record["job_id"]==job and len(record["output_pages_raw"])==1,"exact original one-page source/cold authority")
        launched=unwrap(record["launch_raw"])
        need(launched["job"]["id"]==job,"actual original launch identity")
    source_print=authority(source["terminal_raw"],source["output_pages_raw"][0],"1a269620f22-10ced-d7b2",894)
    cold_print=authority(cold["terminal_raw"],cold["output_pages_raw"][0],"1a2696302a3-10ced-d7c6",275)
    sr=json.loads(read(SOURCE_REPORT,SOURCE_REPORT_SHA,ledger))
    br=json.loads(read(D/"build.json",BUILD,ledger))
    need(source_print==sr,"complete actual source result emitted by actual job")
    need(sr["status"]=="PASS_COMPLETE_1419_SOURCE_INVERSE_AND_PARTITION_ONLY" and sr["functions"]==1419
         and sr["source_sha256"]==SOURCE and sr["source_contract_sha256"]==SOURCE_CONTRACT
         and sr["units_planned"]==27 and sr["source_refusals"]==12 and sr["source_variants"]==6
         and sr["all_source_bytes_and_modes_unchanged"]is True
         and sr["parent_source_sha256"]=="5c43e415e0a83df16c35dadba1f205bb2417db9fdd47d5a9db3d1eda44d73642"
         and sr["unchanged_complete_parent_bodies"]==1408 and sr["composer_sha256"]==COMPOSE,
         "actual complete source inverse and partition evidence")
    need(all(br[key]==value for key,value in cold_print.items()),
         "actual cold summary exactly agrees with complete physical report")
    sc=json.loads(read(Q/"source-contract.json",SOURCE_CONTRACT,ledger))
    need(sc["source_sha256"]==SOURCE and sc["functions"]==1419 and sc["complete_parent_inverse"]is True,
         "exact complete production contract")
    for name,pin in sc["local_inputs"].items():read(Q/name,pin,ledger)
    candidate=read(D/"runtime.hepta",SOURCE,ledger)
    need(len(candidate)==sc["source_bytes"]==4615430,"complete aggregate length")
    composer=module(Q/"compose.py","argextrema153_exact_source_composer",COMPOSE,ledger)
    proof=composer.verify_source(candidate)
    need(proof["source_sha256"]==SOURCE and proof["functions"]==1419 and proof["complete_parent_inverse"]
         and proof["parent_source_sha256"]==sc["parent_source_sha256"]
         and proof["original147_through152_bodies_unchanged"]is True,"fresh full source verification and old domain closure")
    arena_record=json.loads(read(HERE/"arena-source-manifest.json",c["local_inputs"]["arena-source-manifest.json"]["sha256"],ledger))
    original_arena_source=read(arena_record["source"]["path"],arena_record["source"]["sha256"],ledger)
    need(original_arena_source==composer.recover_parent(candidate),"actual arena parent equals entire1419 inverse")
    actual_bodies=composer.functions(candidate);old_bodies=composer.functions(original_arena_source)
    for name,row in arena_record["files"].items():
        captured=read(HERE/row["file"],row["sha256"],ledger)
        need(captured==old_bodies[name]==actual_bodies[name],"whole unchanged actual arena call body "+name)
    proof["complete_descriptor_arena_closure_unchanged"]=dict(functions=len(arena_record["files"]),
        parent_source_sha256=arena_record["source"]["sha256"],actual_source_sha256=SOURCE)
    for path,row in proof["inputs"].items():
        data=read(path,row["sha256"],ledger);need(len(data)==row["bytes"],"every complete transitive source input")
    binder=module(HERE/"build_binding.py","argextrema153_complete_build",c["local_inputs"]["build_binding.py"]["sha256"],ledger)
    binding=binder.bind_build(D/"build.json",D/"heptatorch")
    need(binding["functions"]==1419 and binding["objects"]==27 and binding["native_sha256"]==NATIVE
         and binding["source_sha256"]==SOURCE and binding["report_sha256"]==BUILD,"full actual linked-image binding")
    need(read(D/"heptatorch",NATIVE,ledger).startswith(b"\x7fELF") and br["native_bytes"]==5984256,"complete actual native ELF")
    for path,row in br["inputs"].items():
        data=read(path,row["sha256"],ledger);need(len(data)==row["bytes"],"all actual compiler inputs unchanged")
    limits={"blocks":2560,"blocks_per_function":256,"functions":256,"instructions":8192,"link_bytes":8388608,
      "object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,
      "stack_path_bytes":8384512,"stack_reserve_bytes":4096}
    need(br["limits"]==limits and br["stack"]["maximum_path_bytes"]==166464
         and br["stack"]["required_stack_bytes"]==170560 and br["stack"]["reserved_helper_and_startup_bytes"]==4096,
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
    profile=dict(source_sha256=SOURCE,functions=1419,native_sha256=NATIVE,source_contract_sha256=SOURCE_CONTRACT,
      build_sha256=BUILD,independent_cold_builds=1,source_proof=proof,build=binding,source_authority_sha256=AUTH_SHA,cold_authority_sha256=COLD_AUTH_SHA,
      complete_previous_qualification_contract_sha256=PREVIOUS_CONTRACT)
    return profile,ledger,c

def reference_binding(c,ledger):
    rr=json.loads(read(REF/"report.json",REF_REPORT,ledger))
    a=json.loads(read(REF/"actual-authority-raw-v1.json",REF_AUTH,ledger))
    emitted=authority(a["status_raw"],a["output_raw"],"1a2694da6c0-10ced-d5d9",6819)
    need(emitted==rr and rr["status"]=="PASS_FIXED_REFERENCE_ONLY" and rr["cases"]==85072
         and rr["cases_sha256"]==CASE_DIGEST and rr["source_contract_sha256"]==REF_CONTRACT,
         "original actual successful reference report and complete output")
    need(rr["counts"]["success"]==56076 and rr["counts"]["rejected"]==28996
         and rr["counts"]["observed"]==85072,"complete real success/refusal populations")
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
    source_inputs=json.loads(read(REF/"source-input-manifest.json","6f88742a947fad2a777aa2773164e3d3e0af349b12f8a04b9c151d55efd81ccb",ledger))
    for path,row in source_inputs.items():
        captured=read(REF/row["snapshot"],row["sha256"],ledger)
        need(len(captured)==row["bytes"] and captured==read(path,row["sha256"],ledger)
             and stat.S_IMODE(Path(path).stat().st_mode)==row["mode"],"complete actual reference source custody")
    capsule=json.loads(read(REF/"reference-capsule/reference-inputs.json","536ddb9694a4d1a4cf58b57824f3a5cf87796a6ddac441795134727b4db32bf9",ledger))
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
    recipes=module(HERE/"cases.py","argextrema153_original_recipes",CASES_SHA,ledger)
    fixed=recipes.rows()
    need(len(fixed)==85072 and recipes.digest(fixed)==CASE_DIGEST and recipes.census(fixed)==rc["matrix"]==rr["matrix"],
         "all original input order and complete finite matrix")
    return dict(report_sha256=REF_REPORT,observations_sha256=OBS_SHA,observations_bytes=OBS_BYTES,
      actual_authority_sha256=REF_AUTH,reference_contract_sha256=REF_CONTRACT,counts=rr["counts"],matrix=rr["matrix"],
      custody=rr["custody"],reference_files=c["reference_files"]),recipes,fixed
def reference_groups(expected):
    path=REF/"observations.jsonl";before=path.lstat();h=hashlib.sha256();size=0;index=0;group=[];geometry=None
    with path.open("rb") as stream:
        for raw in stream:
            h.update(raw);size+=len(raw);need(raw.endswith(b"\n"),"complete reference record terminator")
            row=json.loads(raw);need(index<len(expected) and row["spec"]==expected[index],"original complete reference case in exact order")
            need(row["status"]in("SUCCESS","REJECTED") and row["before"]==row["input_after"],"original reference status and immutable input")
            if row["status"]=="REJECTED":
                need(row["error_type"]=="IndexError" and isinstance(row["message"],str),"original exception type/message")
            else:need("output"in row and type(row["same_tensor"])is bool and type(row["same_storage"])is bool,"actual result and identities")
            current=row["spec"]["geometry"]["index"]
            if geometry is not None and current!=geometry:
                need(current==geometry+1,"all1462 consecutive geometries");yield group;group=[]
            geometry=current;group.append(row);index+=1
    need(index==len(expected)==85072 and size==OBS_BYTES and h.hexdigest()==OBS_SHA
         and metadata(before)==metadata(path.lstat()),"complete actual reference stream, count, full SHA and stable bytes")
    if group:yield group
def finish_inputs(ledger):
    for path,row in ledger.items():need(file_digest(path,row["sha256"],row["bytes"])==row,"all bound bytes and physical metadata unchanged")
