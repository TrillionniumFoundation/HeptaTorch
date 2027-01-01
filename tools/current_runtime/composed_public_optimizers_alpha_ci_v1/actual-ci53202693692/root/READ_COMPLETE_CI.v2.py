#!/usr/bin/env python3
"""Restore every bounded log original and independently read the complete Actions artifact."""
import base64,hashlib,json,os,re,resource,signal,stat,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def same(b,p,label):need(all(pin(b)[k]==p[k] for k in ("bytes","sha256","git_blob_sha")),label)
def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:need(f.write(b)==len(b),"whole output")
    need(p.read_bytes()==b,"output readback")
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def safe(path):
    p=Path(path);need(not p.is_absolute() and path and "\\" not in path and all(x not in ("",".","..") for x in path.split("/")),"relative original member");return p
def main():
    resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90)
    start=time.monotonic();cpu=time.process_time()
    out=ROOT/"decoded-log-v2";need(not out.exists(),"fresh independent full read");out.mkdir()
    log=(ROOT/"JOB.log").read_bytes();need(len(log)==3195707 and hashlib.sha256(log).hexdigest()=="a082b15f3409d3466079b8bf433d95e96083f2b170fcb6ed07ba7ade0769418b","complete fetched original log")
    marker=b"HEPTATORCH_COMPOSED_ALPHA_FULL65_TRANSPORT_V1 "
    rows=[]
    for line_no,line in enumerate(log.splitlines()):
        if marker not in line:continue
        prefix,payload=line.split(marker,1)
        if prefix.startswith(b"\xef\xbb\xbf"):
            need(line_no==614,"only the observed transport log BOM line");prefix=prefix[3:]
        need(re.fullmatch(rb"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:.]+Z ",prefix) is not None,"exact timestamp and marker")
        rows.append(json.loads(payload))
    need(len(rows)==277 and rows[0]["record"]=="TRANSPORT_BEGIN" and rows[-1]["record"]=="TRANSPORT_END","entire original record interval")
    first,last=rows[0],rows[-1]
    for name,value in (("head","9dde01267b9c5d6d016340736dabc80d80d4f67a"),("run_id","53202693692"),("attempt",1),("original_file_count",66),("decoded_original_bytes",2260936),("decoded_total_with_census",2292257)):
        need(first[name]==last[name]==value,"same whole original transport "+name)
    need(last["transport_complete"] and last["all_final_whole_rereads"] and first["census"]==last["census"],"actual transport end")
    outputs={};index=1;chunks=0
    while index<len(rows)-1:
        begin=rows[index];index+=1
        need(begin["record"]=="FILE_BEGIN","whole file begin");path=begin["path"];safe(path);need(path not in outputs,"unique original")
        data=[];offset=0
        for sequence in range(begin["chunk_count"]):
            part=rows[index];index+=1;need(part["record"]=="FILE_CHUNK" and part["path"]==path and part["sequence"]==sequence and part["offset"]==offset,"contiguous complete chunks")
            b=base64.b64decode(part["base64"],validate=True);same(b,part,"whole chunk identity");need(base64.b64encode(b).decode()==part["base64"],"canonical complete base64")
            need(len(b)<=begin["chunk_bytes"]==24576,"original chunk bound");data.append(b);offset+=len(b);chunks+=1
        end=rows[index];index+=1;need(end["record"]=="FILE_END" and end["path"]==path and end["EOF"] and end["chunk_count"]==begin["chunk_count"],"whole file EOF")
        b=b"".join(data);same(b,begin,"whole begin pin");same(b,end,"whole end pin")
        write(out/"originals"/safe(path),b);outputs[path]=b
    need(index==len(rows)-1 and len(outputs)==67 and chunks==141,"all original file records")
    census_raw=outputs["log-transport/CENSUS.json"];same(census_raw,first["census"],"original entire census")
    census=json.loads(census_raw);need(census["present_count"]==66 and census["missing"]==[],"all declared roles present")
    need(len(census["files"])==66 and set(outputs)-{"log-transport/CENSUS.json"}=={r["path"] for r in census["files"]},"full census set")
    for row in census["files"]:same(outputs[row["path"]],row,"whole census original")
    need(sum(len(v) for v in outputs.values())==2292257,"whole decoded byte population")
    archive=ROOT/"heptatorch_composed_alpha_full65_53202693692.zip"
    with archive.open("rb") as f:archive_hash=hashlib.file_digest(f,"sha256").hexdigest()
    need(archive.stat().st_size==78923455 and archive_hash=="ecdc833f3f81bb7a8d39400758d7e4064b90e7a75a7a296bbd4a6ee2d624a857","complete original Actions ZIP")
    archive_rows=[];total=0;names=set();matched=set()
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            path=info.filename;safe(path);need(path not in names and not info.is_dir(),"unique complete regular artifact");names.add(path)
            mode=(info.external_attr>>16)&65535;need(not stat.S_ISLNK(mode),"no links")
            need(0<=info.file_size<=134217728 and total+info.file_size<=1073741824,"whole existing artifact inventory bound")
            sha=hashlib.sha256();git=hashlib.sha1(b"blob "+str(info.file_size).encode()+b"\0");count=0;keep=[] if path in outputs or path.startswith("log-transport-process/") else None
            with z.open(info) as f:
                while True:
                    b=f.read(1048576)
                    if not b:break
                    count+=len(b);sha.update(b);git.update(b)
                    if keep is not None:keep.append(b)
                need(f.read()==b"","actual member EOF")
            need(count==info.file_size,"whole member byte count");total+=count
            row={"path":path,"bytes":count,"sha256":sha.hexdigest(),"git_blob_sha":git.hexdigest(),"mode":mode,"CRC32":info.CRC};archive_rows.append(row)
            if keep is not None:
                b=b"".join(keep)
                if path in outputs:need(b==outputs[path],"log original equals whole artifact original");matched.add(path)
                else:write(out/"artifact-extra"/safe(path),b)
    need(len(archive_rows)==926 and matched==set(outputs),"all926 artifacts and all67 exact log joins")
    report={"schema":"heptatorch.root.ci53202693692.complete-log-and-artifact-read.v1","status":"PASS_ALL67_LOG_FILES_AND926_ARTIFACT_MEMBERS","run_id":53202693692,"head":"9dde01267b9c5d6d016340736dabc80d80d4f67a","log":pin(log),"transport_records":277,"chunks":141,"original_results":66,"census_files":1,"decoded_bytes":2292257,"all67_log_files_match_artifact":True,"artifact":{"bytes":78923455,"sha256":archive_hash,"members":len(archive_rows),"decoded_bytes":total},"archive_members":archive_rows,"original_result_files":[{"path":k,**pin(v)} for k,v in outputs.items()],"all_original_JSON_kept_as_bytes":True,"native_reexecuted":False,"workflow_result":"failure","workflow_failed_step":"log-print outer one-minute timeout after complete transport end","CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"limits":{"CPU":60,"wall":90,"AS":536870912}}
    write(out/"ROOT_COMPLETE_CUSTODY_REPORT.json",enc(report));signal.alarm(0);print(json.dumps({k:report[k] for k in ("status","original_results","artifact","CPU_seconds","wall_seconds")},sort_keys=True),flush=True)
if __name__=="__main__":main()
