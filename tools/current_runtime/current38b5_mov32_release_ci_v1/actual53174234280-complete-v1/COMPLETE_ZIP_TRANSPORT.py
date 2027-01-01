#!/usr/bin/env python3
"""Exact original CI53174234280 ZIP transport and independent whole inverse.
Only the three named public root files and the fixed archive are read. Never
walk the download root or capture .download.private.json / a signed URL.
"""
import argparse,base64,hashlib,io,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
ARCHIVE={"bytes":35457057,"sha256":"058aab88c4bd94785793d41a36885795edd0853ef90f0beb0abbc3d1e879b912","git_blob_sha":"a8ee23ef471c2a28aab42462f77bd4078a30863c"}
CENSUS={"bytes":545649,"sha256":"f88e2e34b30d25340aad6ac533c38c8209e530a45ae0cffb1e28cc69d598f37d"}
CHUNK=196608
PARTS=181
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def parse(b):
    def pairs(xs):
        d={}
        for k,v in xs:need(k not in d,"duplicate key");d[k]=v
        return d
    def bad(v):raise ValueError("nonfinite:"+v)
    return json.loads(b,object_pairs_hook=pairs,parse_constant=bad)
def equal(a,b,m):need(enc(a)==enc(b),m)
def fields(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def path(p):
    p=Path(os.path.abspath(p));need(not any(q.is_symlink()for q in(p,*p.parents)),"ordinary whole path");return p
def read(p,want=None):
    p=path(p);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    try:
        a=os.fstat(fd);need(stat.S_ISREG(a.st_mode),"regular complete file")
        with os.fdopen(os.dup(fd),"rb")as f:b=f.read()
        need(fields(a)==fields(os.fstat(fd))==fields(p.lstat())and len(b)==a.st_size,"stable complete EOF")
        r={"path":str(p),**pin(b),"physical_fields":fields(a)}
        if want:
            for k in("bytes","sha256","git_blob_sha"):
                if k in want:equal(r[k],want[k],"whole exact pin "+str(p))
        return b,r
    finally:os.close(fd)
def write(p,b,mode=None):
    p=path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only output")
    if mode is not None:p.chmod(mode)
    raw,r=read(p);need(raw==b,"whole written output readback")
    if mode is not None:need(stat.S_IMODE(r["physical_fields"][2])==mode,"exact original mode restoration")
    return r
def rel(s):
    p=PurePosixPath(s);need(type(s)is str and s and p.as_posix()==s and not p.is_absolute()and".."not in p.parts and"."not in p.parts and"\\"not in s and"\0"not in s,"canonical contained member");return p
def bounded():
    need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60)and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912)and os.getpriority(os.PRIO_PROCESS,0)==19,"actual original60/90/512MiB/nice19")
    resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.alarm(90)
def pack(a):
    src=path(a.original);out=path(a.output);out.mkdir(parents=True,exist_ok=False)
    raw,ziprow=read(src/"ORIGINAL_ARTIFACT.zip",ARCHIVE)
    census,censusrow=read(src/"COMPLETE_ARTIFACT_READBACK.json",CENSUS);d=parse(census)
    need(d["file_count"]==588 and d["decoded_bytes"]==192385639 and len(d["files"])==588,"original complete588 census")
    write(out/"MANIFEST.json",census)
    parts=[]
    for i,start in enumerate(range(0,len(raw),CHUNK)):
        body=raw[start:start+CHUNK];doc={"schema":"heptatorch.original-ci53174234280.zip-part.v1","index":i,"offset":start,"decoded":pin(body),"base64":base64.b64encode(body).decode()}
        b=enc(doc);name="part-"+str(i).zfill(4)+".json";r=write(out/name,b)
        parts.append({"name":name,"index":i,"offset":start,"decoded":pin(body),"encoded":pin(b)})
    need(len(parts)==PARTS and sum(p["decoded"]["bytes"]for p in parts)==ARCHIVE["bytes"],"whole181 part population")
    transport={"schema":"heptatorch.original-ci53174234280.complete-zip-transport.v1","run_id":53174234280,"artifact_id":18414762781,"head":"0cca47e692398f3170d7521410202bf260cbc10b","attempt":1,"archive":ARCHIVE,"manifest":pin(census),"part_bytes":CHUNK,"part_count":PARTS,"parts":parts,"all_original_members":588,"all_original_decoded_bytes":192385639,"original_zip_byte_reencoding":False,"original64bitns_JSON_bytes_unchanged":True,"archive_reconstructed_from_all_parts_required":True,"default_qualification_changed":False,"original_source_job11116":"UNKNOWN"}
    transportrow=write(out/"TRANSPORT.json",enc(transport))
    # The named public records are explicit; no glob of the download directory.
    originals=[]
    for name in("DOWNLOAD.json","VERIFY_COMPLETE_ARTIFACT.py","COMPLETE_ARTIFACT_READBACK.json"):
        b,r=read(src/name)
        need(b".download.private.json"not in b and b"X-Amz-Signature="not in b and b"&sig="not in b,"no signed/private material")
        originals.append({"name":name,"source":r,"copy":write(out/"public-original"/name,b)})
    need(read(src/"ORIGINAL_ARTIFACT.zip",ARCHIVE)[1]==ziprow and read(src/"COMPLETE_ARTIFACT_READBACK.json",CENSUS)[1]==censusrow,"whole original archive/census unchanged after transport")
    return {"status":"PASS_ALL181_ORIGINAL_ZIP_PARTS_CREATED","archive":ziprow,"manifest":censusrow,"transport":transportrow,"public_records":originals,"part_count":len(parts),"compressed_bytes":len(raw),"read_only_originals":True,"originals_reexecuted":False}
def restore(a):
    src=path(a.transport);out=path(a.output);out.mkdir(parents=True,exist_ok=False)
    raw,tr=read(src/"TRANSPORT.json");t=parse(raw)
    need(t["schema"]=="heptatorch.original-ci53174234280.complete-zip-transport.v1"and t["run_id"]==53174234280 and t["artifact_id"]==18414762781 and t["attempt"]==1 and t["head"]=="0cca47e692398f3170d7521410202bf260cbc10b","exact original transport identity")
    equal(t["archive"],ARCHIVE,"fixed whole original ZIP");need(t["part_bytes"]==CHUNK and t["part_count"]==PARTS and len(t["parts"])==PARTS,"whole181 fixed parts")
    census,cr=read(src/"MANIFEST.json",t["manifest"])
    for k,v in CENSUS.items():equal(pin(census)[k],v,"fixed original588 census")
    c=parse(census);need(len(c["files"])==588 and len({x["path"]for x in c["files"]})==588 and sum(x["bytes"]for x in c["files"])==192385639,"complete fixed588 population")
    original=(out/"ORIGINAL_ARTIFACT.zip");parts=[];offset=0
    with original.open("xb")as target:
        for i,row in enumerate(t["parts"]):
            need(row["name"]=="part-"+str(i).zfill(4)+".json"and type(row["index"])is int and row["index"]==i and type(row["offset"])is int and row["offset"]==offset,"canonical part name/order/offset")
            b,r=read(src/row["name"],row["encoded"]);doc=parse(b);need(enc(doc)==b,"whole canonical part JSON")
            need(set(doc)=={"schema","index","offset","decoded","base64"}and doc["schema"]=="heptatorch.original-ci53174234280.zip-part.v1"and type(doc["index"])is int and doc["index"]==i and type(doc["offset"])is int and doc["offset"]==offset,"entire exact part role")
            decoded=base64.b64decode(doc["base64"],validate=True);need(base64.b64encode(decoded).decode()==doc["base64"],"canonical complete base64")
            equal(pin(decoded),doc["decoded"],"whole inner decoded part pin");equal(pin(decoded),row["decoded"],"whole outer decoded part pin")
            need(len(decoded)==min(CHUNK,ARCHIVE["bytes"]-offset),"complete fixed exact part length")
            need(target.write(decoded)==len(decoded),"whole raw reconstruction write");offset+=len(decoded);parts.append(r)
    need(offset==ARCHIVE["bytes"],"all original ZIP bytes")
    zipraw,zr=read(original,ARCHIVE)
    footer=struct.unpack_from("<IHHHHIIH",zipraw,len(zipraw)-22)
    need(footer==(0x06054b50,0,0,588,588,61038,35395997,0),"exact whole original ZIP EOF and single directory")
    rows=[];local=0;central=footer[6];total=0
    with zipfile.ZipFile(io.BytesIO(zipraw))as archive:
        infos=archive.infolist();need(len(infos)==588 and not archive.comment and archive.start_dir==central,"whole original directory")
        for i,want in zip(infos,c["files"]):
            need(i.filename==want["path"]and not i.is_dir(),"entire original ordered path census")
            q=rel(i.filename);mode=i.external_attr>>16;need(stat.S_ISREG(mode)and i.flag_bits==8 and i.compress_type==8 and i.header_offset==local,"whole fixed ordinary DEFLATE")
            h=struct.unpack_from("<IHHHHHIIIHH",zipraw,local);filename=i.filename.encode()
            need(h[:4]==(0x04034b50,20,8,8)and h[6:9]==(0,0,0)and h[-2]==len(filename)and h[-1]==0 and zipraw[local+30:local+30+len(filename)]==filename,"entire local header")
            start=local+30+len(filename);end=start+i.compress_size
            need(struct.unpack_from("<IIII",zipraw,end)==(0x08074b50,i.CRC,i.compress_size,i.file_size),"whole original data descriptor")
            ch=struct.unpack_from("<IHHHHHHIIIHHHHHII",zipraw,central)
            need(ch[0]==0x02014b50 and ch[3:5]==(8,8)and ch[7:10]==(i.CRC,i.compress_size,i.file_size)and ch[10:15]==(len(filename),0,0,0,0)and ch[15:17]==(i.external_attr,local)and zipraw[central+46:central+46+len(filename)]==filename,"whole central/local identity")
            local=end+16;central+=46+len(filename)
            d=zlib.decompressobj(-15);body=d.decompress(zipraw[start:end],i.file_size+1)
            need(d.eof and not d.unused_data and not d.unconsumed_tail and len(body)==i.file_size and zlib.crc32(body)==i.CRC and archive.read(i)==body,"whole independently decoded rawDEFLATE EOF and all CRC")
            equal(pin(body),{k:want[k]for k in("bytes","sha256","git_blob_sha")},"entire original body")
            need(want["zip_CRC32"]==i.CRC and want["compressed_bytes"]==i.compress_size and want["external_attributes"]==i.external_attr,"entire archive census metadata")
            r=write(out/"complete"/q,body,stat.S_IMODE(mode));rows.append({"original_member":want,"new_restored_file":r});total+=len(body)
    need(local==footer[6]and central==len(zipraw)-22 and total==192385639,"complete archive and all588 EOF")
    for r in parts:
        need(read(r["path"],r)[1]==r,"all transport source entities unchanged")
    need(read(src/"TRANSPORT.json")[1]==tr and read(src/"MANIFEST.json",CENSUS)[1]==cr,"complete transport/census unchanged")
    return {"status":"PASS_COMPLETE181_PART_ZIP_INVERSE_ALL588_ORIGINAL_FILES","original_archive":ARCHIVE,"new_archive":zr,"original_census":cr,"transport":tr,"parts":parts,"all588_files":rows,"file_count":588,"decoded_bytes":total,"every_original_CRC_SHA256_GitSHA_DEFLATE_EOF_mode_restored":True,"original_JSON_raw_bytes_preserved":True,"old_inodes_or_service_observations_inherited":False,"new_native_or_model_or_original_controller_executed":False,"default_qualification_changed":False,"runtime_qualified":False,"full_SOURCE_admission":None,"full_pytorch_rewrite_complete":False,"original_source_job11116":"UNKNOWN"}
def main():
    ap=argparse.ArgumentParser();sp=ap.add_subparsers(dest="mode",required=True)
    p=sp.add_parser("pack");p.add_argument("--original",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    p=sp.add_parser("restore");p.add_argument("--transport",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=ap.parse_args();bounded();start=time.monotonic();cpu=time.process_time()
    r=pack(a)if a.mode=="pack"else restore(a);r.update(schema="heptatorch.original-ci53174234280.complete-custody-"+a.mode+".v1",CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,actual_limits={"CPU_seconds":60,"wall_seconds":90,"RLIMIT_AS_bytes":536870912,"nice":19})
    need(r["CPU_seconds"]<=60 and r["wall_seconds"]<=90,"actual complete custody budget")
    row=write(a.output/"REPORT.json",enc(r));signal.alarm(0)
    print(json.dumps({"status":r["status"],"report":row,"CPU_seconds":r["CPU_seconds"],"wall_seconds":r["wall_seconds"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
