#!/usr/bin/env python3
"""Source-only original290 observer admission. Executes no HIA instruction or numerical case."""
import ast,copy,hashlib,importlib.util,json,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
O=B/"negative-softmax1265-targeted-entry-v1/original290-observer-preflight-v1"
P=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-negative-softmax1265-original290-v1.py")
PIN="75efd7a50f3e11d62e0753a681d353cdaf878186a82d96b668ceddb6cfe16b53"
D=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-negative-softmax1265-original290-v1.derivation.json")
DPIN="46c56132ce6d2ecc8e89d99794a378fc53740dae1c05a9889b32c8c00d66cb93"
OLD=B/"continuation-inputs/model-negative-f32-full-entry-v3-exact-fixture.py"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,text):
 if not ok:raise AssertionError(text)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated original source gates")
 raw=P.read_bytes();der=D.read_bytes();old=OLD.read_bytes()
 need(sha(raw)==PIN and sha(der)==DPIN and sha(old)=="1016beb94ed5a642c80bb82b3e1e9ffeb057955a93876ce3da6fc06337752c39","all complete observer pins")
 source=raw.decode();record=json.loads(der)
 begin=source.index("\n  # BEGIN COMPLETE ORIGINAL290 OBSERVER INVERSE\n")+1
 end=source.index("\n  # END COMPLETE ORIGINAL290 OBSERVER INVERSE\n")+len("\n  # END COMPLETE ORIGINAL290 OBSERVER INVERSE\n")
 core=source[:begin]+source[end:];need(sha(core.encode())==record["derived_core_sha256"],"whole new observer core")
 restored=core
 for edit in reversed(record["edits"]):
  need(restored.count(edit["after"])==edit["count"],"whole inverse occurrence");restored=restored.replace(edit["after"],edit["before"])
 need(restored.encode()==old,"complete old observer inverse")
 forward=old.decode()
 for edit in record["edits"]:
  need(forward.count(edit["before"])==edit["count"],"whole forward occurrence");forward=forward.replace(edit["before"],edit["after"])
 need(forward==core,"complete observer derivation forward")
 def span(text,a,b):return text[text.index(a):text.index(b)]
 need(span(source,"\n  class Session:\n","\n  # END COMPLETE SHARED SESSION\n")==span(old.decode(),"\n  class Session:\n","\n  # END COMPLETE SHARED SESSION\n"),"whole Session byte identity")
 need(span(source,"  def full_storage(","  for path,info in list(m.watched.items())")==span(old.decode(),"  def full_storage(","  for path,info in list(m.watched.items())"),"all original290 fixture requests/comparisons/Owner/aliases/failure census byte identity")
 parsed=ast.parse(raw);old_ast=ast.parse(old)
 for name in ("sha","need","save","module","packet","factory","view"):
  a=next(x for x in parsed.body if isinstance(x,ast.FunctionDef)and x.name==name)
  z=next(x for x in old_ast.body if isinstance(x,ast.FunctionDef)and x.name==name)
  need(ast.dump(a,include_attributes=False)==ast.dump(z,include_attributes=False),"whole unchanged helper "+name)
 spec=importlib.util.spec_from_file_location("negative1265_original290_sourceonly",P);mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod
 exec(compile(raw,str(P),"exec",dont_inherit=True,optimize=0),mod.__dict__)
 mod.O=O
 entry=copy.deepcopy(next(x for x in parsed.body if isinstance(x,ast.FunctionDef)and x.name=="main"))
 tries=[x for x in entry.body if isinstance(x,ast.Try)];need(len(tries)==1,"complete original source-admission try")
 body=tries[0].body
 cuts=[i for i,x in enumerate(body)if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="original"for t in x.targets)]
 need(len(cuts)==1,"single boundary before original engine derivation")
 tries[0].body=body[:cuts[0]]
 finish='''for path,info in list(m.watched.items()):m.read(path,info["sha256"])
report=dict(status="PASS_COMPLETE_ORIGINAL290_OBSERVER_INVERSE_AND_CURRENT1265_SOURCE_ADMISSION_ONLY",source_sha256=CSHA,functions=1265,original_observer_sha256="1016beb94ed5a642c80bb82b3e1e9ffeb057955a93876ce3da6fc06337752c39",complete_original_observer_inverse=True,whole_Session_byte_identical=True,all_original290_cases_and870_rounds_unchanged=True,reference_sha256="19711c5a2231496e794d7631404ddd641141f154cd905e27def77a974d09ed10",own_compiler_report_sha256="15e0fd37762b2919603fb843bff00c018fa62b74080645135a975c410e62994b",original_timeout_seconds=7200,complete_inputs=m.watched,HIA_instructions_executed=False,Torch_executed=False,native_executed=False,whole290_matrix_executed=False)
save(O/"report.json",report)
print(json.dumps(dict(status=report["status"],source_sha256=CSHA,functions=1265,report_sha256=sha((O/"report.json").read_bytes()))),flush=True)
'''
 tries[0].body.extend(ast.parse(finish).body)
 exec(compile(ast.fix_missing_locations(ast.Module(body=[entry],type_ignores=[])),str(P)+"[source-only-exact-prefix]","exec",dont_inherit=True,optimize=0),mod.__dict__)
 mod.main()
 need(P.read_bytes()==raw and D.read_bytes()==der and OLD.read_bytes()==old,"complete source inputs unchanged after actual source-only admission")
if __name__=="__main__":main()
