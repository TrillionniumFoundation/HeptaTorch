#!/usr/bin/env python3
"""Independently read all select_scatter60006 own-cold originals; execute no product."""
import argparse, ast, hashlib, importlib.util, json, os, stat, tarfile
from pathlib import Path, PurePosixPath

MASTER = (22365, "23a5fad45eb9d3efc794c68b53f4c6d324ca8878d30218a4613afe8987612439",
          "faa315d10d5e62648df7282e38f8f13b39f9532c")

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def signature(s):
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]

def read(path, expected=None):
    path=Path(path);a=path.lstat()
    assert stat.S_ISREG(a.st_mode) and a.st_nlink==1
    with path.open("rb") as f:
        assert signature(os.fstat(f.fileno()))==signature(a)
        raw=f.read()
        assert signature(os.fstat(f.fileno()))==signature(a)
    assert signature(path.lstat())==signature(a) and len(raw)==a.st_size
    if expected is not None:
        assert identity(raw)=={k:expected[k] for k in ("bytes","sha256","git_blob_sha1")}
    return raw,a

def document(raw):
    def pairs(items):
        out={}
        for k,v in items:
            assert k not in out,("duplicate JSON key",k)
            out[k]=v
        return out
    return json.loads(raw,object_pairs_hook=pairs)

def clean_process(row):
    assert row["started"] is True and row["exit_code"]==0
    assert row["stdout_EOF"] is True and row["stderr_EOF"] is True
    assert row["stderr_bytes"]==0
    for key in ("forced_cleanup","execution_error","cleanup_errors","running_descendants_after_cleanup"):
        assert not row.get(key),key

def main():
    ap=argparse.ArgumentParser()
    for key in ("root","master","first","terminal","output"):
        ap.add_argument("--"+key,required=True)
    a=ap.parse_args();root=Path(a.root).resolve(strict=True);output=Path(a.output)
    assert not output.exists()
    raw,_=read(a.master)
    assert tuple(identity(raw)[k] for k in ("bytes","sha256","git_blob_sha1"))==MASTER
    master=document(raw)
    assert master["status"]=="PASS_OWN_COLD_ONLY"
    originals={}
    for relative,want in master["original_reports"].items():
        part=PurePosixPath(relative)
        assert not part.is_absolute() and not any(x in (".","..") for x in part.parts)
        data,_=read(root/relative,want);originals[relative]=data
    first=document(read(a.first,master["FIRST"])[0])
    terminal=document(read(a.terminal,master["terminal"])[0])
    assert first["result"]["session_id"]==19113 and first["result"]["chunk_id"]=="b9934c"
    assert "exit_code" not in first["result"]
    assert terminal["FIRST"]==master["FIRST"]
    assert terminal["result"]["exit_code"]==0 and terminal["result"]["chunk_id"]=="75575c"
    cold=document(originals["own-cold-v1/report.json"])
    build=document(originals["own-cold-v1/native/build.json"])
    manifest=document(originals["sealed-cold-v1/manifest.json"])
    summary=document(originals["sealed-cold-v1/summary.json"])
    assert cold["status"]=="PASS_OWN_SELECT_SCATTER60006_COLD_ONLY"
    assert cold["source"]==master["source"] and cold["native"]==master["native"]
    assert cold["source_functions"]==2387 and cold["source_units"]==43
    assert cold["tool_processes"]==44 and cold["complete_artifacts"]==135
    assert cold["all_inputs_unchanged"] is True
    assert cold["compiler_executed"] is cold["linker_executed"] is True
    for key in ("runtime_qualified","result_executable_executed","torch_executed","qualification_transferred"):
        assert cold[key] is False
    assert cold["build_report"]==identity(originals["own-cold-v1/native/build.json"])
    assert build["functions"]==2387 and build["units_planned"]==43 and len(build["processes"])==44
    assert build["limits"]["parameters"]==16 and build["limits"]["image_bytes"]==16777216
    assert build["limits"]["link_bytes"]==33554432
    for process in build["processes"]:
        clean_process(process)
    arc=root/"sealed-cold-v1/complete-cold.tar.xz"
    archive_raw,archive_stat=read(arc,master["archive"]["identity"])
    assert manifest["member_count"]==290 and manifest["member_bytes"]==98350344
    assert manifest["full_readback"] is True
    assert manifest["source_sha256"]==master["source"]["sha256"]
    assert manifest["native_executed"] is manifest["Torch_executed"] is False
    seen={};total=0
    with tarfile.open(arc,"r:xz") as tf:
        for member in tf:
            p=PurePosixPath(member.name)
            assert member.isfile() and not member.issym() and not member.islnk()
            assert not p.is_absolute() and not any(x in (".","..") for x in p.parts)
            assert member.name not in seen and member.name in manifest["members"]
            want=manifest["members"][member.name]
            assert member.size==want["bytes"] and member.mode==want["mode"]
            b=tf.extractfile(member).read()
            assert identity(b)=={k:want[k] for k in ("bytes","sha256","git_blob_sha1")}
            live,s=read(root/member.name,want)
            assert live==b and signature(s)==want["physical"]
            assert stat.S_IMODE(s.st_mode)==member.mode
            assert all(type(x) is int for x in want["physical"]) and len(want["physical"])==7
            seen[member.name]=want;total+=len(b)
    assert set(seen)==set(manifest["members"]) and len(seen)==290 and total==98350344
    assert signature(arc.lstat())==signature(archive_stat)
    for group in ("cold-supervision-v1","own-cold-v1/processes/partition","own-cold-v1/processes/native"):
        process=document(originals[group+"/runner.json"]);clean_process(process)
        for stream in ("stdout","stderr"):
            body=originals[group+"/runner."+stream]
            assert len(body)==process[stream+"_bytes"]
            assert hashlib.sha256(body).hexdigest()==process[stream+"_sha256"]
    original_process=document(originals["cold-supervision-v1/runner.json"])
    assert original_process==manifest["original_supervisor"]==summary["outer"]
    reader=root/"cold-v1/artifacts43.py"
    ast.parse(originals["cold-v1/artifacts43.py"],filename=str(reader))
    spec=importlib.util.spec_from_file_location("root_select_scatter60006_cold_reader",reader)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    bound=module.bind(root/"own-cold-v1/native",2387,"select_scatter60006_f32_v1",root/"repository")
    assert bound==cold["actual_artifact_binding"]
    proof=module.proof(root/"repository")
    assert proof==cold["artifact_reader_proof"]
    assert len(bound["artifacts"])==135 and bound["units"]==43
    assert bound["source_sha256"]==master["source"]["sha256"]
    assert bound["native_sha256"]==master["native"]["sha256"]
    for rel,raw in originals.items():
        assert read(root/rel,master["original_reports"][rel])[0]==raw
    result=dict(schema="heptatorch.root.select-scatter60006.complete-own-cold-review.v1",
        status="PASS_COMPLETE290_AND_ORIGINAL135_READER",master=identity(read(a.master)[0]),
        source=master["source"],native=master["native"],archive=master["archive"]["identity"],
        members=seen,member_count=290,member_bytes=98350344,all_original_physical_metadata_unchanged=True,
        complete_original_small_files=len(originals),original_supervisor=original_process,
        original_FIRST=master["FIRST"],original_terminal=master["terminal"],
        original_exec_session=19113,original_tool_processes=44,original_artifact_binding=bound,
        original_artifact_reader_proof=proof,native_executed=False,Torch_executed=False,
        compiler_executed_by_review=False,linker_executed_by_review=False,full_contract_qualified=False)
    with output.open("x") as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
    print(json.dumps(dict(status=result["status"],members=290,bytes=98350344,artifacts=135,
        source=master["source"],native=master["native"],result=identity(output.read_bytes())),sort_keys=True))

if __name__=="__main__":
    main()
