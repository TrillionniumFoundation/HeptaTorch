"""Local lossless validation of complete real native bytes and capture data binding.

This performs no H I/O, process launch, capture, oracle, or contract admission.
The existing H PHASE_BINDER remains responsible for its complete eight reads.
"""
from pathlib import Path
import copy, hashlib, json

ROOT=Path('/workspace/scratch/d5c0a953b5f8/type54-phase-review-v1')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1'
def need(v,m):
 if not v: raise ValueError(m)
def pin(b): return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def gitsha(b): return hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()
def enc(v): return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def parse(b):
 def pairs(rows):
  d={}
  for k,v in rows:
   need(k not in d,'duplicate JSON key'); d[k]=v
  return d
 return json.loads(b.decode('utf-8','strict'),object_pairs_hook=pairs,parse_constant=lambda v:(_ for _ in ()).throw(ValueError('nonfinite '+v)))

helper=(ROOT/'capture-prepared-v1/BIND_CAPTURE_FROM_ACTUAL_NATIVE.py').read_bytes()
need(pin(helper)=={'bytes':9098,'sha256':'b448928b5d2cb7a7eff65318bff3d9569c3079539b1038b583c4d68b02ad1411'},'fixed reviewed pure helper')
N={}; exec(compile(helper,'BIND_CAPTURE_FROM_ACTUAL_NATIVE.py','exec'),N)
report_raw=(ROOT/'native-actual-report/REPORT.json').read_bytes()
report_row={'path':H+'/puretype-r54-observation-v1/actual/report.json','bytes':3001806,'sha256':'febcd326fd57313275ff0c49fa332691bc49ba7322e7b16e9c6a98181f0efa1a'}
need(pin(report_raw)=={k:report_row[k] for k in ('bytes','sha256')},'complete actual native report')
need(gitsha(report_raw)=='cb5160373c7e772b1cf19c07d44922b0a342a70b','complete report Git identity')
small=parse((ROOT/'native-actual-report/SMALL_ORIGINALS.json').read_bytes())
need(len(small['files'])==5,'all five complete original small files')
known={
 'process/terminal.json':('955409771ada6cd210eb0ccc9b16d8f9af2c8501',1516,'3660526114824e29a41184831b240c63f803995f354bd7c2548b91cf09defcaa'),
 'suite-summary.json':('3cd3298eb1777ff3d2c8c0c7752e59c96428c9d2',2525,'9551565989cc94c5b71f118b91881ee6f9b04e5603a85d49e3fc70b1053a122a'),
 'process/runner.stdout':('750cc890fff619a087007d5c3bbed89030322188',1183,'bec082e3d066ef5a1a7154d7052a7e11e0f295a6d0099db92f183123e1dfd327'),
 'process/runner.stderr':('e69de29bb2d1d6434b8b29ae775ad8c2e48c5391',0,'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'),
 'process/request.json':('1ee30e56ce49eb47ea55e808522ee7002a72c30c',722,'3275d2687e9af868ae13b15a38dcb4a9dcb3bed6f812d8b78f6a955005617de8')}
native_root=H+'/puretype-r54-observation-v1'; byname={}
for entry in small['files']:
 r=entry['row']; name=r['name']; b=entry['whole_utf8'].encode('utf-8')
 need(name in known and name not in byname,'complete unique small file')
 g,size,sha=known[name]
 need(r['path']==native_root+'/'+name and r['sha']==g and pin(b)=={'bytes':size,'sha256':sha} and gitsha(b)==g,'whole small file identity')
 byname[name]={'row':{k:r[k] for k in ('path','bytes','sha256')},'raw':b}
records={'report':{'row':report_row,'raw':report_raw},'terminal':byname['process/terminal.json'],'summary':byname['suite-summary.json']}
template_root=ROOT/'inputs/puretype-bind-controls-v1'
request=(template_root/'BIND_CAPTURE_REQUEST.unbound.json').read_bytes()
launch=(template_root/'BIND_CAPTURE_LAUNCH.unbound.json').read_bytes()
outputs=N['derive'](records,request,launch)
need(set(outputs)=={'BIND_CAPTURE_REQUEST.ready.json','BIND_CAPTURE_LAUNCH.ready.json','BIND_CAPTURE_REQUEST_READY_WHOLE_INVERSE.json','BIND_CAPTURE_LAUNCH_READY_WHOLE_INVERSE.json','CAPTURE_RUNNER_BINDING_PROOF.json'},'five exact derived files')
for name in ('REQUEST','LAUNCH'):
 before=request if name=='REQUEST' else launch
 after=outputs['BIND_CAPTURE_'+name+'.ready.json']
 inverse=parse(outputs['BIND_CAPTURE_'+name+'_READY_WHOLE_INVERSE.json'])
 need(inverse['before']['whole_utf8'].encode()==before and inverse['after']['whole_utf8'].encode()==after,'whole inverse endpoints')
 forward,reverse=parse(before),parse(after)
 for edit in inverse['edits']:
  f,r=forward,reverse
  for k in edit['path'][:-1]: f,r=f[k],r[k]
  k=edit['path'][-1]; need(f[k]==edit['before'] and r[k]==edit['after'],'full forward/reverse data leaf')
  f[k],r[k]=copy.deepcopy(edit['after']),copy.deepcopy(edit['before'])
 need(enc(forward)==after and enc(reverse)==before,'complete independent data inverse replay')
 need(len(inverse['edits'])==(5 if name=='REQUEST' else 1),'only original actual-row binding edits')
terminal=parse(records['terminal']['raw']); summary=parse(records['summary']['raw']); report=parse(report_raw)
for s in ('stdout','stderr'):
 need(pin(byname['process/runner.'+s]['raw'])=={'bytes':terminal[s+'_bytes'],'sha256':terminal[s+'_sha256']},'entire actual stream custody')
need(summary['process']==terminal and summary['report']==pin(report_raw),'whole actual report/summary/terminal relation')
stats={'integer_count':0,'integers_above_2_pow_53':0,'maximum_absolute_integer':0}
def walk(x):
 if type(x) is int:
  stats['integer_count']+=1; stats['integers_above_2_pow_53']+=int(abs(x)>2**53); stats['maximum_absolute_integer']=max(stats['maximum_absolute_integer'],abs(x))
 elif type(x) is list:
  for v in x: walk(v)
 elif type(x) is dict:
  for v in x.values(): walk(v)
for v in (report,terminal,summary): walk(v)
verification={
 'schema':'r54.c8fd.puretype.actual-native-capture-data-binding-verification.v1',
 'status':'PASS_COMPLETE_ACTUAL_NATIVE_BYTES_AND_CAPTURE_RUNNER_DATA_BINDING_ONLY',
 'actual_report':report_row,'report_Git_blob':gitsha(report_raw),'actual_record_rows':{k:v['row'] for k,v in records.items()},
 'all_three_records_strict_UTF8_and_duplicate_key_checked':True,'lossless_integer_statistics':stats,
 'whole_python_canonical_report_roundtrip_equal':enc(report)==report_raw,
 'whole_python_canonical_terminal_roundtrip_equal':enc(terminal)==records['terminal']['raw'],
 'whole_python_canonical_summary_roundtrip_equal':enc(summary)==records['summary']['raw'],
 'both_full_streams_match_original_terminal':True,'complete_summary_process_equals_terminal':True,
 'original_populations':{k:report[k] for k in ('matrix_observations','family_controls','frames','complete_Owner_endpoints','repeated_semantics','protocol_boundaries','frame_boundaries','foreign_interleaved_refusals')},
 'current_source':report['source'],'current_native':report['native'],'functions':report['functions'],
 'request_metadata_inverse_steps':5,'launch_metadata_inverse_steps':1,
 'same_original_H_phase_binder_still_required':True,'reference_zip_read_locally':False,
 'local_H_process_started':False,'new_native_execution':False,'new_capture_execution':False,
 'full_contract_qualification':None,'registry_modified':False}
out=ROOT/'ready-capture-v1'; out.mkdir(exist_ok=False); rows=[]
for name,b in sorted({**outputs,'ACTUAL_NATIVE_DATA_VERIFICATION.json':enc(verification)}.items()):
 with (out/name).open('xb') as f: f.write(b)
 need((out/name).read_bytes()==b,'complete local output reread')
 rows.append({'name':name,**pin(b),'git_blob':gitsha(b)})
print(json.dumps({'status':verification['status'],'files':rows,'lossless_integer_statistics':stats},sort_keys=True))
