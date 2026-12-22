#!/usr/bin/env python3
"""Verify fixed saved union evidence; no compiler, HIA process or Torch is started."""
import argparse,copy,hashlib,importlib.util,json,os,re,stat,struct,subprocess,sys,time,traceback
from pathlib import Path,PurePosixPath
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def need(ok,message):
 if not ok:raise AssertionError(message)
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),str(p))
 return {k:str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')}
def filepin(p):
 h=hashlib.sha256();size=0
 with p.open('rb')as f:
  while True:
   b=f.read(1048576)
   if not b:break
   size+=len(b);h.update(b)
 return {'bytes':size,'sha256':h.hexdigest()}
def save(p,v):
 b=v if isinstance(v,bytes)else enc(v);p.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'short write');f.flush();os.fsync(f.fileno())
 p.chmod(0o600)
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--config',type=Path,default=Path(__file__).with_name('config.json'));a.add_argument('--manifest',type=Path);a.add_argument('--restored-root',type=Path);a.add_argument('--output',type=Path,required=True);args=a.parse_args()
 out=args.output.resolve();out.mkdir(mode=0o700,parents=True,exist_ok=False);started=time.monotonic();seen={};steps=[]
 c_raw=args.config.read_bytes();C=json.loads(c_raw);need(pin(Path(__file__).read_bytes())==C['reader'],'reader identity')
 save(out/'reader.py',Path(__file__).read_bytes());save(out/'config.json',c_raw)
 manifest_path=args.manifest or Path(C['manifest']['path']);need(filepin(manifest_path)=={k:C['manifest'][k]for k in('bytes','sha256')},'full manifest identity')
 manifest=json.loads(manifest_path.read_bytes());need(manifest['file_count']==len(manifest['files'])==C['manifest_files'],'manifest population')
 need(sum(r['bytes']for r in manifest['files'])==manifest['total_file_bytes']==C['manifest_file_bytes'],'manifest byte count')
 rows={r['source']:r for r in manifest['files']};need(len(rows)==len(manifest['files']),'unique source inventory')
 def mapped(path):
  path=str(path)
  if args.restored_root is None:return Path(path)
  if path in rows:return args.restored_root/rows[path]['path']
  for t in sorted(manifest['trees'],key=lambda t:len(t['path']),reverse=True):
   try:rel=Path(path).relative_to(t['path']);return args.restored_root/t['label']/rel
   except ValueError:pass
  raise AssertionError('unmapped original directory '+path)
 def observe(p,want=None):
  p=Path(p);ph=physical(p);b=p.read_bytes();need(physical(p)==ph,'changed read '+str(p));q=pin(b)
  if want is not None:need(q=={k:want[k]for k in('bytes','sha256')},'bytes '+str(p))
  rec={**q,'current9':ph}
  if str(p)in seen:need(seen[str(p)]==rec,'changed input '+str(p))
  else:seen[str(p)]=rec
  return b
 def read(path,want=None):
  row=rows.get(str(path));need(row is not None,'file outside fixed inventory '+str(path))
  if want is not None:need({k:row[k]for k in('bytes','sha256')}=={k:want[k]for k in('bytes','sha256')},'config/inventory identity')
  return observe(mapped(path),row)
 def record(path,want=None):return json.loads(read(path,want))
 def step(name,argv):
  d=out/'steps'/name;d.mkdir(mode=0o700,parents=True,exist_ok=False)
  req={'argv':[sys.executable,'-I','-S','-B']+[str(x)for x in argv],'cwd':str(d),'env':{'PATH':'','PYTHONDONTWRITEBYTECODE':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'},'timeout_seconds':360};save(d/'request.json',req)
  t=time.monotonic();p=subprocess.Popen(req['argv'],cwd=d,env=req['env'],stdout=subprocess.PIPE,stderr=subprocess.PIPE);save(d/'started.json',{'pid':p.pid,'started_unix_ns':str(time.time_ns())});timed=False
  try:stdout,stderr=p.communicate(timeout=360)
  except subprocess.TimeoutExpired:p.kill();stdout,stderr=p.communicate();timed=True
  save(d/'stdout.bin',stdout);save(d/'stderr.bin',stderr)
  result={'name':name,'exit_code':p.returncode,'timed_out':timed,'stdout_EOF':True,'stderr_EOF':True,'stdout':pin(stdout),'stderr':pin(stderr),'seconds':time.monotonic()-t};save(d/'terminal.json',result);steps.append(result)
  need(p.returncode==0 and not timed and not stderr,'saved reader subprocess '+name);return stdout
 try:
  for i,row in enumerate(manifest['files'],1):
   rel=PurePosixPath(row['path']);need(not rel.is_absolute()and '..'not in rel.parts and str(rel)==row['path'],'manifest path')
   p=mapped(row['source']);ph=physical(p);need(filepin(p)=={k:row[k]for k in('bytes','sha256')}and physical(p)==ph,'complete scientific file '+str(p))
   need(stat.S_IMODE(int(ph['st_mode']))==row['mode'],'preserved file mode')
   seen[str(p)]={**{k:row[k]for k in('bytes','sha256')},'current9':ph}
   if i%50000==0:print(json.dumps({'phase':'full_inventory','files':i}),flush=True)
  for job in C['jobs']:
   s=job['status'];need(s['job_id']==job['job_id']and s['state']=='succeeded'and s['exit_code']==0 and s['output_complete']and s['output_durable']and not s['timed_out']and not s['cancelled'],'recorded authoritative status')
  frontend=record(C['frontend']['report']['path'],C['frontend']['report']);fr=Path(C['frontend']['root']);opcodes=record(fr/'inverse-opcodes.json')
  need(frontend['ref']==C['scope']['main_client_ref']and len(frontend['modules'])==13,'current 13-module frontend')
  main_count=0
  for row in frontend['main_module_comparison']:
   n=row['name'];new=read(fr/'client/heptatorch'/n,row['candidate'])
   if row['kind']=='added':need(n=='_grad_mode.py'and row['main']is None,'only explicit added module');continue
   main_count+=1;old=read(fr/'main556/bindings/python/heptatorch'/n,row['main']);inv=read(fr/'inverse-to-main556/bindings/python/heptatorch'/n,row['main'])
   need(old==inv and hashlib.sha1(b'blob '+str(len(old)).encode()+b'\0'+old).hexdigest()==row['main_git_blob'],'main full inverse/Git blob')
   lines=new.splitlines(keepends=True)
   for edit in reversed(opcodes.get(n,[])):
    j1,j2=edit['new_lines'];need(b''.join(lines[j1:j2])==edit['new_bytes'].encode(),'frontend patch new hunk');lines[j1:j2]=edit['old_bytes'].encode().splitlines(keepends=True)
   need(b''.join(lines)==old,'frontend complete opcode inverse')
  need(main_count==12,'historical main 12 modules')
  nn=read(fr/'client/heptatorch/nn.py');old_nn=read(fr/'main556/bindings/python/heptatorch/nn.py')
  need(len(old_nn)==62081 and nn[:len(old_nn)]==old_nn and pin(nn[len(old_nn):])==frontend['nn_append'],'checkpoint nn prefix and GELU append')
  source_reviews=[]
  for x in C['source_reviews']:
   r=Path(x['root']);sr=record(r/'report.json');need(sr['status']=='PASS_EXACT_SOURCE_INVERSE_TWO_COLD_AND_SCOPED_WRITE_REVIEW','source review report')
   parent=r/'parent/tools/current_runtime/source';current=r/'current/tools/current_runtime/source';inverse=r/'inverse/tools/current_runtime/source'
   builder=read(r/'current/tools/current_runtime/build.py');need(pin(builder)['sha256']=='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46','frozen source parser')
   ns={'__name__':'saved_source_reader','__file__':str(mapped(r/'current/tools/current_runtime/build.py'))};exec(compile(builder,ns['__file__'],'exec'),ns)
   old=read(parent/'runtime.hepta',sr['parent_runtime']);new=read(current/'runtime.hepta',sr['current_runtime']);p=ns['parse_source'](old)['definitions'];q=ns['parse_source'](new)['definitions']
   changed=sorted(n for n in p if q[n]!=p[n]);added=sorted(set(q)-set(p))
   need(len(p)==x['parent_functions']and len(q)==x['current_functions']and len(changed)==x['changed']and len(added)==x['added']and changed==sr['changed_functions']and added==sr['added_functions']and not(set(p)-set(q)),'exact whole-function population')
   restored=new.split(b'\n',1)[0]+b'\n'+b''.join(p[n]if n in changed else q[n]for n in q if n not in added)
   need(restored==old==read(inverse/'runtime.hepta'),'whole runtime inverse')
   pm=record(parent/'manifest.json');cm=record(current/'manifest.json');need(read(parent/'manifest.json')==read(inverse/'manifest.json'),'whole manifest inverse')
   for unit in sr['unit_inverse']:
    a_raw=read(parent/unit['path'],unit['parent']);b_raw=read(current/unit['path'],unit['current']);back=read(inverse/unit['path'],unit['inverse'])
    pd=ns['parse_source'](a_raw,unit=True)['definitions'];qd=ns['parse_source'](b_raw,unit=True)['definitions'];prefix=a_raw[:a_raw.index(next(iter(pd.values())))]
    need(prefix+b''.join(pd[n]if n in changed else qd[n]for n in qd if n in pd)==a_raw==back,'complete unit inverse '+unit['name'])
   def primitives(d):return [(name,line.strip())for name,b in d.items()for line in b.splitlines()if re.match(rb'\s*[^\n=]+=\s*(?:buffer|memory)\.',line)]
   pp=primitives(p);qq=primitives(q);need(len(pp)==x['old_primitives']and len(qq)==x['new_primitives']and set(pp)<=set(qq),'unchanged direct primitive sites')
   extra=[z for z in qq if z not in set(pp)]
   if x['name']=='resize':need(len(extra)==1 and extra[0][0]=='runtime_resize_inplace_command_v1'and b'buffer.len'in extra[0][1],'resize only direct length primitive')
   else:need(not extra,'GELU introduces no direct memory primitive')
   cold=record(r/'cold-pair.json');first=Path(x['cold_first']);second=Path(x['cold_second']);b1=record(first/'build.json');b2=record(second/'build.json')
   need(b1['units']==b2['units']and b1['limits']==b2['limits']==ns['LIMITS']and len(ns['LIMITS'])==14,'exact cold units/limits')
   for b in(b1,b2):
    need(b['status']=='PASS_NATIVE_BUILD_ONLY'and b['objects_reused']==0 and b['all_inputs_unchanged']and len(b['units'])==33 and len(b['processes'])==34,'cold build population')
    need(all(t['started']and t['exit_code']==0 and t['stdout_EOF']and t['stderr_EOF']and t['stderr_bytes']==0 for t in b['processes']),'cold process terminals')
   for item in cold['items']:need(read(first/item['relative_path'],item)==read(second/item['relative_path'],item),'all cold object/link/product bytes')
   source_reviews.append({'name':x['name'],'changed':len(changed),'added':len(added),'parent_functions':len(p),'current_functions':len(q),'units':len(cm['units']),'cold_objects':33,'cold_processes':34,'full_inverse':True,'generic_global_address_proof':False})
  census=record(C['census']['report']['path'],C['census']['report']);counts={}
  for label,bdir in C['census']['builds'].items():
   bdir=Path(bdir);build=record(bdir/'build.json');external=0;unit_records=[]
   for u in build['units']:
    raw=read(bdir/(u['name']+'.o'),{'bytes':u['object_bytes'],'sha256':u['object_sha256']})
    need(raw[:6]==b'\x7fELF\x02\x01','ELF64 LE');shoff=struct.unpack_from('<Q',raw,40)[0];entsize,num=struct.unpack_from('<HH',raw,58);need(entsize==64 and shoff+num*entsize<=len(raw),'section extent')
    sections=[struct.unpack_from('<IIQQQQIIQQ',raw,shoff+i*entsize)for i in range(num)];alln=extn=0;types={}
    for s in sections:
     if s[1]not in(4,9):continue
     need(s[6]<len(sections),'symbol section index');sy=sections[s[6]];need(sy[1]in(2,11)and sy[9]==24 and sy[4]+sy[5]<=len(raw),'symbol section')
     stepbytes=24 if s[1]==4 else 16;need(s[9]==stepbytes and s[5]%stepbytes==0 and s[4]+s[5]<=len(raw),'relocation extent')
     for pos in range(s[4],s[4]+s[5],stepbytes):
      info=struct.unpack_from('<Q',raw,pos+8)[0];idx=info>>32;rtype=info&0xffffffff;need((idx+1)*24<=sy[5],'symbol bound');shndx=struct.unpack_from('<H',raw,sy[4]+idx*24+6)[0];alln+=1;types[str(rtype)]=types.get(str(rtype),0)+1
      if idx!=0 and shndx==0:extn+=1
    external+=extn;unit_records.append({'name':u['name'],'relocations':alln,'undefined_symbol_relocations':extn,'types':types})
   need(unit_records==census['builds'][label]['units']and external==C['census']['expected'][label],'actual ELF census exact');counts[label]=external
  need(counts['resize_gelu_union']-counts['parent']==C['census']['external_delta']==45,'ELF delta')
  observer_rows=[]
  for g in C['groups']:
   for k in('profile','run','compare','observer','plan'):read(g[k],g[k+'_pin'])
   read(Path(g['reference'])/'case-results.json',g['reference_case_results_pin']);original=record(g['profile'],g['profile_pin']);profile=copy.deepcopy(original)
   need(profile['modules']==frontend['modules']and profile['products']==C['products'],'same image and all13 modules');profile['bindings']=str(mapped(original['bindings']))
   for product in profile['products'].values():read(product['path'],product);product['path']=str(mapped(product['path']))
   inverse=copy.deepcopy(profile);inverse['bindings']=original['bindings']
   for k in inverse['products']:inverse['products'][k]['path']=original['products'][k]['path']
   need(enc(inverse)==read(g['profile']),'only explicit profile relocation')
   dest=out/'observers'/g['name'];dest.mkdir(parents=True,exist_ok=False);profile_path=dest/'profile.json';save(profile_path,profile)
   step(g['name']+'-saved-replay',[mapped(g['run']),'--profile',profile_path,'--plan',mapped(g['plan']),'--observer',mapped(g['observer']),'--replay',mapped(g['native_output']),'--output',dest/'replayed'])
   replay=json.loads(observe(dest/'replayed/report.json'));need(replay['cases']==replay['sessions']==g['cases']and replay['frames']==g['expected_prior_frames']and replay['all_sessions_clean']and replay['all_inputs_unchanged']and not replay['native_executed']and not replay['body_failure_cases'],'saved frozen observer result')
   need(observe(dest/'replayed/case-results.json')==read(Path(g['native_output'])/'case-results.json'),'complete saved observation replay bytes')
   step(g['name']+'-saved-compare',[mapped(g['compare']),'--reference',mapped(g['reference']),'--native',dest/'replayed','--plan',mapped(g['plan']),'--output',dest/'comparison'])
   comparison=json.loads(observe(dest/'comparison/report.json'));need(comparison['cases']==comparison['passed']==g['cases']and comparison['compared_fields']==g['expected_prior_compared_fields']and not comparison['failed_ids']and comparison['all_inputs_unchanged'],'frozen strict comparison')
   observer_rows.append({'group':g['name'],'cases':g['cases'],'frames':replay['frames'],'compared_fields':comparison['compared_fields']})
  wire_rows=[]
  for w in C['wire_groups']:
   wr=Path(w['root']);old_manifest=record(w['origin_manifest']['path'],w['origin_manifest']);by_source={r['source']:r for r in old_manifest['files']}
   def origin(logical):
    row=by_source[str(logical)];return read(Path(w['restored_root'])/'records'/row['path'],row)
   original_manifest=json.loads(origin(Path(w['group']['origin'])/'scientific-manifest.json'));original_rows={r['source']:r for r in original_manifest['files']}
   plan=record(wr/'frozen-original-session-plan.json');report=record(w['report']['path'],w['report']);need(report['status']=='PASS_EXACT_FROZEN_NATIVE_WIRE'and report['sessions']==w['group']['sessions']and not report['failed_sessions'],'saved wire report')
   tasks=plan['sessions'];need(plan['total_sessions']==len(tasks)==w['group']['sessions']and plan['total_frames']==w['group']['frames'],'original wire population');total=0
   for t in tasks:
    folder=wr/'sessions'/('%04d'%t['index']);base=t['transport_source'].rsplit('/',1)[0];origfolder=Path(w['group']['origin'])/'sessions'/('%04d'%t['index'])
    q=read(folder/'requests.frames.bin');r=read(folder/'responses.frames.bin');events=read(folder/'expected-frames.jsonl')
    need(q==origin(origfolder/'requests.frames.bin')and r==origin(origfolder/'responses.frames.bin')and events==origin(origfolder/'frames.jsonl'),'entire original/new wire bytes')
    need(pin(q)=={k:original_rows[base+'/requests.frames.bin'][k]for k in('bytes','sha256')}and pin(r)=={k:original_rows[base+'/responses.frames.bin'][k]for k in('bytes','sha256')},'original scientific trace identity')
    records=[json.loads(line)for line in events.splitlines()];need(len(records)==t['frames'],'frame population');qi=ri=0
    for i,e in enumerate(records,1):
     need(e['frame']==i,'frame sequence');qm,qn=struct.unpack_from('<8sQ',q,qi);rm,rn=struct.unpack_from('<8sQ',r,ri);need(qm==b'HTOWNR01'and rm==b'HTOWNS01'and qn>0 and rn>=32,'wire envelope')
     qb=q[qi:qi+16+qn];rb=r[ri:ri+16+rn];need(len(qb)==16+qn and len(rb)==16+rn and pin(qb)==e['request']and pin(rb)==e['response'],'complete frame identity');qi+=len(qb);ri+=len(rb)
    need(qi==len(q)and ri==len(r),'no omitted wire bytes')
    terminal=record(folder/'terminal.json');need(terminal['status']=='PASS_EXACT_COMPLETE_NATIVE_SESSION'and terminal['exit_code']==0 and not terminal['timed_out']and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['process_stopped']and not read(folder/'stderr.bin'),'wire terminal');total+=len(records)
   need(total==w['group']['frames'],'wire frame total');wire_rows.append({'group':w['name'],'sessions':len(tasks),'frames':total})
  cr=Path(C['checkpoint']['root']);saved=record(C['checkpoint']['report']['path'],C['checkpoint']['report']);actual=cr/'actual-v1';public=cr/'public/tests/python_module_state_hooks_v1'
  spec=importlib.util.spec_from_file_location('checkpoint_frozen_verify',mapped(public/'verify.py'));v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
  for label,reference,count in [('control','actual_reference.json',41),('native','native_reference.json',14)]:
   comparison=v.compare(record(cr/'archived/reference'/reference),record(actual/(label+'.json')));need(comparison==record(actual/(label+'-comparison.json'))and comparison['pass']and comparison['cases']==comparison['passed']==count,'saved checkpoint comparison')
  for name,count in [('nn',16),('optim',25)]:
   r=record(actual/name/'report.json');need(r['status']=='PASS'and r['total']==r['passed']==count,'saved Module/SGD assertions')
  need(saved['status']=='PASS_FROZEN_CHECKPOINT41_NATIVE14_MODULE16_SGD25'and len(saved['traces'])==56,'checkpoint trace set')
  total=0;imagepin={k:C['products']['image'][k]for k in('bytes','sha256')}
  for tr in saved['traces']:
   d=actual/tr['path'];t=record(d/'transport.json',tr['transport']);need(t['binary_before']==t['binary_after']==imagepin and t['exit_code']==0 and t['clean_eof']and t['process_stopped']and not t['cleanup_errors']and not t['automatic_request_retry']and t['error']is None,'checkpoint transport')
   requests=v.frames(read(d/'requests.frames.bin',t['requests.frames.bin']),b'HTOWNR01');responses=v.frames(read(d/'responses.frames.bin',t['responses.frames.bin']),b'HTOWNS01');events=[json.loads(line)for line in read(d/'frames.jsonl',t['frames.jsonl']).splitlines()]
   need(len(requests)==len(responses)==len(events)==t['completed_frames']==t['attempted_frames']==tr['frames'],'checkpoint frames')
   need(not read(d/'stderr.bin',t['stderr'])and not read(d/'stdout-after-responses.bin',t['stdout_after_responses']),'checkpoint streams')
   for i,(q,r,e)in enumerate(zip(requests,responses,events),1):need(e['frame']==i and 'transport_error'not in e,'checkpoint event');v.pair(q,r,e,{b'HTORCH03':0,b'HTINSP01':1})
   total+=len(events)
  need(total==saved['native_frames']==1648,'checkpoint total')
  need(sum(r['cases']for r in observer_rows)==6379 and sum(r['frames']for r in observer_rows)==617010 and sum(r['compared_fields']for r in observer_rows)==3015874,'observer totals')
  need(sum(r['sessions']for r in wire_rows)==4272 and sum(r['frames']for r in wire_rows)==472868,'wire totals')
  for path,row in seen.items():
   p=Path(path);need(physical(p)==row['current9']and filepin(p)=={k:row[k]for k in('bytes','sha256')}and physical(p)==row['current9'],'final full byte/current9 readback '+path)
  save(out/'current-inputs-before-after.json',seen)
  report={'schema':'heptatorch.resize-gelu.saved-union-reader.result.v1','status':'PASS_COMPLETE_SAVED_UNION_EVIDENCE','manifest':C['manifest'],'manifest_files':len(rows),'manifest_file_bytes':C['manifest_file_bytes'],'observers':observer_rows,'wire':wire_rows,'checkpoint':{'control_cases':41,'native_cases':14,'module_cases':16,'sgd_cases':25,'native_sessions':56,'native_frames':total},'source_reviews':source_reviews,'elf_undefined_symbol_relocations':counts,'elf_headroom':32768-counts['resize_gelu_union'],'frontend_historical_main_modules':12,'qualified_current_modules':13,'full_main_inverses':12,'full_main_nn_prefix_bytes':62081,'profile_relocation_only_bindings_and_four_product_paths':True,'all_fixed_driver_observer_compare_plan_reference_bytes_unchanged':True,'all_scientific_files_full_bytes_and_current9_unchanged':True,'historical_current9_not_claimed_as_restored_identity':True,'new_native_executed':False,'compiler_executed':False,'Torch_executed':False,'scope':C['scope'],'steps':steps,'seconds':time.monotonic()-started}
  save(out/'report.json',report);print(json.dumps({k:report[k]for k in('status','manifest_files','manifest_file_bytes','observers','wire','checkpoint','source_reviews','elf_undefined_symbol_relocations','elf_headroom','new_native_executed','compiler_executed','Torch_executed','seconds')},sort_keys=True),flush=True)
 except BaseException:
  save(out/'failure.txt',traceback.format_exc().encode());save(out/'failure-steps.json',steps);raise
if __name__=='__main__':main()
