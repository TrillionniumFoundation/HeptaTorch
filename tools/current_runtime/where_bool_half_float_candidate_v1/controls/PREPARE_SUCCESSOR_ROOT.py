#!/usr/bin/env python3
"""Restore exact successor controls and fixed historical fixture; no model or native execution."""
import ast,gzip,hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path,PurePosixPath
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(536870912,)*2);signal.alarm(60)
start=time.monotonic();cpu=time.process_time();root=Path("/tmp/heptatorch-where-bool-half-float-v1")
PINS=[{"path":"controls/APPLY_SUCCESSOR.py","bytes":8781,"sha256":"06904c234c792968d57013ef286c598505084b691ef0c7ae2df77dd877f94c54","git_blob_sha":"2adbc5dc0c315134409448a198824adba2f23c16"},{"path":"controls/CHECK_PUBLIC_CASE.successor-v1.py","bytes":14206,"sha256":"62407ace1211948047d5c9562d525322a19ad944f56d8230045280ef396b667c","git_blob_sha":"fb4642f3884753a40a23851df0d1cac9301341b2"},{"path":"controls/CHECK_CONTROLS.successor-v1.py","bytes":7804,"sha256":"f6d6afd5db24c9138158da4a1218ad492d764395ab12f6fbcadde6b246516ece","git_blob_sha":"7504aac73e04b8f4fb83ca8cd38dc036dbdafee4"},{"path":"controls/RUN_ONE.py","bytes":2388,"sha256":"135f3c3a6a26f1eec10111b009c5269ace8cf5db696be1b633750d632d7e6032","git_blob_sha":"4a642fa7df577bd0a2075a2e1b1ebfd3c9e644fa"},{"path":"controls/ORIGINAL_SOURCE_VM.py","bytes":7092,"sha256":"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c","git_blob_sha":"be8f6ebdd2f7eed5d037abc773f4ba2374912f0e"},{"path":"controls/ORIGINAL_BUILDER.py","bytes":18797,"sha256":"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c","git_blob_sha":"bd9ff2bc0dc08fbf8a82267e4e6fa92b4c48b376"},{"path":"controls/FIXED_CASES.json","bytes":27581,"sha256":"960ec5894a91e994d8d965623122a749e49132d9c9f81fec18bc72571339a090","git_blob_sha":"17084e07ec99dce87a8bc1802772fb97062d453d"},{"path":"actual/oracle/REPORT.json","bytes":142371,"sha256":"2f2d5fb62e8716153bd68a83b905bafcd74516f4ae4302f778859f0b5cdee1ca","git_blob_sha":"239f0a9858aaf9a3b458b5fe536e65fed3d81ebb"},{"path":"before/u1524_rankn_where_promoted_dtype.hepta","bytes":3968,"sha256":"46ceb057549c572e20d7ba4381ad9eb1e19a14d29d5ee4a4ef0286756e92253e","git_blob_sha":"21a5595e5bcf55435834153428330a4da77af5c4"},{"path":"original-before/u1524_rankn_where_promoted_dtype.hepta","bytes":3834,"sha256":"e0e4145ea0216855565f1d215f8df2325cbb16c350739c5e5c9da104fc4216b3","git_blob_sha":"cac3eb38470d2a2ec2a73e4f4efa639575de29d0"},{"path":"after/u1524_rankn_where_promoted_dtype.hepta","bytes":4975,"sha256":"ab109d24881e438fe74dd0dd01b55fc02b48bc4d4272b4f547a956fc20d442c4","git_blob_sha":"5e7ffbcae9550d37da40ed3bc312819e55812a3b"}]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(o):return(json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
def fields(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,w):
 assert not any(q.is_symlink()for q in[p,*p.parents])
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert fields(a)==fields(z)and pin(b)==w
 return b,dict(path=str(p),body=pin(b),fields=fields(a),whole_EOF=True)
def write(path,b):
 p=PurePosixPath(path);assert not p.is_absolute()and ".."not in p.parts and "."not in p.parts
 target=root/path;target.parent.mkdir(parents=True,exist_ok=True)
 with target.open("xb")as f:f.write(b)
 rb,identity=read(target,pin(b));assert rb==b
 return dict(path=path,**pin(b),git_blob_sha=git(b),new_physical_fields=identity["fields"],whole_EOF=True)
raw=sys.stdin.buffer.read(1048577);assert len(raw)<=1048576;body=json.loads(raw);assert len(body)==len(PINS);rows=[]
for item,want in zip(body,PINS):
 assert {k:v for k,v in item.items()if k!="body"}==want
 b=item["body"].encode();assert dict(path=item["path"],**pin(b),git_blob_sha=git(b))==want
 if item["path"].endswith(".py"):ast.parse(b)
 rows.append(write(item["path"],b))
copies=[];original=Path("/tmp/heptatorch-where-ai395-continuation-cp166-v1/actual/case-recovery-v1-00")
for name,want in[("REPORT.json",dict(bytes=53051,sha256="bc9ed1d76183170f18ae77b380f1cc93f30d845cc97cc993bd6cf98d5d606c06")),("complete-common-before.bin.gz",dict(bytes=772,sha256="59b9e5fe2621a4289aa7c62b17356034415f61f1a986dc39e08c1330e253f8a6"))]:
 b,identity=read(original/name,want)
 if name.endswith(".gz"):assert pin(gzip.decompress(b))==dict(bytes=436880,sha256="2e9ea387ca013d156078dcd9cac13eee38db592dd53e45985e028825fad55883")
 copy=write("actual/case-recovery-v1-00/"+name,b);b2,identity2=read(original/name,want);assert b2==b and identity2==identity
 copies.append(dict(original_read=identity,new_copy=copy,old_identity_not_inherited=True))
r=dict(status="PASS_EXACT_SUCCESSOR_CONTROLS_AST_AND_HISTORICAL_FIXTURE",files=rows,files_count=len(rows),all_Python_AST=True,historical_fixture_copies=copies,exact_stdin=pin(raw),whole_original_input_population_and_oracle_unchanged=True,model_or_native_executed=False,source_or_hard_resource_qualification=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
out=enc(r);(root/"PREPARATION_REPORT.json").write_bytes(out);signal.alarm(0);print(json.dumps(dict(status=r["status"],report=pin(out),files_count=len(rows))),flush=True)
