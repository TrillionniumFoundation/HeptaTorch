#!/usr/bin/env python3
"""Read every byte of the fixed successful MOV32 CI archive, without executing it."""
import argparse,hashlib,io,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
ARCHIVE={"bytes":35457057,"sha256":"058aab88c4bd94785793d41a36885795edd0853ef90f0beb0abbc3d1e879b912"}
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def fields(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
    p=Path(os.path.abspath(p));need(not any(x.is_symlink()for x in(p,*p.parents)),"no symbolic path")
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    try:
        s=os.fstat(fd);need(stat.S_ISREG(s.st_mode),"ordinary file")
        with os.fdopen(os.dup(fd),"rb")as f:b=f.read()
        need(fields(s)==fields(os.fstat(fd))==fields(p.lstat())and len(b)==s.st_size,"full stable EOF")
        return b,dict(path=str(p),**pin(b),physical_fields=fields(s))
    finally:os.close(fd)
def put(p,b,mode=None):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only write")
    if mode is not None:p.chmod(mode)
    raw,row=read(p);need(raw==b,"whole output reread")
    if mode is not None:need(stat.S_IMODE(row["physical_fields"][2])==mode,"archive original mode")
    return row
def main():
    a=argparse.ArgumentParser();a.add_argument("--original",type=Path,required=True);a.add_argument("--output",type=Path,required=True);x=a.parse_args()
    need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60)and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912)and os.getpriority(os.PRIO_PROCESS,0)==19,"actual60/90/512MiB")
    resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.alarm(90);start,cpu=time.monotonic(),time.process_time()
    raw,original=read(x.original/"ORIGINAL_ARTIFACT.zip");need(all(pin(raw)[k]==v for k,v in ARCHIVE.items()),"whole fixed archive")
    public,pr=read(x.original/"DOWNLOAD.json");d=json.loads(public)
    need(d["run_id"]==53174234280 and d["artifact_id"]==18414762781 and d["attempt"]==1 and d["head"]=="0cca47e692398f3170d7521410202bf260cbc10b"and d["bytes"]==len(raw)and d["sha256"]==ARCHIVE["sha256"],"whole public download identity")
    x.output.mkdir(parents=True,exist_ok=False)
    put(x.output/"ORIGINAL_ARTIFACT.zip",raw);put(x.output/"DOWNLOAD.json",public);put(x.output/"VERIFY_COMPLETE_ARTIFACT.py",Path(__file__).read_bytes())
    end=struct.unpack_from("<IHHHHIIH",raw,len(raw)-22)
    need(end==(0x06054b50,0,0,588,588,61038,35395997,0),"one complete fixed original central directory and EOF")
    local=0;central=end[6];rows=[];physical=[]
    with zipfile.ZipFile(io.BytesIO(raw))as z:
        info=z.infolist();need(len(info)==588 and sum(i.file_size for i in info)==192385639 and len({i.filename for i in info})==588 and not z.comment and z.start_dir==central,"full588 population")
        for i in info:
            q=PurePosixPath(i.filename);need(not q.is_absolute()and ".."not in q.parts and "."not in q.parts and q.as_posix()==i.filename and "\\"not in i.filename and "\0"not in i.filename and not i.is_dir(),"canonical ordinary member")
            mode=i.external_attr>>16;need(stat.S_ISREG(mode)and i.compress_type==8 and i.flag_bits==8 and i.header_offset==local,"ordinary contiguous DEFLATE member")
            h=struct.unpack_from("<IHHHHHIIIHH",raw,local);fn=i.filename.encode()
            need(h[:4]==(0x04034b50,20,8,8)and h[6:9]==(0,0,0)and h[-2]==len(fn)and h[-1]==0 and raw[local+30:local+30+len(fn)]==fn,"complete local header and exact name")
            first=local+30+len(fn);finish=first+i.compress_size
            need(finish+16<=end[6]and struct.unpack_from("<IIII",raw,finish)==(0x08074b50,i.CRC,i.compress_size,i.file_size),"whole data descriptor")
            ch=struct.unpack_from("<IHHHHHHIIIHHHHHII",raw,central)
            need(ch[0]==0x02014b50 and ch[3:5]==(8,8)and ch[7:10]==(i.CRC,i.compress_size,i.file_size)and ch[10:15]==(len(fn),0,0,0,0)and ch[15:17]==(i.external_attr,local)and raw[central+46:central+46+len(fn)]==fn,"complete central/local join")
            local=finish+16;central+=46+len(fn)
            dec=zlib.decompressobj(-15);body=dec.decompress(raw[first:finish],i.file_size+1)
            need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and len(body)==i.file_size and zlib.crc32(body)==i.CRC and body==z.read(i),"whole bounded DEFLATE EOF and independent ZIP CRC")
            physical.append(put(x.output/"complete"/q,body,stat.S_IMODE(mode)))
            rows.append(dict(path=i.filename,zip_CRC32=i.CRC,compressed_bytes=i.compress_size,external_attributes=i.external_attr,**pin(body)))
    need(local==end[6]and central==len(raw)-22 and sum(r["bytes"]for r in rows)==192385639,"all original compressed and decoded bytes")
    need(read(x.original/"ORIGINAL_ARTIFACT.zip")[1]==original and read(x.original/"DOWNLOAD.json")[1]==pr,"whole original archive and public record unchanged")
    report=dict(schema="heptatorch.actual38b5-exact-release-ci.complete-artifact-readback.v1",status="PASS_WHOLE_ZIP_AND_ALL588_ORIGINAL_MEMBERS",run_id=53174234280,artifact_id=18414762781,attempt=1,actual_head="0cca47e692398f3170d7521410202bf260cbc10b",archive=pin(raw),original_archive=original,public_download=pr,file_count=len(rows),decoded_bytes=sum(r["bytes"]for r in rows),every_member_CRC_SHA_GitSHA_single_DEFLATE_EOF_and_archive_mode_checked=True,all_originals_unchanged=True,actual_workflow_status="SUCCESS",CI_retried=False,compiler_or_native_or_VM_reexecuted=False,files=rows,new_restored_physical_files=physical,old_physical_identity_inherited=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU_seconds=60,wall_seconds=90,AS_bytes=536870912,nice=19))
    need(report["CPU_seconds"]<=60 and report["wall_seconds"]<=90,"actual complete resource bounds")
    r=put(x.output/"COMPLETE_ARTIFACT_READBACK.json",enc(report));signal.alarm(0)
    print(json.dumps(dict(status=report["status"],file_count=len(rows),decoded_bytes=report["decoded_bytes"],archive=pin(raw),report=r,CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"]),sort_keys=True),flush=True)
if __name__=="__main__":main()
