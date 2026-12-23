#!/usr/bin/env python3
"""Freeze two explicit public backward exception-contract migrations with whole-file inverses."""
import argparse,ast,hashlib,json,os,stat,sys
from pathlib import Path
TESTS={"tests/python_grad_mode_r42_v1/test_native.py":{"edits":[{"before":"                with self.assertRaises(ht.NativeError) as caught:\n                    output.backward(seed, retain_graph=True)\n                self.assertEqual(caught.exception.status, 6)","after":"                with self.assertRaises(RuntimeError) as caught:\n                    output.backward(seed, retain_graph=True)\n                self.assertIs(type(caught.exception), RuntimeError)\n                self.assertIs(type(caught.exception.__context__), ht.NativeError)\n                self.assertEqual(caught.exception.__context__.status, 6)\n                self.assertEqual(str(caught.exception), str(caught.exception.__context__))\n                self.assertIsNone(caught.exception.__cause__)\n                self.assertTrue(caught.exception.__suppress_context__)"}],"function_scope":["NativeGradientModeTests.test_no_grad_fill_causes_real_saved_version_refusal"],"added_functions":[],"before_pin":{"bytes":12333,"sha256":"31afd38165f223abb9538f12199c09cb3e7d333143174df8429f9e67fce0fb3e"}},"tests/f64_paired_r43_v1/test_live.py":{"edits":[{"before":"def geometry(rank, kind):","after":"def public_backward_refusal6(api, action):\n    try:\n        action()\n    except RuntimeError as error:\n        need(type(error) is RuntimeError, 'exact public RuntimeError boundary')\n        need(type(error.__context__) is api.NativeError,\n             'original protocol exception retained as context')\n        need(error.__context__.status == 6, 'exact native refusal status')\n        need(str(error) == str(error.__context__), 'complete native message unchanged')\n        need(error.__cause__ is None and error.__suppress_context__,\n             'explicit from None exception display contract')\n    else:\n        raise AssertionError('native refusal required')\n\n\ndef geometry(rank, kind):"},{"before":"        refusal(api, lambda: output.backward(seed, retain_graph=True), 6)","after":"        public_backward_refusal6(api, lambda: output.backward(seed, retain_graph=True))"}],"function_scope":["saved_case"],"added_functions":["public_backward_refusal6"],"before_pin":{"bytes":12188,"sha256":"07b0a3db595f3a5db7ca04b4ee4912ae983a37e88e7c4f67902e28fd729670bc"}}}
RUNNER_EDITS=[{"before":"\"\"\"Run the ten frozen public regression phases on an explicitly pinned 14-module client.\"\"\"","after":"\"\"\"Run original ten populations with two explicit public-backward exception-contract bindings.\"\"\""},{"before":"HERE=Path(__file__).resolve().parent","after":"PACKAGE=Path(__file__).resolve().parent\nHERE=PACKAGE.parents[1]/\"public_complex_version_joint_r43_v1\"/\"regression\""},{"before":" watch={};own_raw=read(Path(__file__).resolve(),watch)\n binding=","after":" watch={};own_raw=read(Path(__file__).resolve(),watch)\n transition_raw=read(PACKAGE/\"BINDING.json\",watch);transition=json.loads(transition_raw)\n original_runner=read(HERE/\"run_r2.py\",watch,transition[\"runner_before\"])\n recovered=own_raw\n for change in reversed(transition[\"runner_edits\"]):\n  before=change[\"before\"].encode();after=change[\"after\"].encode();need(recovered.count(after)==1,\"one exact public transition runner inverse\");recovered=recovered.replace(after,before,1)\n need(recovered==original_runner,\"whole original public runner inverse\");own_raw=recovered\n binding="},{"before":" sources={name:read(HERE/\"frozen\"/name,watch,expected)for name,expected in idx[\"files\"].items()}\n raw=","after":" sources={name:read(HERE/\"frozen\"/name,watch,expected)for name,expected in idx[\"files\"].items()}\n for name,item in transition[\"tests\"].items():\n  before=read(PACKAGE/\"before\"/name,watch,item[\"before\"]);after=read(PACKAGE/\"after\"/name,watch,item[\"after\"])\n  need(sources[name]==before,\"whole original test input\")\n  candidate=before\n  for change in item[\"edits\"]:\n   old,new=change[\"before\"].encode(),change[\"after\"].encode();need(candidate.count(old)==1,\"one test boundary binding\");candidate=candidate.replace(old,new,1)\n  need(candidate==after,\"whole test forward binding\")\n  for change in reversed(item[\"edits\"]):\n   old,new=change[\"before\"].encode(),change[\"after\"].encode();need(candidate.count(new)==1,\"one inverse test boundary binding\");candidate=candidate.replace(new,old,1)\n  need(candidate==before,\"whole original test inverse\");sources[name]=after\n raw="},{"before":"\"whole original public test/controller bytes\"","after":"\"whole staged public test/controller bytes\""},{"before":"\"test_controller_observer_and_expected_bytes_unchanged\":True","after":"\"test_controller_observer_and_expected_bytes_unchanged\":name not in (\"mode34\",\"live32\"),\"public_error_type_contract_transition\":name in (\"mode34\",\"live32\"),\"all_original_numeric_inputs_and_comparisons_unchanged\":True"},{"before":"\"staged original test bytes unchanged\"","after":"\"staged explicit public contract test bytes unchanged\""},{"before":"\"all_original_test_controller_observer_expected_bytes_unchanged\":True","after":"\"all_original_test_controller_observer_expected_bytes_unchanged\":False,\"all_original_numeric_inputs_and_comparisons_unchanged\":True,\"two_public_error_type_contracts_explicitly_versioned\":True,\"public_error_contract_binding\":pin(transition_raw)"}]
RUNNER={"bytes":9263,"sha256":"12d5495d91458bf622a64752dd0afcbb14cd06aec66fd70c20d4bfe975752555"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def physical(p):
 s=p.stat();return{k:str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def span(b,n):
 start=min([n.lineno]+[x.lineno for x in getattr(n,"decorator_list",[])])
 return b"".join(b.splitlines(keepends=True)[start-1:n.end_lineno])
def functions(b):
 out={}
 for n in ast.parse(b).body:
  if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):out[n.name]=span(b,n)
  elif isinstance(n,ast.ClassDef):
   for m in n.body:
    if isinstance(m,(ast.FunctionDef,ast.AsyncFunctionDef)):out[n.name+"."+m.name]=span(b,m)
 return out
def transform(b,changes):
 c=b
 for e in changes:
  old,new=e["before"].encode(),e["after"].encode();need(c.count(old)==1,"one literal edit");c=c.replace(old,new,1)
 ast.parse(c);inverse=c
 for e in reversed(changes):
  old,new=e["before"].encode(),e["after"].encode();need(inverse.count(new)==1,"one inverse literal edit");inverse=inverse.replace(new,old,1)
 need(inverse==b,"entire file byte inverse");return c
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"-I -S -B")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--repository",type=Path,required=True);p.add_argument("--package",type=Path,required=True);a=p.parse_args()
 need(a.repository.is_absolute()and a.package.is_absolute()and not a.package.exists(),"absolute fresh package")
 a.package.mkdir(mode=0o700);watch={};files={}
 def read(p,expected=None):
  s=physical(p);need(int(s["st_nlink"])==1,"single-link input");b=p.read_bytes();need(s==physical(p),"stable")
  if expected is not None:need(pin(b)==expected,"fixed source")
  watch[str(p)]={**pin(b),"physical":s};return b
 def put(n,x):
  b=x if isinstance(x,bytes)else enc(x);q=a.package/n;q.parent.mkdir(parents=True,exist_ok=True)
  with q.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  need(q.read_bytes()==b,"whole output readback");files[n]=pin(b);return files[n]
 original=a.repository/"tools/current_runtime/public_complex_version_joint_r43_v1/regression"
 before=read(original/"run_r2.py",RUNNER);after=transform(before,RUNNER_EDITS)
 put("original_run_r2.py",before);put("run.py",after)
 binding={"schema":"heptatorch.public-backward.error-type-test-contract.r45.v1","runner_before":RUNNER,"runner_after":pin(after),"runner_edits":RUNNER_EDITS,"tests":{},"public_backward_status_domain":[6],"native_protocol_assertions_unchanged":True,"original_numerical_input_population_and_comparison_bytes_preserved":True,"original_failure_reports_preserved":True}
 for n,item in TESTS.items():
  b=read(original/"frozen"/n,item["before_pin"]);c=transform(b,item["edits"])
  old,new=functions(b),functions(c)
  need(set(new)-set(old)==set(item["added_functions"]),"only new strict error checker")
  need({k for k in old if new.get(k)!=old[k]}==set(item["function_scope"]),"only specified public exception controls changed")
  need(not(set(old)-set(new)),"no original function removed")
  put("before/"+n,b);put("after/"+n,c)
  binding["tests"][n]={"before":pin(b),"after":pin(c),"edits":item["edits"],"changed_functions":item["function_scope"],"added_functions":item["added_functions"],"all_other_functions_byte_unchanged":True,"unchanged_functions":{k:pin(v)for k,v in old.items()if k not in item["function_scope"]}}
 put("BINDING.json",binding);put("generate.py",Path(__file__).read_bytes())
 for p,e in watch.items():need(physical(Path(p))==e["physical"]and pin(Path(p).read_bytes())=={k:e[k]for k in("bytes","sha256")},"original inputs unchanged")
 put("SOURCE_INVERSE.json",{"status":"PASS_SOURCE_ONLY","whole_runner_inverse":True,"whole_two_test_files_inverse":True,"changed_methods":["NativeGradientModeTests.test_no_grad_fill_causes_real_saved_version_refusal","saved_case"],"six_original_native_subcases":[2,4],"original_population_counts":[34,32],"all_other_test_functions_byte_unchanged":True,"new_assertions":["exact RuntimeError","exact original NativeError context","original status6","whole original message","cause None","suppress_context True"],"no_api_or_native_changes":True,"inputs":watch})
 put("INPUTS.json",{"files":dict(files),"native_qualification":"NOT_RUN_BY_SOURCE_PREPARER"})
 print(json.dumps({"status":"PASS_EXACT_PUBLIC_TEST_CONTRACT_INVERSES","package":str(a.package),"runner":pin(after),"binding":files["BINDING.json"],"source_inverse":files["SOURCE_INVERSE.json"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
