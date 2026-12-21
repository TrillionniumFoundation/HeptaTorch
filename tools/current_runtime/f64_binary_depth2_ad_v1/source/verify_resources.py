"""Compare complete producer objects and recompute the original stack bounds."""
import argparse,hashlib,json,os,stat,struct,sys,types
from pathlib import Path
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('root','baseline-native','output','path-map'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 inputs={}
 relocation=json.loads(a.path_map.read_bytes())
 def relocated(path):return Path(relocation.get(str(path),{}).get("path",str(path)))
 def identity(path):
  path=relocated(path)
  s=path.lstat();assert stat.S_ISREG(s.st_mode) and not path.is_symlink()
  return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
 def read(path):
  path=relocated(path).resolve(strict=True);before=identity(path);raw=path.read_bytes();assert before==identity(path)
  row={'physical':before,**pin(raw)};assert str(path) not in inputs or inputs[str(path)]==row
  inputs[str(path)]=row;return raw
 root=a.root.resolve(strict=True);native=root/'cold-v1/native';read(Path(__file__).resolve())
 build=json.loads(read(native/'build.json'));old_raw=read(a.baseline_native/'build.json')
 assert pin(old_raw)=={'bytes':49863,'sha256':'2b6419c7c7edefa2ae8e96acac448a4885dadbd2300db059f9591406d133552a'}
 old=json.loads(old_raw);source=json.loads(read(root/'materialized-v3/source-report.json'))
 assert build['status']==old['status']=='PASS_NATIVE_BUILD_ONLY'
 assert source['unchanged_complete_units']==29 and source['unchanged_old_functions']==3778
 assert source['limits']==build['limits']==old['limits'] and len(build['limits'])==14
 assert read(root/'cold-inputs-before-v1.json')==read(root/'cold-inputs-after-v1.json')
 cold=json.loads(read(root/'cold-inputs-before-v1.json'));assert len(cold)==37
 for item in cold:
  assert pin(read(Path(item['path'])))=={k:item[k] for k in ('bytes','sha256')}
  restored=relocation[item['path']]
  assert restored['original_physical']==[item['physical'][k] for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')]
  assert identity(Path(item['path']))==restored['restored']['physical']
 ip=root/'materialized-v3/candidate/tools/stack_budget/inspect_stack.py';ir=read(ip)
 assert pin(ir)['sha256']=='71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'
 I=types.ModuleType('original_stack_inspector');exec(compile(ir,str(ip),'exec'),I.__dict__)
 old_units={u['name']:u for u in old['units']};source_units={u['unit']:u for u in source['units']};views=[];rows=[]
 for unit in build['units']:
  n=unit['name'];raw=read(native/(n+'.hepta'));obj=read(native/(n+'.o'))
  before=read(a.baseline_native/(n+'.hepta'));before_obj=read(a.baseline_native/(n+'.o'))
  assert pin(raw)['sha256']==unit['source_sha256']==source_units[n]['sha256']
  assert pin(obj)['sha256']==unit['object_sha256']
  assert pin(before)['sha256']==old_units[n]['source_sha256'] and pin(before_obj)['sha256']==old_units[n]['object_sha256']
  unchanged=n not in ('scan3920v1_03','scan3920v1_18');assert (raw==before)==unchanged and (obj==before_obj)==unchanged
  views.append(I.inspect(raw,obj));off=struct.unpack_from('<Q',obj,40)[0];count=struct.unpack_from('<H',obj,60)[0]
  sections=[struct.unpack_from('<IIQQQQIIQQ',obj,off+i*64) for i in range(count)];rela=[s for s in sections if s[1]==4]
  assert len(rela)==1 and rela[0][9]==24 and rela[0][5]%24==0
  calls=rela[0][5]//24;assert calls==source_units[n]['external_calls']
  rows.append({'name':n,'source':pin(raw),'object':pin(obj),'identical_to_baseline':unchanged,'external_call_relocations':calls})
 assert len(rows)==31 and sum(r['identical_to_baseline'] for r in rows)==29
 stack=I.longest(views);assert {k:v for k,v in stack.items() if k!='per_function_path_bytes'}==build['stack']
 limits=build['limits'];assert stack['maximum_path_bytes']<=limits['stack_path_bytes']
 assert stack['required_stack_bytes']<=limits['stack_bytes'] and stack['reserved_helper_and_startup_bytes']==limits['stack_reserve_bytes']
 assert max(r['object']['bytes'] for r in rows)<=limits['object_bytes']
 calls=sum(r['external_call_relocations'] for r in rows);assert calls==source['external_calls_after']==31951 and calls<=32768
 for path,row in inputs.items():
  assert identity(Path(path))==row['physical'] and pin(Path(path).read_bytes())=={k:row[k] for k in ('bytes','sha256')}
 out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
 report={'status':'PASS_COMPLETE_OBJECT_IDENTITY_AND_RESOURCE_RECOMPUTATION','unchanged_source_and_objects':29,'changed_units':['scan3920v1_03','scan3920v1_18'],'units':rows,'stack':stack,'limits':limits,'external_call_relocations':calls,'external_call_limit':32768,'historical_physical_cold_inputs_unchanged':37,'new_restored_cold_inputs_verified':37,'original_physical_identity_not_transferred':True,'all_inputs_unchanged':True,'inputs':inputs,'native_executed':False,'compiler_executed':False,'Torch_executed':False,'default_promoted':False,'source33_qualified':False,'original35_qualified':False}
 raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
 with (out/'report.json').open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 print(json.dumps({'status':report['status'],'unchanged_source_and_objects':29,'external_call_relocations':calls,'maximum_stack_path':stack['maximum_path_bytes'],'report':pin(raw)},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
