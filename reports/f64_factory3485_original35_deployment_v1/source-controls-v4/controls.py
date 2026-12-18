#!/usr/bin/env python3
"""Finite source controls for bounded transport; no remote/candidate execution."""
import ast,copy,hashlib,json,os,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(name,path):
 raw=path.read_bytes();m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 assert __debug__ and not sys.flags.optimize
 out=HERE/"controls-v1";assert not out.exists();out.mkdir()
 source=(HERE/"validation_git_transport_v4.py").read_bytes();parent=(HERE/"parent-v3.py").read_bytes()
 inverse=json.loads((HERE/"inverse.json").read_bytes())
 M=load("new_transport",HERE/"validation_git_transport_v4.py")
 basis=Path("/tmp/heptatorch-validation-git-v3-controls-c10d-v1")
 R=load("original_reader",basis/"validation_inputs.py")
 manifest=json.loads((basis/"frozen-validation-tree.json").read_bytes())
 observation=json.loads((HERE/"seed-observation.json").read_bytes())
 positives=[];negative=[]
 def yes(label,ok):assert ok,label;positives.append(label)
 def reject(label,call):
  try:call()
  except (ValueError,AssertionError)as e:negative.append(dict(name=label,type=type(e).__name__,message=str(e)));return
  raise AssertionError("control unexpectedly accepted "+label)
 fixed=R.verify_manifest(manifest)
 yes("full unchanged3432 entry/2829 blob original manifest",len(fixed)==2829 and sum(r["size"]for r in fixed.values())==708963896)
 unique,seeded,batches=M.object_batches(fixed,observation["matched"])
 missing=[r for b in batches for r in b]
 yes("complete actual partial seed gives all579 missing unique blobs",len(unique)==2417 and len(seeded)==1838 and len(missing)==579 and sum(r["size"]for r in missing)==275317266)
 yes("all missing objects disjoint from readonly seed and exhaust full original unique object set",{r["sha"]for r in missing}.isdisjoint(seeded) and {r["sha"]for r in missing}|seeded==set(unique))
 yes("every request respects both bounds or one oversized object",all(0<len(b)<=32 and (sum(r["size"]for r in b)<=8*(1<<20)or len(b)==1)for b in batches))
 all_matched={n:dict(bytes=r["size"],git_blob_sha1=r["sha"])for n,r in fixed.items()}
 yes("complete inputs need no missing transfer, final original populations unchanged",M.object_batches(fixed,all_matched)[2]==[] and len(fixed)==2829)
 yes("empty seed still requests every fixed unique object",sum(len(b)for b in M.object_batches(fixed,{})[2])==2417)
 toy={str(i):dict(sha=format(i+1,"040x"),size=size)for i,size in enumerate([8*(1<<20),0,1,9*(1<<20),8*(1<<20)-1]+[0]*33)}
 plan=M.object_batches(toy,{})[2]
 yes("zero/equal/oversized/count boundaries retain every object",len([r for b in plan for r in b])==38 and all(len(b)<=32 and (sum(r["size"]for r in b)<=8*(1<<20)or len(b)==1)for b in plan))
 text=source.decode();restored=text
 for edit in reversed(inverse["edits"]):
  assert restored.count(edit["replacement"])==1;restored=restored.replace(edit["replacement"],edit["old"],1)
 yes("entire v3 full source inverse",restored.encode()==parent and len(source)==inverse["candidate"]["bytes"] and M.sha(source)==inverse["candidate"]["sha256"] and M.sha(parent)==inverse["parent"]["sha256"])
 for name in ("census","parse_tree","stable","put","relative"):
  a=next(n for n in ast.parse(parent).body if isinstance(n,ast.FunctionDef)and n.name==name)
  b=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)and n.name==name)
  yes("unchanged full function "+name,ast.dump(a)==ast.dump(b))
 original_tail=parent.decode().split('  ordered=sorted(fixed.items());',1)[1].split("def main():",1)[0]
 new_tail=text.split('  ordered=sorted(fixed.items());',1)[1].split("def main():",1)[0]
 yes("every original final payload/mode/physical/census/source gate byte retained",new_tail.replace("  seed_recheck(seed_root,seed_matched)\n","")==original_tail)
 pin={"x":dict(sha="1"*40,size=1)}
 reject("negative byte count",lambda:M.object_batches({"x":dict(sha="1"*40,size=-1)},{}))
 reject("boolean byte count",lambda:M.object_batches({"x":dict(sha="1"*40,size=True)},{}))
 reject("short object identity",lambda:M.object_batches({"x":dict(sha="1"*39,size=1)},{}))
 reject("uppercase object identity",lambda:M.object_batches({"x":dict(sha="A"*40,size=1)},{}))
 reject("conflicting full object sizes",lambda:M.object_batches({"x":dict(sha="1"*40,size=1),"y":dict(sha="1"*40,size=2)},{}))
 reject("outside seed path",lambda:M.object_batches(pin,{"y":dict(git_blob_sha1="1"*40,bytes=1)}))
 reject("wrong full seed identity",lambda:M.object_batches(pin,{"x":dict(git_blob_sha1="2"*40,bytes=1)}))
 reject("wrong whole seed size",lambda:M.object_batches(pin,{"x":dict(git_blob_sha1="1"*40,bytes=2)}))
 reject("non-ASCII Git quoted path",lambda:M.object_batches({chr(233):dict(sha="1"*40,size=1)},{}))
 damaged=copy.deepcopy(manifest);damaged["entries"][0]["sha"]="0"*40
 reject("original whole Git manifest rejects changed entry",lambda:R.verify_manifest(damaged))
 p=out/"seed.txt";p.write_bytes(b"whole readonly seed\n");p.chmod(0o644)
 raw,phys=M.stable(p);row=dict(bytes=len(raw),sha256=M.sha(raw),git_blob_sha1=M.git(raw),source_identity=tuple(phys[k]for k in M.FIELDS),source_mode=0o644)
 M.seed_recheck(out,{"seed.txt":row});yes("whole seed real stable bytes/mode/physical positive",True)
 bad=copy.deepcopy(row);bad["sha256"]="0"*64;reject("same inode wrong whole SHA",lambda:M.seed_recheck(out,{"seed.txt":bad}))
 bad=copy.deepcopy(row);bad["git_blob_sha1"]="0"*40;reject("same inode wrong original Git blob",lambda:M.seed_recheck(out,{"seed.txt":bad}))
 bad=copy.deepcopy(row);bad["source_mode"]=0o600;reject("same inode wrong expected mode",lambda:M.seed_recheck(out,{"seed.txt":bad}))
 bad=copy.deepcopy(row);bad["source_identity"]=list(row["source_identity"]);bad["source_identity"][1]+=1;reject("wrong source physical identity",lambda:M.seed_recheck(out,{"seed.txt":bad}))
 report=dict(status="PASS_FINITE_SOURCE_CONTROLS_ONLY",positives=positives,rejections=negative,positive_count=len(positives),rejection_count=len(negative),whole_source=inverse["candidate"],parent=inverse["parent"],actual_batch_count=len(batches),actual_missing_unique_bytes=275317266,batches=batches,complete_validation_qualification=False,remote_transfer_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False)
 (out/"report.json").write_bytes(M.encoded(report))
 print(json.dumps({k:report[k]for k in ("status","positive_count","rejection_count","actual_batch_count","actual_missing_unique_bytes","whole_source")},sort_keys=True))
 return 0
if __name__=="__main__":raise SystemExit(main())
