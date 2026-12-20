"""Fourteen complete, linked and typed semantic controls for retain frames."""
import gc,gzip,hashlib,json,os,re,stat,traceback
from pathlib import Path
import retain_frames as M
from ssa_paths import body_parse,linked,type_proof,unit_parse,need,pin
R=Path(__file__).resolve().parent.parent
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,'ordinary complete input');b=p.read_bytes();t=p.lstat()
 need((s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_mode,t.st_nlink,t.st_size,t.st_mtime_ns,t.st_ctime_ns),'stable whole input');return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,'full saved control bytes')
def once(raw,old,new):
 need(raw.count(old)==1 and old!=new,'one real exact source change');return raw.replace(old,new)
def edit(raw,block,old,new):
 part=''.join(body_parse(raw)[3][block][1]).encode();return once(raw,part,once(part,old.encode(),new.encode()))
def run(definitions,resolutions,exports,out):
 out=Path(out);out.mkdir(parents=True,exist_ok=False);N=R/'inputs/native'
 units0={p.name:read(p)for p in sorted((N/'units').glob('*.hepta'))};manifest0=read(N/'manifest.json')
 d,r,x,_,calls=linked(units0,manifest0);need(d==definitions and r==resolutions and x==exports,'exact complete original compiled inputs');del d,r,x,calls;gc.collect()
 specs=[]
 def add(label,function,block,old,new,callee=None):specs.append(dict(label=label,function=function,block=block,old=old,new=new,extra_callee=callee))
 add('storage-live-wrong-family','so_storage_live','b0','{"value":2}','{"value":1}')
 add('version-live-wrong-family','so_version_live','b0','{"value":3}','{"value":1}')
 add('version-nonzero-select-inverted','so_version_live','b2','select(v17,v16,v11)','select(v17,v11,v16)')
 add('storage-reference-read-wrong-word','so_storage_live','b2','{"value":40}','{"value":32}')
 add('storage-flags-read-wrong-word','so_storage_live','b5','{"value":56}','{"value":48}')
 add('version-reference-partial-write','so_version_retain','b4','{"value":24}','{"value":25}')
 add('storage-reference-wrong-write','so_storage_retain','b4','{"value":40}','{"value":32}')
 add('storage-reference-increment-two','so_storage_retain','b4','{"value":1}','{"value":2}')
 add('version-reference-limit-off-by-one','so_version_retain','b2','compare.ge(v14,v15)','compare.gt(v14,v15)')
 add('storage-invalid-handle-success','so_storage_retain','b1','{"value":1}','{"value":0}')
 add('version-limit-success','so_version_retain','b3','{"value":8}','{"value":0}')
 fill='  retain_bad_n:u64 = const() {"value":64}\n  retain_bad_zero:u64 = const() {"value":0}\n  retain_bad_fill:u64 = call(v21,v23,retain_bad_n,retain_bad_zero) {"function":"memory_fill"}\n'
 add('version-unmodeled-whole-row-fill','so_version_retain','b4','  ret(v31)\n',fill+'  ret(v31)\n','memory_fill')
 write='  retain_bad_offset:u64 = const() {"value":16}\n  retain_bad_zero:u64 = const() {"value":0}\n  retain_bad_write:u64 = call(v21,retain_bad_offset,retain_bad_zero) {"function":"so_uput"}\n'
 add('storage-hidden-capacity-write','so_storage_retain','b4','  ret(v31)\n',write+'  ret(v31)\n','so_uput')
 write='  live_bad_offset:u64 = const() {"value":16}\n  live_bad_zero:u64 = const() {"value":0}\n  live_bad_write:u64 = call(v9,live_bad_offset,live_bad_zero) {"function":"so_uput"}\n'
 add('storage-live-hidden-capacity-write','so_storage_live','b2','  branch v17 b4(v9,v11,v17) b3(v9,v11)\n',write+'  branch v17 b4(v9,v11,v17) b3(v9,v11)\n','so_uput')
 need(len(specs)==14,'frozen complete fourteen control population');put(out/'specifications.json',enc(specs))
 semantic=[];raw=[]
 for spec in specs:
  key=exports[spec['function']];old=definitions[key];new=edit(old,spec['block'],spec['old'],spec['new']);case=out/spec['label'];put(case/'original.hepta',old);put(case/'changed.hepta',new)
  units=dict(units0);whole=once(units[key[0]],old,new);declaration=None
  if spec['extra_callee']:
   local,ext,_,_=unit_parse(whole);callee=spec['extra_callee']
   if callee not in local and callee not in ext:
    header=definitions[exports[callee]].splitlines(keepends=True)[0];declaration=re.sub(rb' entry\([^)]*\)\n$',b' external()\n',header);need(declaration!=header,'exact actual external declaration')
    first,rest=whole.split(b'\n',1);whole=first+b'\n'+declaration+rest
  units[key[0]]=whole;manifest=json.loads(manifest0)
  for row in manifest['units']:
   if row['path']=='units/'+key[0]:row['sha256']=hashlib.sha256(whole).hexdigest()
  manifest['control_only']=dict(function=spec['function'],unit=key[0],native_qualification=False,unchanged_runtime_field_is_original_baseline=True);mr=enc(manifest);put(case/'changed-unit.hepta',whole);put(case/'manifest.json',mr)
  changed,links,public,unitrows,calls=linked(units,mr)
  need(set(changed)==set(definitions)and public==exports and all(changed[k]==(new if k==key else b)for k,b in definitions.items()),'exactly one whole function changed in the full compiled population')
  typed=type_proof(key,new,changed,links);typedraw=enc(typed);put(case/'whole-type-proof.json',typedraw)
  linkage=enc(dict(units=unitrows,all_calls=calls,definitions=len(changed),changed_body=pin(new),extra_external_declaration=declaration.decode()if declaration else None,all_other_thirty_units_identical=True));zipraw=gzip.compress(linkage,mtime=0);put(case/'whole-linkage.json.gz',zipraw);need(gzip.decompress(read(case/'whole-linkage.json.gz'))==linkage,'full linkage gzip roundtrip')
  try:result=M.prove(changed,links,public)
  except ValueError as error:
   row=dict(label=spec['label'],function=spec['function'],status='REJECTED_BY_SOURCE_SEMANTICS',exception_type=type(error).__name__,reason=str(error),original=pin(old),changed=pin(new),changed_unit=pin(whole),whole_type_proof=pin(typedraw),full_linkage=pin(linkage),full_linkage_gzip=pin(zipraw),all31_units_linked=True,whole_changed_body_typed=True,hash_gate_used=False)
   observed=dict(**row,traceback=traceback.format_exc());put(case/'raw-observation.json',enc(observed));put(case/'semantic-observation.json',enc(row));semantic.append(row);raw.append(observed)
  else:put(case/'unexpected-accepted-proof.json',enc(result));raise ValueError('incorrectly accepted mutation '+spec['label'])
  del changed,links,public,unitrows,calls,typed,typedraw,linkage,zipraw;gc.collect()
 proof=dict(schema='heptatorch.retain-pair-frame-controls.v1',status='PASS_ALL_14_WHOLE_LINKED_TYPED_MUTATIONS',count=len(semantic),complete_controls=semantic,raw_tracebacks_preserved_separately=True,native_executed=False,source33_admitted=False)
 rawproof=enc(proof);put(out/'proof.json',rawproof);put(out/'proof.json.gz',gzip.compress(rawproof,mtime=0));observations=enc(dict(complete_controls=raw));put(out/'raw-observations.json',observations)
 report=dict(status=proof['status'],count=len(semantic),proof=pin(rawproof),raw_observations=pin(observations),native_executed=False,source33_admitted=False);put(out/'report.json',enc(report));return report
