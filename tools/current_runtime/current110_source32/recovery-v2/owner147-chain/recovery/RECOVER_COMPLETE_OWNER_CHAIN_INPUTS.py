#!/usr/bin/env python3
"""Recover only byte-pinned original Owner chain inputs from complete originals."""
import base64,copy,hashlib,json,resource,signal,sys,time,zlib
from pathlib import Path

def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(v):return{k:v[k]for k in('bytes','sha256')}
def version(s):return dict(device=s.st_dev,inode=s.st_ino,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def strict_zlib(packed,wanted):
 d=zlib.decompressobj();raw=d.decompress(packed,wanted['bytes']+1);assert d.eof and not d.unused_data and not d.unconsumed_tail;raw+=d.flush();assert pin(raw)==wanted;return raw

def main(output):
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
 started=time.monotonic();cpu=time.process_time();r=Path('/tmp/heptatorch-source32-ci-recovery-v2');o=r/'owner-chain-originals';reads=[];transport=[]
 def read(p,wanted):
  a=p.stat();raw=p.read_bytes();b=p.stat();assert version(a)==version(b) and pin(raw)==wanted
  reads.append(dict(path=str(p),**wanted,version=version(a)));return raw
 union134_raw=read(r/'owner134-recovered-v1/union.json',dict(bytes=4894889,sha256='d88a7f347054cc752fa92323960d557cc57266cb5adcc9c4fe6e45797006201d'))
 semantic134=read(r/'original-owner-inputs-v2/OLD_SEMANTIC_d696.hepta',dict(bytes=15727498,sha256='d69640eab3b96bce0aa8ccb3cf5982c297485d90b451de8384590b298fcf4f12'))
 baseline=read(r/'original-owner-inputs-v2/OWNER_BASELINE.original.hepta',dict(bytes=15614669,sha256='b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a'))
 relation132=json.loads(read(o/'relation132.json',dict(bytes=126155,sha256='ba1c7cae4a8b2cdc433a12247f85380533cbe9b094d1522b4ca771b977c87b91')))
 relation134=json.loads(read(o/'relation134.json',dict(bytes=132689,sha256='58552697cb447695f07f3b00ff00a24d045cb608072efea4b7265f9988165188')))
 delta=json.loads(read(r/'owner134-recovered-v1/delta.json',dict(bytes=40548158,sha256='84091cbb462e44ddcb5a9974e62ae7c3c099f10d1e0c0f9b557edd1c0006809b')))
 encoded=read(r/'COMPLETE_CURRENT_STATIC_CONSTRUCTION.git09ac4c6f.zlib.base64',dict(bytes=1610469,sha256='b7998710894e049d50bb25d198d841ca3c8e06a6f52fd45d90bde6451894d6a9'))
 packed=base64.b64decode(encoded,validate=False);assert pin(packed)==dict(bytes=1207850,sha256='ab0a732ec6bce20b334c80537fb1587f4ff35c7901156f919780db8cfb6d976c')
 position=json.loads(strict_zlib(packed,dict(bytes=7223139,sha256='59639eedd2e441852ae4a4d6d49db2b61a12857ef9c8f42e075e2275572a441c')))
 originals={}
 for name,wanted in(
  ('owner130.actual.json',dict(bytes=606827,sha256='4c6b54291e2bec1932e7ba70ba8ae786d1f48e9a21d5830d2dd2332daffeed7f')),
  ('difference130.actual.json',dict(bytes=116543,sha256='d699ae779c34e7c49034858faef3fb345236d985ab69d0c1680a2965c66c3879')),
  ('owner70.actual.json',dict(bytes=438016,sha256='a799e096a4b8fbbe1b7b00f51ed518bf2bc722474865493f89b9206df2d8b44e'))):
  envelope=read(o/name,wanted);j=json.loads(envelope);packed=base64.b64decode(j['complete_original_bytes_base64'],validate=True);assert pin(packed)==ident(j['original']);raw=strict_zlib(packed,ident(j['decoded']));originals[name]=raw;transport.append(dict(source=str(o/name),envelope=pin(envelope),compressed=pin(packed),decoded=pin(raw),single_complete_original_stream=True))
 union134=json.loads(union134_raw);union130=copy.deepcopy(union134)
 removed_keys=('all_previous130_function_prefixes_retained','all_previous132_function_prefixes_retained','copy_phase64_complete_physical_binding','copy_phase64_previous_smallint_union','smallint_complete_physical_binding','smallint_previous_current130_union')
 metadata_removed={k:union130.pop(k)for k in removed_keys};source_rows={**relation134['exact_two_additional_source_rows'],**relation132['exact_two_additional_source_rows']};assert sorted(source_rows)==['hardswish_inplace_phase64_r46_v1','rankn_to_copy_command','rankn_typed_classify_common_tensor','rankn_typed_classify_layout']
 removed_functions={n:union130['functions'].pop(n)for n in sorted(source_rows)};assert removed_functions==source_rows and len(union130['functions'])==130
 union130['owner_function_rows']=130;union130['current_semantic']=dict(bytes=15728856,sha256='901c73a26cd66327b16b2ca4f32d5ae9879d3f28e977ae5eb28c782777e75998');union130_raw=enc(union130)
 assert pin(union130_raw)==dict(bytes=4818497,sha256='4e0d8a46df1a40740c6559a3cfd10afd36eaff06434f4aeec4589c3fafd8779a')
 restored=copy.deepcopy(union130);restored.update(metadata_removed);restored['functions'].update(removed_functions);restored['owner_function_rows']=134;restored['current_semantic']=union134['current_semantic'];assert enc(restored)==union134_raw
 semantic130=semantic134;four_steps=[]
 for name,row in sorted(source_rows.items()):
  before,after=(row[k]['text'].encode()for k in('before','after'));assert pin(before)==ident(row['before']) and pin(after)==ident(row['after']) and semantic130.count(after)==1
  nxt=semantic130.replace(after,before,1);four_steps.append(dict(function=name,old=pin(semantic130),new=pin(nxt),before=pin(before),after=pin(after)));semantic130=nxt
 assert pin(semantic130)==union130['current_semantic'];replay=semantic130
 for name,row in sorted(source_rows.items(),reverse=True):
  before,after=(row[k]['text'].encode()for k in('before','after'));assert replay.count(before)==1;replay=replay.replace(before,after,1)
 assert replay==semantic134
 union70=position['complete70_plus5_union'];union70_raw=enc(union70);assert pin(union70_raw)==dict(bytes=2868798,sha256='aefd490a7ece665a32a89d56ad0771e4adf98ca902de5c8dcd44ae79c991a855')
 positioned=delta['complete_prior70_positioned_inverse'];assert len(positioned['steps'])==75 and positioned['whole_before']==pin(baseline)
 semantic70=baseline
 for step in reversed(positioned['steps']):
  assert pin(semantic70)==step['after'];at=step['offset'];name=step['name']
  if step['kind']=='helper':
   raw=union70['new_helpers'][name]['text'].encode();assert pin(raw)==step['removed'];semantic70=semantic70[:at]+raw+semantic70[at:]
  else:
   assert step['kind']=='function';a,b=(union70['functions'][name][k]['text'].encode()for k in('before','after'));assert pin(a)==step['inserted'] and pin(b)==step['removed'] and semantic70[at:at+len(a)]==a;semantic70=semantic70[:at]+b+semantic70[at+len(a):]
  assert pin(semantic70)==step['before']
 assert pin(semantic70)==dict(bytes=15708918,sha256='d259a9809f0d54988447bddcc6201d174a8b9d59226eda97e713bcf59051557c')
 replay=semantic70
 for step in positioned['steps']:
  assert pin(replay)==step['before'];at=step['offset'];name=step['name']
  if step['kind']=='helper':
   raw=union70['new_helpers'][name]['text'].encode();assert replay[at:at+len(raw)]==raw;replay=replay[:at]+replay[at+len(raw):]
  else:
   a,b=(union70['functions'][name][k]['text'].encode()for k in('before','after'));assert replay[at:at+len(b)]==b;replay=replay[:at]+a+replay[at+len(b):]
  assert pin(replay)==step['after']
 assert replay==baseline
 outputs={'OWNER130_UNION.original.json':union130_raw,'SEMANTIC130.original.hepta':semantic130,'OWNER70_UNION.original.json':union70_raw,'SEMANTIC70.original.hepta':semantic70,'OWNER130_RETURNED.original.json':originals['owner130.actual.json'],'OWNER130_DIFFERENCE.original.json':originals['difference130.actual.json'],'OWNER70_RETURNED.original.json':originals['owner70.actual.json']}
 for row in reads:
  p=Path(row['path']);assert version(p.stat())==row['version'] and pin(p.read_bytes())==ident(row)
 report=dict(schema='heptatorch.current110.complete-original-owner-chain-input-recovery.v1',status='PASS_BYTE_EXACT_ORIGINAL_INPUT_RECOVERY_ONLY',inputs=reads,whole_read_count=len(reads)*2,original_transports=transport,complete134_to130_source_inverse=four_steps,complete75_positioned_forward_inverse=positioned,complete_union130_metadata_inverse=dict(removed_keys=metadata_removed,removed_function_rows=removed_functions,full_reverse_to134=True),outputs={n:pin(raw)for n,raw in outputs.items()},all_original_bytes_match_fixed_historical_pins=True,whole_input_versions_and_bytes_reread_equal=True,model_executed=False,full_SOURCE_admission=None,original32_admission=None,budget=dict(cpu_seconds=60,alarm_seconds=90,address_space_bytes=2147483648),elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu)
 out=Path(output);assert not out.exists();out.mkdir()
 for name,raw in outputs.items():
  with(out/name).open('xb')as f:f.write(raw)
 with(out/'REPORT.json').open('xb')as f:f.write(enc(report))
 print(json.dumps(dict(status=report['status'],report=pin(enc(report)),outputs=len(outputs),input_count=len(reads),elapsed_seconds=report['elapsed_seconds'],cpu_seconds=report['cpu_seconds'])))
if __name__=='__main__':main(sys.argv[1])
