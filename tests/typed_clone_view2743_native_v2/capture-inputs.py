#!/usr/bin/env python3
"""Capture complete external inputs outside both actual reference trees."""
import argparse,hashlib,importlib.util,json,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
FIXED=HERE.parent/'fixed_torch_ci_v2'
COMMON=dict(bytes=4977,sha256='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471')
def need(value,message):
 if not value:raise ValueError(message)
def main():
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for name in ('repository','environment','evidence','output'):
  parser.add_argument('--'+name,type=Path,required=True)
 args=parser.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
  'pure isolated original-input capture')
 raw=(FIXED/'common.py').read_bytes()
 need(dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==COMMON,'whole fixed complete-file identity module')
 spec=importlib.util.spec_from_file_location('typed2743_normal_capture_common',FIXED/'common.py')
 common=importlib.util.module_from_spec(spec);spec.loader.exec_module(common)
 repository=args.repository.resolve(strict=True)
 environment=args.environment.absolute();evidence=args.evidence.absolute();output=args.output.absolute()
 need(not output.exists() and output.is_relative_to(evidence),'fresh capture inside the full evidence root')
 for name in ('reference48','reference96'):
  need(not output.is_relative_to(evidence/name),'never modify an actual reference tree after native admission')
 declarations={};report_rows={};paths=set()
 directories=('tests/typed_clone_view2743_native_v1','tests/typed_clone_view2743_native_v2','tests/typed_retain48_ci_v1',
  'tests/typed_direct_view_clone2743_v1','tests/fixed_torch_ci_v2',
  'tools/current_runtime/typed_clone_view_v3')
 for name in directories:
  directory=repository/name
  if directory.is_dir():
   paths.update(str(path.resolve(strict=True)) for path in directory.rglob('*') if path.is_file())
 keys={'inputs','source_inputs','entire_source_inputs','complete_source_inputs','sources','whole_source_inputs'}
 def bind(mapping,report,key):
  if not isinstance(mapping,dict):return
  for original,wanted in mapping.items():
   if not isinstance(original,str) or not Path(original).is_absolute():continue
   if isinstance(wanted,dict) and type(wanted.get('bytes')) is int and isinstance(wanted.get('sha256'),str):
    paths.add(original)
    declarations.setdefault(original,[]).append(dict(report=str(report),key=key,expected=wanted))
 def visit(value,report):
  if isinstance(value,dict):
   for key,child in value.items():
    if key in keys:bind(child,report,key)
    visit(child,report)
  elif isinstance(value,list):
   for child in value:visit(child,report)
 for name in ('reference48','reference96','native48','native96'):
  root=evidence/name
  if not root.exists():continue
  for path in sorted(root.rglob('*.json')):
   before=common.identity(path)
   data=common.read(path)
   value=json.loads(data)
   need(common.identity(path)==before,'whole evidence report unchanged during source capture')
   report_rows[str(path)]=before
   visit(value,path)
   if path.name=='source-inputs.json':bind(value,path,'direct-input-map')
   if path.name in ('cold-products-before.json','cold-products-after.json'):
    bind(value.get('files',{}),path,'all-complete-cold-files')
 output.mkdir(parents=True,exist_ok=False);(output/'originals').mkdir()
 rows={};missing=[]
 for original in sorted(paths):
  path=Path(original).absolute();declared=declarations.get(original,[])
  if not path.is_file() or path.is_symlink():
   missing.append(original);rows[original]=dict(present=False,declarations=declared);continue
  before=common.identity(path)
  for declaration in declared:
   wanted=declaration['expected']
   need(common.simple(before)==common.simple(wanted),'every full declared source byte identity')
   if 'mode' in wanted:need(before['mode']==wanted['mode'],'original declared source mode')
   if 'identity' in wanted:need(before['identity']==wanted['identity'],'original full physical source identity')
   if 'nlink' in wanted:need(before['nlink']==wanted['nlink'],'original source link count')
  if path.is_relative_to(environment) or path.is_relative_to(evidence) or path.is_relative_to(FIXED.resolve(strict=True)):
   rows[original]=dict(present=True,captured_by_complete_fixed_freeze=True,
    original=before,declarations=declared)
   continue
  name='originals/%06d.bin'%len(rows);target=output/name
  with path.open('rb') as source,target.open('xb') as destination:
   while block:=source.read(common.CHUNK):destination.write(block)
  os.chmod(target,before['mode'])
  copied=common.identity(target)
  need(common.identity(path)==before and common.simple(copied)==common.simple(before)
   and copied['mode']==before['mode'],'complete original unchanged while all bytes and original mode copied')
  rows[original]=dict(present=True,captured_by_complete_fixed_freeze=False,
   original=before,copy=name,copy_identity=copied,declarations=declared,
   copy_is_original_physical_identity=False)
 common.unchanged(report_rows)
 result=dict(schema='heptatorch.typed2743.normal-native-whole-external-input-capture.v1',
  status='PASS_COMPLETE_PRESENT_ORIGINAL_INPUTS_CAPTURED' if not missing else 'FAIL_MISSING_DECLARED_ORIGINAL_INPUTS',
  originals=rows,source_reports=report_rows,missing_original_paths=missing,
  copied_files=sum('copy' in row for row in rows.values()),
  all_actual_reference_trees_unchanged=True,all_declared_paths_present=not missing,
  new_physical_copies_explicit=True,native_executed=False,Torch_executed=False,
  numerical_or_raw_replay_qualification_inferred=False)
 common.save(output/'manifest.json',result)
 print(json.dumps({k:result[k] for k in ('status','copied_files','missing_original_paths')},sort_keys=True),flush=True)
 return 0 if not missing else 1
if __name__=='__main__':raise SystemExit(main())
