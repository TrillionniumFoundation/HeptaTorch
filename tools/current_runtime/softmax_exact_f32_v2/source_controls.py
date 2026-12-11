#!/usr/bin/env python3
"""Damaged complete-source and actual model-receipt controls for exact F32 Softmax semantics."""
import argparse,copy,hashlib,importlib.util,json,re,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load():
 spec=importlib.util.spec_from_file_location("softmax_exact_f32_source_control_project",HERE/"project.py");p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
 exec(compile((HERE/"project.py").read_bytes(),str(HERE/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__);return p
def local_variants(p,parent,candidate):
 rows=p.bodies(candidate);d=p.derivation()
 for name in sorted(p.CHANGED):
  yield "restore-prior-exact-"+name,p.once(candidate,rows[name],d["changed"][name]["before"].encode())
 for name in sorted(d["normalization_changes"]):
  yield "restore-pre-normalization-"+name,p.once(candidate,rows[name],d["normalization_changes"][name]["before"].encode())
 for name in sorted(p.ADDED):
  yield "missing-"+name,p.once(candidate,rows[name],b"\n")
 for name in sorted(p.CHANGED|p.ADDED):
  body=rows[name];needle=("fn "+name+"(").encode()
  yield "renamed-"+name,p.once(candidate,body,p.once(body,needle,("fn corrupted_"+name+"(").encode()))
 for operation in ("add","sub","div"):
  name="native_softmax_exact_"+operation;body=rows[name]
  yield "positive-indefinite-"+operation,p.once(candidate,body,p.once(body,b'{"value":4290772992}',b'{"value":2143289344}'))
 for label,name,before,after in (
  ("inner-one-instead-of-last-axis","native_softmax_exact_group",b"v96:bool = compare.eq(v95,v28)",b"v96:bool = compare.eq(v29,v94)"),
  ("reverse-full-vector-multiply","native_softmax_exact_normalize",b'call(v69,v72) {"function":"native_softmax_exact_mul"}',b'call(v72,v69) {"function":"native_softmax_exact_mul"}'),
  ("reverse-tail-vector-multiply","native_softmax_exact_normalize",b'call(v83,v80) {"function":"native_softmax_exact_mul"}',b'call(v80,v83) {"function":"native_softmax_exact_mul"}')):
  yield label,p.once(candidate,rows[name],p.once(rows[name],before,after))
 yield "extra-complete-function",candidate+b'\nfn protocol_corrupt_extra(c0:u64) -> (u64) effects() entry(c)\nblock c(c0:u64)\n  ret(c0)\nend\n'
 yield "truncated-final-byte",candidate[:-1]
def receipt_controls(p):
 manifest=json.loads(p.read(HERE/"source-models.json",p.MODELS));item=manifest["roles"]["geometry205"]
 terminal=json.loads(p.read(Path(item["terminal"]["path"]),item["terminal"]["sha256"]))
 output=json.loads(p.read(Path(item["output"]["path"]),item["output"]["sha256"]));job=item["job_id"]
 p.validate_terminal(terminal,output,job)
 defects=[
 ("terminal",("state",),"failed"),("terminal",("exit_code",),1),("terminal",("exit_code",),False),
 ("terminal",("job_id",),"different-actual-job"),("terminal",("output_complete",),False),
 ("terminal",("output_durable",),False),("terminal",("terminal_publication_confirmed",),False),
 ("terminal",("timed_out",),True),("terminal",("cancelled",),True),("terminal",("automatic_retry",),True),
 ("terminal",("log_bytes","stdout","seen"),terminal["log_bytes"]["stdout"]["seen"]+1),
 ("terminal",("log_bytes","stdout","stored"),terminal["log_bytes"]["stdout"]["stored"]+1),
 ("terminal",("log_synced","stdout"),False),("terminal",("log_truncated","stdout"),True),
 ("terminal",("log_errors","stdout"),"synthetic error"),("terminal",("log_bytes","stderr","seen"),1),
 ("terminal",("log_bytes","stderr","stored"),1),("terminal",("log_synced","stderr"),False),
 ("terminal",("log_truncated","stderr"),True),("terminal",("log_errors","stderr"),"synthetic error"),
 ("output",("job_id",),"different-actual-job"),("output",("stdout","offset"),1),
 ("output",("stdout","next_offset"),output["stdout"]["next_offset"]+1),
 ("output",("stdout","size"),output["stdout"]["size"]+1),("output",("stdout","eof"),False),
 ("output",("stdout","bytes_hex"),"00"+output["stdout"]["bytes_hex"][2:]),
 ("output",("stdout","text"),output["stdout"]["text"]+"x"),("output",("stderr","eof"),False),
 ("output",("stderr","offset"),1),("output",("stderr","next_offset"),1),
 ("output",("stderr","size"),1),("output",("stderr","bytes_hex"),"00")]
 records=[]
 for index,(which,path,value)in enumerate(defects):
  t=copy.deepcopy(terminal);o=copy.deepcopy(output);target=t if which=="terminal"else o
  for key in path[:-1]:target=target[key]
  old=target[path[-1]];p.need(type(old)!=type(value)or old!=value,"actual changed receipt value");target[path[-1]]=value
  try:p.validate_terminal(t,o,job)
  except(ValueError,AssertionError,KeyError)as e:records.append(dict(index=index,object=which,path=list(path),error_type=type(e).__name__,message=str(e)))
  else:raise AssertionError("actual process receipt defect accepted "+str(index))
 p.need(len(records)==32,"all exact receipt negative controls");return records
def variants(p,candidate):return local_variants(p,p.recover_parent(candidate),candidate)
def local(p,parent,candidate,output_path):
 p.contract();p.need(p.construct(parent)==candidate and p.recover_parent(candidate)==parent,"full valid source positive")
 p.generic_parse(candidate);receipts=receipt_controls(p);records=[]
 for name,bad in local_variants(p,parent,candidate):
  rejected=[]
  for label,fn in (("recover_parent",lambda:p.recover_parent(bad)),("verify_parent",lambda:p.verify_parent(parent,bad))):
   try:fn()
   except (AssertionError,ValueError) as e:rejected.append(dict(entry=label,error_type=type(e).__name__,message=str(e)))
   else:raise AssertionError("damaged whole source accepted "+name+"/"+label)
  records.append(dict(name=name,source_sha256=p.sha(bad),production_refusals=rejected))
 p.need(len(records)==46,"all exact local source variants")
 report=dict(status="PASS_LOCAL_COMPLETE_SOURCE_REFUSALS_ONLY",source_sha256=p.SOURCE,functions=p.FUNCTIONS,corrupted_candidates=len(records),production_refusals=2*len(records),controls=records,complete_source_inverse_positive=True,original_parser_and_global_SSA_positive=True,native_executed=False,compiler_executed=False,reference_or_model_rewritten=False,actual_model_receipt_refusals=len(receipts),receipt_controls=receipts,all_four_same_source_model_receipts_verified=True)
 output_path=Path(output_path)
 with output_path.open("x") as f:json.dump(report,f,sort_keys=True,indent=2);f.write("\n")
 return report
def save_json(path,value):
 with Path(path).open("x")as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--parent-source",type=Path,required=True);ap.add_argument("--fixed858-source",type=Path);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--local-only",action="store_true");a=ap.parse_args();p=load()
 p.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed isolated unoptimized CPython3.12")
 parent=p.read(a.parent_source.resolve(strict=True),p.PARENT);candidate=p.construct(parent)
 if a.local_only or a.fixed858_source is None:
  a.output.mkdir(parents=True,exist_ok=False);r=local(p,parent,candidate,a.output/"report.json")
  print(json.dumps({k:v for k,v in r.items()if k not in("controls","receipt_controls")},sort_keys=True),flush=True);return
 watched=p.verify_inputs();fixed=a.fixed858_source.resolve(strict=True);p.read(fixed,p.FIXED858)
 a.output.parent.mkdir(parents=True,exist_ok=True)
 directory=a.output.parent/(a.output.stem+"-exact1247");directory.mkdir(exist_ok=False)
 current=local(p,parent,candidate,directory/"local46.json")
 p.need(current["corrupted_candidates"]==46 and current["production_refusals"]==92 and current["actual_model_receipt_refusals"]==32,"all actual exact46 and32 receipt controls")
 protocol=p.parent_module();common=protocol.parent_module()
 p.need(len({HERE,protocol.HERE,common.HERE})==3 and common.SOURCE=="00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084","strict ancestor modules, no self recursion")
 common_source=protocol.recover_parent(parent)
 p.need(p.sha(common_source)==common.SOURCE,"complete actual common ancestor identity")
 protocol_controls=p.module(protocol.HERE/"source_controls.py","367fe00cf029a5aafc78d65dd9a7e58c2181b41beb649ae3a83089ea0edb80f4","softmax_exact_original_protocol58_controls")
 original58=protocol_controls.local(protocol,common_source,parent,directory/"protocol58.json")
 p.need(original58["source_sha256"]==p.PARENT and original58["corrupted_candidates"]==58 and original58["production_refusals"]==116,"all original protocol58 actual controls")
 prior_parent=common.recover_parent(common_source)
 inherited_dir=directory/"inherited-common926";inherited_dir.mkdir()
 source=inherited_dir/"parent-view-saved1177.hepta";source.write_bytes(prior_parent)
 script=common.HERE/"source_controls.py";p.read(script,"2b83f2b7cb6f3def8268c4c6dd96a34ec55dd30d44995b8c233c407875684a6a")
 argv=[sys.executable,"-I","-S","-B",str(script),"--parent-source",str(source),"--fixed858-source",str(fixed),"--output",str(inherited_dir/"report.json")]
 stdout=inherited_dir/"stdout";stderr=inherited_dir/"stderr";start=time.monotonic()
 with stdout.open("xb")as out,stderr.open("xb")as err:
  child=subprocess.run(argv,cwd=p.ROOT,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=7200,check=False)
 process=dict(argv=argv,cwd=str(p.ROOT),exit_code=child.returncode,seconds=time.monotonic()-start,timeout_seconds=7200,timed_out=False,stdout_EOF=True,stderr_EOF=True,stdout_bytes=stdout.stat().st_size,stdout_sha256=p.sha(stdout.read_bytes()),stderr_bytes=stderr.stat().st_size,stderr_sha256=p.sha(stderr.read_bytes()))
 save_json(inherited_dir/"process.json",process)
 p.need(child.returncode==0 and source.read_bytes()==prior_parent,"all actual complete inherited controls")
 inherited=json.loads(p.read(inherited_dir/"report.json"))
 p.need(inherited["status"]=="PASS_SOURCE_CONTROLS_ONLY"and inherited["source_sha256"]==common.SOURCE and inherited["corrupted_candidates"]==926 and inherited["production_refusals"]==1852 and inherited["inherited111_executions"]==1 and inherited["all_inputs_unchanged"]is True,"all926 actual variants and original111 exactly once")
 p.need(inherited["local_controls"]["corrupted_candidates"]==65 and inherited["local_controls"]["production_refusals"]==130 and inherited["inherited_controls"]["corrupted_candidates"]==861 and inherited["inherited_controls"]["production_refusals"]==1722,"exact861 plus65 decomposition")
 p.need(all(p.read(path)==raw for path,raw in watched.items()),"all complete inputs unchanged")
 report=dict(schema="heptatorch.softmax-exact1247.source-controls.v2",status="PASS_SOURCE_CONTROLS_ONLY",source_sha256=p.SOURCE,functions=p.FUNCTIONS,local_controls=current,protocol_controls=original58,inherited_controls=inherited,inherited_process=process,inherited111_executions=1,corrupted_candidates=1030,production_refusals=2060,actual_math_model_receipt_refusals=32,all_inputs_unchanged=True,native_runtime_executed=False,numerical_qualification_transferred=False)
 save_json(a.output,report);print(json.dumps({k:report[k]for k in("status","functions","corrupted_candidates","production_refusals","inherited111_executions")},sort_keys=True),flush=True)
if __name__=="__main__":main()
