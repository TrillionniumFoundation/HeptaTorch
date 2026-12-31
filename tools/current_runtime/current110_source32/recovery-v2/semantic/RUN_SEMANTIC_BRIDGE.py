#!/usr/bin/env python3
"""Run the complete pure source relation under the original preparation limits."""
import argparse, ast, hashlib, json, os, resource, signal, time, types, zlib
from pathlib import Path
BRIDGE=dict(bytes=69653,sha256="b0435ea43d237913bb40d362b8d52d95b8428607455788c3f077dcb365bfc1e8")
READER=dict(bytes=10028,sha256="cb4678d388a1731ed1034c0919efdfe7a09096b58ff6a2a92077cf776c7a210f")
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def load(raw,name):
 m=types.ModuleType(name);m.__file__="/fixed-source-control/"+name+".py";exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def main(q):
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
 start=time.monotonic();cpu=time.process_time();ctl=Path(q["controls"]);arc=Path(q["archive"]);old=Path(q["recovered"]);package=Path(q["package"]);out=Path(q["output"])
 assert out.is_absolute() and not out.exists()
 reader_raw=(ctl/"RECOVER_OWNER_INPUTS.py").read_bytes();assert pin(reader_raw)==READER
 R=load(reader_raw,"original_fixed_reader");read=R.Reader();read.read(ctl/"RECOVER_OWNER_INPUTS.py",READER)
 source=read.read(ctl/"CURRENT110_OWNER_SEMANTIC_BRIDGE.py",BRIDGE);ast.parse(source)
 B=load(source,"current110_complete_semantic_bridge")
 paths=dict(factory=arc/"factory.py",parser=package/"source82/tools/current_runtime/build.py",
  baseline=old/"OWNER_BASELINE.original.hepta",prior_physical=old/"OLD_PHYSICAL_1cf8.hepta",prior_semantic=old/"OLD_SEMANTIC_d696.hepta",
  current_physical=package/"source82/tools/current_runtime/source/runtime.hepta",prior_union=arc/"union.json",projection=arc/"projection.json",query_after=ctl/"owner-inputs/QUERY_AFTER_13750.hepta")
 inputs={name:read.read(path,B.CI_SEMANTIC_INPUT_PINS[name])for name,path in paths.items()}
 assert source[:54235]==inputs["factory"]
 cache_controls=B.ci_semantic_cache_controls()
 product=B.ci_derive_semantic(inputs)
 assert B.pin is B.CI_SEMANTIC_ORIGINAL_PIN
 assert product["negative_controls"]["original8"]["count"]==8 and product["negative_controls"]["nine_fixed_inputs"]["count"]==9
 assert cache_controls["count"]==12 and cache_controls["all_passed"]
 stable=read.finish()
 union=B.enc(product["union"]);proof=B.enc(product["proof"]);negative=B.enc(product["negative_controls"])
 out.mkdir()
 outputs={}
 for name,raw in(("CURRENT_SEMANTIC_VIEW.hepta",product["semantic"]),("OWNER147_UNION_SPEC.json",union),
                  ("COMPLETE_SOURCE_RELATION.json",proof),("COMPLETE_SOURCE_RELATION.json.zlib",zlib.compress(proof,9)),
                  ("CONSTRUCTION_NEGATIVES.json",negative),("IMMUTABLE_PIN_CACHE_CONTROLS.json",enc(cache_controls))):
  outputs[name]=R.put(out/name,raw)
 report=dict(schema="heptatorch.current110.semantic147.actual-preparation.v2",
  status="PASS_COMPLETE_SOURCE_SEMANTIC147_PREPARATION_ONLY",controller=pin(Path(__file__).read_bytes()),bridge=BRIDGE,
  original_factory=pin(inputs["factory"]),original_reader=READER,inputs=stable,ordered_reads=2*len(stable),
  outputs=outputs,complete_projection_count=33,original_union_function_count=134,current_union_function_count=147,unchanged_helper_count=14,
  original_positioned_steps=len(product["proof"]["complete_original134_positioned_inverse"]["steps"]),
  current_positioned_steps=len(product["proof"]["complete_current147_positioned_inverse"]["steps"]),
  complete_physical_changed_functions=list(B.CI_SEMANTIC_CHANGED),original8_controls=8,complete_fixed_input_refusals=9,
  immutable_pin_cache_controls=12,pin_cache_execution=product["pin_cache_execution"],
  resource=dict(cpu_seconds=60,wall_seconds=90,memory_bytes=2147483648),cpu_seconds=time.process_time()-cpu,
  elapsed_seconds=time.monotonic()-start,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
  model_executed=False,native_executed=False,full_SOURCE_admission=None,original32_admission=None)
 R.put(out/"REPORT.json",enc(report));signal.alarm(0)
 print(json.dumps(dict(status=report["status"],cpu_seconds=report["cpu_seconds"],elapsed_seconds=report["elapsed_seconds"],outputs=outputs),sort_keys=True))
if __name__=="__main__":
 p=argparse.ArgumentParser()
 for name in("controls","archive","recovered","package","output"):p.add_argument("--"+name,required=True)
 main(vars(p.parse_args()))
