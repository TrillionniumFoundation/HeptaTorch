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
 need(summary["forward"]["candidate_exact"]==345 and summary["raw_reducer"]["candidate_native_exact"]==757,"completed actual qualifications")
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
 tree(D,"workspace/HeptaTorch/tools/current_runtime/softmax_lastdim_nan_f32")
 finite=R/"tools/current_runtime/softmax_lastdim_reduction_f32"
 tree(finite,"workspace/HeptaTorch/tools/current_runtime/softmax_lastdim_reduction_f32",lambda r:r.parts[0]=="recovery" or str(r)=="recover_archive.py")
 prior=B/"native-source-review-softmax-reduction-publication-v2"
 for n in ("complete-evidence.tar.xz","manifest.json","restore.py","roundtrip.stdout","roundtrip.stderr","README.md","optimization-refusal.json"):add(prior/n,"workspace/HeptaTorch/tools/current_runtime/softmax_lastdim_reduction_f32/recovery/"+n)
 add(prior/"publish-map.json","prior-publication/finite-reduction-publish-map.json")
 tree(R/"tools/current_runtime/softmax_lastdim_reduction_f32_forward_qualification","workspace/HeptaTorch/tools/current_runtime/softmax_lastdim_reduction_f32_forward_qualification")
 for n in ("native-source-review-softmax-nan-source-v1","native-source-review-softmax-nan-source-failed-v1","native-source-review-softmax-reduction-source-v1","native-source-review-softmax-reduction-model-v1","native-source-review-softmax-forward-reference-v1","native-source-review-softmax-forward-native-v1","native-source-review-softmax-nan-forward-native-v1","native-source-review-softmax-nan-reducer-model-v1","native-source-review-softmax-nan-reducer-native-v1"):tree(B/n,"workspace/"+n)
 for n in ("softmax-normalization-draft-v1/aggregate.hepta","continuation-inputs/model-rrelu-saved-order-entry-v4.py","HeptaTorch/tools/current_runtime/build.py","HeptaTorch/tests/pinned_reference_custody.py"):add(B/n,"workspace/"+n)
 toolhome="integrated-view-saved1177/cold-v1/two-cold/native-1/toolchain/"
 for n in ("stack-module-compiler","stack-linker-session"):add(B/(toolhome+n),"workspace/"+toolhome+n)
 npath="integrated-view-saved1177/rrelu-qualification-v1/execution/native/"
 for n in ("native-000/owner-events.jsonl","native-000/requests.frames.bin","native-000/responses.frames.bin"):add(B/(npath+n),"workspace/"+npath+n)
 rows=[json.loads(line) for line in (B/(npath+"native-000/owner-events.jsonl")).read_text().splitlines()]
 owner=rows[17]["before"]["path"];add(B/(npath+owner),"workspace/"+npath+owner)
 A=a.peer_evidence.resolve()
 for n in ("avx2-add-priority-v1","official-softmax-avx2-v1","official-softmax-nonfinite-v1","raw-reducer-machine-order-v1","vaddps-operand-priority-v1"):tree(A/n,"peer-nan-analysis/"+n)
 for f in sorted(A.iterdir()):
  if f.is_file() and f.suffix in (".py",".json",".S"):add(f,"peer-nan-analysis/"+f.name)
 members=[];buf=io.BytesIO()
 with tarfile.open(fileobj=buf,mode="w",format=tarfile.PAX_FORMAT) as tar:
  for name,path in sorted(mapping.items()):
   raw,mode=read(path);info=tarfile.TarInfo(name);info.size=len(raw);info.mode=mode;info.uid=info.gid=0;info.uname=info.gname="";info.mtime=0
   tar.addfile(info,io.BytesIO(raw));members.append(dict(name=name,bytes=len(raw),sha256=sha(raw),mode=mode,original_path=str(path)))
 plain=buf.getvalue();packed=lzma.compress(plain,preset=6)
 for r in members:
  raw,mode=read(mapping[r["name"]]);need(sha(raw)==r["sha256"] and mode==r["mode"],"bound inputs unchanged")
 manifest=dict(schema="heptatorch.softmax-nan.complete-evidence.v1",archive_name="complete-evidence.tar.xz",archive_sha256=sha(packed),archive_bytes=len(packed),tar_sha256=sha(plain),tar_bytes=len(plain),file_count=len(members),members=members,parent_source_sha256=summary["parent_source_sha256"],source_sha256=summary["source_sha256"],source800_complete_inverse_rerun=False,full_pytorch_rewrite_complete=False)
 put(O/"complete-evidence.tar.xz",packed);put(O/"manifest.json",encode(manifest))
 template=(D/"restore_template.py").read_text();need(template.count("__MANIFEST_SHA256__")==1,"one manifest binding")
 put(O/"restore.py",template.replace("__MANIFEST_SHA256__",sha(encode(manifest))).encode())
 put(O/"replay_archive.py",(D/"replay_archive.py").read_bytes())
 python=B/"native-activation-oracle-v1/python-base/bin/python3.12"
 def execute(args,label):
  r=subprocess.run([str(python),"-I","-S","-B"]+args,capture_output=True,timeout=180,cwd=O)
  put(O/(label+".stdout"),r.stdout);put(O/(label+".stderr"),r.stderr)
  need(r.returncode==0 and not r.stderr,label+" failed: "+r.stderr.decode(errors="replace"))
 restored=a.restore_output.resolve()
 execute([str(O/"restore.py"),"--output",str(restored)],"roundtrip")
 execute([str(O/"replay_archive.py"),"--root",str(restored),"--manifest",str(O/"manifest.json"),"--output",str(O/"replay")],"replay")
 refused=O/"optimized-output-must-not-exist"
 r=subprocess.run([str(python),"-I","-S","-B","-O",str(O/"restore.py"),"--output",str(refused)],capture_output=True,timeout=30,cwd=O)
 need(r.returncode!=0 and not refused.exists() and b"refuses -O" in r.stderr,"optimization refusal before any output")
 put(O/"optimization-refusal.json",encode(dict(returncode=r.returncode,output_created=False,guard_executed=True,stderr=r.stderr.decode())))
 text="""# Complete evidence recovery

The single archive contains full parent/candidate aggregates, both source layers, the prior finite distribution, original failed outputs, all reference and native request/response frames, and actual HIA compiler/linker binaries.

Restore into a new absolute destination:

    python3 -I -S -B restore.py --output /absolute/new/recovered

Every member's bytes, size and mode, unique relative path, and complete archive/manifest identities are verified before extraction. The restored bytes and modes are checked again. Optimized Python is refused.

Replay restored native images and both source inverses:

    python3 -I -S -B replay_archive.py --root /absolute/new/recovered --manifest manifest.json --output /absolute/new/replay-results

Replay requires the original Linux x86-64 execution environment. It executes 345 parent forward frames, 345 candidate forward frames and 757 candidate reducer frames, requiring identical complete raw stdout and empty stderr. Reproducing the parent's preserved failures is evidence replay, not an assertion that the parent matches Torch. The candidate's original pinned official comparisons are 345/345 actual Softmax frames and 757/757 AVX2 reducer cases.

Original acquisition/qualification scripts are under recovered/workspace and recovered/peer-nan-analysis. They retain original workspace and interpreter identities. New official Torch reference acquisition requires its pinned installation, which is not redistributed here; restored native replay requires no Torch or numerical Python libraries.

The roundtrip and replay receipts are actual executions. This package does not grant full runtime, public owner protocol, autograd or source800 ancestry admission.
"""
 put(O/"README.md",text.encode())
 published=[];base="tools/current_runtime/softmax_lastdim_nan_f32"
 def publish(path,target):
  raw,_=read(path);published.append(dict(source=str(path),path=target,bytes=len(raw),sha256=sha(raw),git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()))
 for f in sorted(D.rglob("*")):
  if f.is_file() and "__pycache__" not in f.parts:publish(f,base+"/"+str(f.relative_to(D)))
 for f in sorted(O.rglob("*")):
  if f.is_file():publish(f,base+"/recovery/"+str(f.relative_to(O)))
 put(O/"publish-map.json",encode(dict(schema="heptatorch.softmax-nan.publication-map.v1",frozen=True,files=published,archive_sha256=sha(packed),archive_bytes=len(packed),archive_members=len(members),source_sha256=summary["source_sha256"],source_directory=str(D),distribution_directory=str(O),restore_directory=str(restored))))
 print(json.dumps(dict(status="PASS_FROZEN_SOURCE_COMPLETE_RECOVERY_AND_NATIVE_REPLAY",archive_sha256=sha(packed),archive_bytes=len(packed),tar_bytes=len(plain),archive_members=len(members),publication_files=len(published),source_sha256=summary["source_sha256"]),sort_keys=True),flush=True)
if __name__=="__main__":main()
