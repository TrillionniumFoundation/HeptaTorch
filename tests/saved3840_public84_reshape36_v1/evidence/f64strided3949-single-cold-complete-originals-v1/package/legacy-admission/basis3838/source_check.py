"""Closed complete3838 source and whole-parent inverse gate; no native/Torch."""
from pathlib import Path
import ast,hashlib,importlib.util,json,stat
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def inverse(before,after,record):
 need(pin(before)==record["original"]and pin(after)==record["derived"],"whole inverse identities");value=before
 for row in record["changes"]:
  a,b=row["before"].encode(),row["after"].encode();need(value.count(a)==row["count"],"unique complete forward count");value=value.replace(a,b)
 need(value==after,"entire forward source")
 for row in reversed(record["changes"]):
  a,b=row["before"].encode(),row["after"].encode();need(value.count(b)==row["count"],"unique complete reverse count");value=value.replace(b,a)
 need(value==before,"entire original source recovered")
def function(raw,name):
 tree=ast.parse(raw);return ast.get_source_segment(raw,next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==name)).encode()
def native_block_inverse(old,new):
 changes=[('capacity["external_call_sites"]==31560','capacity["external_call_sites"]==31568'),('summary["complete_core_bodies_matched"]==3633','summary["complete_core_bodies_matched"]==3634')]
 value=old
 for before,after in changes:
  need(value.count(before)==1 and new.count(after)==1,"one exact original/new native census predicate")
  value=value.replace(before,after)
 need(value==new,"entire native reader forward with only actual call/core counts")
 for before,after in reversed(changes):
  need(value.count(after)==1,"one exact reverse native census predicate");value=value.replace(after,before)
 need(value==old,"entire original native reader recovered")
 return dict(original=pin(old.encode()),derived=pin(new.encode()),whole_forward=True,whole_reverse=True,external_calls_before=31560,external_calls_after=31568,core_bodies_before=3633,core_bodies_after=3634)
def local_source_inputs(raw,data,expected_basis):
 paths=[n.right.value for n in ast.walk(ast.parse(raw))if isinstance(n,ast.BinOp)and isinstance(n.op,ast.Div)and isinstance(n.left,ast.Name)and n.left.id=="HERE"and isinstance(n.right,ast.Constant)and isinstance(n.right.value,str)]
 expected={"source_check.py","source_evidence.py","basis3837/admission.py","basis3837/basis-lock.json"}
 need(len(paths)==4 and set(paths)==expected and all(n in data for n in paths),"all four exact local J source inputs physically belong to closed package")
 lock=data["basis3837/basis-lock.json"];need(pin(lock)==expected_basis and lock==data["basis3837/basis-original/basis-lock.json"]==data["basis3837/basis-original/basis-admission-v4/basis-lock.json"],"entire same fixed original basis lock in all three ancestors")
 return dict(paths={n:pin(data[n])for n in sorted(paths)},original_basis_lock=pin(lock),all_four_local_inputs_in_closed_package=True,all_three_original_basis_locks_whole_equal=True)
def source_request_controls(E):
 raw='{\n  "argv": [\n    "/tmp/HeptaTorch-cpython31216-full35-runtime-v1/runtime/bin/python3.12",\n    "-I",\n    "-S",\n    "-B",\n    "/tmp/HeptaTorch-joint3838-public-source-H-v1/repository/tools/current_runtime/f32_saved_fill_incoming3838_v1/evidence/primary-full-source-v1/run_source.py",\n    "--parent",\n    "/tmp/HeptaTorch-joint3837-public-entry-H-v2/actual/parent/source/aggregate.hepta",\n    "--parent-source-package",\n    "/tmp/HeptaTorch-joint3837-public-entry-H-v2/actual/parent/inputs/package",\n    "--joint-package",\n    "/tmp/HeptaTorch-joint3837-public-entry-H-v2/repository/tools/current_runtime/joint3837_fill_reshape_v1/source-stage-package",\n    "--incoming-package",\n    "/tmp/HeptaTorch-joint3838-public-source-H-v1/repository/tools/current_runtime/f32_saved_fill_incoming3838_v1/source-package",\n    "--verifier-package",\n    "/tmp/HeptaTorch-joint3838-public-source-H-v1/repository/tools/current_runtime/joint3837_fill_reshape_v1/admission-package-v1",\n    "--parent-admission-original",\n    "/tmp/HeptaTorch-joint3838-public-source-H-v1/historical-J/original/admission-v2/admission.json",\n    "--output",\n    "/tmp/HeptaTorch-joint3838-public-source-H-v1/actual"\n  ],\n  "cwd": "/tmp/HeptaTorch-joint3838-public-source-H-v1",\n  "original_supervisor": {\n    "bytes": 9586,\n    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"\n  },\n  "timeout_seconds": 1200\n}\n'
 need(pin(raw.encode())==dict(bytes=1400,sha256="20b597b389b196f98af62558c483ff6ab9d1a794c0d65a7103d029293f2bf636"),"entire actual H request fixture bytes")
 request=json.loads(raw);root=Path(request["argv"][-1]);need(E.validate_source_request(request,root)==request["argv"],"actual four-key original request accepted")
 controls=[]
 def reject(name,bad,path=root):
  try:E.validate_source_request(bad,path)
  except ValueError:controls.append(dict(name=name,rejected=True))
  else:raise ValueError("invalid source request accepted "+name)
 def clone():return json.loads(raw)
 for seconds in (1199,1201):
  bad=clone();bad["timeout_seconds"]=seconds;reject("source-timeout-"+str(seconds),bad)
 bad=clone();bad["timeout_seconds"]=1200.0;reject("source-timeout-type",bad)
 bad=clone();bad["phase_timeout_seconds"]=bad.pop("timeout_seconds");reject("source-old-key-without-real-key",bad)
 bad=clone();bad["phase_timeout_seconds"]=1200;reject("source-extra-posthoc-key",bad)
 bad=clone();bad["cwd"]+="/wrong";reject("source-working-directory",bad)
 bad=clone();bad["original_supervisor"]["sha256"]="0"*64;reject("source-supervisor-identity",bad)
 bad=clone();bad["argv"][0]="python3";reject("source-relative-interpreter",bad)
 bad=clone();bad["argv"][4]="relative/controller.py";reject("source-relative-controller",bad)
 bad=clone();bad["argv"][2]="-s";reject("source-interpreter-flag",bad)
 bad=clone();bad["argv"][5],bad["argv"][7]=bad["argv"][7],bad["argv"][5];reject("source-flag-order",bad)
 bad=clone();bad["argv"][-1]+="/wrong";reject("source-output-root",bad)
 bad=clone();bad["argv"][6]="/tmp/../wrong";reject("source-parent-path-traversal",bad)
 bad=clone();bad["argv"].append("unexpected");reject("source-extra-argument",bad)
 need(len(controls)==14,"all actual source request refusal controls")
 return dict(actual_raw_request=pin(raw.encode()),actual_four_keys=sorted(request),original_worker_budget=1200,negative_controls=controls,producer_executed=False)
def validate():
 lock=json.loads((HERE/"source-lock.json").read_bytes());rows=lock["files"];names={r["path"]for r in rows}|{"source-lock.json"}
 need(len(rows)==37 and len(names)==38 and not any(p.is_symlink()for p in HERE.rglob("*"))and{p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}==names,"all38 complete source files")
 data={};pins={}
 for name in sorted(names):
  p=HERE/name;s=p.lstat();raw=p.read_bytes();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and s==p.lstat(),"whole stable ordinary0644 source");data[name]=raw;pins[name]=pin(raw)
  if p.suffix==".py":ast.parse(raw)
 for row in rows:need(pins[row["path"]]=={k:row[k]for k in("bytes","sha256")}and row["mode"]==0o644,"complete declared source pin")
 parent=load(HERE/"basis3837/source_check.py","complete3837_parent_source_gate").validate()
 before,after=data["basis3837/admission.py"],data["admission.py"];record=json.loads(data["admission-inverse.json"]);inverse(before,after,record)
 e_record=json.loads(data["source-evidence-inverse.json"]);inverse(data["basis3837/source_evidence.py"],data["source_evidence.py"],e_record)
 old=before.decode();new=after.decode();oldE=data["basis3837/source_evidence.py"].decode();newE=data["source_evidence.py"].decode()
 inverse(function(oldE,"validate_preflight"),function(newE,"validate_preflight"),json.loads(data["preflight-function-inverse.json"]))
 need(data["original-preflight-full-readback.txt"]in data["source_evidence.py"]and data["original-preflight-full-readback.txt"]in data["basis3837/source_evidence.py"],"entire original actual31-unit preflight reader retained")
 helpers=["need","pin","ident","load","explicit_functions","original_adapter_controls"]
 for name in helpers:need(function(old,name)==function(new,name),"whole original native helper "+name)
 marker=' partition_root=build_root/"partition";';stop=' phases=[]'
 old_native=old[old.index(marker):old.index(stop,old.index(marker))];new_native=new[new.index(marker):new.index(stop,new.index(marker))]
 native_inverse=native_block_inverse(old_native,new_native);native_controls=[]
 for label,bad in [("stale3837-core-count",new_native.replace('summary["complete_core_bodies_matched"]==3634','summary["complete_core_bodies_matched"]==3633')),("wrong3839-core-count",new_native.replace('summary["complete_core_bodies_matched"]==3634','summary["complete_core_bodies_matched"]==3635')),("wrong-current-call-count",new_native.replace('capacity["external_call_sites"]==31568','capacity["external_call_sites"]==31567')),("unlisted-native-reader-byte",new_native+" ")]:
  try:native_block_inverse(old_native,bad)
  except ValueError:native_controls.append(dict(name=label,rejected=True))
  else:raise ValueError("invalid native census reader accepted "+label)
 need(len(native_controls)==4,"all exact native block/census refusals")
 oldJ=load(HERE/"basis3837/admission.py","complete3837_original_constants");newJ=load(HERE/"admission.py","complete3838_current_constants")
 need(oldJ.LIMITS==newJ.LIMITS and oldJ.BAD==newJ.BAD and oldJ.LINKER_DERIVATION==newJ.LINKER_DERIVATION,"all original14 limits and failure/linker predicates")
 need(data["run_admission.py"]==data["basis3837/run_admission.py"],"entire original standalone CLI and audit ownership")
 need(newJ.BASIS_LOCK==oldJ.BASIS_LOCK,"exact same complete original basis lock identity")
 local_inputs=local_source_inputs(new,data,newJ.BASIS_LOCK);local_controls=[]
 local_cases=[("missing-root-basis-lock",new.replace('HERE/"basis3837/basis-lock.json"','HERE/"basis-lock.json"'),data),("modified-original-basis-lock",new,dict(data,**{"basis3837/basis-lock.json":data["basis3837/basis-lock.json"]+b" "}))]
 for label,body,values in local_cases:
  try:local_source_inputs(body,values,newJ.BASIS_LOCK)
  except ValueError:local_controls.append(dict(name=label,rejected=True))
  else:raise ValueError("invalid local source input accepted "+label)
 need(len(local_controls)==2,"both local source closure refusals")
 controls=[]
 cases=[("J-current-byte",before,after+b"\n",record),("J-original-byte",before+b"\n",after,record),("E-current-byte",data["basis3837/source_evidence.py"],data["source_evidence.py"]+b"\n",e_record)]
 for label,key in[("J-edit-count","count"),("J-edit-body","body")]:
  bad=json.loads(json.dumps(record))
  if key=="count":bad["changes"][0]["count"]+=1
  else:bad["changes"][0]["after"]+=" "
  cases.append((label,before,after,bad))
 for label,b,a,d in cases:
  try:inverse(b,a,d)
  except ValueError:controls.append(dict(name=label,rejected=True))
  else:raise ValueError("invalid whole source accepted "+label)
 need(len(controls)==5,"all exact whole inverse refusals")
 request_controls=source_request_controls(load(HERE/"source_evidence.py","complete3838_actual_request_profile"))
 for name,raw in data.items():need((HERE/name).read_bytes()==raw,"complete final source reread")
 return dict(schema="heptatorch.joint3838.complete-admission-source-check.v1",status="PASS_COMPLETE_SOURCE_PACKAGE_AND_WHOLE_PARENT_INVERSES_ONLY",files=pins,source_files=38,whole_admission_edits=len(record["changes"]),whole_source_evidence_edits=len(e_record["changes"]),complete_original3837_source_gate=parent,whole_original_helpers_unchanged=helpers,whole_original_native_reader=pin(old_native.encode()),exact_new_external_call_count=31568,exact_new_complete_core_bodies=3634,native_block_whole_inverse=native_inverse,native_census_negative_controls=native_controls,current_local_source_inputs=local_inputs,local_source_negative_controls=local_controls,original14_limits_unchanged=True,whole_original_cli_unchanged=True,original_actual31_unit_preflight_reader_unchanged=True,negative_controls=controls,actual_source_request_controls=request_controls,native_executed=False,Torch_executed=False,numeric_qualification_granted=False)
