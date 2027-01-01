#!/usr/bin/env python3
"""Exact isolated client14 change for legal repeated SGD parameters; no numeric execution."""
import argparse,ast,hashlib,json,os,resource,signal,time
from pathlib import Path
EXPECTED=(42121,"c0a8abb602d48b5a9da942a03470376df9f141f2d5022018e8311fc6b9f2fc1d")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only write")
 need(p.read_bytes()==b,"whole close/readback")
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument("--client",type=Path,required=True);a.add_argument("--output",type=Path,required=True);v=a.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);start,cpu=time.monotonic(),time.process_time()
 v.output.mkdir(parents=True,exist_ok=False);source=v.client/"heptatorch";files={p.name:p.read_bytes()for p in source.glob("*.py")};need(len(files)==14,"whole current client14")
 old=files["optim.py"].decode();need((len(files["optim.py"]),pin(files["optim.py"])["sha256"])==EXPECTED,"fixed complete baseline optim")
 pairs=[
 ('normalized, session = self._prepare(groups, expected_session=None)','normalized, session = self._prepare(groups, expected_session=None, warn_from=0)'),
 ('def _prepare(self, groups, *, expected_session):','def _prepare(self, groups, *, expected_session, warn_from=None):'),
 ('        seen = set()\n        for group in prepared:\n            for parameter in group["params"]:', '        seen = set()\n        for group_index, group in enumerate(prepared):\n            group_seen = set()\n            for parameter in group["params"]:'),
 ('                if identity in seen:\n                    raise ValueError("a parameter occurs more than once in the optimizer")\n                seen.add(identity)\n                session._handle(parameter)', '                group_seen.add(identity)\n                session._handle(parameter)\n            if (warn_from is not None and group_index >= warn_from\n                    and len(group["params"]) != len(group_seen)):\n                warnings.warn(\n                    "optimizer contains a parameter group with duplicate parameters; "\n                    "in future, this will cause an error; "\n                    "see github.com/pytorch/pytorch/issues/40967 for more information",\n                    UserWarning, stacklevel=3)\n            if not seen.isdisjoint(group_seen):\n                raise ValueError("some parameters appear in more than one parameter group")\n            seen.update(group_seen)'),
 ('groups, _ = self._prepare(current + [param_group], expected_session=self._session)', 'groups, _ = self._prepare(current + [param_group], expected_session=self._session,\n                                      warn_from=len(current))'),
 ('                row["params"] = list(range(offset, offset + count))\n                identifiers.update(zip(group["params"], row["params"]))', '                identifiers.update({parameter: index\n                                    for index, parameter in enumerate(group["params"], offset)\n                                    if parameter not in identifiers})\n                row["params"] = [identifiers[parameter] for parameter in group["params"]]'),
 ('                    if type(identity) is not int or identity < 0 or identity in identifiers_to_parameters:\n                        raise ValueError("saved parameter identifiers must be distinct nonnegative integers")', '                    if type(identity) is not int or identity < 0:\n                        raise ValueError("saved parameter identifiers must be nonnegative integers")'),
 ('    Groups may override scalar options and mix the four floating dtypes.\n', '    Groups may override scalar options and mix the four floating dtypes.\n    Repeated parameters within one group retain their occurrence order and\n    share one state entry and checkpoint identifier.\n')
 ]
 new=old;hunks=[]
 for before,after in pairs:
  need(new.count(before)==1,"one exact existing hunk");new=new.replace(before,after,1);hunks.append(dict(before=before,after=after))
 inverse=new
 for before,after in reversed(pairs):need(inverse.count(after)==1,"one inverse hunk");inverse=inverse.replace(after,before,1)
 need(inverse==old,"whole optim inverse")
 allowed={"__init__","_prepare","add_param_group","state_dict","load_state_dict"}
 def tree(text):
  t=ast.parse(text);c=next(x for x in t.body if isinstance(x,ast.ClassDef)and x.name=="SGD")
  for x in c.body:
   if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))and x.name in allowed:x.body=[ast.Pass()];x.args=ast.arguments(posonlyargs=[],args=[],kwonlyargs=[],kw_defaults=[],defaults=[])
  if isinstance(c.body[0],ast.Expr)and isinstance(c.body[0].value,ast.Constant)and isinstance(c.body[0].value.value,str):c.body[0].value=ast.Constant(value="allowed SGD docstring")
  return ast.dump(t,include_attributes=False)
 need(tree(old)==tree(new),"all other complete ASTs unchanged including Adam/AdamW and HIA arithmetic dispatch")
 result=dict(files);result["optim.py"]=new.encode()
 for name,body in result.items():put(v.output/"client"/"heptatorch"/name,body);ast.parse(body,filename=name)
 manifest={n:pin(b)for n,b in sorted(result.items())};put(v.output/"CLIENT14_MANIFEST.json",enc(manifest))
 relation=dict(schema="heptatorch.sgd-duplicate.complete-client-source-relation.v1",before=pin(files["optim.py"]),after=pin(result["optim.py"]),before_text=old,after_text=new,hunks=hunks,whole_inverse=True,other13_byte_exact=True,other_ASTs_equal=True,allowed_methods=sorted(allowed),HIA_modified=False)
 put(v.output/"COMPLETE_SOURCE_RELATION.json",enc(relation))
 for n,b in files.items():need((source/n).read_bytes()==b,"all complete original inputs unchanged")
 report=dict(status="PASS_COMPLETE_ISOLATED_CLIENT14_SOURCE_ONLY",baseline={n:pin(b)for n,b in sorted(files.items())},candidate=manifest,changes=["optim.py"],hunks=len(hunks),all13_other_files_equal=True,all_other_ASTs_equal=True,native_executed=False,Torch_executed=False,source_VM_executed=False,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 need(report["CPU_seconds"]<=10 and report["wall_seconds"]<15,"original bounded source gate");put(v.output/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],optim=manifest["optim.py"],hunks=len(hunks))),flush=True)
if __name__=="__main__":main()

