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
 need(old_native.count('capacity["external_call_sites"]==31560')==1 and new_native.replace('capacity["external_call_sites"]==31568','capacity["external_call_sites"]==31560')==old_native,"entire original31-unit object/ELF/stack/linker/product reader only exact call count changes")
 oldJ=load(HERE/"basis3837/admission.py","complete3837_original_constants");newJ=load(HERE/"admission.py","complete3838_current_constants")
 need(oldJ.LIMITS==newJ.LIMITS and oldJ.BAD==newJ.BAD and oldJ.LINKER_DERIVATION==newJ.LINKER_DERIVATION,"all original14 limits and failure/linker predicates")
 need(data["run_admission.py"]==data["basis3837/run_admission.py"],"entire original standalone CLI and audit ownership")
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
 for name,raw in data.items():need((HERE/name).read_bytes()==raw,"complete final source reread")
 return dict(schema="heptatorch.joint3838.complete-admission-source-check.v1",status="PASS_COMPLETE_SOURCE_PACKAGE_AND_WHOLE_PARENT_INVERSES_ONLY",files=pins,source_files=38,whole_admission_edits=len(record["changes"]),whole_source_evidence_edits=len(e_record["changes"]),complete_original3837_source_gate=parent,whole_original_helpers_unchanged=helpers,whole_original_native_reader=pin(old_native.encode()),exact_new_external_call_count=31568,original14_limits_unchanged=True,whole_original_cli_unchanged=True,original_actual31_unit_preflight_reader_unchanged=True,negative_controls=controls,native_executed=False,Torch_executed=False,numeric_qualification_granted=False)
