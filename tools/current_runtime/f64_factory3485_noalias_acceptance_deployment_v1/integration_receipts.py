"""Validate the full integration manifest and its explicitly bounded component subset."""
import hashlib,json,stat
from pathlib import PurePosixPath
SOURCE="e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
RECORD_FIELDS=("path","bytes","sha256","git_blob_sha1","mode","physical_identity")
MANIFEST_SCHEMA="heptatorch.noalias3485.complete-integration-input-manifest.v1"
DEPLOYMENT_SCHEMA="heptatorch.noalias3485.actual-complete-components-subset-deployment.v1"
DEPLOYMENT_STATUS="PASS_COMPLETE_SOURCE_COMPONENT_SUBSET_DEPLOYMENT_ONLY"
FALSE_FIELDS=("compiler_executed","native_execution_performed","Torch_executed","profile_admission_executed",
 "original35_numerically_qualified","numerical_qualification_transferred","full_pytorch_rewrite_complete")
TRUE_FIELDS=("exact_component_membership","every_whole_file_rechecked","all_whole_git_blobs_matched",
 "all_actual_physical_identities_rechecked")
def need(ok,message):
 if not ok:raise ValueError("complete integration receipt: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def parse(raw):
 def pairs(items):
  result={}
  for key,value in items:
   need(key not in result,"unique JSON member");result[key]=value
  return result
 def constant(value):raise ValueError("non-finite JSON constant: "+value)
 return json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)
def relative(name):
 need(type(name)is str and name and name.isascii()and "\\"not in name,"ordinary relative member")
 p=PurePosixPath(name)
 need(not p.is_absolute()and not {".","..",".git"}.intersection(p.parts)and p.as_posix()==name,"canonical relative member")
 return p
def digest(value,length):
 return type(value)is str and len(value)==length and all(c in"0123456789abcdef"for c in value)
def file_record(row):
 need(type(row)is dict and all(k in row for k in RECORD_FIELDS),"complete physical file record")
 need(type(row["path"])is str and PurePosixPath(row["path"]).is_absolute()
  and PurePosixPath(row["path"]).as_posix()==row["path"]and ".."not in PurePosixPath(row["path"]).parts,"absolute physical file path")
 need(type(row["bytes"])is int and row["bytes"]>=0 and type(row["mode"])is int and row["mode"]in(0o644,0o755)
  and digest(row["sha256"],64)and digest(row["git_blob_sha1"],40),"whole byte, Git and mode record")
 identity=row["physical_identity"]
 need(type(identity)is dict and set(identity)==set(FIELDS)and all(type(identity[k])is int and identity[k]>=0 for k in FIELDS),
  "all seven exact physical integers")
 need(identity["st_nlink"]==1 and identity["st_ino"]>0 and stat.S_ISREG(identity["st_mode"])
  and stat.S_IMODE(identity["st_mode"])==row["mode"]and identity["st_size"]==row["bytes"],"ordinary independent physical file")
 return {key:row[key]for key in RECORD_FIELDS}
def validate_manifest(value):
 need(type(value)is dict and set(value)=={"schema","repository","source_sha256","files_count","files_bytes","census","files"},
  "complete exact integration manifest fields")
 root=value["repository"]
 need(value["schema"]==MANIFEST_SCHEMA and value["source_sha256"]==SOURCE and type(root)is str
  and PurePosixPath(root).is_absolute()and PurePosixPath(root).as_posix()==root and ".."not in PurePosixPath(root).parts,
  "actual fixed source and canonical repository")
 records=value["files"]
 need(type(records)is dict and records,"whole integration file map")
 directories=set();entities=set()
 for name,row in records.items():
  p=relative(name);file_record(row)
  need(row["path"]==root+"/"+name,"actual complete repository-relative physical path")
  origins=row["origins"]
  need(type(origins)is list and origins and len(origins)==len(set(origins))
   and all(role in("foundation","supplement","components","materializer")for role in origins),"all retained file origins")
  entity=(row["physical_identity"]["st_dev"],row["physical_identity"]["st_ino"])
  need(entity not in entities,"all actual integration file entities distinct");entities.add(entity)
  directories.update(q.as_posix()for q in p.parents if q!=PurePosixPath("."))
 need(type(value["files_count"])is int and type(value["files_bytes"])is int
  and value["files_count"]==len(records)and value["files_bytes"]==sum(r["bytes"]for r in records.values()),
  "whole integration byte and file totals")
 need(value["census"]==dict(files=len(records),directories=len(directories))
  and all(type(n)is int for n in value["census"].values()),"complete integration census excluding only root Git metadata")
 return records
def validate_subset(value,components_raw,integration_raw,integration_record):
 components=parse(components_raw);manifest=parse(integration_raw);records=validate_manifest(manifest)
 file_record(integration_record)
 need(len(integration_raw)==integration_record["bytes"]and sha(integration_raw)==integration_record["sha256"]
  and git(integration_raw)==integration_record["git_blob_sha1"]and integration_record["mode"]==0o644,
  "whole integration manifest bytes, Git and physical record")
 need(value["schema"]==DEPLOYMENT_SCHEMA and value["status"]==DEPLOYMENT_STATUS and value["source_sha256"]==SOURCE,
  "explicit component subset result")
 need("exact_deployed_population"not in value,"no false claim that the complete repository is only the subset")
 need(value["repository"]==manifest["repository"]and value["original_components"]==components
  and value["complete_manifest_sha256"]==sha(components_raw),"same complete original component manifest")
 need(components["schema"]=="heptatorch.noalias3485.complete-admission-components.v1"
  and components["repository"]=="TrillionniumFoundation/HeptaTorch"and components["source_sha256"]==SOURCE
  and components["actual_cold_receipts_included"]is False and components["numerical_qualification_transferred"]is False,
  "source-only component inputs")
 rows=components["files"];need(type(rows)is list,"complete component list")
 pins={}
 for row in rows:
  name=row["path"];relative(name);need(name not in pins,"unique complete component member");pins[name]=row
 need(len(pins)==components["files_count"]and sum(r["bytes"]for r in pins.values())==components["files_bytes"]
  and value["files_count"]==components["files_count"]and value["files_bytes"]==components["files_bytes"],"whole subset totals")
 need(set(value["deployed_components"])==set(pins)and set(pins)<=set(records),"exact subset membership within full integration")
 for name,pin in pins.items():
  row=value["deployed_components"][name]
  need(set(row)==set(RECORD_FIELDS)and row==file_record(records[name]),"same entire actual component physical record")
  need(all(row[key]==pin[key]for key in("bytes","sha256","git_blob_sha1","mode"))and row["mode"]==0o644,
   "every component whole-byte, Git and original mode pin")
 need(value["integration_manifest"]==integration_record
  and value["integration_repository_files"]==manifest["files_count"]and value["integration_repository_bytes"]==manifest["files_bytes"]
  and value["complete_integration_census"]==manifest["census"],"same whole integration receipt and exact population")
 need(all(value[k]is True for k in TRUE_FIELDS)and all(value[k]is False for k in FALSE_FIELDS),"complete observed deployment scope")
 return dict(files_count=len(pins),files_bytes=sum(r["bytes"]for r in pins.values()),
  integration_files=manifest["files_count"],integration_bytes=manifest["files_bytes"])
