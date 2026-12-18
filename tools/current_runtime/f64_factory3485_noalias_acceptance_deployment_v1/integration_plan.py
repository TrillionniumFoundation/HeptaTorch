"""Validate a complete integration population while retaining every original input."""
import base64,hashlib,json,re
from pathlib import PurePosixPath
SOURCE="e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d"
BASE_COUNTS={"foundation":2130,"supplement":83}
PIN_FIELDS=("bytes","sha256","git_blob_sha1","mode")
def need(ok,message):
 if not ok:raise ValueError("complete E48 integration plan: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def parse(raw):
 def pairs(items):
  result={}
  for key,value in items:
   need(key not in result,"unique JSON keys");result[key]=value
  return result
 def constant(value):raise ValueError("non-finite JSON constant: "+value)
 return json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)
def relative(name):
 need(type(name)is str and name and name.isascii()and "\\"not in name,"ordinary nonempty relative input")
 p=PurePosixPath(name)
 need(not p.is_absolute()and not {"..",".",".git"}.intersection(p.parts)and p.as_posix()==name,"canonical relative input path")
 return name
def pin(row):
 need(type(row)is dict and all(k in row for k in PIN_FIELDS),"complete ordinary file pin")
 need(type(row["bytes"])is int and row["bytes"]>=0 and type(row["mode"])is int and row["mode"]in(0o644,0o755),"whole file byte and mode")
 need(type(row["sha256"])is str and re.fullmatch("[0-9a-f]{64}",row["sha256"])is not None
  and type(row["git_blob_sha1"])is str and re.fullmatch("[0-9a-f]{40}",row["git_blob_sha1"])is not None,"complete byte digests")
 return {key:row[key]for key in PIN_FIELDS}
def rows(value):
 need(type(value)is list,"whole file record list")
 result={}
 for row in value:
  name=relative(row["path"]);need(name not in result,"unique complete source-file path");result[name]=pin(row)
 return result
def construct(old_groups,parent,components,materializer,envelope,expected):
 need(parent["status"]=="PASS_COMPLETE_FIXED_INPUT_ASSEMBLY_ONLY"and parent["complete_files"]==2907
  and parent["complete_bytes"]==75748810 and len(parent["files"])==2907,"complete actual original integration parent")
 need(all(parent[k]is False for k in("compiler_executed","native_executed","Torch_executed","original33_executed","original35_executed","F64_executed")),"parent is input preparation only")
 need(set(old_groups)=={"foundation","supplement","components","materializer"}
  and all(len(old_groups[role])==count for role,count in BASE_COUNTS.items()),"every original foundation and supplemental member")
 need(len(old_groups["components"])==209 and len(old_groups["materializer"])==496,"whole original component populations")
 baseline={}
 for role,group in old_groups.items():
  for name,value in group.items():
   relative(name);record=pin(value)
   if name in baseline:
    need(all(baseline[name][key]==record[key]for key in PIN_FIELDS),"all original overlapping file pins agree")
    baseline[name]["origins"].append(role)
   else:baseline[name]=dict(record,origins=[role])
 actual={}
 for row in parent["files"]:
  name=relative(row["relative"]);need(name not in actual,"unique complete parent result")
  need(row["path"]==parent["repository"]+"/"+name,"actual original file path")
  actual[name]=dict(pin(row),origins=row["origins"])
 need(actual==baseline and len(baseline)==2907,"entire actual parent agrees with all original source groups")
 need(components["source_sha256"]==SOURCE and components["repository"]=="TrillionniumFoundation/HeptaTorch"
  and components["actual_cold_receipts_included"]is False and components["numerical_qualification_transferred"]is False
  and components["schema"]=="heptatorch.noalias3485.complete-admission-components.v1","exact source component manifest")
 component_rows=rows(components["files"]);materializer_rows=rows(materializer)
 need(len(component_rows)==components["files_count"]and sum(r["bytes"]for r in component_rows.values())==components["files_bytes"],
  "complete component file and byte counts")
 need(set(old_groups["components"])<=set(component_rows)and set(old_groups["materializer"])<=set(materializer_rows),
  "every original component and materializer file remains represented")
 need(len(component_rows)>=209 and len(materializer_rows)>=500,"complete original populations plus explicit physical-profile bridge")
 need(all(r["mode"]==0o644 for group in(component_rows,materializer_rows)for r in group.values()),"entire fixed source component modes")
 groups={"foundation":old_groups["foundation"],"supplement":old_groups["supplement"],
  "components":component_rows,"materializer":materializer_rows}
 desired={};overlaps=[]
 for role,group in groups.items():
  for name,value in group.items():
   relative(name);record=pin(value)
   if name in desired:
    need(all(desired[name][key]==record[key]for key in PIN_FIELDS),"all new complete overlapping sources agree: "+name)
    desired[name]["origins"].append(role);overlaps.append(dict(path=name,role=role))
   else:desired[name]=dict(record,origins=[role])
 need(set(baseline)<=set(desired),"no original integration input is omitted")
 changed=sorted(name for name in baseline if any(desired[name][key]!=baseline[name][key]for key in PIN_FIELDS))
 added=sorted(set(desired)-set(baseline))
 need(not any(name in old_groups[role]for name in changed for role in BASE_COUNTS),"original foundation and supplemental bytes/modes never change")
 need(expected["schema"]=="heptatorch.noalias-acceptance.integration-update-plan.v1"and expected["source_sha256"]==SOURCE,
  "one complete explicitly bound new integration plan")
 need(expected["changed_paths"]==changed and expected["added_paths"]==added
  and expected["files_count"]==len(desired)and expected["files_bytes"]==sum(r["bytes"]for r in desired.values())
  and expected["role_counts"]=={role:len(group)for role,group in groups.items()}
  and expected["overlapping_origins"]==overlaps,"exact complete expected merge with all overlaps and deltas")
 need(envelope["schema"]=="heptatorch.noalias-acceptance.integration-replacement-bytes.v1"and type(envelope["files"])is list,"complete replacement payload")
 payload={}
 for row in envelope["files"]:
  name=relative(row["path"]);need(name not in payload and name in desired,"unique actual replacement")
  need(pin(row)==pin(desired[name]),"whole new payload pin matches every origin")
  raw=base64.b64decode(row["base64"],validate=True)
  need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and git(raw)==row["git_blob_sha1"],"every complete replacement byte")
  need(type(row["source_commit"])is str and re.fullmatch("[0-9a-f]{40}",row["source_commit"])is not None
   and relative(row["source_path"])==name,"immutable complete original Git source role")
  payload[name]=raw
 need(set(payload)==set(changed)|set(added),"all and only actual added or changed source files")
 return dict(groups=groups,baseline=baseline,desired=desired,payloads=payload,changed_paths=changed,added_paths=added,
  overlapping_origins=overlaps,files_count=len(desired),files_bytes=sum(r["bytes"]for r in desired.values()))
