import concurrent.futures, hashlib, json, os, pathlib, shutil, subprocess, sys, time, zipfile
ROOT=pathlib.Path("/tmp/heptatorch-readonly2929-hosted4-intake-c10d-v1")
def digest(path):
    out=hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda:stream.read(1024*1024),b""): out.update(block)
    return out.hexdigest()
def write_json(path,value):
    path.write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")
def main():
    request=json.load(sys.stdin)
    assert set(request)=={"helpers","items"}
    assert len(request["items"])==9
    ROOT.mkdir(mode=0o700,parents=False,exist_ok=False)
    helpers=ROOT/"official-helper"; helpers.mkdir(mode=0o700)
    original=ROOT/"official-parts"; original.mkdir()
    captures=ROOT/"helper-processes"; captures.mkdir(mode=0o700)
    fixed={"library_file_transfer.py":(24043,"3442adec7c5aca50c6517509ad8e0a044cf569bb2bb26e2015c1f9e9dc7bc2d9"),"library_hosted_apps.py":(16329,"9a24999b0b9b782d438c99fa4a7ac5b8e921c4cb9927482edad7b86f8f0acd69")}
    assert set(request["helpers"])==set(fixed)
    for name,text in request["helpers"].items():
        raw=text.encode(); assert (len(raw),hashlib.sha256(raw).hexdigest())==fixed[name]
        path=helpers/name; path.write_bytes(raw); path.chmod(0o600)
    items=request["items"]
    assert len({item["file_name"] for item in items})==9
    assert all(set(item)=={"file_name","bytes","sha256","artifact_id","transfer"} for item in items)
    assert all(item["transfer"].get("download_url") and not item["transfer"].get("workspace_path") and item["transfer"]["file_name"]==item["file_name"] for item in items)
    report={"schema":"heptatorch.readonly2929.official-original-zip-parts-materialization.v1","status":"RUNNING","original_native_run":50171479762,"original_native_job":154720387467,"transport_run":50179474401,"transport_head":"21a50c04e821e13117f50c66dfe23e8ace34c829","numeric_processes_started":0,"full_original_tar_readback":False,"library_saved":False,"items":[]}
    write_json(ROOT/"report.json",report)
    def one(index,item):
        assert shutil.disk_usage(ROOT).free>=20*1024**3,"20 GiB disk floor"
        out=original/item["file_name"]
        assert not out.exists()
        process_root=captures/f"{index:02d}"; process_root.mkdir()
        cmd=["/usr/bin/python3","-B",str(helpers/"library_file_transfer.py"),"materialize",str(out),"--expected-sha256",item["sha256"]]
        begin=time.monotonic()
        with (process_root/"stdout").open("wb") as so, (process_root/"stderr").open("wb") as se:
            process=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=so,stderr=se)
            try:
                process.communicate((json.dumps(item["transfer"],separators=(",",":"))+"\n").encode(),timeout=3600)
                timed_out=False
            except subprocess.TimeoutExpired:
                process.kill(); process.communicate(); timed_out=True
        receipt={"argv":cmd,"pid":process.pid,"exit_code":process.returncode,"timed_out":timed_out,"elapsed_seconds":time.monotonic()-begin,"stdout":{"bytes":(process_root/"stdout").stat().st_size,"sha256":digest(process_root/"stdout")},"stderr":{"bytes":(process_root/"stderr").stat().st_size,"sha256":digest(process_root/"stderr")},"both_output_files_read_completely":True}
        write_json(process_root/"receipt.json",receipt)
        result={key:item[key] for key in ("file_name","bytes","sha256","artifact_id")}
        result["file_id"]=item["transfer"]["file_id"]; result["process"]=receipt
        try:
            assert not timed_out and process.returncode==0,"official helper terminal failed"
            assert out.is_file() and not out.is_symlink()
            assert out.stat().st_size==item["bytes"] and digest(out)==item["sha256"]
            members=[]
            with zipfile.ZipFile(out,"r") as archive:
                names=[entry.filename for entry in archive.infolist()]
                assert len(names)==len(set(names))
                for entry in archive.infolist():
                    check=hashlib.sha256(); n=0
                    with archive.open(entry,"r") as stream:
                        for block in iter(lambda:stream.read(1024*1024),b""):
                            n+=len(block); check.update(block)
                    assert n==entry.file_size
                    members.append({"name":entry.filename,"bytes":n,"sha256":check.hexdigest(),"mode":(entry.external_attr>>16)&0xffff,"CRC":entry.CRC,"directory":entry.is_dir()})
            assert digest(out)==item["sha256"]
            result.update(status="PASS_COMPLETE_OFFICIAL_HELPER_AND_ZIP_BYTES_CRC_EOF",members=members,xattrs={name:os.getxattr(out,name).decode("utf-8") for name in os.listxattr(out)})
        except Exception as error:
            result.update(status="FAIL",error=repr(error))
        write_json(process_root/"result.json",result)
        return index,result
    completed={}
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            futures=[pool.submit(one,index,item) for index,item in enumerate(items)]
            for future in concurrent.futures.as_completed(futures):
                index,result=future.result(); completed[index]=result
                report["items"]=[completed[key] for key in sorted(completed)]
                write_json(ROOT/"report.json",report)
        assert len(completed)==9 and all(x["status"]=="PASS_COMPLETE_OFFICIAL_HELPER_AND_ZIP_BYTES_CRC_EOF" for x in completed.values())
        report["status"]="PASS_NINE_OFFICIAL_ZIPS_COMPLETE_SHA_CRC_EOF_ONLY"
        report["whole_original_zip_reassembled"]=False
        write_json(ROOT/"report.json",report)
        print(json.dumps({"status":report["status"],"files":9,"bytes":sum(x["bytes"] for x in completed.values()),"full_original_tar_readback":False,"library_saved":False},sort_keys=True))
    except Exception as error:
        report["status"]="FAIL"; report["error"]=repr(error); write_json(ROOT/"report.json",report); raise
if __name__=="__main__":main()
