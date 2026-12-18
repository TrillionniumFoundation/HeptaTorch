#!/usr/bin/env python3
import sys
AUDIT={"process_attempts":0,"network_attempts":0}
def audit(event,args):
    if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
        AUDIT["process_attempts"]+=1
        raise RuntimeError("data-only custody reconstruction prohibits child processes")
    if event.startswith("socket."):
        AUDIT["network_attempts"]+=1
        raise RuntimeError("data-only custody reconstruction prohibits networking")
sys.addaudithook(audit)
import base64,gzip,hashlib,io,json,lzma,os,stat,tarfile,time
from pathlib import Path,PurePosixPath
def need(value,message):
    if not value:raise AssertionError(message)
def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"blob":hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest()}
def expected_pin(row):
    return {key:row[key] for key in ("bytes","sha256","blob")}
def identity(st):
    return [st.st_dev,st.st_ino,st.st_size,st.st_mode,st.st_mtime_ns,st.st_ctime_ns,st.st_nlink]
SOURCES={}
def read_regular(path):
    path=str(path)
    need(path.startswith("/") and os.path.realpath(path)==path,"absolute canonical input path")
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        before=os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary single-link input")
        with os.fdopen(fd,"rb",closefd=False) as stream:raw=stream.read()
        after=os.fstat(fd)
        need(identity(before)==identity(after) and len(raw)==before.st_size,"stable complete input")
    finally:os.close(fd)
    record={"path":path,"identity":identity(after),"mode":stat.S_IMODE(after.st_mode),**pin(raw)}
    if path in SOURCES:need(SOURCES[path]==record,"source unchanged since first complete read")
    else:SOURCES[path]=record
    return raw
def write_new(path,raw,mode=0o600):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:stream.write(raw)
    path.chmod(mode)
    need(path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==mode,"all output bytes and mode read back")
    return {"path":str(path),"mode":mode,**pin(raw)}
def compare_all(a,b):
    counts={"objects":0,"arrays":0,"mapping_entries":0,"array_entries":0,"scalar_values":0}
    pending=[(a,b)]
    while pending:
        left,right=pending.pop()
        need(type(left) is type(right),"exact parsed JSON type")
        if isinstance(left,dict):
            need(left.keys()==right.keys(),"every complete JSON mapping key")
            counts["objects"]+=1;counts["mapping_entries"]+=len(left)
            pending.extend((left[key],right[key]) for key in left)
        elif isinstance(left,list):
            need(len(left)==len(right),"every complete JSON array extent")
            counts["arrays"]+=1;counts["array_entries"]+=len(left)
            pending.extend(zip(left,right))
        else:
            need(left==right,"every complete JSON scalar")
            counts["scalar_values"]+=1
    return counts
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated interpreter flags")
request_raw=sys.stdin.buffer.read(1048577)
need(len(request_raw)<=1048576,"bounded full frozen request")
config=json.loads(request_raw)
argv=sys.orig_argv
need("-c" in argv and argv[argv.index("-c")+1]==config["controller_code"],"exact frozen controller body is executing")
root=Path(config["output_root"])
root.mkdir(parents=True,exist_ok=False)
write_new(root/"controller.py",config["controller_code"].encode())
write_new(root/"request.json",request_raw)
started=time.time()
packet_raw=config["packet_text"].encode()
files_raw=config["files_text"].encode()
need(pin(packet_raw)==config["packet_pin"],"complete frozen packet bytes")
need(pin(files_raw)==config["files_pin"],"complete frozen file manifest bytes")
packet=json.loads(packet_raw);manifest=json.loads(files_raw)
package=Path(config["package_root"])
need(read_regular(package/"packet.json")==packet_raw,"remote packet equals frozen complete Git packet")
need(read_regular(package/"files.json")==files_raw,"remote file manifest equals frozen complete Git manifest")
need(pin(files_raw)==packet["files"],"packet names exact full manifest")
need(packet["file_count"]==manifest["file_count"]==214,"frozen all214 file census")
need(packet["logical_bytes"]==manifest["logical_bytes"]==29049046,"frozen complete logical extent")
blocks=[]
parts_checked=[]
for row in packet["parts"]:
    encoded=read_regular(package/row["path"])
    need(pin(encoded)==expected_pin(row),"every complete encoded segment")
    decoded=base64.b64decode(b"".join(encoded.split()),validate=True)
    need(pin(decoded)==row["raw"],"every complete raw segment")
    blocks.append(decoded);parts_checked.append(row["path"])
archive=b"".join(blocks)
need(pin(archive)==packet["archive"],"complete reassembled archive")
need(read_regular(package/"complete.tar.xz")==archive,"complete existing archive equals all Git-pinned pieces")
decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=134217728)
rawtar=decoder.decompress(archive,max_length=41943041)
need(len(rawtar)<=41943040 and decoder.eof and decoder.unused_data==b"","bounded exact XZ stream EOF")
rows={row["path"]:row for row in manifest["files"]}
need(len(rows)==214,"unique frozen members")
selected_names=config["selected_members"]
need(len(selected_names)==2 and set(selected_names)<=set(rows),"two exact original custody members")
selected={}
seen=set()
member_proof=hashlib.sha256()
with tarfile.open(fileobj=io.BytesIO(rawtar),mode="r:") as tar:
    for member in tar:
        name=member.name
        rel=PurePosixPath(name)
        need(member.isfile() and not rel.is_absolute() and ".." not in rel.parts and str(rel)==name and name in rows and name not in seen,"exact all214 ordinary archive member census")
        row=rows[name]
        need(member.size==row["bytes"] and member.mode==row["mode"],"each frozen original member extent and mode")
        extracted=tar.extractfile(member)
        need(extracted is not None,"ordinary member data present")
        data=extracted.read(member.size+1)
        need(pin(data)==expected_pin(row),"every complete original archive member")
        member_proof.update((name+"\0"+row["sha256"]+"\0"+str(row["bytes"])+"\0"+str(row["mode"])+"\n").encode())
        if name in selected_names:selected[name]=data
        seen.add(name)
    need(not any(rawtar[tar.offset:]),"all trailing tar padding is zero")
need(seen==set(rows) and len(seen)==214,"exact whole archived file set")
need(sum(rows[name]["bytes"] for name in seen)==29049046,"all archived logical bytes covered")
need(set(selected)==set(selected_names),"both original custody files recovered")
before=selected[selected_names[0]]
after=selected[selected_names[1]]
need(before==after and pin(before)==config["custody_pin"],"original whole before and after are exactly equal")
original=json.loads(before)
need(original["files"]==17467 and original["official_members"]==12567,"original full private and official census")
need(original["all_complete_inputs_unchanged"] is True and original["status"]=="PASS_COMPLETE17467_AND_OFFICIAL12567_NEW_CI_PREFIX","original whole custody success")
need(original["Torch_executed"] is False and original["native_executed"] is False and original["processes_started"]==0,"original custody performed no numerical execution")
original_counts=compare_all(original,json.loads(after))
restored=[]
for name in selected_names:
    restored.append(write_new(root/"reference100"/PurePosixPath(name).name,selected[name],rows[name]["mode"]))
comparisons=[]
for path in config["actual_custody_paths"]:
    actual=read_regular(path)
    need(pin(actual)==config["custody_pin"] and actual==before,"every full actual reference custody byte equals full original")
    actual_doc=json.loads(actual)
    counts=compare_all(original,actual_doc)
    need(counts==original_counts,"every actual comparison covers the same complete JSON shape")
    comparisons.append({"path":path,"pin":pin(actual),"all_bytes_identical":True,"all_entries_identical":True,"compared_json":counts})
compressed=gzip.compress(before,compresslevel=9,mtime=0)
need(gzip.decompress(compressed)==before,"complete deterministic gzip decompression matches original")
gzip_row=write_new(root/"complete-private-custody.json.gz",compressed)
compressed_parts=[]
for index,start in enumerate(range(0,len(compressed),45000)):
    part=compressed[start:start+45000]
    encoded=base64.b64encode(part)+b"\n"
    out=write_new(root/("custody-part-%04d.b64"%index),encoded)
    out["raw"]=pin(part);compressed_parts.append(out)
need(b"".join(base64.b64decode(Path(row["path"]).read_bytes(),validate=False) for row in compressed_parts)==compressed,"every written custody transport part reassembled")
for path in tuple(SOURCES):read_regular(path)
need(AUDIT=={"process_attempts":0,"network_attempts":0},"zero child-process or network attempts")
report={
 "schema":"heptatorch.complete-private-custody-reconstruction.r146.v1",
 "status":"PASS_ALL214_AND_COMPLETE_ACTUAL_CUSTODY_COMPARISONS",
 "controller":pin(config["controller_code"].encode()),"request":pin(request_raw),
 "packet":pin(packet_raw),"manifest":pin(files_raw),"archive":pin(archive),
 "all_archive_parts_verified":parts_checked,"all_archive_files_verified":len(seen),
 "all_archive_logical_bytes_verified":29049046,"member_sequence_proof_sha256":member_proof.hexdigest(),
 "original_complete_custody":pin(before),"original_private_files":17467,"original_official_members":12567,
 "original_before_after_all_bytes_identical":True,"original_before_after_all_entries_identical":True,
 "complete_parsed_comparison_counts":original_counts,"restored":restored,
 "actual_custody_comparisons":comparisons,"actual_custody_file_count":len(comparisons),
 "gzip":gzip_row,"gzip_parts":compressed_parts,
 "source_files_all_complete_and_unchanged":list(SOURCES.values()),
 "new_numerical_execution":False,"new_private_installation_scan":False,"Torch_executed":False,"native_executed":False,
 "processes_started":0,"audit":AUDIT,"elapsed_seconds":time.time()-started,
 "scope":"Full original published custody records reconstructed and compared with complete actual reference custody files; no execution of Torch or native and no new installation qualification."
}
report_raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
report_row=write_new(root/"report.json",report_raw)
print(json.dumps({"status":report["status"],"report":report_row,"actual_custody_file_count":len(comparisons),"gzip":gzip_row,"gzip_parts":len(compressed_parts),"audit":AUDIT},sort_keys=True))
