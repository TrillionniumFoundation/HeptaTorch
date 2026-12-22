"""Restore every declared original with exact shared-atom and inventory inverses."""
import argparse,base64,lzma,re,tarfile
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
SPEC = {'scope': 'hard1008', 'files': 9152, 'scientific_bytes': 219998188, 'auxiliary_files': 7, 'manifest': {'bytes': 9744251, 'sha256': 'e5b40e2054466f56f00c752343445fde8f0cdee3755c5bfda04f734cb151b6b7'}, 'inventory': {'bytes': 6390348, 'path': '/var/tmp/HeptaTorch-hard-activations1008-handoff-r36-v1/scientific-inputs.json', 'sha256': 'a2b7cecfc9862ad3456952489548e9c2723f323c82e3ec9f7b6736d0bbe1d4c3'}, 'handoff': {'path': '/var/tmp/HeptaTorch-hard-activations1008-handoff-r36-v1/handoff.json', 'bytes': 6211, 'sha256': '16ad7ebc2682d97efe0840216a7c0a8421b3efc45ea05bb069f81717317dfb2b'}, 'scientific': {'cases': 1008, 'compared_fields': 517416, 'frames': 93808, 'passed': 1008, 'raised': 32, 'returned': 976, 'sessions': 1008}, 'profile': {'path': '/var/tmp/HeptaTorch-root-hard-activations-f32-v1/candidate-v2/profile.json', 'bytes': 3491, 'sha256': 'dba6ebe93adb3a6ee7d5c44c7855841d81d0818b332a84520b7014586d5d7bae'}, 'derivation': {'path': '/var/tmp/HeptaTorch-root-hard-activations-f32-v1/candidate-v2/report.json', 'bytes': 7618, 'sha256': 'c98b76ace7f41a657363e7995de29e736e9a37cdbe1e69c8c89c09391a74ebd1'}, 'freeze': {'path': '/var/tmp/HeptaTorch-root-hard-activations-f32-v1/frozen-v1/freeze.json', 'bytes': 3042, 'sha256': 'b0da8a489e81fe7b19b0a3da3f7eb7134722a87fbda21dc5dbb5e61b9bd3fbc4'}, 'append_bytes': {'_functional.py': 584, 'nn.py': 832}, 'products': {'build': {'bytes': 49903, 'sha256': 'b016654bcfd4e5af2f98ca2ed9a454b448593d7e695a96b51c64e5ab45a56c68', 'original_path': '/var/tmp/HeptaTorch-abs-softplus-logsigmoid-joint-v1/cold-v1/native/build.json'}, 'image': {'bytes': 14442496, 'sha256': 'aba4bda8b84d2080da6bc8a5f1419660c4f073dab5da469b3eeafef16aea468f', 'original_path': '/var/tmp/HeptaTorch-abs-softplus-logsigmoid-joint-v1/cold-v1/native/heptatorch'}, 'manifest': {'bytes': 6609, 'sha256': '8d263e03c241d21e0653b1fb243bd2cf92a3a77e6f3f5cbe5358d987189b5c6e', 'original_path': '/var/tmp/HeptaTorch-abs-softplus-logsigmoid-joint-v1/cold-v1/native/manifest.json'}, 'runtime': {'bytes': 12524923, 'sha256': 'd6ef8b87520105966c4745358956ac2eea9886f7e4094ef20343428562072dbc', 'original_path': '/var/tmp/HeptaTorch-abs-softplus-logsigmoid-joint-v1/cold-v1/native/runtime.hepta'}}, 'reference_source_root': '/var/tmp/HeptaTorch-root-hard-activations-f32-v1/frozen-v1/reference-v2/source', 'history_derivation': {'before': {'bytes': 11975, 'sha256': '7f4f58a59c9725d37977ca8c7f84f5fa4b62b0a91eafa3ed80b30905c4cc9caf'}, 'after': {'bytes': 11945, 'sha256': 'e4be7802a23c546289eeb50ea997051e82566c7e28adcf9c25d39913fa3c2149'}, 'replacements': [['Recheck complete saved SiLU histories', 'Recheck complete saved activation histories', 1], ["assert manifest['schema']in('heptatorch.silu-f32.scientific-base.v1','heptatorch.silu-f32.scientific-records.v1')", "assert manifest['schema']=='heptatorch.activation-scientific-manifest.v1'", 1], ['heptatorch.silu-f32.', 'heptatorch.activation.', 2]]}}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--packet",type=Path,required=True);p.add_argument("--joint-restore",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 packet=a.packet.resolve(strict=True);parent=a.joint_restore.resolve(strict=True);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 tr,tp=read(packet/"transport.json");transport=json.loads(tr);assert transport["schema"]=="heptatorch.activation-shared-transport.v1"and transport["scope"]==SPEC["scope"]
 assert transport["manifest"]==SPEC["manifest"]and transport["files"]==SPEC["files"]and transport["scientific_bytes"]==SPEC["scientific_bytes"]
 pr,pp=read(parent/"manifest.json",PARENT_MANIFEST);pm=json.loads(pr);assert pm["schema"]=="heptatorch.abs-softplus-logsigmoid-joint.scientific-base.v1"and pm["private_sdk_included"]is False
 assert len(pm["files"])==96765 and sum(r["bytes"]for r in pm["files"])==2237663503
 pa={}
 for r in pm["files"]:
  if r["sha256"]in pa:assert pa[r["sha256"]]==r["bytes"]
  pa[r["sha256"]]=r["bytes"]
 parent_report=json.loads(read(parent/"report.json")[0]);assert parent_report["status"]=="PASS_SELF_CONTAINED_COMPLETE_SCIENTIFIC_RESTORE"and parent_report["manifest"]==PARENT_MANIFEST
 assert parent_report["all_file_bytes_and_modes_verified"]and parent_report["all_current_nine_physical_fields_unchanged"]
 archive=out/"scientific-atoms.tar.xz";parts=[];seen=set();h=hashlib.sha256();count=0
 with archive.open("xb")as f:
  for row in transport["parts"]:
   name=safe(row["path"]);assert name not in seen;seen.add(name);raw,ph=read(packet/name,row);assert raw.endswith(b"\n")and b"\n"not in raw[:-1]
   b=base64.b64decode(raw[:-1],validate=True);assert pin(b)=={"bytes":row["decoded_bytes"],"sha256":row["decoded_sha256"]};assert f.write(b)==len(b);h.update(b);count+=len(b);parts.append({"path":str(packet/name),**pin(raw),"physical":ph})
  f.flush();os.fsync(f.fileno())
 assert {"bytes":count,"sha256":h.hexdigest()}==transport["archive"]
 decoder=lzma.LZMADecompressor();expanded=0;maximum=transport["manifest"]["bytes"]+transport["catalog"]["bytes"]+transport["auxiliary_index"]["bytes"]+transport["local_atom_bytes"]+2048*(transport["local_atoms"]+3)+1048576
 with archive.open("rb")as f:
  while b:=f.read(65536):
   assert not decoder.eof;expanded+=len(decoder.decompress(b,max_length=1048576))
   while not decoder.needs_input and not decoder.eof:expanded+=len(decoder.decompress(b"",max_length=1048576))
   assert not decoder.unused_data and expanded<=maximum
 assert decoder.eof and not decoder.unused_data
 atoms=out/"atoms";atoms.mkdir();manifest=catalog=aux=None;members=set();specs={}
 with tarfile.open(archive,"r:xz")as t:
  for member in t:
   name=safe(member.name);assert member.isfile()and name not in members;members.add(name);raw=t.extractfile(member).read();assert len(raw)==member.size
   if name=="manifest.json":
    assert len(members)==1 and pin(raw)==SPEC["manifest"];save(out/name,raw);manifest=json.loads(raw)
    assert manifest["schema"]=="heptatorch.activation-scientific-manifest.v1"and manifest["scope"]==SPEC["scope"]and manifest["private_operator_SDK_included"]is False
    assert len(manifest["files"])==SPEC["files"]and sum(r["bytes"]for r in manifest["files"])==SPEC["scientific_bytes"];paths=set();sources=set()
    for r in manifest["files"]:
     assert r["path"]=="originals/"+r["source"].lstrip("/")and Path(r["source"]).is_absolute()and Path(r["current_source_at_handoff"]).is_absolute()
     name2=safe(r["path"]);assert name2 not in paths and r["source"]not in sources;paths.add(name2);sources.add(r["source"]);safe(r["archive_member"])
     assert type(r["bytes"])is int and r["bytes"]>=0 and re.fullmatch("[0-9a-f]{64}",r["sha256"])and type(r["mode"])is int and 0<=r["mode"]<=0o777
     assert set(r["historical_physical"])==set(FIELDS)and all(type(v)is str for v in r["historical_physical"].values())
   elif name=="catalog.json":
    assert len(members)==2 and manifest is not None and pin(raw)==transport["catalog"];save(out/name,raw);catalog=json.loads(raw)
    assert catalog["schema"]=="heptatorch.activation-shared-atoms.v1"and catalog["parent_namespace"]==PARENT_TREE and catalog["parent_manifest"]==PARENT_MANIFEST and catalog["manifest"]==SPEC["manifest"]
    for r in catalog["atoms"]:
     sha=r["sha256"];assert re.fullmatch("[0-9a-f]{64}",sha)and sha not in specs and type(r["bytes"])is int and r["bytes"]>=0
     assert r["origin"]in("immutable_joint3892","this_packet")
     if r["origin"]=="immutable_joint3892":assert pa[sha]==r["bytes"]
     else:assert sha not in pa
     specs[sha]=r
    local=[r for r in specs.values()if r["origin"]=="this_packet"];shared=[r for r in specs.values()if r["origin"]=="immutable_joint3892"]
    assert(len(local),len(shared))==(transport["local_atoms"],transport["shared_atoms"])and sum(r["bytes"]for r in local)==transport["local_atom_bytes"]and sum(r["bytes"]for r in shared)==transport["shared_atom_bytes"]
   elif name=="auxiliary-index.json":
    assert len(members)==3 and catalog is not None and pin(raw)==transport["auxiliary_index"];save(out/name,raw);aux=json.loads(raw)
    assert aux["schema"]=="heptatorch.activation-auxiliary.v1"and len(aux["files"])==transport["auxiliary_files"]and len({safe(r["path"])for r in aux["files"]})==len(aux["files"])
    needed={}
    for r in manifest["files"]+aux["files"]:
     if r["sha256"]in needed:assert needed[r["sha256"]]==r["bytes"]
     needed[r["sha256"]]=r["bytes"]
    assert needed=={sha:r["bytes"]for sha,r in specs.items()}
   else:
    assert aux is not None and name.startswith("atoms/")and re.fullmatch("[0-9a-f]{64}",name[6:]);r=specs[name[6:]];assert r["origin"]=="this_packet"and pin(raw)=={k:r[k]for k in("bytes","sha256")};save(atoms/name[6:],raw)
 assert manifest is not None and catalog is not None and aux is not None
 assert members=={"manifest.json","catalog.json","auxiliary-index.json"}|{"atoms/"+r["sha256"]for r in local}
 shared_observed={};observed=[];aux_observed=[];restored=out/"restored";restored.mkdir()
 def atom(r):
  spec=specs[r["sha256"]];p=(atoms if spec["origin"]=="this_packet"else parent/"atoms")/r["sha256"];b,ph=read(p,r)
  if spec["origin"]=="immutable_joint3892":
   row={"path":str(p),**pin(b),"physical":ph};assert r["sha256"]not in shared_observed or shared_observed[r["sha256"]]==row;shared_observed[r["sha256"]]=row
  return b
 for rows,base,identities in((manifest["files"],restored,observed),(aux["files"],out/"auxiliary",aux_observed)):
  for r in rows:
   p=base/safe(r["path"]);raw=atom(r);save(p,raw);os.chmod(p,r["mode"]);again,ph=read(p,r);assert again==raw and stat.S_IMODE(int(ph["st_mode"]))==r["mode"]
   identities.append({"path":r["path"],**pin(raw),"physical":ph})
 assert len(shared_observed)==len(shared)
 inventory=json.loads(read(out/"auxiliary/metadata/scientific-inputs.json",SPEC["inventory"])[0]);by={r["relative"]:r for r in inventory["files"]};assert len(by)==SPEC["files"]
 for r in manifest["files"]:
  old=by[r["archive_member"]];assert r["source"]==old.get("original_path",old["path"])and r["current_source_at_handoff"]==old["path"]
  assert all(r[k]==old[k]for k in("bytes","sha256"))and r["mode"]==stat.S_IMODE(int(old["physical"]["st_mode"]))
  assert r["historical_physical"]=={k:str(old["physical"][k])for k in FIELDS}
 for rows,base in((observed,restored),(aux_observed,out/"auxiliary")):
  for r in rows:assert read(base/safe(r["path"]),r)[1]==r["physical"]
 for r in shared_observed.values():assert read(Path(r["path"]),r)[1]==r["physical"]
 for r in parts:assert read(Path(r["path"]),r)[1]==r["physical"]
 assert read(parent/"manifest.json",PARENT_MANIFEST)==(pr,pp)and read(packet/"transport.json")==(tr,tp)
 identities=save(out/"current-identities.json",{"files":observed,"auxiliary":aux_observed,"shared_atoms":shared_observed})
 report={"status":"PASS_COMPLETE_ORIGINAL_ACTIVATION_FILES_AND_INVENTORY_INVERSE","scope":SPEC["scope"],"files":SPEC["files"],"scientific_bytes":SPEC["scientific_bytes"],"auxiliary_files":len(aux_observed),"manifest":SPEC["manifest"],"current_identities":identities,"shared_atoms":len(shared),"local_atoms":len(local),"all_bytes_and_modes_verified":True,"all_current_nine_physical_fields_unchanged":True,"complete_original_inventory_inverse":True,"historical_physical_identities_separate_from_current":True,"new_native_Torch_compiler_execution":False,"seconds":time.monotonic()-started}
 save(out/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
