#!/usr/bin/env python3
"""Run fourteen frozen actual-Torch high-axis seed observations with native lifetime and byte replay."""
import argparse,base64,gzip,hashlib,importlib,json,os,stat,sys,types
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--repository',type=Path,required=True);p.add_argument('--client',type=Path,required=True);p.add_argument('--binary',type=Path,required=True);p.add_argument('--expected-image-sha256',required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--diagnostic',action='store_true');a=p.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__,'use unoptimized -I -S -B')
 need(all(x.is_absolute()for x in(a.repository,a.client,a.binary,a.output))and not a.output.exists(),'fresh absolute output')
 watch={}
 def read(path,expected=None):
  st=path.lstat();need(stat.S_ISREG(st.st_mode)and st.st_nlink==1 and not any(x.is_symlink()for x in(path,*path.parents)),'direct regular file')
  raw=path.read_bytes();meta={**pin(raw),'physical':{k:str(getattr(st,k))for k in FIELDS}}
  need(meta['physical']=={k:str(getattr(path.lstat(),k))for k in FIELDS},'stable complete input read')
  if expected:need(pin(raw)==expected,'exact complete input')
  if str(path)in watch:need(meta==watch[str(path)],'input identity unchanged')
  watch[str(path)]=meta;return raw
 package=Path(__file__).absolute().parent;runner=read(Path(__file__).absolute())
 manifest=json.loads(read(package/'REFERENCE.json'));packed=read(package/'torch-reference.json.gz.b64',manifest['compressed'])
 reference_raw=gzip.decompress(base64.b64decode(packed));need(pin(reference_raw)==manifest['reference'],'exact decoded actual Torch reference')
 ref=json.loads(reference_raw);planraw=read(package/'cases.json',manifest['plan']);plan=json.loads(planraw)
 read(package/'torch-reference-capture.json',manifest['capture_report']);read(package/'torch_reference.py',manifest['capture_driver'])
 need(ref['plan']==pin(planraw)and ref['native_results_used']is False and len(ref['cases'])==len(plan['cases'])==14,'actual complete reference population')
 need([x['case']for x in ref['cases']]==plan['cases']and all(x['status']=='PASS'for x in ref['cases']),'fixed cases and actual reference success')
 image=read(a.binary);need(pin(image)['sha256']==a.expected_image_sha256,'caller-pinned native image')
 client={path.name:pin(read(path))for path in sorted((a.client/'heptatorch').glob('*.py'))}
 need(len(client)==13 and {x.name for x in(a.client/'heptatorch').iterdir()}==set(client),'complete thirteen-module client')
 helper_path=a.repository/'tools/current_runtime/rankn_f64_regression_r41_v1/reduce.py'
 helper=read(helper_path,{'bytes':16631,'sha256':'ed51aabf18ba2d40a8c0e25f2f4067b959f4792a5802aba218e29b6ed0e9f200'})
 M=types.ModuleType('frozen_reduce_observer');M.__file__=str(helper_path);exec(compile(helper,str(helper_path),'exec'),M.__dict__)
 original_compare=M.compare
 def compare(observation,label,tensor,expected,rank,gradient=False):
  actual=original_compare(observation,label,tensor,expected,rank,gradient)
  if actual is not None and not gradient:
   strides=expected['strides'];shape=expected['shape']
   geometry=all(actual['strides'][i]==strides[i]for i,n in enumerate(shape)if n>1)
   geometry=geometry and actual['offset_bytes']==expected['offset_elements']*8 and actual['storage_bytes']==expected['storage_bytes']
   observation['comparisons'][-1]['passed']=bool(observation['comparisons'][-1]['passed']and geometry)
   observation['comparisons'][-1]['active_stride_offset_storage_matches']=geometry
  return actual
 M.compare=compare
 sys.path.insert(0,str(a.client));api=importlib.import_module('heptatorch')
 a.output.mkdir(parents=True,exist_ok=False);M.save(a.output/'request.json',{'argv':sys.argv,'image':pin(image),'client':client,'reference':manifest,'runner':pin(runner),'helper':pin(helper),'diagnostic':a.diagnostic,'inputs_before':watch.copy()})
 rows=[]
 for reference in ref['cases']:
  source={**reference['case'],'expected_before':reference['expected_before'],'expected_rounds':reference['expected_rounds']}
  row=M.execute_case(api,a.binary,a.expected_image_sha256,a.output/'cases'/reference['id'],source,source['rank'])
  row['reference_id']=reference['id'];rows.append(row)
  print(json.dumps({'id':reference['id'],'status':row['status'],'native_status':row.get('error',{}).get('native_status'),'rounds':row['observation']['completed_backward_rounds'],'lifetime':row['lifetime']['status'],'wire_replay':row['wire_replay']}),flush=True)
 for path,meta in list(watch.items()):read(Path(path),{k:meta[k]for k in('bytes','sha256')})
 passed=sum(row['status']=='PASS'for row in rows)
 report={'schema':'heptatorch.rankn-seed-axes.native14.r41.v1','status':'PASS'if passed==14 else'FAILURES_PRESERVED','cases':14,'passed':passed,'failed':14-passed,'lifetime_passed':sum(x['lifetime']['status']=='PASS'for x in rows),'wire_replay_passed':sum(x['wire_replay']for x in rows),'image':pin(image),'client':client,'reference':manifest['reference'],'controller':pin(runner),'helper':pin(helper),'complete_actual_torch_population':True,'comparison':'exact original binary64 bytes without tolerance or zero normalization','all_input_bytes_and_nine_fields_unchanged':True,'inputs_after':watch,'native_source_changed_by_controller':False,'torch_executed':False,'diagnostic_image':a.diagnostic,'cold_build_qualification_claimed':False,'deterministic_replay_is_not_an_independent_numerical_oracle':True,'results':[{'id':x['reference_id'],'status':x['status'],'error':x.get('error'),'lifetime':x['lifetime'],'wire_replay':x['wire_replay'],'completed_backward_rounds':x['observation']['completed_backward_rounds'],'failed_comparisons':[v['label']for v in x['observation']['comparisons']if not v['passed']]}for x in rows]}
 M.save(a.output/'report.json',report);print(json.dumps({'status':report['status'],'cases':14,'passed':passed,'report':pin((a.output/'report.json').read_bytes())}),flush=True)
 return 0 if passed==14 else 2
if __name__=='__main__':raise SystemExit(main())
