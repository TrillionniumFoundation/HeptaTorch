import ast,base64,contextlib,copy,hashlib,io,json,lzma,os,resource,runpy,signal,stat,subprocess,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
CODE=(HERE/"PRELOAD_EXACT19.py").read_bytes()
QRAW=(HERE/"PRELOAD_REQUEST.ready.json").read_bytes()
BASE=json.loads(QRAW)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def load_control(parent):
 ns=runpy.run_path(str(HERE/"PRELOAD_EXACT19.py"),run_name="preloader_local_fixture")
 ns=ns["run"].__globals__;fixed=copy.deepcopy(ns["FIXED"])
 fixed.update(parent=str(parent),root=str(parent/"inputs"),output=str(parent/"evidence"),contract_root=str(parent/"contract"))
 ns["FIXED"]=fixed;q=copy.deepcopy(BASE);q.update(root=fixed["root"],output=fixed["output"])
 return ns,q
def source_expected(name):
 prior=HERE.parent/"type54-static"/"prepared-route"
 if name=="INSTALL.py":return(prior/name).read_bytes()
 value=json.loads((prior/(name+".json")).read_bytes())
 need(set(value)=={"whole_utf8"},"original wrapper");return value["whole_utf8"].encode("utf-8")
def positive_child():
 with tempfile.TemporaryDirectory(prefix="preloader-positive-",dir=HERE)as temp:
  parent=Path(temp);ns,q=load_control(parent);fixed=ns["FIXED"]
  request=enc(q);saved_stdin=sys.stdin;saved_argv=sys.orig_argv
  class Input:
   buffer=io.BytesIO(request)
  stdout=io.StringIO();started=time.monotonic()
  try:
   sys.stdin=Input();sys.orig_argv=[sys.executable,"-I","-S","-B","-c",CODE.decode()]
   with contextlib.redirect_stdout(stdout):ns["main"]()
  finally:sys.stdin=saved_stdin;sys.orig_argv=saved_argv
  root=Path(fixed["root"]);out=Path(fixed["output"])
  need(sorted(p.name for p in root.iterdir())==sorted(fixed["names"]),"complete nineteen actual files")
  need(sorted(p.name for p in out.iterdir())==["CONTROLLER.py","FILE_MANIFEST.json","REPORT.json","REQUEST.json"],"exact separate evidence files")
  actual={}
  for name in fixed["names"]:
   raw=(root/name).read_bytes();need(raw==source_expected(name),"full actual input equals original wrapper bytes "+name)
   need((root/name).stat().st_nlink==1,"single-link final input");actual[name]=pin(raw)
  aggregate={}
  for key,g in fixed["groups"].items():
   joined=b"".join((root/n).read_bytes()for n in g["parts"]);need(pin(joined)=={k:g[k]for k in("bytes","sha256")},"independent actual full aggregate")
   aggregate[key]=pin(joined)
  need(sum(r["bytes"]for r in actual.values())==8383512 and not(parent/"contract").exists(),"complete original population and contract untouched")
  report=(out/"REPORT.json").read_bytes();value=json.loads(report)
  need(value["status"]=="PASS_EXACT19_INPUT_PRELOAD_ONLY"and len(value["complete_file_readbacks"])==19,"real positive record")
  need(value["INSTALL_executed"]is False and value["HIA_executed"]is False and value["native_executed"]is False and value["full_contract_qualification"]is None,"input-only scope")
  before={p.name:pin(p.read_bytes())for p in root.iterdir()};evidence_before={p.name:pin(p.read_bytes())for p in out.iterdir()}
  rejected=None
  try:ns["run"](request,CODE)
  except AssertionError as exc:rejected=str(exc)
  need(rejected and before=={p.name:pin(p.read_bytes())for p in root.iterdir()}and evidence_before=={p.name:pin(p.read_bytes())for p in out.iterdir()},"repeat request refuses existing roots without change")
  (HERE/"LOCAL_POSITIVE_ACTUAL_REPORT.json").write_bytes(report)
  bound_relation=dict(original_request=pin(QRAW),local_bound_request=pin(request),only_path_data_changes={"root":dict(before=BASE["root"],after=q["root"]),"output":dict(before=BASE["output"],after=q["output"])},source_code=pin(CODE),all_other_request_fields_equal=all(q[k]==BASE[k]for k in q if k not in("root","output")))
  (HERE/"LOCAL_POSITIVE_INPUT_RELATION.json").write_bytes(enc(bound_relation))
  result=dict(status="PASS_FULL19_LOCAL_PRELOADER_AND_CREATE_ONLY_REPEAT_REFUSAL",files=actual,total_bytes=8383512,aggregate=aggregate,exact_evidence_files=sorted(evidence_before),stdout=stdout.getvalue(),report=pin(report),repeat_rejection=rejected,
   resource=dict(cpu_limit=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space=list(resource.getrlimit(resource.RLIMIT_AS)),maxrss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),elapsed_seconds=time.monotonic()-started,
   local_paths_substituted_only=True,production_functions_unchanged=True,INSTALL_executed=False,H_process_executed=False,contract_root_created=False)
  (HERE/"LOCAL_POSITIVE_RESULT.json").write_bytes(enc(result))
  print(json.dumps({k:result[k]for k in("status","total_bytes","resource","elapsed_seconds")},sort_keys=True))
def payload_for(q,fixed,decoded,update_decoded=True,compressed=None):
 if compressed is None:compressed=lzma.compress(decoded,format=lzma.FORMAT_XZ,preset=3)
 b64=base64.b64encode(compressed);fixed["compressed"]=pin(compressed);fixed["base64"]=pin(b64)
 if update_decoded:fixed["decoded"]=pin(decoded)
 q["payload"].update(base64=b64.decode(),compressed=fixed["compressed"],decoded=fixed["decoded"])
def negatives():
 compressed=base64.b64decode(BASE["payload"]["base64"],validate=True);original_raw=lzma.decompress(compressed)
 original=json.loads(original_raw);results=[]
 cases=["not_ready","arbitrary_root","changed_resource","extra_request_field","existing_input","symlink_input","existing_evidence","invalid_base64","truncated_xz","trailing_xz_bytes","concatenated_xz","decoded_over_bound","duplicate_json_key","extra_manifest_field","reordered_manifest","duplicate_file","escaping_filename","wrong_original_file_bytes","aggregate_mismatch","invalid_INSTALL_syntax","noncanonical_manifest"]
 for kind in cases:
  with tempfile.TemporaryDirectory(prefix="preloader-negative-",dir=HERE)as temp:
   parent=Path(temp);ns,q=load_control(parent);fixed=ns["FIXED"];doc=None;deep=False;retained=None
   if kind=="not_ready":q["ready"]=False
   elif kind=="arbitrary_root":q["root"]=str(parent/"other")
   elif kind=="changed_resource":q["resource"]["cpu_seconds"]=30
   elif kind=="extra_request_field":q["arbitrary_path"]=str(parent/"foreign")
   elif kind=="existing_input":
    target=Path(fixed["root"]);target.mkdir();(target/"sentinel").write_bytes(b"existing input must remain");retained=(target/"sentinel",b"existing input must remain")
   elif kind=="symlink_input":
    foreign=parent/"foreign";foreign.mkdir();(foreign/"sentinel").write_bytes(b"foreign unchanged");Path(fixed["root"]).symlink_to(foreign,target_is_directory=True);retained=(foreign/"sentinel",b"foreign unchanged")
   elif kind=="existing_evidence":
    target=Path(fixed["output"]);target.mkdir();(target/"sentinel").write_bytes(b"existing evidence must remain");retained=(target/"sentinel",b"existing evidence must remain")
   elif kind=="invalid_base64":q["payload"]["base64"]+="\n"
   elif kind in("truncated_xz","trailing_xz_bytes","concatenated_xz"):
    c=compressed[:-1]if kind=="truncated_xz"else compressed+b"trailing"if kind=="trailing_xz_bytes"else compressed+compressed
    payload_for(q,fixed,original_raw,compressed=c);deep=True
   elif kind=="decoded_over_bound":payload_for(q,fixed,original_raw+b"x",update_decoded=False);deep=True
   elif kind=="duplicate_json_key":
    raw=original_raw[:-2]+b',"schema":"r54.c8fd.puretype-exact-installation-inputs.v1"}\n';payload_for(q,fixed,raw);deep=True
   else:
    doc=copy.deepcopy(original);deep=True
    if kind=="extra_manifest_field":doc["arbitrary_output"]="/tmp/forbidden"
    elif kind=="reordered_manifest":doc["files"][0],doc["files"][1]=doc["files"][1],doc["files"][0]
    elif kind=="duplicate_file":doc["files"][1]=copy.deepcopy(doc["files"][0])
    elif kind=="escaping_filename":doc["files"][0]["name"]="../escape"
    elif kind=="wrong_original_file_bytes":doc["files"][0]["text"]+="x"
    elif kind=="aggregate_mismatch":
     r=doc["files"][0];r["text"]="x"+r["text"][1:];newpin=pin(r["text"].encode());r.update(newpin);fixed["files"][r["name"]]=newpin
    elif kind=="invalid_INSTALL_syntax":
     r=doc["files"][-1];r["text"]="def broken(\n";newpin=pin(r["text"].encode());old_bytes=r["bytes"];r.update(newpin);fixed["files"]["INSTALL.py"]=newpin;fixed["total_original_file_bytes"]+=newpin["bytes"]-old_bytes
    elif kind!="noncanonical_manifest":raise AssertionError("unknown case")
    raw=enc(doc)if kind!="noncanonical_manifest"else(json.dumps(doc,sort_keys=True,separators=(",",":"))+"\n").encode()
    payload_for(q,fixed,raw)
   rawq=enc(q);need(len(rawq)<=fixed["maximum_request_bytes"],"counterexample must reach its intended inner gate");error=None
   try:
    with contextlib.redirect_stdout(io.StringIO()):ns["run"](rawq,CODE)
   except (AssertionError,ValueError,KeyError,SyntaxError,lzma.LZMAError,UnicodeError,OSError)as exc:error=dict(type=type(exc).__name__,text=str(exc))
   need(error is not None,"required rejection "+kind)
   required={"not_ready":"explicit exact preload readiness","arbitrary_root":"fixed roots and exact small resource budget","changed_resource":"fixed roots and exact small resource budget","extra_request_field":"exact request fields","existing_input":"both exact roots must be absent; no replacement or merge","symlink_input":"no symlink in complete path","existing_evidence":"both exact roots must be absent; no replacement or merge","invalid_base64":"complete fixed base64 identity","truncated_xz":"one complete bounded XZ stream with no trailing bytes","trailing_xz_bytes":"one complete bounded XZ stream with no trailing bytes","concatenated_xz":"one complete bounded XZ stream with no trailing bytes","decoded_over_bound":"one complete bounded XZ stream with no trailing bytes","duplicate_json_key":"duplicate JSON key","extra_manifest_field":"closed decoded payload schema","reordered_manifest":"exact original ordered filename population","duplicate_file":"exact original ordered filename population","escaping_filename":"exact original ordered filename population","wrong_original_file_bytes":"complete original file bytes NATIVE_ASSETS.utf8.part000","aggregate_mismatch":"complete aggregate original bytes NATIVE_ASSETS","noncanonical_manifest":"canonical whole decoded JSON without trailing content"}
   if kind=="invalid_INSTALL_syntax":need(error["type"]=="SyntaxError","exact syntax gate was exercised")
   else:need(error["text"]==required[kind],"exact intended rejection gate "+kind)
   need(not(parent/"contract").exists(),"no contract root on rejection")
   if kind not in("existing_input","symlink_input"):need(not os.path.lexists(fixed["root"]),"validation failure creates no input root "+kind)
   if kind!="existing_evidence":need(not os.path.lexists(fixed["output"]),"validation failure creates no evidence root "+kind)
   if retained:need(retained[0].read_bytes()==retained[1],"existing or foreign bytes unchanged")
   need(not(parent/"escape").exists()and not(parent/"other").exists(),"no injected target")
   results.append(dict(name=kind,rejected=True,error=error,intended_rejection_stage_verified=True,complete_counterexample_request=pin(rawq),compressed=q["payload"]["compressed"],decoded=q["payload"]["decoded"],no_new_output_roots=True,existing_bytes_preserved=True,dependency_pins_rebound_only_in_local_fixture=deep))
   print(json.dumps(dict(case=kind,rejected=True,error_type=error["type"])),flush=True)
 report=dict(schema="r54.c8fd.puretype-preloader-local-negative-controls.v1",status="PASS_ALL_LOCAL_PRELOADER_BOUNDARY_REFUSALS",controller=pin(CODE),negative=len(results),results=results,H_processes_executed=0,INSTALL_executed=False,native_executed=False,main_ref_changed=False)
 (HERE/"LOCAL_NEGATIVE_RESULT.json").write_bytes(enc(report))
 return report
def main():
 if len(sys.argv)==2 and sys.argv[1]=="--positive-child":positive_child();return
 launch=[sys.executable,"-I","-S","-B",str(Path(__file__).resolve()),"--positive-child"]
 if sys.argv[1:]!=["--negatives-only"]:
  proc=subprocess.run(launch,cwd=HERE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=35)
  original=dict(args=launch,cwd=str(HERE),exit_code=proc.returncode,stdout=proc.stdout.decode("utf-8","strict"),stderr=proc.stderr.decode("utf-8","strict"),H_process=False)
  (HERE/"LOCAL_POSITIVE_PROCESS.json").write_bytes(enc(original));need(proc.returncode==0,"complete bounded local positive child")
 else:
  original=json.loads((HERE/"LOCAL_POSITIVE_PROCESS.json").read_bytes());need(original["exit_code"]==0,"previous complete positive retained")
  prior=json.loads((HERE/"LOCAL_COMPLETE_CHECKS.initial.json").read_bytes());need(prior["controller"]==pin(CODE),"same exact positive production controller")
 negative=negatives();positive=json.loads((HERE/"LOCAL_POSITIVE_RESULT.json").read_bytes())
 tree=ast.parse(CODE);forbidden=[]
 for n in ast.walk(tree):
  if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id in("exec","eval","__import__"):forbidden.append(n.func.id)
 need(not forbidden,"preloader does not execute payload code")
 result=dict(schema="r54.c8fd.puretype-preloader-complete-local-controls.v1",status="PASS_FULL19_LOCAL_PRELOAD_AND_BOUNDARY_CONTROLS_ONLY",controller=pin(CODE),positive=1,negative=negative["negative"]+1,repeat_create_only_refusal=True,full_original_file_bytes=8383512,files=19,aggregate_documents=2,original_install_AST_compile_only=True,actual_positive_resource=positive["resource"],original_functions_preserved=9,whole_source_inverse_steps=3,local_paths_substituted=True,source_code_unchanged=True,forbidden_payload_execution_calls=forbidden,H_processes_executed=0,INSTALL_executed=False,native_executed=False,main_ref_changed=False)
 (HERE/"LOCAL_COMPLETE_CHECKS.json").write_bytes(enc(result));print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
