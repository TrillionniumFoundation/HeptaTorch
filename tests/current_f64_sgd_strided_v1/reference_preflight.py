#!/usr/bin/env python3
"""Complete reference-only source admission; no Torch or native execution."""
import argparse,hashlib,importlib.util,itertools,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"ordinary complete source")
 raw=path.read_bytes();z=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"whole stable source")
 return raw
def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"isolated source check")
 a.output.mkdir(parents=True,exist_ok=False)
 lock=json.loads(read(HERE/"inputs-lock.json"))
 paths={ROOT/path for path in lock["inherited_sources"]}|{HERE/name for name in ("cases.py","cases.json","reference.py","collect_reference.py","inputs-lock.json","reference_stage.py","reference_preflight.py","reference-derivation.json")}
 before={str(path):pin(read(path)) for path in sorted(paths)}
 for path,expected in lock["inherited_sources"].items():need(before[str(ROOT/path)]["sha256"]==expected,"full declared source "+path)
 origins=json.loads(read(HERE/"reference-derivation.json"));proofs={}
 for name,spec in origins["files"].items():
  actual=read(HERE/name);need(pin(actual)==spec["derived"],"whole derived source "+name)
  recovered=actual.decode()
  for edit in reversed(spec["edits"]):
   need(recovered.count(edit["after"])==edit["count"],"complete inverse cardinality "+name)
   recovered=recovered.replace(edit["after"],edit["before"])
  original=read(ROOT/spec["original"]["path"])
  need(recovered.encode()==original and pin(original)=={k:spec["original"][k] for k in ("bytes","sha256")},"complete old source inverse "+name)
  proofs[name]=dict(original=pin(original),derived=pin(actual),whole_original_inverse=True)
 cases=module(HERE/"cases.py","current3151_whole_literal_layout_cases");rows=cases.cases()
 need(cases.digest(rows)==lock["cases_sha256"] and pin(read(HERE/"cases.py"))["sha256"]==lock["cases_source_sha256"],"entire frozen literal input population")
 need(cases.COUNTS==origins["counts"] and [lock[k] for k in ("cases","calls","success_calls","error_calls")]==[56,392,360,32],"independent complete population")
 physical=[]
 for row in rows:
  r=row["recipe"];positions=[r["offset"]+sum(i*s for i,s in zip(point,r["strides"])) for point in itertools.product(*(range(n) for n in r["shape"]))]
  need(len(positions)==r["numel"] and len(set(positions))==r["numel"] and all(0<=v<r["storage_words"] for v in positions),"literal input addresses are all valid and distinct")
  physical.append(dict(id=row["id"],logical_input_elements=len(positions),distinct_input_addresses=len(set(positions)),literal_storage_words=r["storage_words"]))
 reference=module(HERE/"reference.py","current3151_complete_reference")
 stage=module(HERE/"reference_stage.py","current3151_complete_reference_stage")
 need(reference.DERIVATION["whole_original_reference_inverse"] and reference.scope["DERIVATION"]["entire_original_source_inverse"],"complete original reference layers")
 need(reference.scope["source"].count("fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)")==1,"same shared Oracle lock with explicit nonblocking admission")
 need(stage.DERIVATION["whole_original_source_inverse"],"complete original three-stage Oracle wrapper")
 for path in paths:
  if path.suffix==".py":compile(read(path),str(path),"exec",dont_inherit=True,optimize=0)
 need("torch" not in sys.modules,"no Torch execution during source admission")
 after={str(path):pin(read(path)) for path in sorted(paths)};need(before==after,"all whole inputs unchanged")
 report=dict(schema="heptatorch.current3151.strided-reference.source.v1",status="PASS_COMPLETE_REFERENCE_SOURCE_ONLY",counts=cases.COUNTS,inputs_before=before,inputs_after=after,complete_wrapper_inverses=proofs,reference_inverses=[reference.DERIVATION,reference.scope["DERIVATION"]],literal_geometry_checks=physical,expected_numerical_results_computed=False,Torch_executed=False,native_executed=False)
 (a.output/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+chr(10))
 print(json.dumps(dict(status=report["status"],cases=len(rows),complete_sources=len(before))),flush=True)
if __name__=="__main__":main()
