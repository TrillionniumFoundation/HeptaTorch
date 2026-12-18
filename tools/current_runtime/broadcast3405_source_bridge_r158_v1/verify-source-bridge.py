#!/usr/bin/env python3
"""Execute only complete HIA source recomposition and historical source contracts."""
import ast,hashlib,importlib.util,json,stat,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
BOUND={};AUDIT={"process_attempts":0,"network_attempts":0}
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 path=Path(path).absolute();a=path.lstat()
 need(path.resolve()==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary whole input")
 raw=path.read_bytes();b=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")),"stable whole input")
 q=pin(raw);need(str(path) not in BOUND or BOUND[str(path)]==q,"whole input unchanged");BOUND[str(path)]=q
 return raw
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp"):
  AUDIT["process_attempts"]+=1;raise RuntimeError("source-only bridge forbids child process")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("source-only bridge forbids network")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source-only validation")
 out=HERE/"bridge-actual-v1";out.mkdir(exist_ok=False);started=time.monotonic()
 result=dict(schema="heptatorch.broadcast3405.source-bridge-actual.r158.v1",status="FAIL",native_executed=False,Torch_executed=False)
 try:
  raw=read(HERE/"source-bridge.py");basis=read(HERE/"basis-singlemul-source-bridge.py")
  inverse=json.loads(read(HERE/"bridge-whole-inverse.json"));config_raw=read(HERE/"runtime-config.json");C=json.loads(config_raw)
  need(pin(raw)==inverse["effective"] and pin(basis)==inverse["original"],"whole bridge inverse endpoints")
  ast.parse(raw);effective=basis.decode()
  for e in inverse["edits"]:
   need(effective.count(e["before"])==e["count"],"whole bridge forward count");effective=effective.replace(e["before"],e["after"])
  need(effective.encode()==raw,"whole bridge forward")
  restored=raw.decode()
  for e in reversed(inverse["edits"]):
   need(restored.count(e["after"])==e["count"],"whole bridge inverse count");restored=restored.replace(e["after"],e["before"])
  need(restored.encode()==basis,"whole old source bridge recovered")
  sys.addaudithook(audit)
  spec=importlib.util.spec_from_file_location("broadcast3405_complete_bridge",HERE/"source-bridge.py")
  bridge=importlib.util.module_from_spec(spec);spec.loader.exec_module(bridge)
  generated,proof=bridge.compose(Path(C["cold_root"])/"basis/aggregate.hepta")
  need(pin(generated)==C["source"],"whole actual generated HIA")
  need(proof["functions"]==3405 and proof["unchanged_parent_functions"]==3397,"entire new population")
  parent=proof["historical_multiplication_parent_contract"]
  need(parent["functions"]==3400 and parent["unchanged_parent_functions"]==3396
       and parent["historical_linear_parent_contract"]["unchanged_parent_functions"]==3397,"all complete parent populations")
  proof_raw=(json.dumps(proof,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
  with (out/"proof.json").open("xb") as f:f.write(proof_raw)
  need(read(out/"proof.json")==proof_raw,"whole proof readback")
  for path,want in list(BOUND.items()):need(pin(read(path))==want,"all complete outer inputs reread")
  need(AUDIT==dict(process_attempts=0,network_attempts=0),"no native reference or network process")
  result.update(status="PASS_COMPLETE3405_SOURCE_BRIDGE_AND_BOTH_HISTORICAL_CONTRACTS",source=C["source"],proof=pin(proof_raw),bridge=pin(raw),
   entire_original_bridge_inverse=True,all_original_source_predicates_preserved=True,inputs=BOUND,all_inputs_unchanged=True,audit=AUDIT)
 except BaseException:
  result.update(error=traceback.format_exc());raise
 finally:
  result["elapsed_seconds"]=time.monotonic()-started
  with (out/"report.json").open("x") as f:f.write(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps({k:result[k] for k in ("status","source","proof","elapsed_seconds")}),flush=True)
if __name__=="__main__":main()
