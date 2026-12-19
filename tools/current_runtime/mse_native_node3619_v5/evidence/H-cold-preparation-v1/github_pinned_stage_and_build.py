from pathlib import Path, PurePosixPath
import base64,gzip,hashlib,json,os,stat,sys,urllib.request
ROOT=Path("/tmp/HeptaTorch-root-mse3619-rank-cold-stage-H-v1")
OUTPUT=Path("/tmp/HeptaTorch-mse-loss3619-rank-native-H-v1")
COMMIT="a2ff93e735829932f6f020462a650346f7bf7644"
URL="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+COMMIT+"/tools/current_runtime/mse_native_node3619_v5/evidence/H-cold-preparation-v1/source-transport.json"
TRANSPORT={"bytes":1104396,"sha256":"315dabcb0a2fe57605f3e8ae0dfe0d08c98659c03ffbfe38f9bddb80030f93c0"}
MANIFEST={"bytes":88072,"sha256":"a550ae4dd4db23b3f3e36951c307f43a5e4296d0aa4118f2aa2b86e5b5a57bbf"}
SOURCE_MANIFEST={"bytes":50033,"sha256":"df3f123a0e1e150fe3eb4f9ef8b9d091e36372359e1d5947fd03c01c808ea88d"}
TEMPLATE={"bytes":4973,"sha256":"4b8f2ad5f41ab699e46ac5a604e11031bc613c2ce474860520f8554f31bb0e6d"}
ORIGINAL={"bytes":4958,"sha256":"cc633542e08d5255fc946323e88dae8051b5df93b907c59e2d198b49a38a04e3"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def save(name,raw):
 path=ROOT/name
 with path.open("xb") as f:f.write(raw)
 path.chmod(0o644)
 s=path.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not path.is_symlink() and path.read_bytes()==raw,"complete ordinary stage readback")
 return path
need(not ROOT.exists() and not ROOT.is_symlink(),"fresh stage")
need(not OUTPUT.exists() and not OUTPUT.is_symlink(),"fresh native output")
ROOT.mkdir(exist_ok=False)
with urllib.request.urlopen(URL,timeout=120) as response:raw=response.read(TRANSPORT["bytes"]+1)
need(pin(raw)==TRANSPORT,"entire immutable transport")
save("source-transport.json",raw)
bundle=json.loads(raw)
need(bundle["schema"]=="heptatorch.mse3619.rank-cold-complete-source-transport.v1" and bundle["source_commit"]=="16f5473ca693eed51615d691e6322aae7ada7aab","fixed source provenance")
manifest_record=bundle["publication_manifest"];manifest_raw=manifest_record["content"].encode()
need(pin(manifest_raw)==MANIFEST==manifest_record["pin"] and blob(manifest_raw)==manifest_record["git_blob_sha"],"entire publication manifest")
manifest=json.loads(manifest_raw);prefix=bundle["source_root"]
need(prefix=="tools/current_runtime/mse_native_node3619_v5/native-package/" and len(manifest["files"])==271 and len(bundle["files"])==271,"closed 271 source population")
want={}
for row in manifest["files"]:
 need(row["path"].startswith(prefix),"source root")
 name=row["path"][len(prefix):];p=PurePosixPath(name)
 need(not p.is_absolute() and ".." not in p.parts and name not in want,"unique relative source")
 want[name]={"pin":{"bytes":row["bytes"],"sha256":row["sha256"]},"git_blob_sha":row["git_blob_sha"]}
need(bundle["files"]==want,"complete declared source identities")
need(set(bundle["blobs"])=={r["git_blob_sha"] for r in want.values()},"closed transport blob population")
package={"files":{}};full={}
for name,row in sorted(want.items()):
 b=bundle["blobs"][row["git_blob_sha"]].encode()
 need(pin(b)==row["pin"] and blob(b)==row["git_blob_sha"],"complete source bytes "+name)
 full[name]=b;package["files"][name]={"data":base64.b64encode(b).decode(),"pin":row["pin"]}
need(pin(full["native-source-manifest.json"])==SOURCE_MANIFEST,"exact current source manifest")
nm=json.loads(full["native-source-manifest.json"])
need(len(nm["files"])==270 and set(nm["files"])==set(full)-{"native-source-manifest.json"},"closed inner source population")
for name,row in nm["files"].items():need(pin(full[name])==row,"whole inner input "+name)
old=bundle["original_controller_template"];template=bundle["controller_template"];d=bundle["controller_derivation"]
need(pin(old.encode())==ORIGINAL==d["old"] and pin(template.encode())==TEMPLATE==d["derived"],"both complete controller identities")
need(len(d["edits"])==6 and d["whole_original_inverse"] and d["all_original_phase_budgets_unchanged"],"complete derivation contract")
candidate=old
for edit in d["edits"]:
 need(edit["count"]==1 and candidate.count(edit["before"])==1,"unique forward edit")
 candidate=candidate.replace(edit["before"],edit["after"])
need(candidate==template,"whole derived controller")
inverse=template
for edit in reversed(d["edits"]):
 need(inverse.count(edit["after"])==1,"unique inverse edit")
 inverse=inverse.replace(edit["after"],edit["before"])
need(inverse==old,"entire original controller inverse")
packed_raw=json.dumps(package,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
compressed=gzip.compress(packed_raw,mtime=0)
encoded=base64.b64encode(compressed).decode()
need(gzip.decompress(compressed)==packed_raw and json.loads(packed_raw)==package,"complete packing roundtrip")
need(template.count("__PAYLOAD__")==1,"single payload placeholder")
candidate=template.replace("__PAYLOAD__",encoded).encode()
need(candidate.decode().count(encoded)==1 and candidate.decode().replace(encoded,"__PAYLOAD__")==template,"entire template restored from packed controller")
save("publication-manifest.json",manifest_raw)
save("original-controller-template.py",old.encode())
save("controller-template.py",template.encode())
save("payload.json",packed_raw)
save("payload.json.gz",compressed)
target=save("controller.py",candidate)
proof=dict(schema="heptatorch.mse3619.rank-immutable-cold-stage.v1",status="PASS_COMPLETE_PINNED_STAGE_ONLY",transport_url=URL,transport_commit=COMMIT,transport=TRANSPORT,source_commit=bundle["source_commit"],source_manifest=SOURCE_MANIFEST,publication_manifest=MANIFEST,original_controller=ORIGINAL,controller_template=TEMPLATE,packed_payload=pin(packed_raw),compressed_payload=pin(compressed),controller=pin(candidate),source_files=len(full),unique_transport_blobs=len(bundle["blobs"]),source_bytes=sum(map(len,full.values())),whole_original_controller_inverse=True,all_original_phase_budgets_preserved=True,all_declared_source_bytes_and_Git_blobs_verified=True,all_declared_inputs_reconstructed_before_execution=True,compiled_objects_reused=False,source_qualification=False,native_qualification=False,numerical_qualification=False,derivation=d)
save("packing-proof.json",(json.dumps(proof,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
print(json.dumps({k:proof[k] for k in ("status","source_files","source_bytes","controller","whole_original_controller_inverse")},sort_keys=True),flush=True)
os.execv(sys.executable,[sys.executable,"-I","-S","-B",str(target)])
