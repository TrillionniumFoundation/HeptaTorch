"""Lossless transfer of the already completed fixed reference; no numerical producer."""
import gzip,hashlib,io,json,lzma,pathlib,stat,sys,tarfile
AUDIT={"process_attempts":0,"Torch_import_attempts":0}
def audit(event,args):
    if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
        AUDIT["process_attempts"]+=1
        raise RuntimeError("no process creation")
    if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):
        AUDIT["Torch_import_attempts"]+=1
        raise RuntimeError("no Torch")
sys.addaudithook(audit)
C=json.load(sys.stdin)
def need(x,m):
    if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def whole(p,want):
    p=pathlib.Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"single ordinary file")
    raw=p.read_bytes();z=p.lstat()
    need(pin(raw)==want and len(raw)==a.st_size,"whole expected original bytes")
    need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable original")
    return raw,tuple(getattr(z,k) for k in ("st_dev","st_ino","st_size","st_nlink","st_mode","st_mtime_ns","st_ctime_ns"))
out=pathlib.Path(C["output"]);out.mkdir(parents=True,exist_ok=False)
original,identity=whole(C["source_gzip"],C["gzip"])
with gzip.GzipFile(fileobj=io.BytesIO(original),mode="rb") as stream:
    tar=stream.read(C["archive"]["bytes"]+1)
    need(stream.read(1)==b"","complete gzip EOF")
need(pin(tar)==C["archive"],"whole original TAR")
expected={x["path"]:x for x in C["files"]};seen={}
with tarfile.open(fileobj=io.BytesIO(tar),mode="r:") as archive:
    for member in archive.getmembers():
        need(member.isfile() and member.name in expected and member.name not in seen and not member.issym() and not member.islnk(),"only original regular members")
        row=expected[member.name];raw=archive.extractfile(member).read()
        need(pin(raw)=={k:row[k] for k in ("bytes","sha256")} and member.mode==row["mode"],"every original whole member and mode")
        current,actual_identity=whole(pathlib.Path(C["source_root"])/member.name,pin(raw))
        need(current==raw and list(actual_identity)==row["physical_identity"],"original physical file remains unchanged")
        seen[member.name]={"bytes":len(raw),"sha256":pin(raw)["sha256"],"mode":member.mode}
need(set(seen)==set(expected) and len(seen)==48,"complete original 48 files")
xz=lzma.compress(tar,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6)
decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
restored=decoder.decompress(xz,max_length=len(tar)+1)
need(decoder.eof and not decoder.unused_data and restored==tar,"whole XZ EOF CRC64 and TAR")
p=out/"complete-reference.tar.xz"
with p.open("xb") as f:f.write(xz)
p.chmod(0o644)
need(p.read_bytes()==xz and whole(C["source_gzip"],C["gzip"])==(original,identity),"entire output and unchanged original")
need(AUDIT==dict(process_attempts=0,Torch_import_attempts=0),"only file transfer")
report=dict(schema="heptatorch.nd192-reference-complete-xz-transfer.v1",status="PASS_COMPLETE_48_ORIGINAL_FILES_LOSSLESS_TRANSFER",source_gzip=C["gzip"],archive=C["archive"],xz=pin(xz),files=seen,all_original_physical_identities_reread=True,audit=AUDIT,native_executed=False,Torch_executed=False,reference_recollected=False)
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
with (out/"report.json").open("xb") as f:f.write(raw)
print(json.dumps(dict(status=report["status"],files=48,xz=pin(xz),archive=C["archive"],report=pin(raw)),sort_keys=True),flush=True)
