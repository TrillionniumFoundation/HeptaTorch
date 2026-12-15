#!/usr/bin/env python3
"""Independent AD tail6 after preserving separate19 failure; original36 and completed13 unchanged."""
from pathlib import Path
import argparse,collections,hashlib,importlib.util,json,struct,sys,traceback
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def module(path,name,pin):
 raw=path.read_bytes();need(sha(raw)==pin,'exact frozen source '+str(path))
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(path),'exec'),m.__dict__);return m
CORE='de6cdf202e9095e2bfac8c2f71ab37f9e111a22485ac6f62277284565408a344'
QUALIFY='cf16d1fdcbc8ee860392f13cee9a0677223e19fa068ba1ce03e7ab36f2540c94'
def plans(source):
 original=json.loads((source/'fixed-inputs.json').read_bytes())['cases'];out=[]
 for dtype in (0,1,2,4,5,6):
  row=next(r for r in original if r['dtype']==dtype and r['case_id'].endswith('-rank5-holes'))
  for kind in ('sole-saved-unpack','last-saved-release'):out.append(dict(kind=kind,case_id=kind+'-'+str(dtype),row=row))
 legacy=dict(dtype=0,width=4,shape=[2,3],strides=[3,1],offset=1,storage_elements=8,
             physical_hex=struct.pack('<8f',*range(8)).hex(),mutation_word=int.from_bytes(struct.pack('<f',19.),'little'))
 out.append(dict(kind='legacy-mixed',case_id='legacy46-56-mixed-with219',row=legacy))
 for dtype in (0,4,5,6):
  row=next(r for r in original if r['dtype']==dtype and r['case_id'].endswith('-rank5-holes'))
  out.append(dict(kind='AD-leaf',case_id='noAD-refuses-leaf-'+str(dtype),row=row))
 for dtype in (5,6):
  row=next(r for r in original if r['dtype']==dtype and r['case_id'].endswith('-rank5-holes'))
  out.append(dict(kind='AD-view',case_id='noAD-refuses-view-'+str(dtype),row=row))
 need(len(out)==19,'twelve retention, one mixed legacy, six separate AD controls')
 return out
def legacy_audit(run,core,parts,pub,saved,row,label):
 native,arena,wire,observer=parts
 state=run.owner(label,True);m=observer.Memory(state['bytes']);tables=arena.live_tables(m);page=arena.inspect(m)
 physical={name:m.tensor(h)for name,h in pub.items()};holdset={p['hold_token']for p in page['descriptor_pages']}
 storage_refs=collections.Counter();versions=collections.Counter();images={}
 for p in physical.values():storage_refs[p['storage']]+=1;versions[p['version_handle']]+=1
 for name,entry in saved.items():
  token=entry['token'];sr=m.row(5,token);hr=m.row(6,sr[7]);ms,raw=m.storage(hr[2])
  need(hr[3:]==(1,0,0,0,0)and ms[5:]==(1,1,0),'exact sole metadata hold/Storage ownership')
  if entry['format']=='typed':
   images[name]=core.saved_image(m,token,row,entry['version'])
  else:
   need(len(raw)==ms[3]==128,'old public Saved remains exact128-byte metadata')
   q=struct.unpack('<16Q',raw);shape=row['shape']+[0]*(4-len(row['shape']))
   strides=row['strides']+[0]*(4-len(row['strides']))
   need(q==(len(row['shape']),6,0,0,*shape,*strides,0,0,0,0),'entire unchanged old header/axes/reserved words')
   images[name]=dict(row=list(sr),hold=list(hr),metadata_hex=raw.hex())
  need(sr[4]==entry['version']and sr[5]==4 and sr[6]==28,'original captureVersion/offset/span')
  holdset.add(sr[7]);storage_refs[sr[2]]+=1;versions[sr[3]]+=1
 for h in tables['6'].values():storage_refs[h[2]]+=1
 need(set(tables['1'])==set(pub.values())and set(tables['5'])=={v['token']for v in saved.values()}
      and set(tables['6'])==holdset and set(tables['2'])==set(storage_refs)and set(tables['3'])==set(versions),
      'complete mixed-format population in all owner tables')
 for token,refs in storage_refs.items():need(tables['2'][token][5:]==(refs,1,0),'all exact Storage strong/weak/expired fields')
 for token,refs in versions.items():need(tables['3'][token][3:]==(refs,0,0,0,0),'all exact Version refs/reserved fields')
 need(not tables['4']and not tables['7']and not tables['8'],'no undeclared Weak/optimizer owners')
 if not pub and not saved:arena.inspect(m,reclaimed=True)
 return dict(label=label,owner_sha256=sha(state['bytes']),physical=physical,saved=images,
             tables={k:{str(t):list(v)for t,v in rows.items()}for k,rows in tables.items()},arena=page)
def execute(plan,source,binary,directory,*,session=None,persist=True):
 core=module(source/'native/saved_core.py','saved219_control_core',CORE);parts=core.framework()
 native,arena,wire,observer=parts;kind=plan['kind'];row=dict(plan['row'],case_id=plan['case_id'])
 if kind in ('sole-saved-unpack','last-saved-release'):
  c=core.SavedRun(parts,binary,directory,row,session=session,persist=persist);run=c.run
  try:
   initial=run.owner('initial',True);need(initial==dict(pointer=0,length=0,bytes=b'',live=1),'fresh retention child')
   r,=c.call('create-original',[run.create(row)]);c.register('original',r['value']);c.observe('created')
   c.save('only','original','saved');c.drop_tensor('original','all-public-tensors-released')
   c.check('only','only-saved-preserves-Version-and-data')
   if kind=='sole-saved-unpack':
    c.unpack('new','only','unpacked-from-sole-Saved');c.drop_saved('only','last-Saved-released')
    c.query('new');c.drop_tensor('new','last-alias-released')
   else:c.drop_saved('only','last-Saved-released-with-no-public-Tensor')
   need(not c.saved and not c.handles,'all finite retention owners released');run.finish()
   value=dict(plan=plan,physical=c.physical,timeline=c.timeline,controls=c.controls)
  except BaseException:c.failure();raise
 else:
  run=native.CapturedRun(wire,observer,binary,directory,session=session,persist=persist)
  records=[];pub={};saved={}
  def call(label,cmds,error=0,readonly=False):
   return run.call(cmds,label=label,error=error,readonly=readonly)
  def record(label):
   if kind=='legacy-mixed':records.append(legacy_audit(run,core,parts,pub,saved,row,label));return
   state=run.owner(label,True);memory=observer.Memory(state['bytes'])
   witnesses={n:native.input_witness(memory,h)for n,h in pub.items()}
   tables=arena.live_tables(memory);need(not tables['5'],'no new Saved after AD-domain refusal')
   records.append(dict(label=label,owner_sha256=sha(state['bytes']),raw_witnesses=witnesses,
       all_eight_tables={k:{str(t):list(v)for t,v in rows.items()}for k,rows in tables.items()}))
   if not pub:arena.inspect(memory,reclaimed=True)
  try:
   need(run.owner('initial',True)==dict(pointer=0,length=0,bytes=b'',live=1),'fresh isolated control child')
   r,=call('create',[run.create(row)]);pub['original']=r['value'];record('created')
   if kind=='legacy-mixed':
    r,=call('legacy46-save',[(46,pub['original'],0,0,0,0,0,0)]);saved['legacy']=dict(token=r['value'],version=0,format='legacy');record('legacy-saved')
    r,=call('typed219-save',[(219,1,1,pub['original'],0,0,0,0)]);saved['typed']=dict(token=r['value'],version=0,format='typed');record('mixed-formats')
    old,new=saved['legacy']['token'],saved['typed']['token']
    for action in (2,3,4):
     call('219-refuses-legacy-'+str(action),[(219,1,action,old,0,0,0,0)],error=9);record('typed-reject-'+str(action))
    for op in (47,48,49,56):
     call('legacy-refuses219-'+str(op),[(op,new,0,0,0,0,0,0)],error=1);record('legacy-reject-'+str(op))
    r,=call('legacy47-check',[(47,old,0,0,0,0,0,0)],readonly=True);need(r['value']==1,'legacy check')
    r,=call('legacy49-read',[(49,old,0,6,0,0,0,0)],readonly=True)
    need(r['value']==6 and r['payload']==bytes.fromhex(row['physical_hex'])[4:28],'old saved full logical bytes')
    r,=call('legacy56-unpack',[(56,old,0,0,0,0,0,0)]);pub['unpacked']=r['value'];record('legacy-unpacked')
    for name in ('original','unpacked'):
     h=pub.pop(name);call('release-'+name,[(147,1,5,h,0,0,0,0)]);record('release-'+name)
    call('legacy-survives-all-source-drops',[(47,old,0,0,0,0,0,0)],readonly=True)
    call('typed-survives-all-source-drops',[(219,1,2,new,0,0,0,0)],readonly=True);record('only-two-Saved')
    r,=call('typed-unpack-from-only-Saved',[(219,1,3,new,0,0,0,0)]);pub['new']=r['value'];record('typed-unpacked')
    call('mutate-new-alias',[(201,1,1,pub['new'],row['mutation_word'],0,0,0)])
    record('both-Saved-Version-mismatch')
    for op in (47,49,56):call('old-mismatch-'+str(op),[(op,old,0,6 if op==49 else 0,0,0,0,0)],error=6);record('old-mismatch-'+str(op))
    call('typed-mismatch',[(219,1,2,new,0,0,0,0)],error=6);record('typed-mismatch')
    call('old48-release-mutated',[(48,old,0,0,0,0,0,0)]);del saved['legacy'];record('old-released')
    call('typed219-release-mutated',[(219,1,4,new,0,0,0,0)]);del saved['typed'];record('typed-released')
    h=pub.pop('new');call('last-Tensor-release',[(147,1,5,h,0,0,0,0)]);record('all-released')
   else:
    call('enable-requires-grad',[(202,1,1,pub['original'],0,0,0,0)]);record('actual-AD-leaf')
    selected=pub['original']
    if kind=='AD-view':
     geometry=native.geometry(row)
     r,=call('actual-AD-view',[(211,1,1,selected,wire.Payload(geometry),len(geometry),0,0)])
     pub['view']=selected=r['value'];record('actual-AD-view')
    call('219-noAD-domain-refusal',[(219,1,1,selected,0,0,0,0)],error=9);record('unchanged-after-refusal')
    for name in list(pub):
     h=pub.pop(name);release_wire=211 if kind=='AD-view' else 202
     call('release-'+name,[(release_wire,1,4,h,0,0,0,0)]);record('released-'+name)
   run.finish();value=dict(plan=plan,physical=records)
  except BaseException:run.failure();raise
 value.update(schema='heptatorch.typed-saved219.separate-control.v1',status='PASS_FIXED_NATIVE_CONTROL_ONLY',
  frames=len(run.frames),owners=len(run.owners),readonly_bytes=run.readonly_bytes,rollback_bytes=run.rollback_bytes,
  child_exit=run.session.exit_code,Torch_executed=False)
 return run,value

def main():
 p=argparse.ArgumentParser()
 for n in ('source','build','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();source=a.source.resolve(strict=True);out=a.output.resolve();need(not out.exists(),'new control output')
 old=module(source/'native/qualify.py','saved219_fixed_qualify',QUALIFY)
 binary,binding=old.bind(a.build);source_before={str(f.relative_to(source)):sha(f.read_bytes())for f in source.rglob('*')if f.is_file()}
 selected=[p for p in plans(source)if p['kind']in ('AD-leaf','AD-view')]
 need(len(selected)==6,'same six original AD recipes; completed thirteen are not rerun')
 out.mkdir();rows=[];errors=[]
 with (out/'plans.json').open('xb')as f:f.write((json.dumps(selected,sort_keys=True,indent=2)+'\n').encode())
 for plan in selected:
  try:
   run,row=execute(plan,source,binary,out/plan['case_id']);rows.append(row)
   with (out/plan['case_id']/'case.json').open('xb')as f:f.write((json.dumps(row,sort_keys=True,indent=2)+'\n').encode())
  except BaseException:
   errors.append(dict(case_id=plan['case_id'],traceback=traceback.format_exc()));break
 need(old.bind(a.build)[1]==binding and source_before=={str(f.relative_to(source)):sha(f.read_bytes())for f in source.rglob('*')if f.is_file()},'full own cold and fixed36 sources unchanged')
 result=dict(schema='heptatorch.typed-saved219.independent-AD-tail6.v2',
  status='PASS_NATIVE_AD_DOMAIN_TAIL6'if not errors and len(rows)==6 else 'FAILED',
  completed=len(rows),planned=6,errors=errors,frames=sum(r['frames']for r in rows),owners=sum(r['owners']for r in rows),
  readonly_bytes=sum(r['readonly_bytes']for r in rows),rollback_bytes=sum(r['rollback_bytes']for r in rows),
  source_files=source_before,build=binding,results=[dict(case_id=r['plan']['case_id'],kind=r['plan']['kind'],frames=r['frames'],owners=r['owners'])for r in rows],
  Torch_executed=False,original36_modified=False)
 with (out/'report.json').open('xb')as f:f.write((json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
 print(json.dumps({k:v for k,v in result.items()if k not in ('build','source_files','results')},sort_keys=True),flush=True)
 return 0 if result['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
