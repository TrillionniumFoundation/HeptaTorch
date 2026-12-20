"""Full-unit, fully linked source mutations for saved-copy pair boundaries.

Each candidate is rebuilt with all31 original units. All changed body types and
all call links are checked before semantic rejection. Raw tracebacks and a
separate complete deterministic semantic record are both retained.
"""
import copy,gc,gzip,hashlib,json,os,re,stat,traceback
from pathlib import Path
import saved_loop_pairs as M
from ssa_paths import Trace,body_parse,linked,type_proof,unit_parse,need,pin
R=Path(__file__).resolve().parent.parent
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole control artifact readback')
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,'ordinary complete control input');b=p.read_bytes()
 need([s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]==[getattr(p.lstat(),a)for a in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')],'stable full input')
 return b
def replace_once(raw,old,new):
 need(raw.count(old)==1,'one exact complete source mutation anchor');changed=raw.replace(old,new)
 need(changed!=raw,'real source change');return changed
def block_edit(raw,label,old,new):
 blocks=body_parse(raw)[3];segment=''.join(blocks[label][1]).encode();replacement=replace_once(segment,old,new);return replace_once(raw,segment,replacement)
def component(definitions,resolutions,exports,name):
 if name in('typed_descriptor','scalar_previous_typed_descriptor','mse3608_capacity_descriptor'):
  return M.rank_bounds(definitions,resolutions,exports)
 vm=Trace(definitions,resolutions);spec=[s for s in M.SPECS if s[0]==name];need(len(spec)==1,'actual selected saved-copy function')
 _,loop,tail,source_offset,ctor=spec[0];key=exports[name];entry=M.selected(vm,key,cuts=(loop,));prefix=M.prefix(entry,loop,ctor);copy=M.loop_equations(vm,key,loop,tail,source_offset);M.S.complete([entry,copy['complete_loop'],copy['complete_tail']],definitions[key])
 return dict(prefix=prefix,loop=copy)
def run(definitions,resolutions,exports,out):
 out=Path(out);out.mkdir(parents=True,exist_ok=False);N=R/'inputs/native'
 original_units={p.name:read(p)for p in sorted((N/'units').glob('*.hepta'))};original_manifest=read(N/'manifest.json')
 base_defs,base_res,base_exports,base_units,base_calls=linked(original_units,original_manifest)
 need(base_defs==definitions and base_res==resolutions and base_exports==exports,'complete exact original compiled population')
 del base_defs,base_res,base_calls;gc.collect()
 specs=[]
 def add(label,name,block,old,new,extra=False):specs.append(dict(label=label,name=name,block=block,old=old.encode(),new=new.encode(),extra_fill=extra))
 for value,label in[(216,'protected-storage-write'),(217,'partial-protected-write')]:
  add(label,'unpack_saved','b12','v173:u64 = const() {"value":128}','v173:u64 = const() {"value":'+str(value)+'}')
 add('wrong-element-width','unpack_saved','b12','v175:u64 = const() {"value":8}','v175:u64 = const() {"value":16}')
 add('skip-copy-index','unpack_saved','b12','v183:u64 = const() {"value":1}','v183:u64 = const() {"value":2}')
 add('one-past-rank','unpack_saved','b11','compare.lt(v148,v149)','compare.le(v148,v149)')
 add('nonzero-entry-index','unpack_saved','b10','v137:u64 = const() {"value":0}','v137:u64 = const() {"value":1}')
 add('unbound-constructor-rank','unpack_saved','b4','call(v18,v27,v29,v30,v30,v33)','call(v18,v30,v29,v30,v30,v33)')
 add('partial-prefix-storage','unpack_saved','b10','v118:u64 = const() {"value":216}','v118:u64 = const() {"value":217}')
 add('wrong-saved-stride-source','unpack_saved','b12','v178:u64 = const() {"value":64}','v178:u64 = const() {"value":128}')
 add('wrong-prefix-physical-writer','unpack_saved','b10','v103:u64 = call(v86,v102,v92) {"function":"so_uput"}','v103:u64 = call(v86,v102,v92) {"function":"putw"}')
 for label,block,owner,descriptor,jump in[
  ('post-pair-descriptor-clear','b10','v86','v91','  jump b11(v86,v89,v90,v91,v137)\n'),
  ('copy-backedge-descriptor-clear','b12','v151','v156','  jump b11(v151,v154,v155,v156,v184)\n')]:
  extra='  control_count:u64 = const() {"value":672}\n  control_zero:u64 = const() {"value":0}\n  control_fill:u64 = call('+owner+','+descriptor+',control_count,control_zero) {"function":"memory_fill"}\n'
  add(label,'unpack_saved',block,jump,extra+jump,True)
 add('softmin-record-kind','native_softmin_saved_result_unpack','b13','{"value":84}','{"value":85}')
 add('dist-partial-version','dist_saved_mask',None,'{"value":224}','{"value":225}')
 for name in('scalar_previous_typed_descriptor','mse3608_capacity_descriptor'):
  add(name+'-high-rank-nonzero',name,'b7','  ret(v82)\n','  control_nonzero:u64 = const() {"value":1}\n  ret(control_nonzero)\n')
 need(len(specs)==16,'complete planned mutation population')
 semantic=[];rawrows=[];all_linkages=[]
 for spec in specs:
  name=spec['name'];key=exports[name];original=definitions[key];changed=block_edit(original,spec['block'],spec['old'],spec['new'])if spec['block']else replace_once(original,spec['old'],spec['new'])
  case=out/spec['label'];put(case/'original.hepta',original);put(case/'changed.hepta',changed)
  units=dict(original_units);whole=replace_once(units[key[0]],original,changed);extra_declaration=None
  if spec['extra_fill']:
   local,external,_,_=unit_parse(whole)
   if 'memory_fill'not in local and 'memory_fill'not in external:
    declaration=definitions[exports['memory_fill']].splitlines(keepends=True)[0]
    extra_declaration=re.sub(rb' entry\([^)]*\)\n$',b' external()\n',declaration);need(extra_declaration!=declaration,'derive exact actual external interface')
    first,rest=whole.split(b'\n',1);whole=first+b'\n'+extra_declaration+rest
  units[key[0]]=whole;manifest=json.loads(original_manifest)
  for row in manifest['units']:
   if row['path']=='units/'+key[0]:row['sha256']=hashlib.sha256(whole).hexdigest()
  manifest['control_only']=dict(changed_unit=key[0],changed_function=name,native_qualification=False,unchanged_runtime_field_is_original_baseline=True)
  mutant_manifest=enc(manifest);put(case/'changed-unit.hepta',whole);put(case/'manifest.json',mutant_manifest)
  altered,links,public,unit_rows,calls=linked(units,mutant_manifest)
  need(set(altered)==set(definitions)and public==exports,'all original definitions and actual exports remain')
  need(all(altered[k]==(changed if k==key else b)for k,b in definitions.items()),'exactly one full function body changed')
  typed=type_proof(key,changed,altered,links);put(case/'whole-type-proof.json',enc(typed))
  linkage=enc(dict(units=unit_rows,all_calls=calls,definitions=len(altered),changed_body=pin(changed),extra_declaration=extra_declaration.decode()if extra_declaration else None,all_other_thirty_units_identical=True))
  zipped=gzip.compress(linkage,mtime=0);put(case/'whole-linkage.json.gz',zipped);need(gzip.decompress(read(case/'whole-linkage.json.gz'))==linkage,'complete linkage gzip round trip')
  try:result=component(altered,links,public,name)
  except ValueError as error:
   row=dict(label=spec['label'],function=name,status='REJECTED_BY_SOURCE_SEMANTICS',type=type(error).__name__,reason=str(error),original=pin(original),changed=pin(changed),whole_changed_unit=pin(whole),whole_type_proof=pin(enc(typed)),full_linkage=pin(linkage),full_linkage_gzip=pin(zipped),all31_units_linked=True,changed_body_typed=True,hash_gate_used=False)
   observation=dict(**row,traceback=traceback.format_exc());put(case/'raw-observation.json',enc(observation));put(case/'semantic-observation.json',enc(row));semantic.append(row);rawrows.append(observation)
  else:
   put(case/'unexpected-accepted-proof.json',enc(result));raise ValueError('semantic mutation was incorrectly accepted: '+spec['label'])
  del altered,links,public,unit_rows,calls,typed,linkage,zipped;gc.collect()
 result=dict(schema='heptatorch.saved-copy-loop-controls.v1',status='PASS_ALL_16_WHOLE_LINKED_TYPED_MUTATIONS',count=len(semantic),complete_controls=semantic,raw_tracebacks_preserved_separately=True,all_original_and_changed_bodies_retained=True,all_changed_units_retained=True,all_full_31_unit_call_ledgers_retained=True,source33_admitted=False,native_executed=False)
 raw=enc(result);put(out/'proof.json',raw);put(out/'proof.json.gz',gzip.compress(raw,mtime=0));rawproof=enc(dict(complete_controls=rawrows));put(out/'raw-observations.json',rawproof)
 report=dict(status=result['status'],count=len(semantic),proof=pin(raw),raw_observations=pin(rawproof),source33_admitted=False,native_executed=False);put(out/'report.json',enc(report));return report

