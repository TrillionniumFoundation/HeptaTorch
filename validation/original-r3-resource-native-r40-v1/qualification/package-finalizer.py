import base64,gzip,hashlib,json,lzma,os,stat,sys
from pathlib import Path
q=json.load(sys.stdin);S=Path(q["stage"]);R=Path(q["root"]);P=R/"repository/validation/original-r3-resource-native-r40-v1";P.mkdir(parents=True,exist_ok=False)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
watch={}
def read(p,want=None):
 need(p.is_absolute()and not any(z.is_symlink()for z in(p,*p.parents)),"ordinary absolute path")
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"ordinary unique source")
 before={k:str(getattr(s,k))for k in F};b=p.read_bytes();need(before=={k:str(getattr(p.lstat(),k))for k in F},"stable whole source")
 row=dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s.st_mode),physical=before)
 if want:need(all(row[k]==v for k,v in want.items()if k in row),"exact complete frozen input")
 need(str(p)not in watch or watch[str(p)]==row,"same frozen source repeated");watch[str(p)]=row;return b,row
def put(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);back,row=read(p);need(back==b,"full output readback");return dict(path=str(p),**row)
ir,ip=read(S/"materials/ARCHIVE.json");old=json.loads(ir)
parts=[read(S/name,pin)[0]for name,pin in ((n,old["parts"][n])for n in old["part_order"])]
compressed=base64.b64decode(b"".join(parts),validate=True);need(len(compressed)==old["gzip"]["bytes"]and sha(compressed)==old["gzip"]["sha256"],"whole original archive")
body=gzip.decompress(compressed);need(len(body)==old["raw_json"]["bytes"]and sha(body)==old["raw_json"]["sha256"],"whole original archived record bytes")
packet=lzma.compress(body,format=lzma.FORMAT_XZ,preset=6);encoded=base64.b64encode(packet);del parts,compressed
for path in sorted(S.rglob("*")):
 if path.is_file()and not path.relative_to(S).as_posix().startswith("materials/"):
  b,row=read(path);put(P/path.relative_to(S),b,row["mode"])
newparts={};order=[]
for i in range(0,len(encoded),64000):
 name="materials/archive/part-%04d.b64"%(i//64000);chunk=encoded[i:i+64000];put(P/name,chunk);newparts[name]=dict(bytes=len(chunk),sha256=sha(chunk));order.append(name)
index={k:v for k,v in old.items()if k not in("gzip","parts","part_order")}
index.update(compression="xz",xz=dict(bytes=len(packet),sha256=sha(packet)),parts=newparts,part_order=order,whole_original_record_archive_bytes_unchanged=True)
archivepin=put(P/"materials/ARCHIVE.json",enc(index))
for name,text in q["scripts"].items():
 if name.endswith(".py"):compile(text,name,"exec",dont_inherit=True,optimize=0)
 put(P/name,text.encode())
files={}
for path in sorted(P.rglob("*")):
 if path.is_file():
  b,row=read(path);files[path.relative_to(P).as_posix()]={k:row[k]for k in("bytes","sha256")}
public_index=dict(schema="heptatorch.r3-resource.public-inputs.r40.v1",files=files,namespace="validation/original-r3-resource-native-r40-v1",
 source_basis_external=True,basis_git_commit=None,basis_files=18903,target_files=18943,archived_material_records=index["record_count"],native_source_files=46,old_native_scope_cases=3,
 source_sha256="891aff8766f2bf9d65f8db2fd2fc09a1013a2b74b34c18cff93b007e8d504782",native_sha256="8c624412fcb8d3569bea5393631078f6a2e5f513ea1c7ab6dcd730f87104bc22",
 original_native_controller_sha256="0ab4d2d33adfea5dc5d06986f3ecb845fb2872c30164af2a3ea835a1a9729605",
 original_cold_controller_sha256="3616ab2e6ee14793f97ef87ef02840a42327996405054404b55fdf3e47a86959",
 all_resource7_qualified=False,current35_qualified=False,full_pytorch_rewrite_complete=False)
inputpin=put(P/"INPUTS.json",enc(public_index))
for name,row in list(watch.items()):need(read(Path(name))[1]==row,"complete all frozen package bytes and nine fields unchanged")
report=dict(schema="heptatorch.r3-resource.public-package-preparation.r40.v1",status="PASS_PACKAGE_INPUTS_PREPARED",package=str(P),inputs=inputpin,archive=archivepin,archive_records=index["record_count"],
 archive_xz_bytes=len(packet),archive_parts=len(order),source_files=len(files)+1,source_bytes=sum(v["bytes"]for v in files.values())+inputpin["bytes"],all_original_archived_record_bytes_unchanged=True,
 previous_staging_archive=dict(bytes=len(ir),sha256=sha(ir)),no_original_test_predicates_changed=True,native_rerun=False,external_frozen_basis_required=True,basis_git_commit=None)
rp=put(R/"PREPARATION.json",enc(report));print(json.dumps(dict(status=report["status"],package=str(P),inputs=inputpin,report=rp,source_files=report["source_files"],source_bytes=report["source_bytes"],archive_xz_bytes=len(packet),archive_parts=len(order)),sort_keys=True),flush=True)
