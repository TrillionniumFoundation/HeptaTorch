#!/usr/bin/env python3
"""Restore and read complete retained archives; never run a product or Torch."""
import base64,concurrent.futures,hashlib,json,os,stat,subprocess,sys,urllib.request
from pathlib import Path
BASE=Path(__file__).resolve().parent

def need(ok,message):
    if not ok:
        raise ValueError(message)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def stable(path):
    a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary input")
    raw=path.read_bytes()
    sig=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(sig(a)==sig(path.lstat()) and len(raw)==a.st_size,"stable complete input")
    return raw
def fetch(expected):
    sha=expected["git_blob_sha1"]
    url="https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/blobs/"+sha
    request=urllib.request.Request(url,headers={"Accept":"application/vnd.github+json","User-Agent":"HeptaTorch-complete-artifact-readback"})
    with urllib.request.urlopen(request,timeout=30) as response:
        need(response.status==200,"actual public Git read status")
        raw=response.read()
    (BASE/"original-responses"/(sha+".json")).write_bytes(raw)
    doc=json.loads(raw)
    need(doc["sha"]==sha and doc["encoding"]=="base64","actual Git blob response")
    body=base64.b64decode(doc["content"].replace("\n",""),validate=True)
    actual=pin(body)
    need(all(actual[k]==expected[k] for k in ("bytes","sha256","git_blob_sha1")),"whole Git identity "+sha)
    path=BASE/"objects"/sha
    with path.open("xb") as stream:stream.write(body)
    need(stable(path)==body,"complete local Git body")
    return dict(blob=actual,response=pin(raw),path=str(path))
def main():
    config_raw=stable(BASE/"config.json")
    config=json.loads(config_raw)
    need(BASE.resolve()==BASE,"canonical fresh root")
    (BASE/"objects").mkdir()
    (BASE/"original-responses").mkdir()
    first=[config["restorer"],*config["indexes"].values()]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        originals=list(pool.map(fetch,first))
    indices={name:json.loads(stable(BASE/"objects"/p["git_blob_sha1"])) for name,p in config["indexes"].items()}
    parts={row["git_blob_sha1"]:row for index in indices.values() for row in index["parts"]}
    need(len(parts)==18,"all original18 carrier identities")
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        originals.extend(pool.map(fetch,parts.values()))
    script=BASE/"objects"/config["restorer"]["git_blob_sha1"]
    reports={}
    processes=[]
    for name,expected in config["indexes"].items():
        output=BASE/(name+"-restored")
        command=[sys.executable,"-I","-S","-B",str(script),"--index",str(BASE/"objects"/expected["git_blob_sha1"]),
                 "--index-sha256",expected["sha256"],"--objects",str(BASE/"objects"),"--output",str(output)]
        completed=subprocess.run(command,capture_output=True,timeout=180)
        (BASE/(name+".stdout")).write_bytes(completed.stdout)
        (BASE/(name+".stderr")).write_bytes(completed.stderr)
        row=dict(argv=command,exit_code=completed.returncode,stdout=pin(completed.stdout),stderr=pin(completed.stderr))
        processes.append(row)
        need(completed.returncode==0,"whole original restorer exit "+name)
        raw=stable(output/"report.json")
        report=json.loads(raw)
        need(report["status"]=="PASS_COMPLETE_ARCHIVE_BYTES_AND_MEMBER_CENSUS"
             and report["native_executed"] is False and report["Torch_executed"] is False
             and report["original_inode_identity_recreated"] is False,"original reader scope")
        reports[name]=dict(report=pin(raw),result=report)
    result=dict(schema="heptatorch.root-narrow-copy60002-complete-archive-replay.v725",
        status="PASS_BOTH_ORIGINAL_COMPLETE_ARCHIVE_READERS",
        root_checker=pin(stable(Path(__file__))),configuration=pin(config_raw),
        unchanged_original_restorer=config["restorer"],complete_actual_Git_responses=originals,
        original_reader_processes=processes,archives=reports,native_executed=False,Torch_executed=False,
        original_native_or_pure_execution_not_replayed=True)
    target=BASE/"report.json"
    with target.open("x") as stream:json.dump(result,stream,sort_keys=True,indent=2);stream.write("\n")
    print(json.dumps(dict(status=result["status"],report=pin(stable(target)),
        archives={n:{k:v["result"][k] for k in ("member_count","regular_files","total_file_bytes")} for n,v in reports.items()}),sort_keys=True))
if __name__=="__main__":
    main()
