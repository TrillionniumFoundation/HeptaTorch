#!/usr/bin/env python3
"""Read original immutable cold evidence. Never execute HIA, compiler, or remote commands."""
from pathlib import Path
import base64, hashlib, json, sys

ROOT=Path(__file__).resolve().parent
CAPSULE=ROOT/"actual-originals.json"
EXPECTED="b3c5e3d1169d69819c22b0767309d13bd360eb30dadb1f8c717d0efdece2c2ef"
def need(v,m):
    if not v: raise AssertionError(m)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def git(raw): return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def canonical(value): return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
def sdk(item):
    need(not item.get("isError"),"positive SDK")
    texts=[v["text"] for v in item["content"] if v["type"]=="text"]
    need(len(texts)==1,"one original SDK text")
    return json.loads(texts[0])
def pin(raw,row):
    need(len(raw)==row["bytes"] and sha(raw)==row["sha256"],"whole byte/SHA pin")
    if "git_blob_sha1" in row: need(git(raw)==row["git_blob_sha1"],"whole Git blob")
def main():
    raw=CAPSULE.read_bytes()
    need(sha(raw)==EXPECTED,"whole immutable capsule")
    c=json.loads(raw); arow=c["root_standard_authority"]; ar=arow["text"].encode(); pin(ar,arow)
    need(git(ar)==arow["actual_git_blob"],"actual root standard authority object")
    a=json.loads(ar); intent=json.loads(c["exact_intent"]["text"])
    need(git(c["exact_intent"]["text"].encode())==c["exact_intent"]["actual_git_blob"],"original exact intent")
    need(a["request"]==intent["request"],"full exact request")
    need(sha(canonical(a["request"]))==intent["request_canonical_sha256"]=="2ebc916bad61fd7567dcded4aacf6270b7d608e6a729710380ce9afc95097dc8","canonical request")
    q=a["request"]
    need((q["timeout_seconds"],q["cpu_quota_percent"],q["memory_max_bytes"],q["env"],intent["session_timeout_seconds"])==(3600,100,17179869184,{},120),"unchanged resources")
    launch=json.loads(a["launch_raw"]); term=json.loads(a["terminal_raw"])
    need(a["job_id"]==c["job_id"]==launch["job"]["id"]==term["job_id"]=="1a272a4f408-10ced-16093","same original job")
    need(launch["job"]["request_digest"]==c["request_digest"] and not launch["reused"] and launch["job"]["launch_state"]=="launched","original first launch")
    need(term["state"]=="succeeded" and term["exit_code"]==0 and term["output_complete"] and term["output_durable"] and not term["cancelled"] and not term["timed_out"],"actual complete successful terminal")
    need(len(a["output_pages_raw"])==1,"one complete output page")
    page=json.loads(a["output_pages_raw"][0]); need(page["job_id"]==a["job_id"],"page same job")
    streams={}
    for kind in ("stdout","stderr"):
        s=page[kind]; data=s["text"].encode()
        need(s["offset"]==0 and s["next_offset"]==s["size"]==len(data)==term["log_bytes"][kind]["seen"]==term["log_bytes"][kind]["stored"] and s["eof"],"complete "+kind)
        need(data==bytes.fromhex(s["bytes_hex"]) and term["log_synced"][kind] and not term["log_truncated"][kind] and term["log_errors"][kind] is None,"exact hex "+kind)
        streams[kind]=data
    need(len(streams["stdout"])==894 and streams["stderr"]==b"","original streams")
    files={r["path"]:r for r in c["complete_physical_files"]}; need(len(files)==7,"seven whole physical originals")
    infos={}
    for entry in c["independent_file_info_SDK"]:
        f=sdk(entry["sdk"]); path=entry["request"]["path"]
        need(f["path"]==path and f["metadata"]["link_count"]==1 and f["mode"]==f["metadata"]["mode"],"independent single-link file info")
        infos[path]=f
    need(len(infos)==8,"eight independent infos")
    for path,row in files.items():
        data=row["text"].encode();pin(data,row);f=infos[path]
        need(len(data)==f["size"] and sha(data)==f["sha256"] and row["version"]==f["version"],"whole text exact independent version")
    small=sdk(c["original_read_SDK"][0]["sdk"])
    need(not small["truncated"] and len(small["files"])==6,"six complete small original files")
    for row in small["files"]:
        f=files[row["path"]]
        need(row["eof"] and row["text"]==f["text"] and row["version"]==f["version"] and row["size"]==f["bytes"] and row["sha256"]==f["sha256"],"whole small SDK text equality")
    b=sdk(c["original_read_SDK"][1]["sdk"]); data=base64.b64decode(b["data_base64"],validate=True)
    need(b["offset"]==0 and b["next_offset"]==b["size"]==len(data)==64608 and b["eof"] and b["chunk_sha256"]==sha(data),"whole inventory binary chunk")
    need(data==files[b["path"]]["text"].encode() and b["version"]==infos[b["path"]]["version"]==c["original_read_SDK"][1]["request"]["expected_version"],"same pinned inventory version")
    out=q["args"][3].split("/continuation-inputs/")[0]+"/tensor-rankn-adview1542-draft-v1"
    d=out+"/native-build-v1"; s=out+"/source-v1/partition"
    build=json.loads(files[d+"/build.json"]["text"]); report=json.loads(files[d+"/own-controller-report.json"]["text"])
    cfg=json.loads(files[d+"/own-cold-config.json"]["text"]); manifest=json.loads(files[s+"/manifest.json"]["text"])
    admission=json.loads(files[out+"/cold-v1-admission.json"]["text"]); inv=json.loads(files[d+"/controller-input-inventory.json"]["text"])
    expected_raw=c["expected_preflight"]["text"].encode()
    need(git(expected_raw)==c["expected_preflight"]["actual_git_blob"],"whole frozen expected census")
    expected=json.loads(expected_raw)
    pre={row["path"]:{k:row[k] for k in ("bytes","sha256","mode")} for row in expected["files"]}
    need(len(pre)==227 and len(inv)==229,"227 preflight to 229 actual")
    need(set(inv)==set(pre)|{d+"/build.json",d+"/heptatorch"},"exact post-build two additions")
    for path,p in pre.items(): need(inv[path]==p,"unchanged complete preflight row "+path)
    for path,p in inv.items():
        if path in infos:
            f=infos[path];need(p==dict(bytes=f["size"],sha256=f["sha256"],mode=f["mode"]),"same independently read inventory row")
    need(build["source_sha256"]==cfg["candidate"]["sha256"]==manifest["runtime"]["sha256"]==report["source_sha256"]=="329fe04842794bd90747d20506154481533aacf67e4947f9c5953b7591a6a6e1","whole candidate identity")
    need(cfg["candidate"]["bytes"]==report["source_bytes"]==5062247 and build["functions"]==manifest["runtime"]["functions"]==report["functions"]==1542,"source counts")
    need(build["manifest_sha256"]==files[s+"/manifest.json"]["sha256"] and report["build_sha256"]==files[d+"/build.json"]["sha256"],"whole build and manifest binding")
    need(report["configuration_sha256"]==admission["configuration_sha256"]==files[d+"/own-cold-config.json"]["sha256"],"whole configuration binding")
    need(admission["controller_sha256"]==files[d+"/own-cold-controller.py"]["sha256"],"whole controller binding")
    need(admission["free_bytes"]>=admission["minimum_free_bytes"]==17179869184 and admission["no_Tensor_execution"] and admission["no_native_qualification_transferred"],"original free-space and scope")
    need(admission["argv"]==["--manifest",s+"/manifest.json","--source-root",s,"--compiler","/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler","--linker","/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker","--output",d],"exact original builder argv")
    need(len(build["units"])==len(manifest["units"])==build["units_planned"]==report["units"]==30,"30 units")
    need(len(build["processes"])==report["tool_processes"]==31 and len(build["inputs"])==36,"31 processes and 36 builder inputs")
    need([v["name"] for v in build["units"]]==[v["name"] for v in manifest["units"]],"complete unit order")
    need([v["name"] for v in build["processes"]]==[v["name"] for v in build["units"]]+["link"],"complete process order")
    for unit,m,process in zip(build["units"],manifest["units"],build["processes"]):
        need(unit["source_sha256"]==m["sha256"]==process["input_sha256"] and build["inputs"][s+"/"+m["path"]]["sha256"]==m["sha256"],"all 30 complete source objects")
        need(unit["object_sha256"]==process["stdout_sha256"] and unit["object_bytes"]==process["stdout_bytes"],"all 30 object identities")
        need(unit["compiler_exit"]==unit["compiler_stderr_bytes"]==0 and unit["object_bytes"]<=build["limits"]["object_bytes"],"all unit success/size limits")
    for p in build["processes"]:
        need(p["started"] and p["exit_code"]==0 and p["stdout_EOF"] and p["stderr_EOF"] and p["stderr_bytes"]==0 and p["stderr_sha256"]==sha(b""),"all 31 actual success and full EOF")
    for path,p in build["inputs"].items():
        need(inv[path]["bytes"]==p["bytes"] and inv[path]["sha256"]==p["sha256"],"all 36 builder inputs retained")
    elf=infos[d+"/heptatorch"]; link=build["processes"][-1]
    need(elf["size"]==build["native_bytes"]==link["stdout_bytes"]==report["native_bytes"]==6438912 and elf["mode"]==320,"exact whole ELF metadata")
    need(elf["sha256"]==build["native_sha256"]==link["stdout_sha256"]==report["native_sha256"]=="f2652d95b47ea949fa69dfc963c5fa96a6096a217dc0c1c75669bce6e89ce7f8","exact ELF SHA")
    stack=build["stack"];need(stack["maximum_path_bytes"]+stack["reserved_helper_and_startup_bytes"]==stack["required_stack_bytes"]==182112,"complete stack bound")
    need(stack["required_stack_bytes"]<=build["limits"]["stack_bytes"],"stack budget")
    need(build["all_inputs_unchanged"] and build["complete_core_bodies_matched"]==1542 and build["link_exit"]==0 and build["status"]=="PASS_NATIVE_BUILD_ONLY","original complete build predicates")
    for key in ("objects_reused","result_executable_executed","torch_executed","historical_runtime_executed","runtime_qualified","full_pytorch_rewrite_complete"): need(build[key] is False,"unchanged qualification boundary "+key)
    lines=[json.loads(v) for v in streams["stdout"].splitlines()]
    need(len(lines)==2 and lines[1]==report,"two original stdout JSON lines and complete physical own report")
    for k,v in lines[0].items(): need(build[k]==v,"original builder stdout equals full build")
    need(CAPSULE.read_bytes()==raw,"final whole local original reread")
    result=dict(schema="heptatorch.adview1542.cold16093.local-byte-validation.v1",status="PASS_BUILD_EVIDENCE_ONLY",capsule=dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw)),job_id=a["job_id"],whole_physical_files=7,independent_file_infos=8,preflight_inputs=227,final_inventory=229,builder_inputs=36,source_functions=1542,units=30,tool_processes=31,whole_ELF_file_info=dict(bytes=elf["size"],sha256=elf["sha256"],mode=elf["mode"],version=elf["version"]),native_payload_retransmitted=False,stack=stack,stdout_bytes=894,stderr_bytes=0,Tensor_executed=False,Torch_executed=False,native_qualification_transferred=False)
    encoded=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
    target=ROOT/"local-validation-report.json"
    with target.open("xb") as f: f.write(encoded)
    print(encoded.decode(),end="")
if __name__=="__main__":main()
