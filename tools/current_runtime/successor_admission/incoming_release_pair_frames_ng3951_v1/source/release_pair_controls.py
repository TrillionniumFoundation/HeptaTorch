"""Twenty whole-linked, typed source controls for release frames and call order."""
import gc,gzip,hashlib,json,os,re,stat,traceback
from pathlib import Path
import release_pair_frames as M
from ssa_paths import body_parse,linked,type_proof,unit_parse,need,pin
R=Path(__file__).resolve().parent.parent
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,'ordinary complete control input');b=p.read_bytes();t=p.lstat()
 need((s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_mode,t.st_nlink,t.st_size,t.st_mtime_ns,t.st_ctime_ns),'stable whole control input');return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,'full saved control bytes')
def once(raw,old,new):need(raw.count(old)==1 and old!=new,'one actual source edit');return raw.replace(old,new)
def edit(raw,block,old,new):
 part=''.join(body_parse(raw)[3][block][1]).encode();return once(raw,part,once(part,old.encode(),new.encode()))
def specifications():
 specs=[]
 def add(label,function,block,old,new,callee=None,secondary=()):specs.append(dict(label=label,function=function,block=block,old=old,new=new,extra_callee=callee,secondary=list(secondary)))
 add('storage-drop-wrong-family1','so_storage_release','b7','{"value":2}','{"value":1}')
 add('version-drop-wrong-family1','so_version_release','b3','{"value":3}','{"value":1}')
 add('slot-drop-clears-generation','so_slot_drop','b2','{"value":8}','{"value":0}')
 add('slot-drop-overlaps-next-row','so_slot_drop','b2','{"value":56}','{"value":64}')
 add('storage-fast-partial-word','so_storage_release','b3','{"value":40}','{"value":41}')
 add('version-fast-partial-word','so_version_release','b4','{"value":24}','{"value":25}')
 add('storage-decrement-two','so_storage_release','b3','{"value":1}','{"value":2}')
 add('version-decrement-two','so_version_release','b4','{"value":1}','{"value":2}')
 add('storage-last-reference-guard','so_storage_release','b2','compare.gt(v14,v15)','compare.ge(v14,v15)')
 add('version-last-reference-guard','so_version_release','b2','compare.eq(v14,v15)','compare.gt(v14,v15)')
 add('storage-releases-raw-length','so_storage_release','b4','{"value":32}','{"value":24}')
 add('storage-swallows-extent-error','so_storage_release','b5','  ret(v44)\n','  release_bad_zero:u64 = const() {"value":0}\n  ret(release_bad_zero)\n')
 add('version-invalid-handle-success','so_version_release','b1','{"value":1}','{"value":0}')
 hidden='  release_bad_offset:u64 = const() {"value":16}\n  release_bad_zero:u64 = const() {"value":0}\n  release_bad_write:u64 = call(v17,release_bad_offset,release_bad_zero) {"function":"so_uput"}\n'
 add('storage-hidden-capacity-write','so_storage_release','b3','  ret(v30)\n',hidden+'  ret(v30)\n','so_uput')
 fill='  release_bad_length:u64 = const() {"value":64}\n  release_bad_zero:u64 = const() {"value":0}\n  release_bad_fill:u64 = call(v21,v23,release_bad_length,release_bad_zero) {"function":"so_fill_range"}\n'
 add('version-unmodeled-full-row-fill','so_version_release','b4','  ret(v32)\n',fill+'  ret(v32)\n','so_fill_range')
 add('incoming-retains-wrong-version-handle','incoming_adopt_gradient','b15','call(v209,v215)','call(v209,v214)')
 add('incoming-releases-wrong-storage-field','incoming_adopt_gradient','b18','{"value":216}','{"value":448}')
 add('incoming-releases-wrong-version-field','incoming_adopt_gradient','b19','{"value":224}','{"value":456}')
 early='  incoming_early_offset:u64 = const() {"value":216}\n  incoming_early_address:u64 = int.add.wrap(v248,incoming_early_offset)\n  incoming_early_store:u64 = call(v244,incoming_early_address,v249) {"function":"putw"}\n'
 old='  v256:u64 = const() {"value":216}\n'
 add('incoming-publishes-pair-before-release','incoming_adopt_gradient','b18',old,early+old,'putw',
  [dict(block='b24',old='  v368:u64 = call(v330,v367,v335) {"function":"putw"}\n',new='')])
 early='  incoming_early_release:u64 = call(v196,v201) {"function":"so_storage_release"}\n'
 old='  v206:u64 = call(v196,v201) {"function":"so_storage_retain"}\n'
 add('incoming-releases-before-both-retains','incoming_adopt_gradient','b14',old,early+old,'so_storage_release')
 need(len(specs)==20,'frozen twenty source-semantic controls');return specs
def run(definitions,resolutions,exports,out):
 out=Path(out);out.mkdir(parents=True,exist_ok=False);N=R/'inputs/native';units0={p.name:read(p)for p in sorted((N/'units').glob('*.hepta'))};manifest0=read(N/'manifest.json')
 d,r,x,_,calls=linked(units0,manifest0);need(d==definitions and r==resolutions and x==exports,'same complete original31-unit population');del d,r,x,calls;gc.collect()
 specs=specifications();put(out/'specifications.json',enc(specs));semantic=[];raw=[]
 for spec in specs:
  key=exports[spec['function']];old=definitions[key];new=edit(old,spec['block'],spec['old'],spec['new'])
  for second in spec['secondary']:new=edit(new,second['block'],second['old'],second['new'])
  case=out/spec['label'];put(case/'original.hepta',old);put(case/'changed.hepta',new)
  units=dict(units0);whole=once(units[key[0]],old,new);declaration=None
  if spec['extra_callee']:
   local,ext,_,_=unit_parse(whole);callee=spec['extra_callee']
   if callee not in local and callee not in ext:
    header=definitions[exports[callee]].splitlines(keepends=True)[0];declaration=re.sub(rb' entry\([^)]*\)\n$',b' external()\n',header);need(declaration!=header,'exact actual external declaration')
    first,rest=whole.split(b'\n',1);whole=first+b'\n'+declaration+rest
  units[key[0]]=whole;manifest=json.loads(manifest0)
  for row in manifest['units']:
   if row['path']=='units/'+key[0]:row['sha256']=hashlib.sha256(whole).hexdigest()
  manifest['control_only']=dict(function=spec['function'],unit=key[0],native_qualification=False,unchanged_runtime_field_is_original_baseline=True)
  mr=enc(manifest);put(case/'changed-unit.hepta',whole);put(case/'manifest.json',mr)
  changed,links,public,unitrows,calls=linked(units,mr)
  need(set(changed)==set(definitions)and public==exports and all(changed[k]==(new if k==key else b)for k,b in definitions.items()),'exactly one whole function changed in all31 linked units')
  typed=type_proof(key,new,changed,links);typedraw=enc(typed);put(case/'whole-type-proof.json',typedraw)
  linkage=enc(dict(units=unitrows,all_calls=calls,definitions=len(changed),changed_body=pin(new),extra_external_declaration=declaration.decode()if declaration else None,all_other_thirty_units_identical=True))
  zipraw=gzip.compress(linkage,mtime=0);put(case/'whole-linkage.json.gz',zipraw);need(gzip.decompress(read(case/'whole-linkage.json.gz'))==linkage,'whole linkage gzip exact roundtrip')
  try:result=M.prove(changed,links,public,R)
  except ValueError as error:
   reason=str(error)
   need(not any(s in reason for s in('published complete parent function equals','complete unchanged published release checker','complete original caller proof reproduced','complete original release/caller frame composition reproduced')),'control must be rejected by source equations, not a frozen source identity')
   row=dict(label=spec['label'],function=spec['function'],status='REJECTED_BY_SOURCE_SEMANTICS',exception_type=type(error).__name__,reason=reason,original=pin(old),changed=pin(new),changed_unit=pin(whole),whole_type_proof=pin(typedraw),full_linkage=pin(linkage),full_linkage_gzip=pin(zipraw),all31_units_linked=True,whole_changed_body_typed=True,hash_gate_used=False)
   observation=dict(**row,traceback=traceback.format_exc());put(case/'raw-observation.json',enc(observation));put(case/'semantic-observation.json',enc(row));semantic.append(row);raw.append(observation)
  else:put(case/'unexpected-accepted-proof.json',enc(result));raise ValueError('incorrectly accepted mutation '+spec['label'])
  del changed,links,public,unitrows,calls,typed,typedraw,linkage,zipraw;gc.collect()
 proof=dict(schema='heptatorch.incoming-release-pair-controls.v1',status='PASS_ALL_20_WHOLE_LINKED_TYPED_MUTATIONS',count=len(semantic),complete_controls=semantic,raw_tracebacks_preserved_separately=True,native_executed=False,source33_admitted=False)
 rawproof=enc(proof);put(out/'proof.json',rawproof);put(out/'proof.json.gz',gzip.compress(rawproof,mtime=0));observations=enc(dict(complete_controls=raw));put(out/'raw-observations.json',observations)
 report=dict(status=proof['status'],count=len(semantic),proof=pin(rawproof),raw_observations=pin(observations),native_executed=False,source33_admitted=False);put(out/'report.json',enc(report));return report
