#!/usr/bin/env python3
"""Whole new56 source/inverse checks with no native, Torch or physical-reference claim."""
import argparse,json,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import adapter
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);t=time.monotonic()
 b=adapter.install();before={str(p):b.identity(p) for p in b.source_paths()}
 import cases,engine,model,reader
 rows=cases.cases()
 b.need(len(rows)==56 and cases.digest(rows)=="40fe5cb8ae483ddcfdc67790fdaaedaf8b4ecfe2efc01677daf5d39f9dcfdaed","entire unchanged actual56 population")
 b.need((sum(len(x["actions"]) for x in rows),sum(sum(y.startswith("backward") for y in x["actions"]) for x in rows),sum(x["error_events"] for x in rows))==(392,168,32),"entire declared events/backwards/errors")
 b.need(tuple(sum(sum(y==action for y in x["actions"]) for x in rows) for action in ("sgd","zero-none","zero-inplace"))==(168,56,0),"all optimizer events without invented in-place-zero coverage")
 b.need(engine.DERIVATION["effective_sha256"]=="0509fee769b5c48e17cafc3783b427f889e9b6c634982d223c314e2f9c721136","complete old numerical engine")
 b.need(model.SGD_SAVED_MODEL_DERIVATION["whole_original_source_inverse"] and model.SGD_SAVED_MODEL_DERIVATION["original_model_file_unchanged"],"original84 words/eight tables and original v2 empty support")
 checks={}
 for name in ("run","gate_stage"):
  module=b.load(HERE/(name+".py"),"strided56_source_"+name)
  checks[name]=module.DERIVATION
 checks["reader"]=reader.DERIVATION
 spec=b._consumer_spec();compiled={}
 for name in spec["own_sources"]:
  path=HERE/name
  if path.suffix==".py":
   raw=b.read(path);compile(raw,str(path),"exec",dont_inherit=True,optimize=0);compiled[name]=b.derive.pin(raw)
 after={p:b.identity(p) for p in before}
 b.need(before==after and "torch" not in sys.modules,"all whole inputs unchanged and no Torch")
 result=dict(schema="heptatorch.current3151.strided56.native-source-preflight.v1",status="PASS_SOURCE_ONLY",source_files=before,whole_original_inverses=checks,compiled=compiled,complete_old_engine=True,complete_original_Model=True,actual_native_executed=False,actual_Torch_executed=False,actual_physical_reference_read=False,all_source_inputs_unchanged=True,elapsed_seconds=time.monotonic()-t)
 b.save(a.output/"report.json",result);print(json.dumps(dict(status=result["status"],sources=len(before),cases=len(rows),events=392,backwards=168,expected_errors=32)),flush=True)
if __name__=="__main__":main()
