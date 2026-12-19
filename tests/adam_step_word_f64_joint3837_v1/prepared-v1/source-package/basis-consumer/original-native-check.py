#!/usr/bin/env python3
"""Admit the complete new public consumer and reverse every permitted edit."""
import argparse,ast,hashlib,importlib.util,json,stat,struct,sys,types
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 ap.add_argument("--package",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated source execution")
 r=a.package;inputs={}
 def read(p,want=None):
  s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,"complete ordinary0644 source")
  b=p.read_bytes();t=p.lstat();need(all(getattr(s,k)==getattr(t,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable source")
  if want is not None:need(pin(b)=={k:want[k] for k in ("bytes","sha256")},"whole source pin")
  inputs[p.relative_to(r).as_posix()]=pin(b);return b
 lock=json.loads(read(r/"source-lock.json"));rows=lock["files"]
 need(len(rows)==21 and len({x["path"] for x in rows})==21,"all21 locked members")
 need({p.relative_to(r).as_posix() for p in r.rglob("*") if p.is_file()}=={x["path"] for x in rows}|{"source-lock.json"},"closed22 source population")
 for row in rows:
  raw=read(r/row["path"],row)
  if row["path"].endswith(".py"):ast.parse(raw)
 inverses=json.loads(read(r/"whole-source-inverses.json"));need(set(inverses)=={"native.py","public_wire.py","reader.py","run_native.py"},"all four complete file inverses")
 checked={}
 for name,d in inverses.items():
  before=read(r/"basis-original"/name,d["original"]).decode();after=read(r/name,d["derived"]).decode();forward=before;counts=[]
  for change in d["changes"]:
   need(forward.count(change["before"])==change["count"],"complete counted forward edit")
   forward=forward.replace(change["before"],change["after"]);counts.append(change["count"])
  need(forward==after,"full forward equality")
  backward=after
  for change in reversed(d["changes"]):
   need(backward.count(change["after"])==change["count"],"complete counted inverse edit")
   backward=backward.replace(change["after"],change["before"])
  need(backward==before,"whole original file recovered")
  checked[name]=counts
 plan=json.loads(read(r/"cases.json",dict(bytes=59298,sha256="052e9d9cacf2187b60041ed54c56e03ed464a921bd3540c6dfe525dd41a62e1e")))
 need(len(plan["cases"])==plan["expected_case_count"]==16 and plan["expected_cycle_count"]==128 and plan["expected_snapshot_count"]==3168,"exact new immutable plan")
 spec=importlib.util.spec_from_file_location("step_word_original_pure_reader",r/"reader.py");C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
 census=[C.plan_census(s) for s in plan["cases"]]
 need(sum(c["frames"] for c in census)==12744 and sum(c["snapshots"] for c in census)==3168,"independent complete public traffic census")
 need(tuple(plan["native_tensor_fields"])==C.FIELDS and set(plan["original_tensor_fields"])==set(C.FULL),"unchanged12 native and14 original fields")
 tree=ast.parse(read(r/"reader.py"));clazz=next(x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=="SavedAdamDefaultReader");run=next(x for x in clazz.body if isinstance(x,ast.FunctionDef) and x.name=="run")
 nodes=[x for x in ast.walk(run) if isinstance(x,ast.Assign) and ast.unparse(x.targets[0]) in ("step_format","self.steps[i]")]
 fmt=next(x for x in nodes if ast.unparse(x.targets[0])=="step_format")
 step=next(x for x in nodes if ast.unparse(x.targets[0])=="self.steps[i]" and isinstance(x.value,ast.Subscript) and "struct.unpack" in ast.unparse(x.value))
 fragment=compile(ast.fix_missing_locations(ast.Module(body=[fmt,step],type_ignores=[])),"<whole-frozen-reader-step-fragment>","exec")
 controls=[]
 for dtype,before,want in [(0,2**24-1,2**24),(0,2**24,2**24),(0,2**32,2**32),(4,2**32-1,2**32),(4,2**53-1,2**53),(4,2**53,2**53)]:
  owner=types.SimpleNamespace(steps={0:before},step_dtypes={0:dtype});exec(fragment,{"struct":struct},{"self":owner,"i":0})
  need(owner.steps[0]==want and type(owner.steps[0]) is float,"actual selected reader dtype rounding at float boundaries")
  controls.append(dict(dtype=dtype,before=before,after=owner.steps[0]))
 need(C.AUDIT==dict(process_attempts=0,Torch_import_attempts=0),"pure source census executes neither backend")
 for name,want in list(inputs.items()):read(r/name,want)
 report=dict(schema="heptatorch.scalar67.complete-consumer-source-gate.v1",status="PASS_COMPLETE_STEP_WORD_PUBLIC16_CONSUMER_SOURCE_ONLY",files=len(inputs),file_inverses=checked,cases=16,cycles=128,planned_snapshots=3168,planned_frames=12744,source_inputs=inputs,census=census,pure_reader_step_rounding_controls=controls,old_complete_sources_preserved=True,original_native_observation_math_unchanged=True,source=pin(read(r/"native.py")),audit=C.AUDIT,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
 with a.output.open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","files","cases","cycles","planned_snapshots","planned_frames")}))
if __name__=="__main__":main()
