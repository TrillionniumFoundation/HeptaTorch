#!/usr/bin/env python3
"""Whole-source proof and complete real initial-Owner corruption controls; no native/Torch."""
import argparse,copy,hashlib,json,lzma,struct,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adapter
def main():
 start=time.monotonic();installed=adapter.install();binding=installed.binding
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 binding.arguments(p)
 for name in ("owner","reference","output"):p.add_argument("--"+name,type=Path,required=True)
 a=p.parse_args();binding.configure(a);a.output.mkdir(parents=True,exist_ok=False)
 result=dict(schema="heptatorch.f64-saved105.empty-owner-source-check.v1",status="RUNNING",native_executed=False,Torch_executed=False)
 try:
  mapping=binding.capture_map();before={str(v):binding.identity(v) for v in mapping.values()}
  for path in before:
   if Path(path).suffix==".py":compile(Path(path).read_bytes(),path,"exec",dont_inherit=True,optimize=0)
  native,wire=binding.native_modules()
  packed=a.owner.read_bytes()
  binding.need(len(packed)==2880 and binding.sha(packed)=="fb83e39c688889cf1f01c683db10036099958def47317e12c65e0dad30982e9c","whole actual original failed-case Owner archive")
  dec=lzma.LZMADecompressor();raw=dec.decompress(packed,max_length=305809)
  binding.need(dec.eof and not dec.unused_data and len(raw)==305808 and binding.sha(raw)=="2ce94f63d8a4565093c6ec1376992194e785065fa13758c5a0aafe96887a5fd5","every original failed-case Owner byte and compressed EOF")
  memory=native.Memory(raw);model=installed.model.Model(raw,native.Memory)
  binding.need(memory.q(8)==1 and not model.known,"actual descriptor index before first allocation")
  expected={k:dict(v) for k,v in model.support.items()}
  binding.need(installed.initial_or_original_pages(memory,copy.deepcopy(expected),raw,False)==(set(),set()),"complete original empty Owner support admitted")
  rejected=[]
  def refusal(label,fn):
   try:fn()
   except (ValueError,AssertionError) as exc:
    rejected.append(dict(label=label,error_type=type(exc).__name__,error=str(exc)));return
   raise ValueError("corruption was accepted: "+label)
  refusal("unchanged original helper reproduces the actual v1 failure",lambda:installed.model.old.page_rows(memory,copy.deepcopy(expected)))
  binding.need(rejected[-1]["error"]=="complete page table","same actual original failure")
  changed=bytearray(raw);changed[memory.start]^=1
  refusal("one altered complete Generator byte",lambda:installed.initial_or_original_pages(native.Memory(bytes(changed)),copy.deepcopy(expected),raw,False))
  refusal("known Tensor forbids the initial-only branch",lambda:installed.initial_or_original_pages(memory,copy.deepcopy(expected),raw,True))
  for label,offset,value in (("descriptor cursor advanced",8,2),("invalid first page",4096,1),("hidden second page",4104,1),("hidden Buffer page",6144,1)):
   changed=bytearray(raw);struct.pack_into("<Q",changed,offset,value)
   refusal(label,lambda b=bytes(changed):installed.initial_or_original_pages(native.Memory(b),copy.deepcopy(expected),raw,False))
  wrong=copy.deepcopy(expected);storage=next(iter(wrong[2]));record=list(wrong[2][storage]);record[5]+=1;wrong[2][storage]=tuple(record)
  refusal("one wrong full Storage reference field",lambda:installed.initial_or_original_pages(memory,wrong,raw,False))
  coordinator=adapter.native();stage,stage_proof=adapter.stage()
  binding.need(coordinator.DERIVATION["entire_original_source_inverse"] and stage_proof["whole_original_source_inverse"] and installed.derivation["whole_original_source_inverse"],"whole original model/coordinator/resource sources preserved")
  import reader,cases
  rows,actual,reference_proof=reader.read_reference(a.reference)
  binding.need(len(rows)==len(actual)==105 and cases.digest(rows)=="3ff1a094e94b83c78d3ce39e905795d958baa718b0f1a0098d4e51cbe50f07ab","entire unchanged actual105 reference population")
  helps=[]
  for name in ("run.py","gate_stage.py"):
   argv=[sys.executable,"-I","-S","-B",str(HERE/name),"--help"]
   proc=subprocess.run(argv,capture_output=True,timeout=60)
   (a.output/(name+".stdout")).write_bytes(proc.stdout);(a.output/(name+".stderr")).write_bytes(proc.stderr)
   binding.need(proc.returncode==0 and not proc.stderr and b"--candidate-kind" in proc.stdout,"actual complete successor CLI")
   helps.append(dict(argv=argv,exit_code=proc.returncode,stdout_bytes=len(proc.stdout),stdout_sha256=binding.sha(proc.stdout),stderr_bytes=0,stdout_EOF=True,stderr_EOF=True))
  after={str(v):binding.identity(v) for v in mapping.values()}
  binding.need(before==after and a.owner.read_bytes()==packed,"complete source and original Owner before/after equality")
  binding.need("torch" not in sys.modules and "numpy" not in sys.modules,"pure source/raw readback only")
  result.update(status="PASS_COMPLETE_EMPTY_OWNER_SOURCE_SUCCESSOR",sources=before,source_mapping={k:str(v) for k,v in mapping.items()},all_inputs_unchanged=True,
   whole_model_inverse=installed.derivation,whole_native_inverse=coordinator.DERIVATION,whole_resource_inverse=stage_proof,
   original_failure_preserved=True,actual_original_Owner=dict(path=str(a.owner),bytes=len(raw),sha256=binding.sha(raw),all_eight_tables={str(k):{str(t):list(v) for t,v in rows.items()} for k,rows in expected.items()}),
   actual_corruption_refusals=rejected,complete_reference_proof=reference_proof,actual_helps=helps,population=dict(cases=105,events=438,backwards=321,genuine_errors=24))
 except BaseException:
  result.update(status="FAIL_EMPTY_OWNER_SOURCE_CHECK_RETAINED",traceback=traceback.format_exc());raise
 finally:
  result["elapsed_seconds"]=time.monotonic()-start;binding.save(a.output/"report.json",result)
 print(json.dumps({k:result[k] for k in ("status","population","elapsed_seconds")}),flush=True)
if __name__=="__main__":main()
