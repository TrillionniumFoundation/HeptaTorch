#!/usr/bin/env python3
"""Restore only complete, manifest-matching originals from the fixed108-part prefix."""
import argparse,base64,hashlib,json,os,resource,signal,stat,sys,time,traceback,zlib
from pathlib import Path
LEDGER={"bytes":73715,"sha256":"6a4f8796914822485b42e688969f9ccc0a1696d7c648bb1ca50366a5fc4ad7af","git_blob_sha":"7edd3525e8a8a883d1807d70d0abb5f71e339dfc"}
MANIFEST={"bytes":116250,"sha256":"341d28ba0a6b91af2ff18d164704c2140230866cedc96717bebc08bb108c0d32"}
PREFIX={"bytes":10616832,"sha256":"fef6594bd2a673796bb7ff28ab58a1af4b4972897d016f64ec7989d1f4b2ae14"}
DECODED={"bytes":60345707,"sha256":"538c41519422e3044ccd2d7ab02660e68cf75a605fbcfcd6d569f27a27493527"}
CAPSULE={"bytes":16695296,"sha256":"2fa457db8283fa49625305c0c9f0537f4b9cd8aea44d41eb8761e6fb3c17f47d"}
DECODED_CAP=92702720
PARTIAL={"kind":"partial-tar-member","name":"objects/a0da51554a1bd41f143f9aa33f5bdff719b9fe4974ae91096140a3dbbadcafeb","header_offset":59876352,"body_offset":59876864,"expected_bytes":487715,"available_body_bytes":468843,"expected_padded_end":60364800}
TARGETS={
 "runtime.hepta":{"bytes":15674964,"sha256":"917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2","body_offset":21281792,"padded_end":36957184},
 "link.request.bin":{"bytes":20700500,"sha256":"9f0969e952e8e3f5f0b762359149eb5b3c304ed28122decc0979ff8b7b722e5f","body_offset":38866944,"padded_end":59567616},
 "stack-linker-session":{"bytes":450560,"sha256":"9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322","body_offset":37967872,"padded_end":38418432}}
WATCH={}
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def gid(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def ver(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def absolute(p):
    p=Path(p);need(p.is_absolute()and str(p)==os.path.normpath(str(p)),"normalized absolute path");return p
def relative(s):
    need(isinstance(s,str)and s and not s.startswith("/")and "\\"not in s and "\0"not in s and all(x not in ("",".","..")for x in s.split("/")),"safe original relative path");return s
def doc(b):
    def pairs(rows):
        d={}
        for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
        return d
    return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda v:(_ for _ in ()).throw(ValueError(v)))
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def whole(path,want=None,watch=True):
    path=absolute(path);handles=[];fd=None
    try:
        parent=os.open(path.anchor,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW);handles.append(parent)
        for name in path.parts[1:-1]:
            parent=os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent);handles.append(parent)
        fd=os.open(path.name,os.O_RDONLY|os.O_NONBLOCK|os.O_NOFOLLOW,dir_fd=parent)
        before=os.fstat(fd);need(stat.S_ISREG(before.st_mode),"regular whole file");chunks=[]
        while True:
            b=os.read(fd,262144)
            if not b:break
            chunks.append(b)
        raw=b"".join(chunks);after=os.fstat(fd)
        need(ver(before)==ver(after)==ver(os.stat(path.name,dir_fd=parent,follow_symlinks=False))and len(raw)==before.st_size,"complete EOF and unchanged nine fields")
    finally:
        if fd is not None:os.close(fd)
        for h in reversed(handles):os.close(h)
    row={"path":str(path),**pin(raw),"git_blob_sha":gid(raw),"entity":ver(after),"EOF":True}
    if want:
        need(pin(raw)=={k:want[k]for k in ("bytes","sha256")},"complete expected bytes/SHA")
        if"git_blob_sha"in want:need(row["git_blob_sha"]==want["git_blob_sha"],"complete expected Git blob")
    if watch:
        if str(path)in WATCH:need(WATCH[str(path)]==row,"same physical input throughout")
        else:WATCH[str(path)]=row
    return raw,row
def write(path,raw):
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,"wb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
    got,row=whole(path,pin(raw),watch=False);need(got==raw,"whole create-only output inverse");return row
def parse_tar_prefix(a):
    p=0;rows=[];seen=set();stop=None
    def field(start,n):
        b=a[start:start+n];left,sep,right=b.partition(b"\0")
        need(not sep or not any(right),"tar trailing NUL bytes");need(all(32<=q<=126 for q in left),"ASCII tar text")
        return left.decode("ascii")
    def octal(start,n):
        b=a[start:start+n].strip(b" \0");need(b and all(48<=q<=55 for q in b),"strict octal tar field");return int(b,8)
    while p<len(a):
        if p+512>len(a):stop={"kind":"partial-tar-header","offset":p,"available":len(a)-p};break
        h=a[p:p+512]
        if not any(h):
            need(p+1024<=len(a)and not any(a[p:]),"complete zero tar ending")
            stop={"kind":"tar-end","offset":p};break
        need(sum(h[:148])+8*32+sum(h[156:])==octal(p+148,8),"tar header checksum")
        need(field(p+257,6)=="ustar"and field(p+263,2)=="00"and h[156]in (0,48)and field(p+157,100)=="","regular USTAR without links/extensions")
        name=field(p,100);prefix=field(p+345,155);name=relative(prefix+"/"+name if prefix else name)
        need(name not in seen,"unique tar member")
        n=octal(p+124,12);body=p+512;end=body+((n+511)//512)*512
        need(end<=DECODED_CAP,"tar original decoded bound")
        if end>len(a):
            stop={"kind":"partial-tar-member","name":name,"header_offset":p,"body_offset":body,"expected_bytes":n,"available_body_bytes":min(n,max(0,len(a)-body)),"expected_padded_end":end};break
        need(not any(a[body+n:end]),"zero whole member padding")
        rows.append({"name":name,"header_offset":p,"body_offset":body,"bytes":n,"padded_end":end});seen.add(name);p=end
    return rows,stop,p
def timeout(signum,frame):raise TimeoutError("independent byte restoration wall bound")
def make_root(path):
    handles=[];parent=os.open(path.anchor,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW);handles.append(parent)
    try:
        for name in path.parts[1:-1]:
            parent=os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent);handles.append(parent)
        os.mkdir(path.name,0o700,dir_fd=parent)
        need(stat.S_ISDIR(os.stat(path.name,dir_fd=parent,follow_symlinks=False).st_mode),"new regular output directory")
    finally:
        for fd in reversed(handles):os.close(fd)
def main():
    started=time.monotonic();resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
    signal.signal(signal.SIGALRM,timeout);signal.alarm(90)
    ap=argparse.ArgumentParser();ap.add_argument("--ledger",type=Path,required=True);ap.add_argument("--parts",type=Path,required=True);ap.add_argument("--output",type=Path,default=Path("/tmp/heptatorch-original65-prefix-restoration-v1"));q=ap.parse_args()
    q.ledger=absolute(q.ledger);q.parts=absolute(q.parts);q.output=absolute(q.output);make_root(q.output)
    write(q.output/"REQUEST.json",enc({"argv":sys.argv,"limits":{"CPU_seconds":60,"wall_seconds":90,"AS_bytes":1<<30},"scope":"independent byte-only restoration; original model/SOURCE limits untouched","native_executed":False,"gzip_CRC_ISIZE_EOF_qualified":False}))
    try:
        controller,controller_row=whole(Path(__file__).absolute());ledger_raw,ledger_row=whole(q.ledger,LEDGER);L=doc(ledger_raw)
        need(L["schema"]=="heptatorch.local-original65.partial-transport-custody.v1"and L["status"]=="PARTIAL108_OF170_EXECUTOR_TRANSPORT_DISCONNECTED","fixed transport status")
        need(L["completed_parts"]==108 and L["required_parts"]==170 and len(L["fully_Git_read_back_parts"])==108 and len(L["expected_parts"])==170,"complete original transport population")
        need(L["expected_complete_capsule"]==CAPSULE and L["expected_complete_tar"]=={"bytes":DECODED_CAP,"sha256":"d8e0bccc5c5ce35527fa180c0c1e6d8f42ff6953f7182660f6cd945c1a8747e9"},"complete historical archive pins")
        need({k:L["expected_manifest"][k]for k in MANIFEST}==MANIFEST and L["complete_capsule_Git_custody"]is False and L["runtime_qualified"]is False,"manifest pin and original scope")
        need(set(p.name for p in q.parts.iterdir())=={str(i).zfill(3)+".json"for i in range(108)},"closed original108 part directory")
        seen_expected=set()
        for i,e in enumerate(L["expected_parts"]):
            need(e["index"]==i and e["offset"]==i*98304 and type(e["bytes"])is int and e["bytes"]>0 and len(e["sha256"])==64 and all(c in "0123456789abcdef"for c in e["sha256"])and e["path"]not in seen_expected,"all170 expected part metadata/order");seen_expected.add(e["path"])
        chunks=[];part_rows=[];offset=0;used=set()
        for i,p in enumerate(L["fully_Git_read_back_parts"]):
            e=L["expected_parts"][i];need(e["index"]==i and e["offset"]==offset and e["bytes"]==p["bytes"]and e["sha256"]==p["sha256"]and p["path"].endswith("/"+str(i).zfill(3)+".json")and p["sha"]not in used,"original ordered part/Git mapping");used.add(p["sha"])
            raw,row=whole(q.parts/(str(i).zfill(3)+".json"),{"bytes":p["bytes"],"sha256":p["sha256"],"git_blob_sha":p["sha"]});x=doc(raw)
            need(set(x)=={"chunk","compressed_capsule","data_base64","eof","index","next_offset","offset","schema"}and x["schema"]=="heptatorch.complete-capsule.transport-part.v1","strict original part schema")
            b=base64.b64decode(x["data_base64"],validate=True);need(base64.b64encode(b).decode()==x["data_base64"],"canonical complete base64")
            need(x["index"]==i and x["offset"]==offset and len(b)==98304 and pin(b)==x["chunk"]and x["next_offset"]==offset+len(b)and x["eof"]is False and x["compressed_capsule"]==CAPSULE,"complete chunk/offset/SHA/EOF")
            chunks.append(b);part_rows.append({"index":i,"offset":offset,"chunk":pin(b),"raw":row});offset=x["next_offset"]
        compressed=b"".join(chunks);del chunks
        need(offset==PREFIX["bytes"]and pin(compressed)==PREFIX,"entire exact compressed prefix")
        d=zlib.decompressobj(31);decoded=d.decompress(compressed,DECODED_CAP+1)
        need(len(decoded)<=DECODED_CAP and not d.eof and not d.unused_data and not d.unconsumed_tail,"bounded incomplete single gzip prefix; no full CRC/ISIZE/EOF claim")
        need(pin(decoded)==DECODED,"whole standard-zlib prefix equals independently frozen V8 bytes")
        rows,partial,record_end=parse_tar_prefix(decoded)
        need(len(rows)==114 and rows[0]["name"]=="MANIFEST.json"and rows[0]["bytes"]==MANIFEST["bytes"]and partial==PARTIAL and record_end==59876352,"exact complete member population and retained partial boundary")
        first=rows[0];manifest_raw=decoded[first["body_offset"]:first["body_offset"]+first["bytes"]]
        need(pin(manifest_raw)==MANIFEST,"entire original manifest SHA");M=doc(manifest_raw)
        need(M["logical_file_count"]==334 and M["unique_contents"]==188 and M["logical_bytes"]==125670508 and M["unique_bytes"]==92438923,"entire original census")
        need(M["original_versions_are_historical"]is True and M["reconstruction_creates_new_physical_entities"]is True,"historical/new physical identities")
        for k in ("aggregate_cgroup_admission","machine64_gate_admission","runtime_qualified","supervised65_gate_admission"):need(M[k]is False,"preserve original qualification "+k)
        by_hash={};names=set();logical_bytes=0
        for f in M["logical_files"]:
            name=relative(f["path"]);sha=f["sha256"];n=f["bytes"]
            need(name not in names and type(n)is int and n>=0 and len(sha)==64 and all(c in "0123456789abcdef"for c in sha),"unique complete logical path/pin");names.add(name);logical_bytes+=n
            item=by_hash.setdefault(sha,{"bytes":n,"sha256":sha,"logical_paths":[]})
            need(item["bytes"]==n,"same original hash/size");item["logical_paths"].append(name)
        need(len(names)==334 and logical_bytes==125670508 and len(by_hash)==188 and sum(x["bytes"]for x in by_hash.values())==92438923,"complete manifest independently recounted")
        recovered={};unique_bytes=logical_count=logical_recovered_bytes=0
        for r in rows[1:]:
            need(r["name"].startswith("objects/")and len(r["name"])==72,"original object name");sha=r["name"][8:]
            need(sha in by_hash and sha not in recovered and by_hash[sha]["bytes"]==r["bytes"],"unique complete member/manifest mapping")
            b=memoryview(decoded)[r["body_offset"]:r["body_offset"]+r["bytes"]]
            need(pin(b)=={"bytes":r["bytes"],"sha256":sha},"entire complete member SHA")
            item={**r,"sha256":sha,"logical_paths":by_hash[sha]["logical_paths"]};recovered[sha]=item
            unique_bytes+=r["bytes"];logical_count+=len(item["logical_paths"]);logical_recovered_bytes+=r["bytes"]*len(item["logical_paths"])
        need(len(recovered)==113 and unique_bytes==59671587 and logical_count==168 and logical_recovered_bytes==86551602,"exact complete recovered population")
        for name,want in TARGETS.items():
            r=recovered[want["sha256"]];need(all(r[k]==v for k,v in want.items()),"entire named consumer input "+name)
        objects=q.output/"objects";paths=q.output/"original-paths";exports=q.output/"exports"
        objects.mkdir(mode=0o700);paths.mkdir(mode=0o700);exports.mkdir(mode=0o700)
        write(q.output/"ORIGINAL_MANIFEST.json",manifest_raw)
        for sha,r in sorted(recovered.items()):
            b=memoryview(decoded)[r["body_offset"]:r["body_offset"]+r["bytes"]]
            write(objects/sha,b)
            for name in r["logical_paths"]:
                dest=paths/relative(name);dest.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
                os.link(objects/sha,dest,follow_symlinks=False)
        for name,want in TARGETS.items():os.link(objects/want["sha256"],exports/name,follow_symlinks=False)
        # Observe new entities only after all create-only aliases are established.
        object_rows=[];logical_rows=[];export_rows={}
        for sha,r in sorted(recovered.items()):
            b,row=whole(objects/sha,{"bytes":r["bytes"],"sha256":sha},watch=False);object_rows.append({"tar_member":r,**row})
            for name in r["logical_paths"]:
                b,alias=whole(paths/name,{"bytes":r["bytes"],"sha256":sha},watch=False)
                need(alias["entity"]==row["entity"],"exact newly created object/path alias")
                logical_rows.append({"original_relative_path":name,**alias})
        for name,want in TARGETS.items():
            b,row=whole(exports/name,want,watch=False)
            source=next(x for x in object_rows if x["sha256"]==want["sha256"])
            need(row["entity"]==source["entity"],"exact newly created consumer alias");export_rows[name]=row
        need(len(object_rows)==113 and len(logical_rows)==168 and set(p.name for p in objects.iterdir())==set(recovered),"closed complete object output census")
        observed_paths={p.relative_to(paths).as_posix()for p in paths.rglob("*")if p.is_file()}
        need(observed_paths=={x["original_relative_path"]for x in logical_rows},"closed exact original path output census")
        for path,before in list(WATCH.items()):whole(Path(path),before)
        for row in object_rows+logical_rows+list(export_rows.values()):
            b,after=whole(Path(row["path"]),row,watch=False);need(after["entity"]==row["entity"],"entire new entity final read")
        need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60)and resource.getrlimit(resource.RLIMIT_AS)==(1<<30,1<<30),"unchanged independent restoration limits")
        elapsed=time.monotonic()-started;usage=resource.getrusage(resource.RUSAGE_SELF)
        need(elapsed<90 and usage.ru_utime+usage.ru_stime<60,"actual bounded byte restoration")
        missing=[v for k,v in sorted(by_hash.items())if k not in recovered]
        need(len(missing)==75 and sum(x["bytes"]for x in missing)==32767336,"entire missing content set unchanged")
        report={"schema":"heptatorch.original65.standard-python-prefix-restoration.v1","status":"PASS_ONLY_COMPLETE_ORIGINAL_PREFIX_MEMBERS_MATERIALIZED","controller":controller_row,"input_ledger":ledger_row,"all108_parts":part_rows,"original_complete_capsule":CAPSULE,"compressed_prefix":pin(compressed),"decompressed_prefix":pin(decoded),"decoded_cap":DECODED_CAP,"zlib_runtime_version":zlib.ZLIB_RUNTIME_VERSION,"gzip_deflate_EOF_observed":False,"gzip_CRC_ISIZE_EOF_qualified":False,"complete_archive_custody":False,"tar_EOF_observed":False,"partial_member":partial,"partial_member_body_published_as_original":False,"partial_bytes_retained_in_immutable_original_transport":True,"original_manifest":MANIFEST,"population":{"original_unique":188,"original_logical":334,"recovered_unique":113,"recovered_unique_bytes":59671587,"recovered_logical":168,"recovered_logical_bytes":86551602,"missing_unique":75,"missing_unique_bytes":32767336},"new_object_entities":object_rows,"new_original_path_entities":logical_rows,"new_consumer_paths":export_rows,"missing_contents":missing,"all_new_original_byte_outputs_complete_and_SHA_verified":True,"new_paths_are_create_only_aliases_of_new_owned_complete_objects":True,"original_physical_identities_inherited":False,"original_manifest_entities_are_historical":True,"elapsed_seconds":elapsed,"CPU_seconds":usage.ru_utime+usage.ru_stime,"max_RSS_KiB":usage.ru_maxrss,"limits":{"CPU_seconds":60,"wall_seconds":90,"AS_bytes":1<<30},"aggregate_cgroup_admission":False,"native_executed":False,"linker_executed":False,"finite_Owner_model_executed":False,"full_SOURCE_admission":None,"runtime_qualified":False}
        rp=write(q.output/"REPORT.json",enc(report))
        need(time.monotonic()-started<90,"complete restoration report within budget");signal.alarm(0)
        print(json.dumps({"status":report["status"],"report":rp,"consumer_paths":export_rows,"recovered_unique":113,"recovered_logical":168,"gzip_CRC_ISIZE_EOF_qualified":False,"native_executed":False},sort_keys=True))
        return 0
    except BaseException as exc:
        signal.alarm(0)
        failure={"schema":"heptatorch.original65.standard-python-prefix-restoration-failure.v1","status":"FAIL_CLOSED_NO_RESTORATION_QUALIFICATION","error":repr(exc),"traceback":traceback.format_exc(),"elapsed_seconds":time.monotonic()-started,"observed_input_entities":list(WATCH.values()),"outputs_may_be_partial_and_are_unqualified":True,"gzip_CRC_ISIZE_EOF_qualified":False,"native_executed":False,"runtime_qualified":False}
        try:write(q.output/"FAILURE.json",enc(failure))
        except BaseException:pass
        print(json.dumps({"status":failure["status"],"error":repr(exc)},sort_keys=True),file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
