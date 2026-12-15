#!/usr/bin/env python3
"""Read-only custody audit of original diagonal native264 and pure264 evidence."""
import argparse, ast, hashlib, json, pathlib, stat, tarfile

ROOT = "/tmp/heptatorch_diagonal_successor_v941/"
COUNTS = dict(recipes=132, lifecycles=264, frames=4788, owners=7464,
              snapshots=2112, fields=35904)
PINS = {
 "native-original.tar.xz": (1533920,"fffd670bb93a7ce7b98efd122574554b8f267b3b8167c089d492a465d6d3047e","fa6e45f18c99f7678bc4a8da54bad92655b65e64"),
 "native-complete-manifest.original.json": (1526758,"470a255cec78f2bc95e25cdaa74f5c9a75914570a113daecd447fb30cbdd200c","c5bc47a2673136aa6247a999b3e6056382475e19"),
 "pure-original.tar.xz": (1119092,"8484fc45d4abc52d61903c4f0bb58daa875a818d8704d450d736e7d99896acdf","857efe11abd306e623cfc3937b9326772908736a"),
 "pure-complete-manifest.original.json": (42657,"eefe3836b436b32fc15189a7e4a376c5c120a90ed83a51bd3b7b1b5e082b2edd","0fa1c9ad05ba0daf7beae8f9a081caf21c501070"),
 "freezer-report.original.json": (124561,"6a859a5e6362bb5986f23e4ab390195cf0bb79b16fac487d35493add96a35c6e","f3511b6807c84c7406f86e2686ada4ddf35e9e14"),
 "native-authority.original.json": (122645,"6057aee04a2affe6fcdf6bb0376cacf05b57ab35c2afc946e24c4e35a26fb9bc","afde754df13c1418ed9748d196e3c56e0c3c01a4"),
 "pure-authority.original.json": (10645,"dfec1e667fc860774434989278c5f70eaeae1fce68861553a20222764e7e3a6a","e5027dc114c0baeeff154a3dbc2cbce6aeb90632"),
 "cold-report.original.json": (67843,"6fc97c4bb775ab04c6955d46ca836b3c31dec052ea033845045cf3c59a506859","8488195ba958946077c5f97ab747381c218b2657"),
 "build.original.json": (79976,"b1793663a96321c691396cca8278c599d0e860559f499d9ffff3d96dc83046bb","76f187e1851cfff6eb9569dea7ddee734666febb"),
}
def identity(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def check_pin(b, p):
    got=identity(b)
    assert tuple(got[k] for k in ("bytes","sha256","git_blob_sha1"))==tuple(p)
    return got
def no_dupes(pairs):
    d={}
    for k,v in pairs:
        assert k not in d,("duplicate key",k)
        d[k]=v
    return d
def parse(b):
    return json.loads(b,object_pairs_hook=no_dupes)
def read_sdk(sdk):
    assert sdk.get("isError") is False
    assert len(sdk["content"])==1 and sdk["content"][0]["type"]=="text"
    return parse(sdk["content"][0]["text"])
def check_h(a, job, key, stdout_size, original_process):
    req=a["request"];first=read_sdk(a["first"])
    j=first["job"]
    assert j["id"]==job and j["host"]==req["host"]=="desktop"
    assert j["idempotency_key"]==req["idempotency_key"]==key
    assert j["executable"]==req["executable"]=="/usr/bin/python3"
    assert j["args"]==req["args"] and j["cwd"]==req["cwd"]
    assert req["env"]=={} and j["env_keys"]==[]
    assert req["timeout_seconds"]==3600 and req["cpu_quota_percent"]==100
    assert req["memory_max_bytes"]==4294967296
    assert first["reused"] is False and first["launch"]["ok"] is True
    assert j["launch_state"]=="launched" and j["launch_error"] is None
    end=read_sdk(a["statuses"][-1])
    assert end["job_id"]==job and end["state"]=="succeeded" and end["exit_code"]==0
    for k in ("cancelled","timed_out"): assert end[k] is False
    for k in ("output_complete","output_durable","terminal_publication_confirmed"):
        assert end[k] is True
    joined={"stdout":bytearray(),"stderr":bytearray()};sizes={"stdout":0,"stderr":0}
    for sdk in a["reads"]:
        r=read_sdk(sdk);assert r["job_id"]==job
        for stream in joined:
            v=r[stream];raw=bytes.fromhex(v["bytes_hex"])
            assert raw.decode("utf-8")==v["text"]
            assert v["offset"]==len(joined[stream])
            assert v["next_offset"]==v["offset"]+len(raw)
            assert v["size"]>=v["next_offset"] and v["size"]>=sizes[stream]
            sizes[stream]=v["size"];joined[stream].extend(raw)
    for stream,n in (("stdout",stdout_size),("stderr",0)):
        final=read_sdk(a["reads"][-1])[stream]
        assert len(joined[stream])==sizes[stream]==n
        assert final["eof"] is True and final["next_offset"]==n
        assert end["log_bytes"][stream]=={"seen":n,"stored":n}
        assert end["log_synced"][stream] is True
        assert end["log_truncated"][stream] is False and end["log_errors"][stream] is None
    last=parse(bytes(joined["stdout"]).splitlines()[-1])
    assert last["process"]==original_process
    return dict(job_id=job,stdout=identity(bytes(joined["stdout"])),
                stderr=identity(bytes(joined["stderr"])),pages=len(a["reads"]),terminal=end)
def archive(path, manifest, expected_count, expected_bytes):
    assert manifest["files"]==expected_count and manifest["bytes"]==expected_bytes
    assert manifest["original_files_unchanged"] is True
    assert manifest["whole_archive_member_reread"] is True
    check_pin(path.read_bytes(),[manifest["archive"][k] for k in ("bytes","sha256","git_blob_sha1")])
    rows={};kept={}
    with tarfile.open(path,"r:xz") as tar:
        for m in tar:
            p=pathlib.PurePosixPath(m.name)
            assert not p.is_absolute() and all(x not in ("",".","..") for x in p.parts)
            assert m.isfile() and not m.issym() and not m.islnk()
            assert m.name not in rows and m.name in manifest["members"]
            expected=manifest["members"][m.name]
            assert m.mode==expected["mode"]==0o600
            b=tar.extractfile(m).read()
            got=check_pin(b,[expected[k] for k in ("bytes","sha256","git_blob_sha1")])
            physical=expected["physical"]
            assert len(physical)==7 and all(type(x) is int for x in physical)
            assert physical[2]==len(b) and stat.S_ISREG(physical[3])
            assert stat.S_IMODE(physical[3])==m.mode and physical[6]==1
            rows[m.name]=dict(got,mode=m.mode,physical=physical)
            if m.name.startswith("execution-source/") or m.name in (
                "native/report.json","native/records.json",
                "process/runner.json","process/runner.stdout","process/runner.stderr"):
                kept[m.name]=b
    assert set(rows)==set(manifest["members"])
    assert len(rows)==expected_count and sum(r["bytes"] for r in rows.values())==expected_bytes
    process=manifest["original_process"]
    assert parse(kept["process/runner.json"])==process
    assert process["exit_code"]==0 and process["started"] is True
    assert process["cleanup_errors"]==[] and process["running_descendants_after_cleanup"]==[]
    assert process["forced_cleanup"] is False and process["terminated_process_groups"]==[]
    for stream in ("stdout","stderr"):
        b=kept["process/runner."+stream]
        assert process[stream+"_bytes"]==len(b) and process[stream+"_sha256"]==hashlib.sha256(b).hexdigest()
        assert process[stream+"_EOF"] is True
    assert kept["process/runner.stderr"]==b""
    return rows,kept
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--directory",required=True);ap.add_argument("--output",required=True)
    args=ap.parse_args();base=pathlib.Path(args.directory);out=pathlib.Path(args.output)
    assert not out.exists()
    data={name:(base/name).read_bytes() for name in PINS}
    inputs={name:check_pin(b,PINS[name]) for name,b in data.items()}
    f=parse(data["freezer-report.original.json"]);cold=parse(data["cold-report.original.json"])
    assert f["status"]=="PASS_ACTUAL_COLD_FINITE_ENTRY_PREPARED"
    assert f["Torch_executed"] is f["native_executed"] is False
    assert f["future_native_result"] is f["future_pure_result"] is f["future_official_comparison"] is None
    assert len(f["files"])==90 and len(f["inputs"])==219
    assert cold["source_functions"]==2379 and cold["source_units"]==43
    assert cold["tool_processes"]==44 and cold["complete_artifacts"]==135
    assert cold["status"]=="PASS_OWN_DIAGONAL60005_COLD_ONLY"
    assert cold["runtime_qualified"] is cold["result_executable_executed"] is cold["torch_executed"] is False
    assert f["cold"]==inputs["cold-report.original.json"]
    assert cold["build_report"]==inputs["build.original.json"]
    assert f["native"]==cold["native"] and f["source"]==cold["source"]
    nm=parse(data["native-complete-manifest.original.json"])
    pm=parse(data["pure-complete-manifest.original.json"])
    nr,nb=archive(base/"native-original.tar.xz",nm,3478,26346942)
    pr,pb=archive(base/"pure-original.tar.xz",pm,94,17679670)
    native=parse(nb["native/report.json"]);pure=parse(pb["native/report.json"])
    assert native["status"]=="PASS_FINITE_NATIVE_MODEL"
    assert pure["status"]=="PASS_COMPLETE_RETAINED_NATIVE_REPLAY"
    assert native["native_executed"] is True and pure["native_executed"] is False
    for report in (native,pure):
        assert report["Torch_executed"] is report["official_comparison_performed"] is False
        for k,v in COUNTS.items(): assert report[k]==v
    assert native["autograd_graph_integration"] is native["full_declaration_qualified"] is False
    assert len(native["sessions"])==264
    assert native["plan_sha256"]==f["plan"]["plan_sha256"]=="730982400d5e95a1b8dfd2f66d7ab9d27c263b67502428d73a93b0527191d029"
    assert native["build"]==f["build"]
    assert pure["original_report"]=={k:identity(nb["native/report.json"])[k] for k in ("bytes","sha256")}
    assert pure["all_owner_blocks_consumed"] is True and pure["complete_rollback_bytes"]==1870588224
    assert pure["output_files"]==3385 and len(pure["inputs"])==3472
    entry={};ast_order=[]
    for rel,want in f["files"].items():
        name="execution-source/"+rel
        assert nr[name]==pr[name] and nb[name]==pb[name]
        assert identity(nb[name])==want
        entry[rel]=nr[name]
    actual_py={p for p in entry if p.endswith(".py")}
    assert len(f["python_AST"])==39 and len(set(f["python_AST"]))==39
    assert set(f["python_AST"])==actual_py
    for rel in f["python_AST"]:
        ast.parse(nb["execution-source/"+rel],filename=rel);ast_order.append(rel)
    assert identity(nb["execution-source/qualification/source-lock.json"])==f["source_lock"]
    assert identity(nb["execution-source/source-package/profile.json"])==f["profile"]
    input_matches={};native_record_count=0
    for absolute,expect in pure["inputs"].items():
        if absolute.startswith(ROOT+"finite-native-v2/native/"):
            name="native/"+absolute[len(ROOT+"finite-native-v2/native/"):]
            native_record_count+=1
        else:
            assert absolute.startswith(ROOT+"native-entry-v2/")
            name="execution-source/"+absolute[len(ROOT+"native-entry-v2/"):]
        row=nr[name];assert expect["bytes"]==row["bytes"] and expect["sha256"]==row["sha256"]
        p=expect["physical"]
        assert len(p)==7 and all(type(v) is int for v in p)
        assert [p[0],p[1],p[4],p[2],p[5],p[6],p[3]]==row["physical"]
        input_matches[absolute]=name
    assert native_record_count==3385
    nh=check_h(parse(data["native-authority.original.json"]),"1a27b4736e5-10ced-1e66e",
               "runtime-diagonal60005-successor-v941-finite-native264-v2",35190,nm["original_process"])
    ph=check_h(parse(data["pure-authority.original.json"]),"1a27b4a157c-10ced-1e695",
               "runtime-diagonal60005-successor-v941-finite-pure264-v2",2041,pm["original_process"])
    result=dict(schema="heptatorch.diagonal60005.original-native-pure-custody-audit.v1",status="PASS",
       inputs=inputs,source=cold["source"],elf=cold["native"],cold_counts=dict(objects=43,processes=44,artifacts=135),
       qualification_counts=COUNTS,native_H=nh,pure_H=ph,native_archive=dict(files=3478,bytes=26346942),
       pure_archive=dict(files=94,bytes=17679670),complete_entry_files=entry,python_AST=ast_order,
       replay_inputs_exact_physical_and_bytes=len(input_matches),native_record_files=3385,
       rollback_bytes=pure["complete_rollback_bytes"],pure_report=identity(pb["native/report.json"]),
       native_report=identity(nb["native/report.json"]),source_lock=f["source_lock"],profile=f["profile"],
       official_diagonal_comparison=None,full_AD_derivative_qualification=False,
       historical_physical_metadata="Preserved original integer tuples; not substituted with local-restoration inode/ns.",
       cold_binary_transport="Original 135-member reader and whole reports are bound; full cold binary archive not included in these two finite archives.")
    with out.open("x",encoding="utf-8") as w:json.dump(result,w,sort_keys=True,indent=2);w.write("\n")
    print(json.dumps(dict(status=result["status"],entry_files=len(entry),AST=len(ast_order),
                         native_files=3478,pure_files=94,rebound_inputs=len(input_matches),
                         counts=COUNTS,result=identity(out.read_bytes())),sort_keys=True))
if __name__=="__main__":main()
