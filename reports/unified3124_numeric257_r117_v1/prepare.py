#!/usr/bin/env python3
from pathlib import Path,PurePosixPath
import ast,base64,gzip,hashlib,json,stat,zipfile
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
Z=Path("/workspace/scratch/26f138161a0c/recovery-r111-v2/HeptaTorch_Current3070_Tanh_Original257_Inputs_v1.zip")
M=Z.with_name("HeptaTorch_Current3070_Tanh_Original257_Inputs_v1.members.json")
need(pin(Z.read_bytes())==dict(bytes=161596,sha256="6c7c6cf0b285090808571402ae6e3d5cca849ee0fd83501f3626e4c8e7928192"),"original complete49 archive")
need(pin(M.read_bytes())==dict(bytes=10155,sha256="789b97d51b62ccd083553b4be2b0d236309b5f8f54c70bdae2afc3c55ae8f854"),"original complete49 manifest")
R=Path("/tmp/heptatorch-root-unified3124-numeric257-r117-v1");R.mkdir(exist_ok=False)
A=Path("/workspace/scratch/26f138161a0c/unified3124-r117-numeric257-results");A.mkdir(exist_ok=False)
m=json.loads(M.read_bytes())
with zipfile.ZipFile(Z) as z:
 need(len(z.namelist())==len(m["members"])==49 and set(z.namelist())=={x["path"] for x in m["members"]},"all49 inputs")
 for row in m["members"]:
  rel=PurePosixPath(row["path"]);need(not rel.is_absolute() and ".." not in rel.parts,"bounded source")
  b=z.read(row["path"]);need(pin(b)=={k:row[k] for k in ("bytes","sha256")},"whole original member");need(stat.S_IMODE(z.getinfo(row["path"]).external_attr>>16)==row["mode"],"original member mode")
  p=R/row["path"];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(row["mode"])
original=(R/"run-group.py").read_text();old_identity=(R/"identity.json").read_bytes();old_inputs=(R/"inputs.json").read_bytes()
for name,b in [("basis-run-group3070.py",original.encode()),("basis-identity3070.json",old_identity),("basis-inputs3070.json",old_inputs)]: (R/name).write_bytes(b)
edits=[
 ("BUILD=Path(\"/tmp/heptatorch-root-current3070-tanh-v1/paired/native-first\")","BUILD=Path(\"/tmp/heptatorch-root-unified3124-r116-restored/paired-v2/native-first\")\nARCHIVES=Path(\""+str(A)+"\")"),
 ("tanh3070_original_process_","unified3124_r117_original_process_"),
 ("dict(bytes=10039892,sha256=\"38e93342621dd71cdfda15a943949c749358c0fd2b814665b660833e60e7f4f5\")","dict(bytes=10210578,sha256=\"e43c07e24033eac642b95c043127686161d50e1425f5044527e42da03f2baa9b\")"),
 ("dict(bytes=11526144,sha256=\"410862e1bc2301395447ce2bb0500a207d40145d02c9e6726b907afb566f0ece\")","dict(bytes=11694080,sha256=\"54f69c0944a54001caed0979463f6411fd5316239b62f277e5e4b1ea934cd08b\")"),
 ("archive=R/(group+\"-complete-originals.zip\");members=[]","archive=ARCHIVES/(group+\"-complete-originals.zip\");members=[]"),
 ("save(R/(group+\"-complete-originals.members.json\"),manifest)","save(ARCHIVES/(group+\"-complete-originals.members.json\"),manifest)")
]
derived=original
for before,after in edits:need(derived.count(before)==1 and after not in derived,"one explicit scope replacement");derived=derived.replace(before,after,1)
inverse=derived
for before,after in reversed(edits):need(inverse.count(after)==1,"one scope inverse");inverse=inverse.replace(after,before,1)
need(inverse==original,"whole original controller inverse");ast.parse(derived)
(R/"run-group.py").write_text(derived)
identity=json.loads(old_identity);identity.update(functions=3124,source_sha256="e43c07e24033eac642b95c043127686161d50e1425f5044527e42da03f2baa9b",native_sha256="54f69c0944a54001caed0979463f6411fd5316239b62f277e5e4b1ea934cd08b");dump(R/"identity.json",identity)
inputs=json.loads(old_inputs)
for row in inputs["files"]:
 if row["path"]=="identity.json":row.update(pin((R/"identity.json").read_bytes()))
 else:need(pin((R/row["path"]).read_bytes())=={k:row[k] for k in ("bytes","sha256")},"all46 original nonidentity inputs")
need(len(inputs["files"])==47,"original full47 manifest population");dump(R/"inputs.json",inputs)
proof=dict(schema="heptatorch.unified3124.original257.scope-derivation.r117",whole_original_controller=pin(original.encode()),derived=pin(derived.encode()),edits=[dict(before=x,after=y,count=1) for x,y in edits],whole_inverse=True,original_manifest=pin(old_inputs),derived_manifest=pin((R/"inputs.json").read_bytes()),original_identity=pin(old_identity),derived_identity=pin((R/"identity.json").read_bytes()),all46_nonidentity_inputs_unchanged=True,original_supervision_7200_seconds_unchanged=True,original_comparison_predicates_unchanged=True,all_original_cases_unchanged=True,all_original_fixed_references_unchanged=True,Torch_reexecuted=False,new_runtime_observations_started=False,archive_destination_explicitly_changed=True,prior_runtime_qualification_transferred=False)
dump(R/"scope-inverse.json",proof);dump(A/"scope-inverse.json",proof)
members=[];archive=A/"HeptaTorch_Unified3124_Original257_Inputs_r117_v1.zip"
with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for p in sorted(R.rglob("*")):
  if p.is_file():
   b=p.read_bytes();name=p.relative_to(R).as_posix();mode=stat.S_IMODE(p.stat().st_mode);i=zipfile.ZipInfo(name);i.create_system=3;i.external_attr=(stat.S_IFREG|mode)<<16;i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9);members.append(dict(path=name,mode=mode,**pin(b)))
with zipfile.ZipFile(archive) as z:
 need(z.testzip() is None and set(z.namelist())=={x["path"] for x in members},"all complete new input population")
 for row in members:need(pin(z.read(row["path"]))=={k:row[k] for k in ("bytes","sha256")} and stat.S_IMODE(z.getinfo(row["path"]).external_attr>>16)==row["mode"],"all original input bytes and modes")
manifest=dict(schema="heptatorch.unified3124.complete-original257-inputs.r117",status="PASS",archive=pin(archive.read_bytes()),files=len(members),original_bytes=sum(x["bytes"] for x in members),all_CRC_SHA_modes_verified=True,members=members)
dump(A/"HeptaTorch_Unified3124_Original257_Inputs_r117_v1.members.json",manifest)
print(json.dumps(dict(preparation=proof,input_archive={k:v for k,v in manifest.items() if k!="members"},root=str(R),outputs=str(A)),sort_keys=True),flush=True)
