#!/usr/bin/env python3
"""Preserve completed Half8, join and source-stage originals without re-execution."""
import hashlib,importlib.util,inspect,json,stat,sys,traceback
from pathlib import Path
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    raw=(json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
    with path.open("xb") as f:f.write(raw)
    return pin(raw)
def module(path,name,sha):
    raw=path.read_bytes();need(pin(raw)["sha256"]==sha,"complete fixed module before import")
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
    p=json.load(sys.stdin)
    need(__debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,
         "actual isolated complete original-byte preservation")
    need(sys.orig_argv[-2:]==["-c",p["controller_source"]],"exact actual executed capture controller")
    out=Path(p["output"]);out.mkdir(parents=True,exist_ok=False)
    report=dict(status="RUNNING",new_numerical_execution=False,new_Torch_execution=False,
                full_private_environment_archived=False)
    try:
        src=out/"source";src.mkdir()
        for name,row in p["sources"].items():
            raw=row["raw"].encode();need(pin(raw)==row["pin"],"whole fixed preservation helper")
            with (src/name).open("xb") as f:f.write(raw)
        (src/"controller.py").write_text(p["controller_source"])
        for name,raw in p["authority_files"].items():
            need(Path(name).name==name,"flat exact authority source name")
            target=out/"authority"/name;target.parent.mkdir(exist_ok=True)
            with target.open("xb") as f:f.write(raw.encode())
        save(out/"authority/request.json",p)
        C=module(Path(p["common_source"]),"half47_complete_capture_common",
            "a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471")
        process=module(Path(p["process_source"]),"half47_complete_capture_original9586",
            "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
        packages={}
        for name,item in p["roots"].items():
            root=Path(item["root"]).resolve(strict=True)
            anchor=root/item["anchor"]
            need(pin(anchor.read_bytes())["sha256"]==item["sha256"],"fixed complete actual root anchor "+name)
            package=out/"packages"/name
            package.parent.mkdir(exist_ok=True)
            cmd=[sys.executable,"-I","-S","-B",str(src/"capture.py"),"--root",str(root),"--output",str(package)]
            d=out/"processes"/(name+"-capture");d.mkdir(parents=True)
            save(d/"request-intent.json",dict(argv=cmd,cwd=str(out)))
            inspect.signature(process.execute).bind(cmd,d,1800,cwd=out,mirror_stderr=False)
            receipt=process.execute(cmd,d,1800,cwd=out,mirror_stderr=False)
            need(C.complete_receipt(receipt,cmd),"complete exact capture process "+name)
            packet=package/"packet.json";packet_pin=pin(packet.read_bytes());value=json.loads(packet.read_bytes())
            restored=out/"restored"/name;restored.parent.mkdir(exist_ok=True)
            cmd=[sys.executable,"-I","-S","-B",str(src/"restore.py"),"--package",str(package),
                 "--packet-sha256",packet_pin["sha256"],"--output",str(restored)]
            d2=out/"processes"/(name+"-restore");d2.mkdir()
            save(d2/"request-intent.json",dict(argv=cmd,cwd=str(out)))
            inspect.signature(process.execute).bind(cmd,d2,1800,cwd=out,mirror_stderr=False)
            second=process.execute(cmd,d2,1800,cwd=out,mirror_stderr=False)
            need(C.complete_receipt(second,cmd),"complete exact independent restore process "+name)
            rr=restored.parent/(name+"-restore-report.json");rv=json.loads(rr.read_bytes())
            need(rv["status"]=="PASS_ALL_SELECTED_ORIGINAL_BYTES_AND_MODES_RESTORED_WITHOUT_ORIGINAL_PATH"
                and rv["files"]==value["file_count"] and rv["logical_bytes"]==value["logical_bytes"]
                and rv["audit"]==dict(process_attempts=0,original_path_read_attempts=0),
                "all physical bytes and modes with no original path or process")
            need(pin(anchor.read_bytes())["sha256"]==item["sha256"],"original complete anchor unchanged")
            for directory,actual in ((d,receipt),(d2,second)):
                need(json.loads((directory/"runner.json").read_bytes())==actual,"whole original actual receipt")
                for ch in ("stdout","stderr"):
                    raw=(directory/("runner."+ch)).read_bytes()
                    need(len(raw)==actual[ch+"_bytes"] and pin(raw)["sha256"]==actual[ch+"_sha256"],
                         "complete actual capture/restore streams")
            packages[name]=dict(original_root=str(root),anchor=item["anchor"],anchor_sha256=item["sha256"],
                packet=packet_pin,file_count=value["file_count"],logical_bytes=value["logical_bytes"],
                archive=value["archive"],capture_process=receipt,restore_process=second,
                restore_report=pin(rr.read_bytes()),package_path=str(package))
            print(json.dumps(dict(status="PASS_COMPLETE_PACKET_AND_ORIGINAL_PATH_FORBIDDEN_RESTORE",
                name=name,files=value["file_count"],logical_bytes=value["logical_bytes"])),flush=True)
        report.update(status="PASS_ALL_COMPLETED_HALF8_JOIN_SOURCE_ORIGINALS_CAPTURED_AND_INDEPENDENTLY_RESTORED",
            packages=packages,all_original_bytes_and_modes_preserved=True,original_qualification_reexecuted=False,
            original47_qualified_by_this_capture=False,original239_qualified_by_this_capture=False)
    except BaseException as e:
        report.update(status="FAIL_PRESERVED_COMPLETE_HALF8_JOIN_SOURCE_CAPTURE",
            error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
    save(out/"report.json",report)
    files=[]
    if report["status"].startswith("PASS_"):
        chosen=[out/"report.json"]
        for part in ("source","authority","processes"):
            chosen += [x for x in (out/part).rglob("*") if x.is_file()]
        chosen += [x for x in (out/"packages").rglob("*") if x.is_file() and x.name!="complete.tar.xz"]
        chosen += sorted((out/"restored").glob("*-restore-report.json"))
        for path in sorted(chosen):
            need(not path.is_symlink() and stat.S_ISREG(path.lstat().st_mode),"ordinary prepared Git original")
            raw=path.read_bytes();raw.decode("utf-8")
            files.append(dict(path=p["repo_prefix"]+"/"+path.relative_to(out).as_posix(),
                local_path=str(path),mode="100644",physical_mode=stat.S_IMODE(path.lstat().st_mode),**pin(raw)))
        prepared=dict(schema="heptatorch.prepared-complete-half8-join-source-physical-packets.v1",
            files=files,packages=report["packages"],whole_original_qualifications_reexecuted=False,
            private17467_files_archived=False,immutable_Git_POST_GET_completed=False)
        save(out/"pending-publication-map.json",prepared)
    print(json.dumps({k:report.get(k) for k in ("status","error")}),flush=True)
    return 0 if report["status"].startswith("PASS_") else 1
if __name__=="__main__":raise SystemExit(main())
