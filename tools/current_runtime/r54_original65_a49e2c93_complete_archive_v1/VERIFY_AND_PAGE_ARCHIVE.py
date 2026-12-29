import base64,hashlib,io,json,lzma,os,resource,signal,stat,sys,tarfile,time
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(30)
started=time.monotonic()
cpu_started=time.process_time()
q=json.loads(sys.stdin.buffer.read(65537))
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def sid(st):return {k:str(getattr(st,"st_"+k))for k in("dev","ino","mode","nlink","uid","gid","size","mtime_ns","ctime_ns")}
root="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
source=root+"/r54-module80-cold-v4/COMPLETE_COLD_ORIGINALS.tar.xz"
output=root+"/r54-original65-a49e2c93-archive-transport-root-v1"
need(set(q)=={"schema","source","output","custody_whole_utf8","summary_whole_utf8"}and q["schema"]=="heptatorch.original65-complete-archive-transport.v1","exact request")
need(q["source"]==dict(path=source,bytes=3378708,sha256="230c47ba38f741fc8073ebb9c0afa42ad644343306b5da7384793af5217f24cd")and q["output"]==output,"fixed archive and isolated output")
need(pin(q["custody_whole_utf8"].encode())==dict(bytes=31695,sha256="469c09acf564431014eb09b772f3f010431e183fda423e49a66b2f474001d45b"),"whole original custody")
need(pin(q["summary_whole_utf8"].encode())==dict(bytes=790,sha256="68d46b527e8c80f68cc4f8ee23ee41be7d07a5a709ef08b6c8f22a6f4feeb979"),"whole original summary")
custody=json.loads(q["custody_whole_utf8"])
summary=json.loads(q["summary_whole_utf8"])
expected=custody["files"]
need(len(expected)==205 and summary["archive_members"]==207 and summary["archive"]==dict(bytes=q["source"]["bytes"],sha256=q["source"]["sha256"]),"original inventory")
flags=os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW
parent=os.open("/",flags|os.O_DIRECTORY)
fd=None
try:
    for part in source.split("/")[1:-1]:
        child=os.open(part,flags|os.O_DIRECTORY,dir_fd=parent);os.close(parent);parent=child
    parent_before=sid(os.fstat(parent))
    fd=os.open(source.split("/")[-1],flags,dir_fd=parent)
    before=sid(os.fstat(fd))
    need(stat.S_ISREG(os.fstat(fd).st_mode)and int(before["size"])==3378708,"regular archive")
    need(before==sid(os.stat(source.split("/")[-1],dir_fd=parent,follow_symlinks=False)),"same directory entry")
    with os.fdopen(os.dup(fd),"rb")as f:compressed=f.read(3378709)
    need(pin(compressed)==summary["archive"],"complete archive SHA")
    class Counted:
        def __init__(self,stream):self.stream=stream;self.bytes=0;self.hash=hashlib.sha256()
        def read(self,n=-1):
            need(0<=n<=65536,"bounded decompressed read")
            b=self.stream.read(n);self.bytes+=len(b)
            need(self.bytes<=134217728,"bounded full tar bytes")
            self.hash.update(b);return b
    members={}
    directories=[]
    with lzma.LZMAFile(io.BytesIO(compressed),"rb")as stream:
        counted=Counted(stream)
        with tarfile.open(fileobj=counted,mode="r|",bufsize=10240)as archive:
            for item in archive:
                name=item.name
                need(not name.startswith("/")and all(p not in("","..",".")for p in name.split("/")),"normalized member")
                if item.isdir():
                    need(item.size==0,"empty directory entry");directories.append(name);continue
                need(item.isfile()and name not in members and len(members)<207,"unique regular member")
                h=hashlib.sha256();size=0
                small=bytearray()if name in("OUTPUT_CUSTODY.json","ARCHIVE_INDEX.json")else None
                with archive.extractfile(item)as f:
                    while True:
                        b=f.read(65536)
                        if not b:break
                        h.update(b);size+=len(b)
                        if small is not None:
                            small.extend(b);need(len(small)<=65536,"bounded original metadata member")
                need(size==item.size,"whole member EOF")
                row=dict(bytes=size,sha256=h.hexdigest())
                if name in expected:need(row==expected[name],"original205 member identity "+name)
                members[name]=row
                if name=="OUTPUT_CUSTODY.json":need(bytes(small)==q["custody_whole_utf8"].encode(),"whole original embedded custody")
                if name=="ARCHIVE_INDEX.json":
                    all_files=dict(expected);all_files["OUTPUT_CUSTODY.json"]=pin(q["custody_whole_utf8"].encode())
                    need(json.loads(small)==dict(files=all_files),"all206 embedded index rows")
        tail=0
        while True:
            b=counted.read(65536)
            if not b:break
            tail+=len(b);need(tail<=10240 and not any(b),"only terminal tar padding")
        decoded_tar=dict(bytes=counted.bytes,sha256=counted.hash.hexdigest())
    need(len(members)==207 and set(members)==set(expected)|{"OUTPUT_CUSTODY.json","ARCHIVE_INDEX.json"}and not directories,"all207 original regular members and exact206 index population")
    after=sid(os.fstat(fd))
    entry_after=sid(os.stat(source.split("/")[-1],dir_fd=parent,follow_symlinks=False))
    parent_after=sid(os.fstat(parent))
    need(before==after==entry_after and parent_before==parent_after,"stable archive and parent")
finally:
    if fd is not None:os.close(fd)
    os.close(parent)
os.mkdir(output,0o700)
def write(name,raw):
    path=output+"/"+name
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_CLOEXEC|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,"wb")as f:
        f.write(raw);f.flush();os.fsync(f.fileno())
    return dict(path=path,**pin(raw))
pages=[]
for index,offset in enumerate(range(0,len(compressed),46080)):
    part=compressed[offset:offset+46080]
    encoded=base64.b64encode(part)
    row=write("archive.page%05d.b64"%index,encoded)
    pages.append(dict(index=index,offset=offset,raw=pin(part),text=row))
report=dict(schema="heptatorch.original65-complete-archive-transport-result.v1",
 status="PASS_ALL207_ARCHIVE_MEMBERS_AND_ORIGINAL205_CUSTODY",input=q["source"],
 source_index=summary["source_index"],native=summary["native"],decoded_tar=decoded_tar,
 complete_members=members,directories=directories,original_custody_members=205,
 additional_members={n:r for n,r in members.items()if n not in expected},
 file_before=before,file_after=after,parent_before=parent_before,parent_after=parent_after,
 page_bytes=46080,pages=pages,page_count=len(pages),
 original_custody=pin(q["custody_whole_utf8"].encode()),
 original_summary=pin(q["summary_whole_utf8"].encode()),
 resource=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=536870912),
 elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu_started,
 maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
 compiler_executed=False,linker_executed=False,native_executed=False,new_qualification=None)
report_row=write("REPORT.json",(json.dumps(report,sort_keys=True,separators=(",",":"))+"\n").encode())
print(json.dumps(dict(status=report["status"],report=report_row,members=len(members),pages=len(pages))))
