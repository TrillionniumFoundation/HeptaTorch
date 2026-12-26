"""Exact four-file canonical application, separate from the matching bridge client."""
import pathlib,sys,types
def pin(b):
 import hashlib
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def apply_client14(original,package):
 p=pathlib.Path(package)/"PORTABLE_DATA.py";m=types.ModuleType("typed_truth_canonical_data");m.__file__=str(p);exec(compile(p.read_bytes(),str(p),"exec"),m.__dict__);D=m.Data(package);D.verify_files()
 T=D.load("original_canonical_truth_transform","truth/TRANSFORM.py");spec=D.obj("truth/spec.json");I=D.obj("truth/inverse.json")["clients"]["canonical"]
 assert {n:pin(b)for n,b in original.items()}==I["before"]and len(original)==14
 after=dict(original)
 for e in spec["client_edits"]["canonical"]:after[e["file"]]=T.one(after[e["file"]],e["before"],e["after"])
 for n,tail in spec["client_appends"].items():after[n]+=tail.encode()
 back=dict(after)
 for n,tail in spec["client_appends"].items():
  b=tail.encode();assert back[n].endswith(b);back[n]=back[n][:-len(b)]
 for e in reversed(spec["client_edits"]["canonical"]):back[e["file"]]=T.one(back[e["file"]],e["after"],e["before"])
 assert back==original and {n:pin(b)for n,b in after.items()}==I["after"]
 changed=sorted(n for n in after if after[n]!=original[n]);assert changed==["heptatorch/__init__.py","heptatorch/_functional_ops.py","heptatorch/_native.py","heptatorch/_tensor.py"]
 for n,b in after.items():compile(b,n,"exec")
 return after,dict(status="PASS_EXACT_CANONICAL_FOUR_FILE_TYPED_TRUTH_APPLICATION",before=I["before"],after=I["after"],changed=changed,whole_changed=I["whole_changed"],complete14_inverse=True,matching_bridge_client_replaced=False,native_executed=False)
