#!/usr/bin/env python3
"""Build a complete bound archive, restore it and replay its actual native images."""
import argparse,hashlib,io,json,lzma,stat,subprocess,tarfile
from pathlib import Path
if not __debug__:raise RuntimeError("packaging refuses optimized Python")
def sha(x):return hashlib.sha256(x).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def encode(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def put(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw)
def read(path):
 a=path.lstat();raw=path.read_bytes();b=path.lstat()
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"single-link regular input "+str(path))
 need((a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns),"stable input "+str(path))
 return raw,a.st_mode&0o7777
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ("workspace","peer-evidence","output","restore-output"):p.add_argument("--"+name,required=True,type=Path)
 a=p.parse_args();B=a.workspace.resolve();R=B/"HeptaTorch";D=Path(__file__).resolve().parent;O=a.output.resolve();O.mkdir(parents=True,exist_ok=False)
 summary=json.loads((D/"evidence/qualification-summary.json").read_bytes())
 need(summary["candidate_official_exact"]==690 and summary["candidate_inherited_controls_exact"]==12,"completed actual qualifications")
 mapping={}
 def add(path,name):
  need(name not in mapping and not Path(name).is_absolute() and ".." not in Path(name).parts,"unique relative archive name")
  mapping[name]=path
 def tree(path,prefix,skip=None):
  need(path.is_dir(),"complete directory "+str(path))
  for f in sorted(path.rglob("*")):
   r=f.relative_to(path)
   if "__pycache__" in r.parts or skip and skip(r):continue
   if f.is_file():add(f,prefix+"/"+str(r))
 tree(D,"workspace/HeptaTorch/tools/current_runtime/logsoftmax_lastdim_nan_f32")
 U=R/"tools/current_runtime/softmax_logsoftmax_forward_union_f32"
 tree(U,"workspace/HeptaTorch/tools/current_runtime/softmax_logsoftmax_forward_union_f32")
 prior=B/"native-source-review-softmax-nan-publication-v1"
 prior_map=json.loads((prior/"publish-map.json").read_bytes())
 need(prior_map["archive_sha256"]=="70aa2373d4e74b3b57286fe6b827abf0c42bc5edfdf5483101b6e3c1d14fa3e9","frozen complete prior distribution")
 for row in prior_map["files"]:
  path=Path(row["source"]);raw,_=read(path);need(len(raw)==row["bytes"] and sha(raw)==row["sha256"],"frozen prior member")
  add(path,"workspace/HeptaTorch/"+row["path"])
 add(prior/"publish-map.json","prior-publication/softmax-nan-publish-map.json")
 def component(name):
  directory=R/"tools/current_runtime"/name
  contract_raw,_=read(directory/"source-contract.json");contract=json.loads(contract_raw)
  entries={"source-contract.json":sha(contract_raw),**contract.get("source_files",contract.get("local_inputs",{}))}
  need(len(entries)>1,"complete pinned component inputs")
  for role,pin in entries.items():
   path=directory/role;raw,_=read(path);need(sha(raw)==pin,"component bound input "+str(path))
   target="workspace/HeptaTorch/tools/current_runtime/"+name+"/"+role
   if target not in mapping:add(path,target)
  for role in ("README.md","LICENSE-SLEEF.txt","NOTICE","prepare_log_reference.py","prepare_sleef_reference.py"):
   path=directory/role;target="workspace/HeptaTorch/tools/current_runtime/"+name+"/"+role
   if path.is_file() and target not in mapping:add(path,target)
 for name in ("softmax_lastdim_reduction_f32","logsoftmax_lastdim_reduction_f32","logsoftmax_lastdim_sleef_log_f32"):component(name)
 for name in ("native-source-review-forward-union-source-v1","native-source-review-logsoftmax-nan-source-v1","native-source-review-forward-union-reference-v1","native-source-review-logsoftmax-nan-native-v1","native-source-review-forward-union-reference-failed-v1","native-source-review-softmax-forward-reference-v1"):
  tree(B/name,"workspace/"+name)
 for name in ("softmax-normalization-draft-v1/aggregate.hepta","native-source-review-softmax-reduction-source-v1/aggregate.hepta","native-source-review-softmax-nan-source-v1/aggregate.hepta","HeptaTorch/tools/current_runtime/build.py","HeptaTorch/tests/pinned_reference_custody.py"):add(B/name,"workspace/"+name)
 A=a.peer_evidence.resolve()
 add(A/"candidate.hepta","workspace/branch-sources/logsoftmax-sleef/aggregate.hepta")
 add(A/"parent.hepta","workspace/branch-sources/logsoftmax-sum/aggregate.hepta")
 tree(A.parent/"20261211-1706-logsoftmax/reference-v1","workspace/original-logsoftmax-reference-v1")
 toolhome="integrated-view-saved1177/cold-v1/two-cold/native-1/toolchain/"
 for name in ("stack-module-compiler","stack-linker-session"):add(B/(toolhome+name),"workspace/"+toolhome+name)
 members=[];buf=io.BytesIO()
 with tarfile.open(fileobj=buf,mode="w",format=tarfile.PAX_FORMAT) as tar:
  for name,path in sorted(mapping.items()):
   raw,mode=read(path);info=tarfile.TarInfo(name);info.size=len(raw);info.mode=mode;info.uid=info.gid=0;info.uname=info.gname="";info.mtime=0
   tar.addfile(info,io.BytesIO(raw));members.append(dict(name=name,bytes=len(raw),sha256=sha(raw),mode=mode,original_path=str(path)))
 plain=buf.getvalue();packed=lzma.compress(plain,preset=6)
 for r in members:
  raw,mode=read(mapping[r["name"]]);need(sha(raw)==r["sha256"] and mode==r["mode"],"bound inputs unchanged")
 manifest=dict(schema="heptatorch.logsoftmax-nan.dual-branch.complete-evidence.v1",archive_name="complete-evidence.tar.xz",archive_sha256=sha(packed),archive_bytes=len(packed),tar_sha256=sha(plain),tar_bytes=len(plain),file_count=len(members),members=members,parent_source_sha256=summary["parent_source_sha256"],source_sha256=summary["source_sha256"],source800_complete_inverse_rerun=False,full_pytorch_rewrite_complete=False)
 put(O/"complete-evidence.tar.xz",packed);put(O/"manifest.json",encode(manifest))
 template=(D/"restore_template.py").read_text();need(template.count("__MANIFEST_SHA256__")==1,"one manifest binding")
 put(O/"restore.py",template.replace("__MANIFEST_SHA256__",sha(encode(manifest))).encode())
 put(O/"replay_archive.py",(D/"replay_archive.py").read_bytes())
 put(O/"run_isolated.py",(D/"run_isolated.py").read_bytes())
 python=B/"native-activation-oracle-v1/python-base/bin/python3.12"
 def execute(args,label):
  r=subprocess.run([str(python),"-I","-S","-B"]+args,capture_output=True,timeout=180,cwd=O)
  put(O/(label+".stdout"),r.stdout);put(O/(label+".stderr"),r.stderr)
  need(r.returncode==0 and not r.stderr,label+" failed: "+r.stderr.decode(errors="replace"))
 restored=a.restore_output.resolve()
 execute([str(O/"restore.py"),"--output",str(restored)],"roundtrip")
 execute([str(O/"replay_archive.py"),"--root",str(restored),"--manifest",str(O/"manifest.json"),"--output",str(O/"replay")],"replay")
 execute([str(O/"run_isolated.py"),"--workspace",str(restored/"workspace"),"--output",str(O/"isolated")],"isolated")
 refused=O/"optimized-output-must-not-exist"
 r=subprocess.run([str(python),"-I","-S","-B","-O",str(O/"restore.py"),"--output",str(refused)],capture_output=True,timeout=30,cwd=O)
 need(r.returncode!=0 and not refused.exists() and b"refuses -O" in r.stderr,"optimization refusal before any output")
 put(O/"optimization-refusal.json",encode(dict(returncode=r.returncode,output_created=False,guard_executed=True,stderr=r.stderr.decode())))
 text="""# Complete dual-branch source and native recovery

The archive contains full union/candidate/primary/secondary/common/intermediate aggregates, every projection dependency, the prior complete Softmax distribution, original and combined reference streams, actual native source/object/image/raw outputs, old preparation failures and pinned HIA compiler/linker.

Restore to a fresh absolute destination:

    python3 -I -S -B restore.py --output /absolute/new/recovered

The manifest, complete compressed/tar bytes, every unique regular relative member, file size, mode and SHA-256 are verified before writing. Restored bytes and modes are checked again. Optimized Python is refused.

Verify all entire source branch inverses and replay both original 702-frame native streams:

    python3 -I -S -B replay_archive.py --root /absolute/new/recovered --manifest manifest.json --output /absolute/new/replay

Perform actual compilation, linking and execution of both images with the original /home absent:

    python3 -I -S -B run_isolated.py --workspace /absolute/new/recovered/workspace --output /absolute/new/isolated

The isolation launcher requires Linux x86-64, bwrap with unprivileged namespace support and system Python under /usr. It exposes /usr, system libraries, minimal /proc and /dev, an empty /home, read-only explicit capsule workspace and fresh writable output. It compiles both complete production dependency closures, links both images, and executes 690 actual official cases plus 12 inherited non-last-axis controls per image. The rebuilt image identities must equal the original images. No Torch installation, numerical Python library, original home path, network or old full-runtime lock is required.

Roundtrip, raw replay and isolated native rebuild receipts here are actual completed executions. Replaying the union parent's preserved 210 failures reproduces evidence; its official baseline remains 480/690. The candidate matches all690 official frames and all12 inherited output controls.

This gate is restricted to the declared forward kernels and references. It grants no full-runtime, public owner protocol, autograd or source800 qualification. Original acquisition scripts retain provenance paths; fresh official Torch reference acquisition remains a separate pinned-installation task.
"""
 put(O/"README.md",text.encode())
 published=[];base="tools/current_runtime/logsoftmax_lastdim_nan_f32"
 def publish(path,target):
  raw,_=read(path);published.append(dict(source=str(path),path=target,bytes=len(raw),sha256=sha(raw),git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()))
 for f in sorted(U.rglob("*")):
  if f.is_file() and "__pycache__" not in f.parts:publish(f,"tools/current_runtime/softmax_logsoftmax_forward_union_f32/"+str(f.relative_to(U)))
 for f in sorted(D.rglob("*")):
  if f.is_file() and "__pycache__" not in f.parts:publish(f,base+"/"+str(f.relative_to(D)))
 for f in sorted(O.rglob("*")):
  if f.is_file():publish(f,base+"/recovery/"+str(f.relative_to(O)))
 put(O/"publish-map.json",encode(dict(schema="heptatorch.logsoftmax-nan.publication-map.v1",frozen=True,files=published,archive_sha256=sha(packed),archive_bytes=len(packed),archive_members=len(members),source_sha256=summary["source_sha256"],source_directory=str(D),distribution_directory=str(O),restore_directory=str(restored))))
 print(json.dumps(dict(status="PASS_FROZEN_SOURCE_RECOVERY_NATIVE_REPLAY_AND_ISOLATED_REBUILD",archive_sha256=sha(packed),archive_bytes=len(packed),tar_bytes=len(plain),archive_members=len(members),publication_files=len(published),source_sha256=summary["source_sha256"]),sort_keys=True),flush=True)
if __name__=="__main__":main()
