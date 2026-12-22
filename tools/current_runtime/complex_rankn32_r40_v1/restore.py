"""Restore the complete pinned complex32 source and evidence bundle offline."""
import argparse,base64,hashlib,json,lzma,os,stat,sys
from pathlib import Path,PurePosixPath
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
    if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(rows):
    d={}
    for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
    return d
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def physical(s):return {k:str(getattr(s,k)) for k in FIELDS}
def relative(name):
    p=PurePosixPath(name)
    need(isinstance(name,str) and name and not p.is_absolute() and p.as_posix()==name and all(x not in (".","..") for x in p.parts),"canonical safe relative path")
    return p
def direct(path):
    p=Path(path);need(p.is_absolute() and not any(x.is_symlink() for x in (p,*p.parents)),"absolute direct path")
    return p
def read(path,pin=None):
    p=direct(path);st=p.lstat();need(stat.S_ISREG(st.st_mode) and st.st_nlink==1,"regular single-link input")
    before=physical(st);b=p.read_bytes();need(before==physical(p.lstat()),"whole read has stable physical identity")
    r={"path":str(p),"bytes":len(b),"sha256":sha(b),"physical":before}
    if pin is not None:need(r["bytes"]==pin["bytes"] and r["sha256"]==pin["sha256"],"complete expected bytes: "+str(p))
    return b,r
def guard():need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated unoptimized Python -I -S -B")
def load_inputs(digest):
    guard();root=Path(__file__).resolve().parent;b,rec=read(root/"INPUTS.json");need(sha(b)==digest,"explicit INPUTS digest")
    index=parse(b);need(index["schema"]=="heptatorch.complex-rankn32.bundle-inputs.r40.v1","bundle schema");watch={rec["path"]:rec}
    for name,pin in index["files"].items():
        relative(name);_,r=read(root/name,pin);watch[r["path"]]=r
    need({str(p.relative_to(root)) for p in (root/"parts").rglob("*") if p.is_file() or p.is_symlink()}==set(index["carrier"]["parts"]),"complete carrier membership")
    return root,index,watch
def unchanged(watch):
    for path,old in watch.items():
        _,now=read(path,old);need(now==old,"complete bytes and nine physical fields unchanged: "+path)
def snapshot(root,files):
    root=direct(root);need(root.is_dir(),"restored source directory")
    found={str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() or p.is_symlink()}
    need(found==set(files)|{"restore-report.json"},"complete restored membership")
    out={}
    for name,pin in files.items():
        relative(name);_,r=read(root/name,pin);out[r["path"]]=r
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument("--inputs-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    root,index,watch=load_inputs(a.inputs_sha256);out=direct(a.output)
    need(not out.exists() and out.parent.is_dir(),"absent absolute output with existing parent")
    data=b"".join(read(root/name,index["files"][name])[0] for name in index["carrier"]["parts"])
    need({"bytes":len(data),"sha256":sha(data)}==index["carrier"]["encoded"],"whole encoded carrier")
    compressed=base64.b64decode(data,validate=True);need({"bytes":len(compressed),"sha256":sha(compressed)}==index["carrier"]["compressed"],"whole XZ carrier")
    decoder=lzma.LZMADecompressor();decoded=decoder.decompress(compressed,max_length=index["carrier"]["decoded"]["bytes"]+1)
    need(decoder.eof and decoder.unused_data==b"" and {"bytes":len(decoded),"sha256":sha(decoded)}==index["carrier"]["decoded"],"whole bounded decoded carrier")
    body=parse(decoded);need(body["schema"]=="heptatorch.complex-rankn32.complete-files.r40.v1","complete source/evidence carrier")
    need(set(body["files"])==set(index["restored_files"]),"exact complete archived membership")
    ready={}
    for name,b64 in body["files"].items():
        relative(name);raw=base64.b64decode(b64,validate=True);need({"bytes":len(raw),"sha256":sha(raw)}==index["restored_files"][name],"exact original member: "+name);ready[name]=raw
    unchanged(watch);out.mkdir(mode=0o700)
    output={}
    for name,raw in ready.items():
        path=out/name;path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("xb") as f:need(f.write(raw)==len(raw),"whole write");f.flush();os.fsync(f.fileno())
        _,r=read(path,index["restored_files"][name]);output[r["path"]]=r
    unchanged(watch);unchanged(output)
    need({str(p.relative_to(out)) for p in out.rglob("*") if p.is_file() or p.is_symlink()}==set(ready),"exact restored tree")
    report={"schema":"heptatorch.complex-rankn32.restore-report.r40.v1","status":"PASS_COMPLETE_OFFLINE_RESTORE","inputs_sha256":a.inputs_sha256,"files":len(ready),"bytes":sum(len(x) for x in ready.values()),
            "all_input_and_output_bytes_and_nine_physical_fields_unchanged":True,"complete_membership_verified":True,"compiler_executed":False,"torch_executed":False,"native_executed":False,"network_used":False,"full_pytorch_rewrite_complete":False}
    raw=js(report)
    with (out/"restore-report.json").open("xb") as f:f.write(raw)
    print(json.dumps({**report,"report":{"path":str(out/"restore-report.json"),"bytes":len(raw),"sha256":sha(raw)}},sort_keys=True))
if __name__=="__main__":main()
