#!/usr/bin/env python3
"""Independent whole-byte inverse for actual density proof transport; never executes archived programs."""
import argparse,base64,collections,hashlib,json,os,resource,signal,stat,time,zlib
from pathlib import Path
INDEX=(10897,'b4ff61fd633dbd712201b02253ddfc426448f4eb572b42845bd4822f89ef2780')
REPORT=(288146,'cec21c3270c7b1c8ff08b7bb590e55e871f8f112d123c60b2f79363adb900de9')
ROOT=Path('/workspace/library-files/heptatorch-execution-cp175/source/frame-disp8-density-fb49-v1')
FIELDS=('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,w=None):
 assert p.is_absolute() and not any(q.is_symlink() for q in (p,*p.parents))
 with p.open('rb') as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode);b=f.read();z=os.fstat(f.fileno())
 fields=lambda s:[getattr(s,k) for k in FIELDS]
 assert fields(a)==fields(z)==fields(p.lstat()) and len(b)==a.st_size
 if w is not None:assert (len(b),hashlib.sha256(b).hexdigest())==tuple(w)
 return b,{'path':str(p),'nine_fields':fields(a),'mode':stat.S_IMODE(a.st_mode),**pin(b)}
def put(p,b,mode=420):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:assert f.write(b)==len(b)
 os.chmod(p,mode);r,fields=read(p);assert r==b and fields['mode']==mode
 return fields
def b64(s):
 b=base64.b64decode(s,validate=True);assert base64.b64encode(b).decode()==s;return b
def safe_name(s):
 p=Path(s);assert not p.is_absolute() and p.parts and all(x not in ('','.','..') for x in p.parts) and str(p)==s
 return p
def check_complete(raw,report):
 kinds=collections.Counter();units=[];summaries={};sums=collections.Counter();current=[];total_lines=0;authority=None;duplicates=None
 for line in raw.splitlines(keepends=True):
  x=json.loads(line);assert line==(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
  total_lines+=1;k=x['kind'];kinds[k]+=1
  if k=='fixed-authority':
   assert total_lines==1;authority=x
   assert x['image']==report['image'] and x['source']==report['source']
  elif k=='complete-function-census':
   q=x['summary'];key=(q['unit'],q['ordinal']);assert key not in summaries;summaries[key]=q;current.append(q)
   assert x['whole_machine_body_pin']['bytes']==q['bytes'] and x['whole_machine_body_pin']['sha256']==q['machine_sha256']
   assert x['whole_source_body_pin']['bytes']==q['source_bytes'] and x['whole_source_body_pin']['sha256']==q['source_sha256']
   assert type(q['exported']) is bool and len(q['signature'])==3 and all(isinstance(a,list) and all(isinstance(v,str) for v in a) for a in q['signature'])
   p=x['complete_instruction_partition'];b=b64(p['base64']);assert pin(b)=={z:p[z] for z in ('bytes','sha256','git_blob_sha')}
   assert len(b)==q['decoded_instructions'] and all((v&15)>0 and (v>>4)<=4 for v in b)
   starts={};offset=0
   for v in b:starts[offset]=v&15;offset+=v&15
   assert offset==q['bytes']
   sites=x['all_candidate_sites'];assert len(sites)==q['candidate_disp8_sites'] and q['potential_disp8_bytes_saved']==3*len(sites)
   assert [v['offset'] for v in sites]==sorted(set(v['offset'] for v in sites))
   for v in sites:
    r=bytes.fromhex(v['raw_hex']);assert r.hex()==v['raw_hex'] and len(r)==7 and starts.get(v['offset'])==7
    assert r[0]==72 and r[1] in (137,139) and (r[2]&199)==133
    assert v['opcode']==r[1] and v['register']==((r[2]>>3)&7) and v['potential_bytes_saved']==3
    disp=int.from_bytes(r[3:7],'little',signed=True);assert -128<=disp<=127 and disp==v['signed_displacement']
   for a,bv in [('functions',1),('instructions',q['decoded_instructions']),('sites',len(sites)),('function_bytes',q['bytes'])]:sums[a]+=bv
  elif k=='complete-unit-census':
   u=x['unit'];assert current and all(q['unit']==u['name'] for q in current) and u['name'] not in [v['name'] for v in units]
   assert [q['offset'] for q in current]==list(__import__('itertools').accumulate([0]+[q['bytes'] for q in current[:-1]]))
   assert len(current)==u['local_functions'] and u['local_functions']<=u['declarations']<=256
   assert sum(q['bytes'] for q in current)==u['function_bytes']
   assert sum(q['decoded_instructions'] for q in current)==u['decoded_instructions']
   assert sum(q['candidate_disp8_sites'] for q in current)==u['candidate_disp8_sites']
   assert u['potential_disp8_bytes_saved']==3*u['candidate_disp8_sites']
   helper=bytes.fromhex(x['helper_bytes_hex']);assert helper.hex()==x['helper_bytes_hex'] and len(helper)==u['fixed_helper_bytes'] and hashlib.sha256(helper).hexdigest()==u['fixed_helper_sha256']
   assert u['text_bytes']==u['function_bytes']+len(helper);sums['helper_bytes']+=len(helper);sums['text_bytes']+=u['text_bytes'];units.append(u);current=[]
  elif k=='complete-duplicate-census':
   assert not current and duplicates is None;duplicates=x
   assert x['merging_not_proven_or_executed'] is True and x['whole_source_duplicates']==[]
   assert len(x['identical_leaf_machine_and_ABI_groups'])==7
   for group in x['identical_leaf_machine_and_ABI_groups']:
    assert len(group['instances'])>=2
    for q in group['instances']:
     assert summaries[(q['unit'],q['ordinal'])]==q and q['calls']==0 and q['machine_sha256']==group['machine_sha256'] and q['signature']==group['same_typed_signature']
    assert group['naive_duplicate_bytes']==sum(q['bytes'] for q in group['instances'][1:])
  else:raise AssertionError('unexpected proof row')
 assert not current and authority is not None and duplicates is not None and total_lines==4723
 assert dict(kinds)=={'fixed-authority':1,'complete-function-census':4657,'complete-unit-census':64,'complete-duplicate-census':1}
 assert dict(sums)=={'functions':4657,'instructions':2578719,'sites':137508,'function_bytes':16647321,'helper_bytes':196,'text_bytes':16647517}
 assert units==report['all_unit_rows']
 assert report['actual_core_functions']==4627 and report['fixed_support_functions']==30
 assert report['candidate_disp8_sites']==sums['sites'] and report['potential_unrounded_text_bytes_saved']==3*sums['sites']
 assert report['new_compiler_executed'] is False and report['new_objects_or_image_created'] is False and report['compiler_qualified'] is False and report['runtime_qualified'] is False and report['full_SOURCE_admission'] is None
 return {'rows':total_lines,'kinds':dict(kinds),'sums':dict(sums),'potential_bytes_saved':3*sums['sites'],'whole_primary_report_crosscheck':True}
def main():
 a=argparse.ArgumentParser();a.add_argument('--input',type=Path,required=True);a.add_argument('--output',type=Path,required=True);args=a.parse_args()
 assert resource.getrlimit(resource.RLIMIT_CPU)==(60,60) and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912) and os.getpriority(os.PRIO_PROCESS,0)==19
 signal.alarm(90);start=time.monotonic();cpu=time.process_time();args.output.mkdir(parents=True,exist_ok=False)
 ir,ient=read(args.input/'INDEX.json',INDEX);idx=json.loads(ir);assert enc(idx)==ir and idx['schema']=='heptatorch.density-proof.complete-transport.v1'
 rr,rent=read(ROOT/'actual-v4/REPORT.json',REPORT);report=json.loads(rr)
 assert idx['part_bytes']==196608 and idx['logical_files']==4 and idx['unique_body_count']==2 and idx['complete_primary_actual_session']==52365
 assert idx['earlier_actual_failed_sessions']==[53530,44668,71567] and idx['original_programs_executed'] is False and idx['old_failed_statuses_preserved'] is True
 assert idx['full_current_native_delivery']=='ec446fa6492b913c0719b3f36087039b3f3d2ec7'
 bodies={};inputs=[ient,rent];census=None;seen=set();part_count=0
 for bi,body in enumerate(idx['unique_bodies']):
  assert body['body_index']==bi and len(body['parts'])==body['part_count'];chunks=[];offset=0
  for j,p in enumerate(body['parts']):
   expected=f'body-{bi:02d}-part-{j:04d}.json';assert p['name']==expected and expected not in seen;seen.add(expected)
   raw,entity=read(args.input/safe_name(expected));assert pin(raw)==p['encoded'];inputs.append(entity);q=json.loads(raw);assert enc(q)==raw
   assert q['schema']=='heptatorch.density-proof.part.v1' and q['body_sha256']==body['original_bytes']['sha256'] and q['index']==p['index']==j and q['offset']==p['offset']==offset
   chunk=b64(q['base64']);assert pin(chunk)==p['decoded']==q['decoded'] and 0<len(chunk)<=196608
   if j+1<len(body['parts']):assert len(chunk)==196608
   chunks.append(chunk);offset+=len(chunk);part_count+=1
  original=b''.join(chunks);assert pin(original)==body['original_bytes']
  z=zlib.decompressobj(31);decoded=z.decompress(original,25571677);assert z.eof and not z.unconsumed_tail and not z.unused_data and pin(decoded)==body['decoded_bytes'] and decoded.count(b'\n')==body['lines']
  assert original not in bodies.values();bodies[body['original_bytes']['sha256']]=original
  if body['complete_census_content']:
   assert census is None;census=check_complete(decoded,report)
  else:assert body['lines']==1 and json.loads(decoded)['kind']=='fixed-authority'
 assert len(bodies)==2 and part_count==12 and census is not None
 restored=[];expected_names=[f'actual-v{i}/COMPLETE_ALL64_DENSITY.jsonl.gz' for i in range(1,5)]
 assert [r['name'] for r in idx['original_files']]==expected_names
 for row in idx['original_files']:
  raw=bodies[row['sha256']];assert pin(raw)=={k:row[k] for k in ('bytes','sha256','git_blob_sha')}
  original,oldent=read(Path(row['path']));assert original==raw and oldent=={k:v for k,v in row.items() if k!='name'}
  inputs.append(oldent);newent=put(args.output/safe_name(row['name']),raw,row['mode']);restored.append({'name':row['name'],'original':row,'new_identity':newent,'whole_bytes_and_mode_equal':True})
 for r in inputs:assert read(Path(r['path']))[1]==r
 out={'status':'PASS_COMPLETE_DENSITY_TRANSPORT_INVERSE_ONLY','complete_index':pin(ir),'original_primary_report':pin(rr),'all_inputs':inputs,'all_four_originals':restored,'census':census,'all_gzip_CRC_SHA_GitSHA_EOF':True,'actual_failed_sessions_preserved':[53530,44668,71567],'actual_primary_session':52365,'programs_or_models_or_native_executed':False,'compiler_or_SOURCE_qualified':False,'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-start,'limits':{'CPU_seconds':60,'wall_seconds':90,'AS_bytes':536870912,'nice':19}}
 assert out['CPU_seconds']<=60 and out['wall_seconds']<=90
 rp=put(args.output/'REPORT.json',enc(out));signal.alarm(0);print(json.dumps({'status':out['status'],'report':{k:rp[k] for k in ('bytes','sha256','git_blob_sha')},'census':census},sort_keys=True))
if __name__=='__main__':main()
