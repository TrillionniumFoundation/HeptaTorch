import base64,hashlib,json,lzma,os,stat,sys,tarfile,time,traceback,urllib.error,urllib.request
from pathlib import Path,PurePosixPath
OUT=Path("/tmp/heptatorch_corrected2364_archive_recovery_ci_v1")
START=time.monotonic()
def require(ok,text):
    if not ok:raise AssertionError(text)
def identity(b):
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def check(b,p):
    r=identity(b);require(r["bytes"]==p["bytes"] and r["sha256"]==p["sha256"],"whole bytes/SHA")
    g=p.get("git",p.get("git_blob_sha1"))
    if g is not None:require(r["git"]==g,"whole Git")
    return r
def write(path,b,mode=0o600):
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
    with os.fdopen(fd,"wb") as f:f.write(b);f.flush();os.fsync(f.fileno());os.fchmod(f.fileno(),mode)
    return identity(b)
def write_json(path,value):
    return write(path,(json.dumps(value,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode())
def read(path,limit):
    a=path.lstat();require(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and a.st_size<=limit,"regular bounded file")
    b=path.read_bytes();z=path.lstat()
    keys=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink")
    require(tuple(getattr(a,k) for k in keys)==tuple(getattr(z,k) for k in keys),"stable file")
    return b,dict(zip(keys,(getattr(z,k) for k in keys)))
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):raise RuntimeError("HTTP redirect refused")
OPENER=urllib.request.build_opener(NoRedirect())
CACHE={};REQUESTS=0
def fetch(pin):
    global REQUESTS
    require(time.monotonic()-START<550,"bounded restoration time")
    git=pin["git"];require(len(git)==40 and all(c in "0123456789abcdef" for c in git),"fixed Git id")
    if git in CACHE:
        b,_=read(CACHE[git],16<<20);check(b,pin);return b
    route=CFG["routes"][git];url=route["url"]
    prefix="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+CFG["publication_commit"]+"/"
    require(url.startswith(prefix) and "?" not in url and "#" not in url and route["git"]==git,"immutable public raw route")
    n=REQUESTS;REQUESTS+=1
    event={"method":"GET","url":url,"authorization_supplied":False,"retry":False,"timeout_seconds":20,"body_timeout_seconds":90,"expected":pin}
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"HeptaTorch-Archive-Recovery-v934"},method="GET")
        with OPENER.open(req,timeout=20) as response:
            event["status"]=response.status;event["headers"]=list(response.headers.items());event["final_url"]=response.geturl()
            require(response.status==200 and response.geturl()==url,"exact raw GET")
            response.fp.raw._sock.settimeout(90)
            b=response.read(pin["bytes"]+1);require(len(b)<=pin["bytes"],"whole raw response bound")
        check(b,pin)
        p=OUT/"blobs"/(git+".body");write(p,b);CACHE[git]=p
        event["body"]=identity(b);event["result"]="VERIFIED_WHOLE"
        write_json(OUT/"http"/("%03d.json"%n),event)
        return b
    except BaseException as e:
        if isinstance(e,urllib.error.HTTPError):
            raw=e.read(65537);event["status"]=e.code;event["headers"]=list(e.headers.items())
            event["error_body"]=write(OUT/"http"/("%03d-error.bin"%n),raw);event["error_body_truncated"]=len(raw)>65536
        event["error_type"]=type(e).__name__;event["error"]=str(e);event["traceback"]=traceback.format_exc()
        write_json(OUT/"http"/("%03d-failure.json"%n),event);raise
def decode(archive,target,bound):
    d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=256<<20);total=0
    fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with archive.open("rb") as f,os.fdopen(fd,"wb") as out:
        while True:
            part=f.read(65536)
            if not part:break
            require(not d.eof,"trailing XZ bytes")
            while True:
                raw=d.decompress(part,max_length=65536);part=b"";total+=len(raw)
                require(total<=bound,"decoded TAR upper bound");out.write(raw)
                if d.eof:require(d.unused_data==b"","unused compressed bytes");break
                if d.needs_input:break
            if d.eof:require(f.read(1)==b"","trailing compressed stream")
        require(d.eof and not d.unused_data,"complete single XZ")
        out.flush();os.fsync(out.fileno())
    return total
def target(root,name):
    p=PurePosixPath(name)
    require(name and len(name)<=4096 and not p.is_absolute() and str(p)==name,"canonical member path")
    require(all(x not in ("",".","..") for x in p.parts),"safe relative path")
    parent=root
    for part in p.parts[:-1]:
        parent/=part
        try:parent.mkdir(mode=0o700)
        except FileExistsError:pass
        require(stat.S_ISDIR(parent.lstat().st_mode),"ordinary parent")
    return root.joinpath(*p.parts)
def restore(name,s,fmap,parts):
    index=json.loads(fetch(s["transport_index"]));manifest=json.loads(fetch(s["manifest"]))
    require(manifest["files"]==s["files"] and manifest["bytes"]==s["bytes"],"stage census")
    require(set(manifest["members"])==set(fmap["members"]),"full map names")
    for path,row in manifest["members"].items():
        require(fmap["members"][path]==[row["bytes"],row["sha256"],row["git_blob_sha1"],row["mode"]],"full map identity")
    root=OUT/"stages"/name;root.mkdir(mode=0o700)
    archive=OUT/"archives"/(name+".tar.xz");position=0
    fd=os.open(archive,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,"wb") as f:
        for row in index["parts"]:
            key=row["name"] if name=="cold" else name+"/"+row["name"]
            pin=parts[key];require(pin["git"]==row["text"]["git" if name=="cold" else "git_blob_sha1"] and pin["bytes"]==row["text"]["bytes"] and pin["sha256"]==row["text"]["sha256"],"actual carrier mapping")
            b=fetch(pin);require(b.isascii(),"base64 ASCII");raw=base64.b64decode(b,validate=True);check(raw,row["raw"])
            require(row["offset"]==position,"contiguous offsets");f.write(raw);position+=len(raw)
        f.flush();os.fsync(f.fileno())
    b,physical=read(archive,32<<20);check(b,index["archive"]);check(b,s["archive"])
    require(position==s["archive"]["bytes"],"archive size")
    tar=OUT/"archives"/(name+".tar");decoded=decode(archive,tar,s["bytes"]+s["files"]*8192+(1<<20))
    found={};last=0
    with tarfile.open(tar,mode="r:") as tf:
        for member in tf:
            require(member.isfile() and not member.issym() and not member.islnk(),"only regular members")
            require(member.name in manifest["members"] and member.name not in found,"exact unique member")
            row=manifest["members"][member.name];require(member.size==row["bytes"] and member.mode==row["mode"],"original mode and size")
            inp=tf.extractfile(member);require(inp is not None,"member stream")
            path=target(root,member.name);fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
            h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(member.size).encode()+b"\0");count=0
            with inp,os.fdopen(fd,"wb") as out:
                while True:
                    chunk=inp.read(65536)
                    if not chunk:break
                    count+=len(chunk);require(count<=member.size,"bounded member");h.update(chunk);g.update(chunk);out.write(chunk)
                require(count==member.size and h.hexdigest()==row["sha256"] and g.hexdigest()==row["git_blob_sha1"],"whole member")
                out.flush();os.fsync(out.fileno());os.fchmod(out.fileno(),member.mode)
            data,fresh=read(path,max(1,member.size));check(data,row)
            require(stat.S_IMODE(fresh["st_mode"])==row["mode"],"restored mode")
            found[member.name]={"bytes":row["bytes"],"sha256":row["sha256"],"git":row["git_blob_sha1"],"mode":row["mode"],"new_physical":fresh}
            last=max(last,member.offset_data+((member.size+511)//512)*512)
    require(set(found)==set(manifest["members"]) and sum(x["bytes"] for x in found.values())==s["bytes"],"whole member census")
    with tar.open("rb") as f:
        f.seek(last)
        while True:
            tail=f.read(65536)
            if not tail:break
            require(not any(tail),"zero TAR tail")
    records=write_json(OUT/"reports"/(name+"-members.json"),found)
    result={"name":name,"status":"PASS_WHOLE_ARCHIVE_AND_MEMBERS","root":str(root),"archive":identity(b),"new_archive_physical":physical,"original_manifest":s["manifest"],"original_index":s["transport_index"],"decoded_tar_bytes":decoded,"files":len(found),"bytes":s["bytes"],"new_member_records":records}
    if "native/cases.jsonl" in found:result["cases_jsonl"]={"path":str(root/"native/cases.jsonl"),**found["native/cases.jsonl"]}
    write_json(OUT/"reports"/(name+".json"),result)
    print(json.dumps({k:result[k] for k in ("name","status","root","files","bytes")},sort_keys=True),flush=True)
    return result
CREATED=False
try:
    require(len(sys.argv)==3,"exact file-entry argv")
    cfg_raw,_=read(Path(sys.argv[2]).resolve(strict=True),1<<20)
    require(hashlib.sha256(cfg_raw).hexdigest()==sys.argv[1],"exact config identity")
    CFG=json.loads(cfg_raw);require(CFG["out"]==str(OUT),"fixed destination")
    require(len(CFG["publication_commit"])==40 and all(c in "0123456789abcdef" for c in CFG["publication_commit"]),"immutable publication")
    require(str(OUT.parent.resolve(strict=True))=="/tmp","original parent")
    space=os.statvfs(OUT.parent);require(space.f_bavail*space.f_frsize>=1<<30,"1GiB recovery capacity")
    OUT.mkdir(mode=0o700);CREATED=True
    for name in ("http","blobs","archives","stages","reports"):(OUT/name).mkdir(mode=0o700)
    write(OUT/"request-config.json",cfg_raw)
    require(Path(sys.argv[0]).resolve(strict=True)==Path(__file__).resolve(strict=True),"real Python file entry")
    code,_=read(Path(__file__).resolve(strict=True),1<<20)
    require(hashlib.sha256(code).hexdigest()==CFG["controller_sha256"],"executing source identity")
    write(OUT/"controller.py",code)
    write_json(OUT/"invocation.json",{"argv":sys.argv,"orig_argv":sys.orig_argv,"executable":sys.executable,"version":sys.version,"original_free_bytes":space.f_bavail*space.f_frsize,"no_subprocess":True})
    master=json.loads(fetch(CFG["master"]))
    filemap=json.loads(fetch(master["complete_6186_member_filemap"]))
    inventory=json.loads(fetch(master["all_41_carriers_and_12_full_texts"]))
    parts={**inventory["cold_parts"],**inventory["finite_parts_and_indices"]}
    results=[]
    for name in ("select144-execution-v1","slice264-execution-v1","select144-pure-v1","slice264-pure-v1","cold"):
        results.append(restore(name,master["stages"][name],filemap["stages"][name],parts))
    require(sum(x["files"] for x in results)==6186 and sum(x["bytes"] for x in results)==190896871,"five-stage total")
    report={"schema":"heptatorch.corrected2364.ci-archive-recovery.v1","status":"PASS_FIVE_ARCHIVES_ALL6186_MEMBERS","master":CFG["master"],"out":str(OUT),"stages":results,"files":6186,"bytes":190896871,"unique_downloads":len(CACHE),"http_requests":REQUESTS,"elapsed_seconds":time.monotonic()-START,"native_executed":False,"pure_executed":False,"cold_executed":False,"Torch_executed":False,"all_restored_physical_metadata_is_new":True}
    pin=write_json(OUT/"recovery-report.json",report)
    print(json.dumps({"status":report["status"],"report":pin,"out":str(OUT),"files":6186,"bytes":190896871,"http_requests":REQUESTS},sort_keys=True),flush=True)
except BaseException as e:
    failure={"schema":"heptatorch.corrected2364.ci-archive-recovery-failure.v1","error_type":type(e).__name__,"error":str(e),"traceback":traceback.format_exc(),"out_created":CREATED,"http_requests":REQUESTS,"elapsed_seconds":time.monotonic()-START,"no_product_executed":True,"automatic_retry":False}
    if CREATED:
        try:write_json(OUT/"failure.json",failure)
        except BaseException:pass
    print(json.dumps(failure,sort_keys=True),file=sys.stderr,flush=True)
    raise
