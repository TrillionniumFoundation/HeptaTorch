import contextlib,copy,hashlib,io,json,os,resource,runpy,stat,subprocess,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def fixture():
 expected=json.loads((HERE/"INSTALL_EXPECTATIONS.json").read_bytes());r={k:copy.deepcopy(expected[k])for k in("root","files","request","python_AST_and_compile","whole_inverse_results","materialization_resource")}
 r.update(schema="r54.c8fd.puretype.complete-control-materialization.v1",status="PASS_EXACT_CURRENT_CONTROL_MATERIALIZATION_ONLY",all_original75_sources_retained=True,installed_fixed_files=128,paired_copies=2,all_launches_unbound=True,every_input_reread=True,native_executed=False,full_contract_qualified=False,registry_changed=False)
 r["complete_inputs"]=[dict(row=row,identity=[2067,i+10000,stat.S_IFREG|0o400,1,row["bytes"],1152921504606846977+i,1152921504606856977+i])for i,row in enumerate(expected["complete_input_rows"].values())]
 return r
def run_factory():
 ns=runpy.run_path(str(HERE/"BIND_REFERENCE_TRANSPORT.py"));F=ns["derive"];fixed=ns["RF_FIXED"]
 expected=(HERE/"INSTALL_EXPECTATIONS.json").read_bytes();request=(HERE/"ORIGINAL_REQUEST.unbound.json").read_bytes();launch=(HERE/"ORIGINAL_LAUNCH.unbound.json").read_bytes();base=fixture();raw=enc(base);row=dict(path=fixed["report_path"],**pin(raw))
 (HERE/"FIXTURE_INSTALL_REPORT.synthetic.json").write_bytes(raw)
 outputs=F(raw,row,expected,request,launch)
 need(set(outputs)=={"REQUEST.ready.json","LAUNCH.ready.json","REQUEST_WHOLE_INVERSE.json","LAUNCH_WHOLE_INVERSE.json","BINDING_PROOF.json"},"all five complete derived artifacts")
 q=json.loads(outputs["REQUEST.ready.json"]);need(q["ready"]is True and q["installation_report"]==row,"only synthetic fixture ready binding")
 need(json.loads(outputs["LAUNCH.ready.json"])["stdin"].encode()==outputs["REQUEST.ready.json"],"whole ready launch stdin")
 for name,original in[("REQUEST_WHOLE_INVERSE.json",request),("LAUNCH_WHOLE_INVERSE.json",launch)]:
  v=json.loads(outputs[name]);a,b=json.loads(v["before"]["whole_utf8"]),json.loads(v["after"]["whole_utf8"])
  for key in v["fields"]:b[key]=a[key]
  need(enc(b)==original,"complete original metadata restored")
 positives=[dict(name="whole_133_row_synthetic_installation",report=pin(raw),outputs={k:pin(v)for k,v in outputs.items()})]
 varied=copy.deepcopy(base);varied["complete_inputs"][0]["identity"][5]+=17;vr=enc(varied);vo=F(vr,dict(path=row["path"],**pin(vr)),expected,request,launch)
 positives.append(dict(name="lossless_dynamic_stat_above_2pow53",report=pin(vr),outputs={k:pin(v)for k,v in vo.items()}))
 mutations=[("status",lambda r:r.__setitem__("status","FAIL")),("root",lambda r:r.__setitem__("root",r["root"]+"-other")),("fixed_count",lambda r:r.__setitem__("installed_fixed_files",127)),("paired_count",lambda r:r.__setitem__("paired_copies",1)),("missing_file",lambda r:r["files"].pop(next(iter(r["files"])))),("changed_file_pin",lambda r:r["files"][next(iter(r["files"]))].__setitem__("sha256","0"*64)),("missing_AST",lambda r:r["python_AST_and_compile"].pop()),("reordered_AST",lambda r:r["python_AST_and_compile"].reverse()),("missing_inverse",lambda r:r["whole_inverse_results"].pop(next(iter(r["whole_inverse_results"])))),("changed_inverse",lambda r:r["whole_inverse_results"][next(iter(r["whole_inverse_results"]))].__setitem__("steps",0)),("missing_input",lambda r:r["complete_inputs"].pop()),("duplicate_input",lambda r:r["complete_inputs"].__setitem__(1,copy.deepcopy(r["complete_inputs"][0]))),("changed_input",lambda r:r["complete_inputs"][0]["row"].__setitem__("sha256","0"*64)),("floating_identity",lambda r:r["complete_inputs"][0]["identity"].__setitem__(5,float(r["complete_inputs"][0]["identity"][5]))),("wrong_mode",lambda r:r["complete_inputs"][0]["identity"].__setitem__(2,stat.S_IFDIR|0o700)),("multiple_links",lambda r:r["complete_inputs"][0]["identity"].__setitem__(3,2)),("wrong_size",lambda r:r["complete_inputs"][0]["identity"].__setitem__(4,0)),("native_executed",lambda r:r.__setitem__("native_executed",True)),("qualified",lambda r:r.__setitem__("full_contract_qualified",True)),("launches_ready",lambda r:r.__setitem__("all_launches_unbound",False)),("incomplete_readback",lambda r:r.__setitem__("every_input_reread",False)),("changed_budget",lambda r:r["materialization_resource"].__setitem__("cpu_seconds",30)),("extra_field",lambda r:r.__setitem__("foreign",0))]
 negatives=[]
 def rejected(name,data,rr,ex=expected,qr=request,lr=launch):
  error=None
  try:F(data,rr,ex,qr,lr)
  except (ValueError,AssertionError,KeyError,TypeError)as exc:error=dict(type=type(exc).__name__,text=str(exc))
  need(error is not None,"required exact refusal "+name);negatives.append(dict(name=name,report=pin(data),error=error,all_only_synthetic_fixture=True))
 for name,mutate in mutations:
  candidate=copy.deepcopy(base);mutate(candidate);data=enc(candidate);rejected(name,data,dict(path=row["path"],**pin(data)))
 rejected("no_actual_report",raw,None)
 rejected("wrong_report_path",raw,dict(row,path=row["path"]+".wrong"))
 rejected("wrong_report_identity",raw,dict(row,sha256="0"*64))
 rejected("altered_expectations",raw,row,expected+b"\n")
 rejected("altered_request_template",raw,row,qr=request+b"\n")
 rejected("altered_launch_template",raw,row,lr=launch+b"\n")
 nc=json.dumps(base,sort_keys=True,separators=(",",":")).encode()+b"\n";rejected("noncanonical_report",nc,dict(path=row["path"],**pin(nc)))
 du=raw[:-2]+b',"status":"PASS_EXACT_CURRENT_CONTROL_MATERIALIZATION_ONLY"}\n';rejected("duplicate_report_key",du,dict(path=row["path"],**pin(du)))
 result=dict(schema="r54.c8fd.puretype-reference-binding-local-factory-fixtures.v1",status="PASS_LOCAL_SYNTHETIC_INSTALLATION_BINDING_CHECKS_ONLY",positive=len(positives),negative=len(negatives),positive_records=positives,negative_records=negatives,synthetic_report=pin(raw),lossless_integer_roundtrip=True,actual_INSTALL_report_used=False,H_process_executed=False,SSH_executed=False,oracle_executed=False,native_qualification=None)
 (HERE/"LOCAL_FACTORY_CHECKS.json").write_bytes(enc(result));return result
def stage_child():
 code=(HERE/"STAGE_REFERENCE_CONTROLS.py").read_bytes();original_q=json.loads((HERE/"STAGE_REQUEST.unbound.json").read_bytes());ns=runpy.run_path(str(HERE/"STAGE_REFERENCE_CONTROLS.py"),run_name="local_fixture");ns=ns["stage"].__globals__
 with tempfile.TemporaryDirectory(prefix="reference-staging-",dir=HERE)as tmp:
  parent=Path(tmp);contract=parent/"contract";contract.mkdir();fixture_raw=enc(fixture());request_original=(HERE.parent/"type54-static"/"prepared-route"/"INSTALL_REQUEST.ready.json").read_bytes()
  report_file=contract/"MATERIALIZATION_REPORT.json";report_file.write_bytes(fixture_raw);request_file=contract/"INSTALL_REQUEST.ready.json";request_file.write_bytes(request_original)
  expected=json.loads((HERE/"INSTALL_EXPECTATIONS.json").read_bytes());original_read=ns["read"];paths={ns["RF_FIXED"]["report_path"]:str(report_file),expected["request"]["path"]:str(request_file)}
  def local_read(row):return original_read(dict(row,path=paths.get(row["path"],row["path"])))
  ns["read"]=local_read;fixed=copy.deepcopy(ns["STAGE_FIXED"]);fixed.update(parent=str(parent),root=str(parent/"controls"),output=str(parent/"evidence"),contract_root=str(contract));ns["STAGE_FIXED"]=fixed
  q=copy.deepcopy(original_q);q.update(ready=True,root=fixed["root"],output=fixed["output"],installation_report=dict(path=ns["RF_FIXED"]["report_path"],**pin(fixture_raw)))
  for row in q["files"]:row["path"]=fixed["root"]+"/"+Path(row["path"]).name
  qraw=enc(q);stdin=sys.stdin;argv=sys.orig_argv
  class Input:buffer=io.BytesIO(qraw)
  out=io.StringIO();started=time.monotonic()
  try:
   sys.stdin=Input();sys.orig_argv=[sys.executable,"-I","-S","-B","-c",code.decode()]
   with contextlib.redirect_stdout(out):ns["stage_main"]()
  finally:sys.stdin=stdin;sys.orig_argv=argv
  root=Path(fixed["root"]);evidence=Path(fixed["output"]);need(len(list(root.iterdir()))==2 and len(list(evidence.iterdir()))==9,"exact real local two-control and nine-evidence population")
  controls={}
  for row in q["files"]:
   raw=Path(row["path"]).read_bytes();need(raw==row["whole_utf8"].encode(),"whole original control on local disk");controls[Path(row["path"]).name]=pin(raw)
  need(not(contract/"reference-input").exists()and report_file.read_bytes()==fixture_raw and request_file.read_bytes()==request_original,"no reference directory and original fixture inputs unchanged")
  saved={str(p):pin(p.read_bytes())for d in(root,evidence)for p in d.iterdir()};error=None
  try:ns["stage"](qraw,code)
  except AssertionError as exc:error=str(exc)
  need(error=="both new staging roots absent"and saved=={str(p):pin(p.read_bytes())for d in(root,evidence)for p in d.iterdir()},"exact repeat create-only refusal and all bytes unchanged")
  result=dict(schema="r54.c8fd.puretype-reference-staging-local-execution.v1",status="PASS_LOCAL_TWO_CONTROL_CREATE_ONLY_WITH_SYNTHETIC_INSTALL_FIXTURE",controller=pin(code),controls=controls,evidence_names=sorted(p.name for p in evidence.iterdir()),repeat_rejection=error,elapsed_seconds=time.monotonic()-started,cpu_limit=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space=list(resource.getrlimit(resource.RLIMIT_AS)),maxrss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,stdout=out.getvalue(),actual_INSTALL_report_used=False,only_two_actual_input_paths_mapped_to_local_fixture=True,production_functions_unchanged=True,SSH_executed=False,H_process_executed=False,reference_input_created=False)
  (HERE/"LOCAL_STAGE_RESULT.json").write_bytes(enc(result));print(json.dumps({k:result[k]for k in("status","controls","elapsed_seconds","maxrss_KiB")},sort_keys=True))
def main():
 if sys.argv[1:]==["--stage-child"]:stage_child();return
 factory=run_factory();args=[sys.executable,"-I","-S","-B",str(Path(__file__).resolve()),"--stage-child"]
 p=subprocess.run(args,cwd=HERE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=35);receipt=dict(args=args,cwd=str(HERE),exit_code=p.returncode,stdout=p.stdout.decode(),stderr=p.stderr.decode(),H_process=False)
 (HERE/"LOCAL_STAGE_PROCESS.json").write_bytes(enc(receipt));need(p.returncode==0,"bounded full local two-control staging")
 q=json.loads((HERE/"STAGE_REQUEST.unbound.json").read_bytes());ns=runpy.run_path(str(HERE/"STAGE_REFERENCE_CONTROLS.py"),run_name="unbound_fixture");error=None
 try:ns["stage"](enc(q),(HERE/"STAGE_REFERENCE_CONTROLS.py").read_bytes())
 except AssertionError as exc:error=str(exc)
 need(error=="actual INSTALL required before control staging","unbound staging refuses before any reads or writes")
 result=dict(schema="r54.c8fd.puretype-reference-binding-preparation-complete-local-checks.v1",status="PASS_LOCAL_FACTORY_AND_TWO_CONTROL_STAGING_ONLY",factory_positive=factory["positive"],factory_negative=factory["negative"],staging_positive=1,staging_repeat_refusal=1,unbound_before_IO_refusal=1,actual_INSTALL_report=None,ready=False,H_process_executed=False,SSH_executed=False,main_changed=False)
 (HERE/"LOCAL_COMPLETE_CHECKS.json").write_bytes(enc(result));print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
