#!/usr/bin/env python3
"""Execute full case, raw-word, exact-wire and framework source controls without native credit."""
import argparse,ast,copy,hashlib,importlib.util,json,struct,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def load(p,name):
 sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sys.modules[name]=m
 exec(compile(p.read_bytes(),str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def run(a):
 need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"source-only actual CPython3.12")
 a.output.mkdir(parents=True,exist_ok=False)
 try:
  common=load(HERE/"common.py","celu_control_common")
  need(sha((HERE/"input-contract.json").read_bytes())==a.expected_input_contract_sha256,"whole explicit input source pin")
  frozen=common.input_contract();cases=load(HERE/"cases.py","celu_control_all_cases");gate=load(HERE/"gate.py","celu_control_exact_predicates")
  frame=load(HERE/"framework_controls.py","celu_control_whole_framework")
  watched,inverse=frame.verify(HERE,ROOT,negative_controls=True)
  rows=cases.cases();priority=cases.priority_cases()
  need(cases.summary(rows)==frozen["matrix"] and cases.digest(rows)==frozen["cases_sha256"]
   and cases.digest(priority)==frozen["priority_sha256"],"entire original1600 and12 inputs")
  reference=load(HERE/"frozen_reference.py","celu_control_full_original_observations")
  files={}
  def bind(p,pin=None):
   p=Path(p);raw=p.read_bytes();need(pin is None or sha(raw)==pin,"complete original reference file")
   files[str(p)]=dict(bytes=len(raw),sha256=sha(raw));return raw
  fixed=reference.read(bind,a.reference_directory,cases,frozen)
  commands=[]
  for row in rows+priority:
   result=gate.command(0x10001,row)
   need(result==(3,65558,0x10001,row["original"]["alpha_word"]),"exact original alpha and bounded native selector")
   record=struct.pack("<8Q",*result,0,0,0,0)
   need(struct.unpack("<8Q",record)==(3,65558,0x10001,row["original"]["alpha_word"],0,0,0,0),"full native eight-word wire record")
   commands.append(record.hex())
  refusals=[]
  def rejects(label,call):
   try:call()
   except (AssertionError,KeyError,TypeError,ValueError,struct.error):refusals.append(dict(name=label,rejected=True));return
   raise AssertionError("bad control admitted: "+label)
  for label,raw in (("negative",-1),("too-wide",1<<64),("null",None),("boolean",True),("float",1.0)):
   rejects("alpha:"+label,lambda raw=raw:gate.command(1,dict(alpha_word=raw)))
  words=[0,0x80000000,0x3f800000,0xbf800000,0x7f800000,0xff800000,0x7fc00123,0xffc00456,0x7fa00123,1,0x80000001]
  raw=b"".join(struct.pack("<I",w) for w in words);count=gate.counter();gate.compare(raw,raw,"all raw classification controls",count)
  need(count["words"]==len(words) and sum(count[k] for k in ("finite","NaN_bits","infinity_bits","zero_bits"))==len(words),"all raw classifications are counted")
  for i,word in enumerate(words):
   for bit in range(32):
    bad=bytearray(raw);struct.pack_into("<I",bad,i*4,word^(1<<bit))
    rejects("word-%d-bit-%d"%(i,bit),lambda bad=bad:gate.compare(bytes(bad),raw,"actual exact raw comparator refusal",gate.counter()))
  rejects("truncated-word",lambda:gate.compare(raw[:-1],raw,"truncation",gate.counter()))
  rejects("extra-word",lambda:gate.compare(raw+b"\0"*4,raw,"extension",gate.counter()))
  helpers=json.loads((HERE/"original-helper-functions.json").read_bytes())
  current=ast.parse((HERE/"gate.py").read_text());current_defs={n.name:ast.get_source_segment((HERE/"gate.py").read_text(),n)+"\n" for n in current.body if isinstance(n,ast.FunctionDef)}
  original=Path(helpers["original_path"]);oldtext=original.read_text();oldtree=ast.parse(oldtext)
  old_defs={n.name:ast.get_source_segment(oldtext,n)+"\n" for n in oldtree.body if isinstance(n,ast.FunctionDef)}
  need(sha(original.read_bytes())==helpers["original_sha256"],"complete originally captured gate scaffold")
  for n,pin in helpers["functions"].items():
   need(current_defs[n]==old_defs[n] and sha(current_defs[n].encode())==pin,"exact unchanged shared raw comparator/physical/Owner helper: "+n)
  for name,pin in frozen["local_inputs"].items():
   raw=(HERE/name).read_bytes();need(sha(raw)==pin,"all frozen source bytes unchanged")
   if name.endswith(".py"):compile(raw,str(HERE/name),"exec",dont_inherit=True,optimize=0)
  need("torch" not in sys.modules,"source controls do not execute Torch")
  report=dict(status="PASS_ALL1612_CASES_WIRE_RAW_WORD_AND_SOURCE_CONTROLS_ONLY",
   cases=1600,priority_cases=12,all1612_wire_records_exact=True,wire_sha256=sha(bytes.fromhex("".join(commands))),
   actual_guard_refusals=len(refusals),refusals=refusals,framework=inverse,original_reference_files=files,
   original_matrix_observed_counts=fixed["matrix_observed_counts"],unchanged_shared_helper_functions=sorted(helpers["functions"]),
   native_executed=False,Torch_executed=False,compiler_executed=False,numerical_native_qualification=False)
  dump(a.output/"report.json",report);print(json.dumps({k:report[k] for k in ("status","cases","priority_cases","actual_guard_refusals","wire_sha256")},sort_keys=True),flush=True)
 except BaseException:
  dump(a.output/"failure.json",dict(status="FAIL_SOURCE_CONTROLS",traceback=traceback.format_exc(),native_executed=False));raise
if __name__=="__main__":
 p=argparse.ArgumentParser()
 for n in ("output","reference-directory"):p.add_argument("--"+n,type=Path,required=True)
 p.add_argument("--expected-input-contract-sha256",required=True);run(p.parse_args())
