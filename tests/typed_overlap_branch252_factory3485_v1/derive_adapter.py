"""Derive only fixed build identity bindings; retain the entire original252 observer."""
from pathlib import Path
import argparse, ast, hashlib, json, os, re, stat

ORIGINAL_MANIFEST={'bytes':3906,'sha256':'894ea4617dd99b432cea7aaf9a3094d6d3c4a9f446a21184157b63dd2f42cbd4'}
ORIGINAL_FIXTURE={'bytes':27409,'sha256':'3927b609da80b34a02d3f436adf9b146412f9625fc366bbdbe0b3124fb5a59b1'}
ORIGINAL_WRAPPER={'bytes':4855,'sha256':'5e753faba2e31d2c02eca4dc48e1f15b1c5f84fa0cffce0376dd18a189adf869'}
ORIGINAL_NATIVE='40d102f58658476186b557f30316b40e307d4fa12bc8315e8edfc09d72dd2625'
ORIGINAL_BINDER='6142b7d60bc90a5aec6870e1df6fd8c4ec4666e04386a53a7156060dcf076527'

def pin(data):return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def need(value,message):
 if not value:raise AssertionError(message)
def valid_pin(value):
 need(isinstance(value,dict) and type(value.get('bytes')) is int and value['bytes']>0,'positive complete file bytes')
 need(re.fullmatch('[0-9a-f]{64}',value.get('sha256','')) is not None,'whole SHA256')
 return value
def validate_profile(profile):
 need(profile['schema']=='heptatorch.branch252.successor3485.build-profile.v1','fixed successor profile schema')
 need(profile['image_label']=='factory3485','one explicit independent image')
 for name in ('native','binder','source','complete_build_report','complete_binding_report'):
  valid_pin(profile[name])
 need(profile['native']['sha256']!=ORIGINAL_NATIVE and profile['binder']['sha256']!=ORIGINAL_BINDER,'new native and full binder, no transferred qualification')
 status=profile['binding_status']
 need(re.fullmatch('PASS_[A-Z0-9_]+',status) is not None and status!='PASS_COMPLETE_TYPED_LEAF_OVERLAP2962_BUILD_BINDING','new full binding status')
 need(profile['binding_api']=='bind(build_json, binary)','complete existing two-argument binder API')
 need(profile['original252_factory_opcode']==147,'old Half/BFloat16 population factory path retained')
 for key in ('build_schema','partition_name','symbol_prefix'):
  need(isinstance(profile[key],str) and profile[key] and '\n' not in profile[key],'complete declared build identity')
 for key in ('object_count','native_process_count','input_count','artifact_count'):
  need(type(profile[key]) is int and profile[key]>0,'complete declared build census')
 need(profile['source_and_cold_actual_evidence_complete'] is True,'profile must be supplied only after its source and cold evidence exists')
 return profile
def transform(raw,replacements):
 current=raw;edits=[]
 for old,new,count in replacements:
  old=old.encode();new=new.encode();need(current.count(old)==count,'exact original occurrence count')
  cursor=0
  for unused in range(count):
   at=current.index(old,cursor);edits.append({'offset':at,'old':old.decode(),'new':new.decode()})
   current=current[:at]+new+current[at+len(old):];cursor=at+len(new)
 back=current
 for e in reversed(edits):
  at=e['offset'];new=e['new'].encode();need(back[at:at+len(new)]==new,'exact reverse location')
  back=back[:at]+e['old'].encode()+back[at+len(new):]
 need(back==raw,'complete original file inverse')
 forward=raw
 for e in edits:
  at=e['offset'];old=e['old'].encode();need(forward[at:at+len(old)]==old,'exact forward location')
  forward=forward[:at]+e['new'].encode()+forward[at+len(old):]
 need(forward==current,'independent whole forward')
 compile(current,'derived-source','exec')
 return current,edits
def functions(raw,nested=False):
 tree=ast.parse(raw);lines=raw.splitlines(keepends=True)
 nodes=ast.walk(tree) if nested else tree.body
 return {n.name:(b''.join(lines[n.lineno-1:n.end_lineno]),ast.dump(n,include_attributes=False)) for n in nodes if isinstance(n,ast.FunctionDef)}
def derive(fixture,wrapper,profile):
 validate_profile(profile)
 need(pin(fixture)==ORIGINAL_FIXTURE and pin(wrapper)==ORIGINAL_WRAPPER,'exact complete original252 basis')
 new_fixture,fixture_edits=transform(fixture,[(ORIGINAL_NATIVE,profile['native']['sha256'],1),('bytes=11214848,sha256=NATIVE_SHA256','bytes='+str(profile['native']['bytes'])+',sha256=NATIVE_SHA256',1)])
 new_wrapper,wrapper_edits=transform(wrapper,[
  ('whole actual2962 cold build','whole actual3485 cold build',1),
  (ORIGINAL_BINDER,profile['binder']['sha256'],1),(ORIGINAL_NATIVE,profile['native']['sha256'],1),
  ('bytes=11082,sha256=BINDER_SHA','bytes='+str(profile['binder']['bytes'])+',sha256=BINDER_SHA',2),
  ('bytes=11214848,sha256=NATIVE_SHA','bytes='+str(profile['native']['bytes'])+',sha256=NATIVE_SHA',2),
  ('PASS_COMPLETE_TYPED_LEAF_OVERLAP2962_BUILD_BINDING',profile['binding_status'],1)])
 before=functions(fixture);after=functions(new_fixture)
 need(set(before)==set(after),'whole top-level function census retained')
 need(all(before[name]==after[name] for name in before if name!='native'),'all non-native functions byte-for-byte identical')
 a=functions(fixture,True);b=functions(new_fixture,True)
 for name in ('tensor','owner','call','create','storage_pointers','stable_value'):
  need(a[name]==b[name],'whole Owner, original147 factory and pointer observer retained: '+name)
 for marker in (b'child_timeout_seconds=3600',b'free>=20*(1<<30)',b'planned_backward_calls\']==756',b'original876_or_joint35_qualification_granted=False'):
  need(wrapper.count(marker)==new_wrapper.count(marker)>0,'original timeout/population/scope gates retained')
 begin=b'   # BEGIN ORIGINAL COMPLETE CLEANUP';end=b'   # END ORIGINAL COMPLETE CLEANUP'
 need(fixture[fixture.index(begin):fixture.index(end)]==new_fixture[new_fixture.index(begin):new_fixture.index(end)],'whole complete cleanup retained')
 return new_fixture,new_wrapper,{'fixture_edits':fixture_edits,'wrapper_edits':wrapper_edits,'fixture':pin(new_fixture),'wrapper':pin(new_wrapper),'entire_original_fixture_inverse':True,'entire_original_wrapper_inverse':True,'original252_cases':252,'original_backwards':756,'unchanged_factory_opcode':147,'child_timeout_seconds':3600,'disk_floor_bytes':20*(1<<30),'whole_owner_pointer_and_cleanup_preserved':True,'native_executed':False,'Torch_executed':False,'new_image_qualified':False}
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('basis','manifest','profile','output'):parser.add_argument('--'+name,type=Path,required=True)
 parser.add_argument('--profile-sha256',required=True);args=parser.parse_args()
 need(not args.output.exists(),'new independent source root')
 raw=args.profile.read_bytes();need(hashlib.sha256(raw).hexdigest()==args.profile_sha256,'externally fixed whole actual profile')
 profile=json.loads(raw);validate_profile(profile)
 manifest_raw=args.manifest.read_bytes();need(pin(manifest_raw)==ORIGINAL_MANIFEST,'original fifteen-file source manifest')
 manifest=json.loads(manifest_raw);need(manifest['count']==15 and manifest['bytes']==1876297,'entire original source population')
 original={};physical={}
 expected={row['rel'] for row in manifest['files']}
 actual={p.relative_to(args.basis).as_posix() for p in args.basis.rglob('*') if p.is_file()}
 need(actual==expected,'no missing or extra source files')
 for row in manifest['files']:
  path=args.basis/row['rel'];s=path.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,'regular original source')
  data=path.read_bytes();need(pin(data)=={k:row[k] for k in ('bytes','sha256')},'whole original source file')
  need(hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==row['git_blob'],'original Git blob identity')
  need(stat.S_IMODE(s.st_mode)==0o644 and row['mode']=='100644','original source mode')
  physical[row['rel']]=(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink);original[row['rel']]=data
 f,w,report=derive(original['fixture/branch252.py'],original['run_bound.py'],profile)
 derived=dict(original);derived['fixture/branch252.py']=f;derived['run_bound.py']=w
 args.output.mkdir(parents=True)
 for root,files in [('basis2962',original),('source',derived)]:
  for name,data in files.items():
   path=args.output/root/name;path.parent.mkdir(parents=True,exist_ok=True)
   with path.open('xb') as stream:stream.write(data)
   path.chmod(0o644);need(path.read_bytes()==data,'complete output reread')
 for name,data in original.items():
  path=args.basis/name;s=path.lstat()
  need(path.read_bytes()==data and physical[name]==(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink),'all original physical inputs unchanged')
 report.update(status='PASS_SOURCE_ONLY_ORIGINAL252_SUCCESSOR_BINDING_DERIVATION',profile=profile,profile_pin=pin(raw),original_source_manifest=ORIGINAL_MANIFEST,original_files=15,unchanged_source_files=13,complete_old_inverse_files_retained=True,profile_evidence_independently_consumed_here=False)
 for name,data in [('actual-build-profile.json',raw),('original-source-manifest.json',manifest_raw),('source-inverse.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode())]:
  with (args.output/name).open('xb') as stream:stream.write(data)
 print(json.dumps({k:report[k] for k in ('status','fixture','wrapper','original252_cases','original_backwards','native_executed','Torch_executed','new_image_qualified')}))
if __name__=='__main__':main()
