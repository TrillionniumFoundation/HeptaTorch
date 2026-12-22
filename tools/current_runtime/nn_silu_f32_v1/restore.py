"""Restore all frozen SiLU376 bytes using the exact immutable Joint3892 atom dependency."""
import argparse, base64, hashlib, json, lzma, os, re, stat, sys, tarfile, time
from pathlib import Path, PurePosixPath

FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns","st_uid","st_gid")
MANIFEST_PIN={"bytes":4868735,"sha256":"0f7dcbfb624ab43e3e20cf95440615315709ee2b5bf98753aaf95dac84ff0f90"}

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def safe(name):
    path=PurePosixPath(name)
    assert name and str(path)==name and not path.is_absolute() and "\\" not in name
    assert all(part not in (".","..") for part in path.parts)
    return name

def physical(path):
    s=path.lstat()
    assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not path.is_symlink()
    return {key:str(getattr(s,key)) for key in FIELDS}

def read(path, expected=None):
    before=physical(path); raw=path.read_bytes()
    assert physical(path)==before and len(raw)==int(before["st_size"])
    if expected is not None:
        assert pin(raw)=={key:expected[key] for key in ("bytes","sha256")}, str(path)
    return raw,before

def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        assert stream.write(raw)==len(raw); stream.flush(); os.fsync(stream.fileno())
    assert path.read_bytes()==raw
    return pin(raw)

PARENT_MANIFEST={"bytes":73638406,"sha256":"ba701ca892dffbff2204e03bc88efcb7ebc2597d907ce86badc917d3f355526e"}
PARENT_INDEX={"bytes":191169,"sha256":"51a17a404e6af23153ca124550f6baa2a3cbe20cadad635a9a5ee056e029d63e"}
PARENT_TREE="feead35fbd362990a6d4cedbc719b2b27e0a64c6"
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument("--packet",type=Path,required=True);parser.add_argument("--joint-restore",type=Path,required=True);parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 started=time.monotonic();packet=args.packet.resolve(strict=True);parent=args.joint_restore.resolve(strict=True);output=args.output.absolute();output.mkdir(parents=True,exist_ok=False)
 traw,tphysical=read(packet/"transport.json");transport=json.loads(traw)
 assert transport["schema"]=="heptatorch.silu376.shared-parent-transport.v1"
 assert transport["manifest"]==MANIFEST_PIN and (transport["scientific_files"],transport["scientific_bytes"])==(6604,150304046)
 dependency=transport["dependency"];assert dependency["namespace_tree"]==PARENT_TREE and dependency["packet_index"]==PARENT_INDEX and dependency["manifest"]==PARENT_MANIFEST
 praw,pphysical=read(parent/"manifest.json",PARENT_MANIFEST);parent_manifest=json.loads(praw)
 assert parent_manifest["schema"]=="heptatorch.abs-softplus-logsigmoid-joint.scientific-base.v1" and parent_manifest["private_sdk_included"] is False
 parent_rows=parent_manifest["files"];assert len(parent_rows)==96765 and sum(r["bytes"] for r in parent_rows)==2237663503
 parent_atoms={}
 for r in parent_rows:
  if r["sha256"] in parent_atoms:assert parent_atoms[r["sha256"]]==r["bytes"]
  parent_atoms[r["sha256"]]=r["bytes"]
 parent_report=json.loads(read(parent/"report.json")[0])
 assert parent_report["status"]=="PASS_SELF_CONTAINED_COMPLETE_SCIENTIFIC_RESTORE" and parent_report["manifest"]==PARENT_MANIFEST
 assert (parent_report["files"],parent_report["bytes"])==(96765,2237663503) and parent_report["all_file_bytes_and_modes_verified"] and parent_report["all_current_nine_physical_fields_unchanged"]
 archive_path=output/"scientific-atoms.tar.xz";parts=[];seen=set();total=0;digest=hashlib.sha256()
 with archive_path.open("xb") as stream:
  for row in transport["parts"]:
   relative=safe(row["path"]);assert relative not in seen;seen.add(relative);raw,current=read(packet/relative,row)
   assert raw.endswith(b"\n") and b"\n" not in raw[:-1];decoded=base64.b64decode(raw[:-1],validate=True)
   assert pin(decoded)=={"bytes":row["decoded_bytes"],"sha256":row["decoded_sha256"]}
   assert stream.write(decoded)==len(decoded);total+=len(decoded);digest.update(decoded);parts.append({"path":str(packet/relative),**pin(raw),"physical":current})
  stream.flush();os.fsync(stream.fileno())
 assert {"bytes":total,"sha256":digest.hexdigest()}==transport["archive"]
 decoder=lzma.LZMADecompressor();decoded_total=0
 maximum=MANIFEST_PIN["bytes"]+transport["catalog"]["bytes"]+transport["auxiliary_index"]["bytes"]+transport["local_atom_bytes"]+2048*(transport["local_atoms"]+3)+1048576
 with archive_path.open("rb") as stream:
  while chunk:=stream.read(65536):
   assert not decoder.eof;decoded_total+=len(decoder.decompress(chunk,max_length=1048576))
   while not decoder.needs_input and not decoder.eof:decoded_total+=len(decoder.decompress(b"",max_length=1048576))
   assert not decoder.unused_data and decoded_total<=maximum
 assert decoder.eof and not decoder.unused_data
 atoms_root=output/"atoms";atoms_root.mkdir();members=set();manifest=None;catalog=None;auxiliary=None;all_atoms={}
 with tarfile.open(archive_path,"r:xz") as archive:
  for member in archive:
   name=safe(member.name);assert member.isfile() and name not in members;members.add(name);raw=archive.extractfile(member).read();assert len(raw)==member.size
   if name=="manifest.json":
    assert manifest is None and len(members)==1 and pin(raw)==MANIFEST_PIN;write(output/name,raw);manifest=json.loads(raw)
    assert manifest["schema"]=="heptatorch.silu-f32.scientific-base.v1"
    rows=manifest["files"];assert len(rows)==6604 and sum(r["bytes"] for r in rows)==150304046
    paths=set();sources=set()
    for row in rows:
     relative=safe(row["path"]);source=row["source"]
     assert Path(source).is_absolute() and relative=="originals/"+source.lstrip("/") and source not in sources and relative not in paths
     sources.add(source);paths.add(relative);assert type(row["bytes"]) is int and row["bytes"]>=0 and re.fullmatch("[0-9a-f]{64}",row["sha256"])
     assert type(row["mode"]) is int and 0<=row["mode"]<=0o777 and set(row["physical"])==set(FIELDS) and all(type(v) is str for v in row["physical"].values())
   elif name=="catalog.json":
    assert manifest is not None and catalog is None and len(members)==2 and pin(raw)==transport["catalog"];write(output/name,raw);catalog=json.loads(raw)
    assert catalog["schema"]=="heptatorch.silu376.shared-scientific-atoms.v1" and catalog["scientific_manifest"]==MANIFEST_PIN
    assert catalog["private_operator_SDK_included"] is False and catalog["shared_parent_namespace_tree"]==PARENT_TREE and catalog["shared_parent_manifest"]==PARENT_MANIFEST and catalog["shared_parent_packet_index"]==PARENT_INDEX
    for r in catalog["atoms"]:
     sha=r["sha256"];assert re.fullmatch("[0-9a-f]{64}",sha) and sha not in all_atoms and type(r["bytes"]) is int and r["bytes"]>=0
     assert r["origin"] in ("this_packet","immutable_joint3892")
     if r["origin"]=="immutable_joint3892":assert parent_atoms[sha]==r["bytes"]
     else:assert sha not in parent_atoms
     all_atoms[sha]=r
    local=[r for r in all_atoms.values() if r["origin"]=="this_packet"];shared=[r for r in all_atoms.values() if r["origin"]=="immutable_joint3892"]
    assert len(all_atoms)==transport["unique_atoms"] and len(local)==transport["local_atoms"] and len(shared)==transport["shared_atoms"]
    assert sum(r["bytes"] for r in local)==transport["local_atom_bytes"] and sum(r["bytes"] for r in shared)==transport["shared_atom_bytes"]
   elif name=="auxiliary-index.json":
    assert manifest is not None and catalog is not None and auxiliary is None and len(members)==3 and pin(raw)==transport["auxiliary_index"]
    write(output/name,raw);auxiliary=json.loads(raw);assert auxiliary["schema"]=="heptatorch.silu376.auxiliary-originals.v1"
    assert len(auxiliary["files"])==transport["auxiliary_files"]==10 and len({safe(r["path"]) for r in auxiliary["files"]})==10
    needed={}
    for r in manifest["files"]+auxiliary["files"]:
     if r["sha256"] in needed:assert needed[r["sha256"]]==r["bytes"]
     needed[r["sha256"]]=r["bytes"]
    assert needed=={sha:r["bytes"] for sha,r in all_atoms.items()}
   else:
    assert auxiliary is not None and name.startswith("atoms/") and re.fullmatch("[0-9a-f]{64}",name[6:])
    sha=name[6:];r=all_atoms[sha];assert r["origin"]=="this_packet" and pin(raw)=={k:r[k] for k in ("bytes","sha256")};write(atoms_root/sha,raw)
 assert manifest is not None and auxiliary is not None and catalog is not None
 assert members=={"manifest.json","catalog.json","auxiliary-index.json"}|{"atoms/"+r["sha256"] for r in local}
 shared_observations={}
 def atom(row):
  spec=all_atoms[row["sha256"]];path=(atoms_root if spec["origin"]=="this_packet" else parent/"atoms")/row["sha256"]
  raw,current=read(path,row)
  if spec["origin"]=="immutable_joint3892":
   observed={"path":str(path),**pin(raw),"physical":current}
   assert row["sha256"] not in shared_observations or shared_observations[row["sha256"]]==observed;shared_observations[row["sha256"]]=observed
  return raw
 restored=output/"restored";restored.mkdir();current_identities=[]
 for row in manifest["files"]:
  raw=atom(row);target=restored/safe(row["path"]);write(target,raw);os.chmod(target,row["mode"]);again,current=read(target,row);assert again==raw and stat.S_IMODE(int(current["st_mode"]))==row["mode"]
  current_identities.append({"source":row["source"],"path":row["path"],"bytes":row["bytes"],"sha256":row["sha256"],"physical":current})
 aux_identities=[]
 for row in auxiliary["files"]:
  raw=atom(row);target=output/"auxiliary"/safe(row["path"]);write(target,raw);os.chmod(target,row["mode"]);again,current=read(target,row);assert again==raw and stat.S_IMODE(int(current["st_mode"]))==row["mode"]
  aux_identities.append({"path":row["path"],"bytes":row["bytes"],"sha256":row["sha256"],"physical":current})
 assert len(shared_observations)==len(shared)
 observations=json.loads(read(output/"auxiliary/current-source-observations.json",{"bytes":13293427,"sha256":"c859ec9ec8db62a25e9499ab738504616677bc5b934619dcfe369c91b7299c6f"})[0])
 assert len(observations["files"])==6604 and observations["historical_physical_identities_are_preserved_as_data"]
 for row,old in zip(manifest["files"],observations["files"],strict=True):
  assert all(old[k]==row[k] for k in ("source","path","bytes","sha256","mode")) and old["historical_physical9"]==row["physical"]
 for row in current_identities:
  _,current=read(restored/safe(row["path"]),row);assert current==row["physical"]
 for row in aux_identities:
  _,current=read(output/"auxiliary"/safe(row["path"]),row);assert current==row["physical"]
 for row in shared_observations.values():
  _,current=read(Path(row["path"]),row);assert current==row["physical"]
 for row in parts:
  _,current=read(Path(row["path"]),row);assert current==row["physical"]
 assert read(parent/"manifest.json",PARENT_MANIFEST)==(praw,pphysical) and read(packet/"transport.json")==(traw,tphysical)
 identities=write(output/"restoration-current-identities.json",encoded({"files":current_identities,"auxiliary":aux_identities,"shared_parent_atoms":shared_observations,"all_bytes_and_nine_physical_fields_unchanged":True}))
 result={"schema":"heptatorch.silu376.shared-parent-restore-result.v1","status":"PASS_COMPLETE_6604_SCIENTIFIC_FILES_AND_10_AUXILIARIES","files":6604,"bytes":150304046,"auxiliary_files":10,"local_atoms":len(local),"shared_atoms":len(shared),"manifest":MANIFEST_PIN,"current_identities":identities,"all_file_bytes_and_modes_verified":True,"all_current_nine_physical_fields_unchanged":True,"historical_physical_identities_separate_from_current":True,"shared_parent_namespace":PARENT_TREE,"parent_dependency_is_not_new_scientific_coverage":True,"new_native_Torch_compiler_execution":False,"seconds":time.monotonic()-started}
 write(output/"report.json",encoded(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
