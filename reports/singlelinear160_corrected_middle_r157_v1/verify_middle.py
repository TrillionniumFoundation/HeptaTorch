#!/usr/bin/env python3
"""Read only the assigned completed archive slice and original transport records."""
import argparse, base64, hashlib, json, pathlib, re, stat, sys

def need(ok, why):
    if not ok: raise AssertionError(why)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def pairs(items):
    result={}
    for key,value in items:
        need(key not in result,"unique original JSON keys")
        result[key]=value
    return result

def parse(raw):
    return json.loads(raw,object_pairs_hook=pairs,parse_int=int,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2)+"\n").encode()

def read(path):
    first=path.lstat()
    need(stat.S_ISREG(first.st_mode) and first.st_nlink==1,"regular single-link source")
    raw=path.read_bytes()
    second=path.lstat()
    fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
    need(all(getattr(first,k)==getattr(second,k) for k in fields)
         and len(raw)==first.st_size,"whole unchanged source during read")
    return raw

def structured(result):
    data=result.get("structuredContent")
    if data is not None:return data
    texts=[v["text"] for v in result["content"] if v["type"]=="text"]
    need(len(texts)==1,"one complete original response text")
    return parse(texts[0])

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--config",required=True);ap.add_argument("--sha256",required=True)
    args=ap.parse_args();cp=pathlib.Path(args.config);cr=read(cp)
    need(hashlib.sha256(cr).hexdigest()==args.sha256,"whole frozen config")
    cfg=parse(cr);root=pathlib.Path(cfg["root"]);output=pathlib.Path(cfg["output"])
    need(pin(read(pathlib.Path(__file__)))==cfg["reader"],"complete fixed reader code")
    audit={"network_attempts":0,"process_attempts":0,"torch_import_attempts":0}
    def hook(event,argv):
        if event.startswith("socket."):
            audit["network_attempts"]+=1;raise RuntimeError("offline data reader")
        if event.startswith("subprocess.") or event in ("os.system","os.fork","os.forkpty","os.exec","os.posix_spawn","os.posix_spawnp"):
            audit["process_attempts"]+=1;raise RuntimeError("offline data reader")
        if event=="import" and argv and str(argv[0]).split(".")[0]=="torch":
            audit["torch_import_attempts"]+=1;raise RuntimeError("offline data reader")
    sys.addaudithook(hook)
    need(not output.exists(),"fresh slice reconstruction output")
    output.mkdir(parents=True,mode=0o700)
    index_raw=read(root/cfg["index"]["path"])
    need(pin(index_raw)==cfg["index"]["pin"] and blob(index_raw)==cfg["index"]["blob"],"complete transport index and Git identity")
    index=parse(index_raw);scope=index["scope"]
    need(scope["assigned_parts"]==[100,174] and scope["assigned_part_count"]==75
         and scope["assigned_bytes"]==4915200 and scope["H_concurrency"]==1,"fixed assigned range")
    need(scope["files"]["tar"]["path"]=="/data/heptatorch-ng6-singlelinear160-v4-complete-transport-r156-v1/complete-runtime.tar.gz"
         and scope["files"]["tar"]["gzip"]=={"bytes":22916056,"sha256":"9aeffc95a3ffcc31cd6fe89b0efb8a2020609a41e338b7d04f05e1e593f52a3c"},"original completed archive identity")
    version="2067:3670744:22916056:1797622982783816616:1797622982783816616"
    need(scope["fixed_version"]==version,"original immutable-read version")
    before={}
    source_rows=[]
    for row in index["sources"]:
        raw=read(root/row["path"])
        need(pin(raw)=={k:row[k] for k in ("bytes","sha256")} and blob(raw)==row["blob"],"complete original transport source")
        before[row["path"]]=raw;source_rows.append(row)
    file_info=next(r for r in source_rows if r["path"]=="original-file-info.json")
    original_info=parse(before[file_info["path"]])
    need(not original_info.get("isError",False),"successful original file identity")
    info=structured(original_info)
    need(info["path"]==scope["files"]["tar"]["path"] and info["size"]==22916056
         and info["sha256"]==scope["files"]["tar"]["gzip"]["sha256"] and info["version"]==version,
         "whole original regular-file info binding")
    recovered={}
    response_rows=[]
    failed=0
    for row in index["responses"]:
        match=re.fullmatch(r"transport/tar/part-(\d{3})-attempt-(\d{2})\.json",row["path"])
        need(match is not None and row["part"]==int(match[1]) and row["attempt"]==int(match[2])
             and 100<=row["part"]<=174,"every response belongs only to exact assigned slice")
        need(row["path"] not in before,"unique original response path")
        raw=read(root/row["path"])
        need(pin(raw)=={k:row[k] for k in ("bytes","sha256")} and blob(raw)==row["blob"],"whole original response and Git blob SHA1")
        before[row["path"]]=raw;result=parse(raw)
        if result.get("isError",False):
            need(row["status"]=="PRESERVED_FAILED_READ" and "chunk" not in row,"failed transport cannot count as bytes")
            failed+=1;response_rows.append(row);continue
        need(row["status"]=="COMPLETE_VERIFIED_CHUNK","successful response explicitly admitted")
        data=structured(result);part=row["part"]
        content=base64.b64decode(data["data_base64"],validate=True)
        need(base64.b64encode(content).decode()==data["data_base64"],"canonical complete base64")
        need(data["path"]==scope["files"]["tar"]["path"] and data["size"]==22916056
             and data["offset"]==part*65536 and data["next_offset"]==(part+1)*65536
             and data["version"]==version and data["eof"] is False and len(content)==65536,
             "every exact original middle range/version/EOF")
        expected={"offset":data["offset"],"next_offset":data["next_offset"],"bytes":len(content),
                  "sha256":hashlib.sha256(content).hexdigest(),"eof":False,"version":version}
        need(expected==row["chunk"] and expected["sha256"]==data["chunk_sha256"],"independent chunk SHA256 and complete stored row")
        need(part not in recovered,"one complete verified response per assigned part")
        recovered[part]=content;response_rows.append(row)
    need(sorted(recovered)==list(range(100,175))
         and index["complete_verified_chunks"]==75 and not index["unread_parts"],"all75 exact parts; no skipped or duplicate bytes")
    digest=hashlib.sha256();size=0
    with (output/"complete-middle.bin").open("xb") as whole:
        for part in range(100,175):
            raw=recovered[part]
            (output/("part-%03d.bin"%part)).write_bytes(raw)
            whole.write(raw);digest.update(raw);size+=len(raw)
    middle={"bytes":size,"sha256":digest.hexdigest()}
    need(size==4915200 and middle==cfg["expected_middle"],"independent Python concatenation equals complete V8 concatenation")
    need(pin(read(output/"complete-middle.bin"))==middle,"entire final middle bytes reread")
    for path,raw in before.items():need(read(root/path)==raw,"every original input wholly reread unchanged")
    need(read(cp)==cr,"entire config reread unchanged")
    report={"status":"PASS_COMPLETE_ASSIGNED_CORRECTED160_TAR_MIDDLE_DATA_ONLY",
            "assigned_parts":[100,174],"parts":75,"offset":6553600,"next_offset":11468800,
            "complete_middle":middle,"original_archive":scope["files"]["tar"],
            "fixed_version":version,"complete_original_sources":source_rows,"complete_original_responses":response_rows,
            "preserved_failed_responses":failed,"all_original_inputs_reread":True,
            "git_blob_sha1_and_whole_sha256_verified":True,"audit":audit,
            "whole_runtime_archive_decompressed":False,"physical_or_numeric_qualification_claimed":False,
            "original_native_Torch_reference_or_observer_executed":False}
    (output/"report.json").write_bytes(encoded(report))
    print(json.dumps({"status":report["status"],"parts":75,"complete_middle":middle,
                      "failed_original_responses":failed,"audit":audit},sort_keys=True))

if __name__=="__main__":main()
