"""Preserve complete finite input-control evidence and validate the six new source modules."""
import ast,difflib,gzip,hashlib,json,platform,sys
from pathlib import Path
ROOT=Path("/dev/shm/heptatorch-noalias-acceptance-recovered-c10d-v2")
CODE=ROOT/"tools/current_runtime/f64_factory3485_noalias_acceptance_deployment_v1"
OUT=ROOT/"reports/f64_factory3485_noalias_acceptance_deployment_v1/integration-source-v2"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def encoded(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as stream:stream.write(raw)
 path.chmod(0o644);assert path.read_bytes()==raw
def copy(source,target):write(target,source.read_bytes())
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode=0o644)
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:3]==(3,12,16)
 names=("integration_plan.py","integration_receipts.py","deploy_integration_v2.py","integration_controls.py","stage_integration_v2.py","prepare_components_v2.py")
 validated={}
 for name in names:
  raw=(CODE/name).read_bytes();ast.parse(raw);compile(raw,str(CODE/name),"exec",dont_inherit=True,optimize=0);validated[name]=pin(raw)
 write(OUT/"source-validation.json",encoded(dict(schema="heptatorch.noalias-acceptance.source-syntax-validation.v1",
  status="PASS_COMPLETE_SOURCE_SYNTAX_ONLY",Python=sys.version,implementation=platform.python_implementation(),files=validated,
  sources_executed_as_deployment=False,source_gates_executed=False,native_executed=False,Torch_executed=False)))
 for version in("v1","v2"):
  source=ROOT/("integration-controls-"+version);target=OUT/("controls-"+version)
  for name in("request.json","terminal.json","stdout","stderr"):copy(source/name,target/name)
  copy(source/"result/report.json",target/"report.json")
 copy(ROOT/"integration-controls-v1/executed.py",OUT/"controls-v1/executed.py")
 copy(CODE/"integration_controls.py",OUT/"controls-v2/executed.py")
 for name in("integration_controls.py","observed-tool-result.json"):
  copy(ROOT/"integration-controls-syntax-v1"/name,OUT/"syntax-failure-v1"/name)
 a=(ROOT/"integration-controls-v1/result/archived-parent-manifest-model.json").read_bytes()
 b=(ROOT/"integration-controls-v2/result/archived-parent-manifest-model.json").read_bytes();assert a==b
 packed=gzip.compress(a,mtime=0);assert gzip.decompress(packed)==a
 write(OUT/"archived-parent-manifest-model.json.gz",packed)
 write(OUT/"archived-parent-manifest-model-index.json",encoded(dict(schema="heptatorch.noalias-acceptance.archived-receipt-model.v1",
  complete_raw=pin(a),complete_gzip=pin(packed),v1_v2_entire_model_bytes_equal=True,model_source="complete archived actual610b records",
  new_physical_deployment_claimed=False,new_admission_claimed=False)))
 old=(OUT/"controls-v1/executed.py").read_bytes();new=(OUT/"controls-v2/executed.py").read_bytes()
 ops=difflib.SequenceMatcher(None,old,new,autojunk=False).get_opcodes();proof=[]
 for tag,i,j,k,l in ops:
  if tag!="equal":proof.append(dict(tag=tag,old_offset=i,new_offset=k,before=old[i:j].decode(),after=new[k:l].decode()))
 restored=new
 for row in reversed(proof):
  at=row["new_offset"];right=row["after"].encode();left=row["before"].encode();assert restored[at:at+len(right)]==right
  restored=restored[:at]+left+restored[at+len(right):]
 assert restored==old
 write(OUT/"controls-input-custody-inverse.json",encoded(dict(schema="heptatorch.noalias-acceptance.controls-input-custody-inverse.v1",
  original=pin(old),derived=pin(new),whole_inverse_exact=True,edits=proof,
  added_requirement="bind and postread all seven complete original inventory inputs",positive_cases=2,refusal_cases=37,
  original_project_gates_modified=False)))
 copy(ROOT/"new-components-manifest-v2.json",OUT/"components-manifest.json")
 copy(ROOT/"components-seven-replacement-v2.json",OUT/"components-seven-whole-Git-inputs.json")
 files=[]
 for path in sorted(OUT.rglob("*")):
  if path.is_file():files.append(dict(path=path.relative_to(ROOT).as_posix(),**pin(path.read_bytes())))
 for name in names:files.append(dict(path=(CODE/name).relative_to(ROOT).as_posix(),**pin((CODE/name).read_bytes())))
 write(OUT/"index.json",encoded(dict(schema="heptatorch.noalias-acceptance.integration-source-preparation.v2",
  files=files,files_count=len(files),files_bytes=sum(row["bytes"]for row in files),
  finite_controls=dict(positive=2,refusal=37,both_complete_runs_retained=True),
  component_subset=dict(files=215,bytes=6290082),new_materializer_closure_pending=True,
  actual_new_integration_deployment_performed=False,source_gates_executed=False,profile_admission_executed=False,
  compiler_executed=False,native_executed=False,Torch_executed=False,original33_executed=False,F64_executed=False,original35_executed=False)))
 print(json.dumps(dict(status="PASS_SOURCE_AND_FINITE_EVIDENCE_PACKAGING_ONLY",files=len(files)+1,bytes=sum(row["bytes"]for row in files)+(OUT/"index.json").stat().st_size,full_model_gzip=pin(packed)),sort_keys=True))
if __name__=="__main__":main()
