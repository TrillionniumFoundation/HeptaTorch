"""Exact reversible 42-to-43-unit rank-N multiply-pair source transform."""
import argparse,base64,gzip,hashlib,json,os,stat,sys,types
from pathlib import Path
if not __debug__:raise SystemExit('optimized execution is not admitted')
P=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
FILES={'apply.py','CONTRACT.json','functions.json','manifest-before.json','manifest-after.json','unit-layout.json.gz.b64'}
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('ascii')
def read(path):
 path=Path(path);need(path.is_absolute()and not any(p.is_symlink()for p in(path,*path.parents)),'absolute nonlinked file')
 with path.open('rb')as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,'ordinary single-link file');raw=f.read();z=os.fstat(f.fileno())
 fields={k:str(getattr(z,k))for k in P};need(fields=={k:str(getattr(a,k))for k in P}and fields=={k:str(getattr(path.lstat(),k))for k in P}and len(raw)==z.st_size,'stable read')
 return raw,{'bytes':len(raw),'sha256':sha(raw),'physical':fields}
def write(path,raw):
 path=Path(path);path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
 need(not any(p.is_symlink()for p in(path,*path.parents)),'nonlinked output')
 with path.open('xb')as f:need(f.write(raw)==len(raw),'full write');f.flush();os.fsync(f.fileno())
 path.chmod(0o600);now,pin=read(path);need(now==raw,'full writeback');return pin

def main(argv=None):
 os.umask(0o077);need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'use -I -S -B')
 p=argparse.ArgumentParser();p.add_argument('--basis',required=True,type=Path);p.add_argument('--output',required=True,type=Path);p.add_argument('--reverse',action='store_true');a=p.parse_args(argv)
 need(a.basis.is_absolute()and a.output.is_absolute()and not a.output.exists(),'fresh absolute output')
 need(a.basis!=a.output and a.basis not in a.output.parents and a.output not in a.basis.parents,'disjoint roots')
 need(not any(p.is_symlink()for p in(a.basis,*a.basis.parents,a.output.parent,*a.output.parent.parents)),'nonlinked roots')
 root=Path(__file__).resolve().parent;watch={};outputs={}
 def checked(path,pin):
  raw,state=read(path);need(len(raw)==pin['bytes']and sha(raw)==pin['sha256'],'exact pin '+str(path));watch[str(path)]=(raw,state);return raw
 ir,ip=read(root/'INPUTS.json');watch[str(root/'INPUTS.json')]=(ir,ip);index=json.loads(ir)
 need(index['schema']=='heptatorch.rankn-mul-pair.package-inputs.r41.v1'and set(index['files'])==FILES,'exact package membership')
 package={name:checked(root/name,pin)for name,pin in index['files'].items()}
 c=json.loads(package['CONTRACT.json']);need(c['schema']=='heptatorch.rankn-mul-pair.exact-transform.r41.v1','contract schema')
 need(set(c['changed_functions'])=={'binary','r41_selfmul_command','r41_selfmul_valid','backward_command'}and len(c['changed_functions'])==4,'fixed four modified functions')
 need(set(c['added_functions'])=={'r41_mul_forward','r41_mul_backward','r41_mul_pair_propagate'}and len(c['added_functions'])==3,'fixed three added functions')
 need(c['before']['source_check']['functions']==3965 and c['after']['source_check']['functions']==3968,'fixed cumulative function counts')
 src,dst=('after','before')if a.reverse else('before','after')
 tools={rel:checked(a.basis/rel,pin)for rel,pin in c['tools'].items()}
 bp=a.basis/'tools/current_runtime/build.py';B=types.ModuleType('rankn_f64_tracked_fixed_builder');B.__file__=str(bp);exec(compile(tools['tools/current_runtime/build.py'],str(bp),'exec'),B.__dict__)
 need(B.LIMITS==c['limits'],'fourteen unchanged limits')
 manifests={side:json.loads(package['manifest-'+side+'.json'])for side in('before','after')};base=a.basis/'tools/current_runtime/source'
 need(checked(base/'manifest.json',c[src]['manifest'])==package['manifest-'+src+'.json'],'whole source manifest')
 runtime=checked(base/'runtime.hepta',c[src]['runtime']);parsed=B.parse_source(runtime);functions=json.loads(package['functions.json'])
 need(set(functions)==set(c['changed_functions'])|set(c['added_functions']),'all declared changes')
 defs=dict(parsed['definitions'])
 for name,change in functions.items():
  old,new=change[src],change[dst]
  for entry in(old,new):
   if entry is not None:
    raw=entry['text'].encode('ascii');need(len(raw)==entry['bytes']and sha(raw)==entry['sha256'],'whole function pin')
  if old is None:need(name not in defs,'new function absent')
  else:need(defs.get(name)==old['text'].encode('ascii'),'exact old whole function')
  if new is None:defs.pop(name)
  else:defs[name]=new['text'].encode('ascii')
 order=c[dst]['function_order'];need(set(order)==set(defs)and len(order)==len(defs),'complete target function order')
 transformed=c[dst]['runtime_header'].encode('ascii')+b''.join(defs[name]for name in order)
 need(len(transformed)==c[dst]['runtime']['bytes']and sha(transformed)==c[dst]['runtime']['sha256'],'complete target aggregate')
 target=B.parse_source(transformed);need(target['functions']==c[dst]['source_check']['functions'],'target function count')
 need(all(target['signatures'][n]==parsed['signatures'][n]for n in set(target['definitions'])&set(parsed['definitions'])),'complete original function ABI')
 need(all(target['definitions'].get(name)==body for name,body in parsed['definitions'].items()if name not in functions),'all unrelated complete bodies unchanged')
 inverse=dict(target['definitions'])
 for name,change in functions.items():
  old=change[src]
  if old is None:inverse.pop(name)
  else:inverse[name]=old['text'].encode('ascii')
 need(c[src]['runtime_header'].encode('ascii')+b''.join(inverse[name]for name in c[src]['function_order'])==runtime,'complete inverse aggregate')
 layouts=json.loads(gzip.decompress(base64.b64decode(package['unit-layout.json.gz.b64'],validate=False)))
 source_units={e['name']:e for e in manifests[src]['units']};target_units={e['name']:e for e in manifests[dst]['units']}
 all_units={side:{e['name']:e for e in manifests[side]['units']}for side in('before','after')}
 delta=c['unit_transition'];need(set(delta)=={'added_units','moved_functions','before_unit_count','after_unit_count','before_file_count','after_file_count'},'explicit unit transition fields')
 need(delta['before_unit_count']==42 and delta['after_unit_count']==43 and delta['before_file_count']==46 and delta['after_file_count']==47,'fixed one-unit expansion counts')
 need(delta['added_units']==[{'name':'rankn_mul_pair_r41_v1','path':'units/rankn_mul_pair_r41_v1.hepta'}],'exact added unit identity')
 extra=delta['added_units'][0];extra_name=extra['name']
 need(set(all_units['before'])<set(all_units['after']) and set(all_units['after'])-set(all_units['before'])=={extra_name},'exact declared added unit and no removed original unit')
 need(extra_name not in B.SUPPORT and all_units['after'][extra_name]['path']==extra['path'],'new core unit identity')
 for side in('before','after'):
  need(len(manifests[side]['units'])==len(all_units[side])==delta[side+'_unit_count'] and set(layouts[side])==set(all_units[side]),'complete unique manifest and layout membership')
  paths=[e['path']for e in all_units[side].values()]
  need(len(paths)==len(set(paths)) and all(Path(p).parts==('units',Path(p).name)for p in paths),'unique safe unit paths')
 for name,entry in all_units['before'].items():need(all_units['after'][name]['path']==entry['path'],'stable original unit path')
 expected_moves={'r41_selfmul_backward','r41_selfmul_saved_check','ranknmmad3128_accumulate','ranknmmad3128_accumulate_fill'}
 need(len(delta['moved_functions'])==4 and {r['function']for r in delta['moved_functions']}==expected_moves,'exact four whole-function moves')
 unit_data={};source_raw={};owners={src:{},dst:{}}
 for name,entry in source_units.items():
  rel=entry['path'];raw,state=read(base/rel);need(sha(raw)==entry['sha256'],'complete source unit');watch[str(base/rel)]=(raw,state);up=B.parse_source(raw,unit=True);source_raw[name]=raw
  ls=layouts[src][name]
  if name in B.SUPPORT:
   need(name in target_units and ls==layouts[dst][name]=={'support':True}and entry['sha256']==target_units[name]['sha256'],'unchanged support')
  else:
   need(ls['definitions']==list(up['definitions']),'source order')
   need(raw==ls['prefix'].encode('ascii')+b''.join(parsed['definitions'][fn]for fn in ls['definitions']),'complete source reconstruction')
   for fn in up['exports']:need(fn not in owners[src],'single source core owner');owners[src][fn]=name
 for name,entry in target_units.items():
  rel=entry['path'];ld=layouts[dst][name]
  if name in B.SUPPORT:new=source_raw[name]
  else:new=ld['prefix'].encode('ascii')+b''.join(target['definitions'][fn]for fn in ld['definitions'])
  np=B.parse_source(new,unit=True);need(sha(new)==entry['sha256'],'whole target unit')
  if name not in B.SUPPORT:
   need(ld['definitions']==list(np['definitions']),'target order')
   for fn in np['exports']:need(fn not in owners[dst],'single target core owner');owners[dst][fn]=name
  need(rel not in unit_data,'single target unit path');unit_data[rel]=new
 need(set(owners[src])==set(parsed['definitions'])and set(owners[dst])==set(target['definitions']),'complete unique ownership')
 before_defs=parsed['definitions']if src=='before'else target['definitions']
 after_defs=target['definitions']if dst=='after'else parsed['definitions']
 for row in delta['moved_functions']:
  need(set(row)=={'function','before_owner','after_owner','bytes','sha256'},'complete moved-function identity')
  name=row['function'];need(row['before_owner']=='scan3920v1_21'and row['after_owner']==extra_name,'declared original and new owners')
  need(owners['before'][name]==row['before_owner']and owners['after'][name]==row['after_owner'],'actual four function ownership transitions')
  body=before_defs[name];need(body==after_defs[name]and len(body)==row['bytes']and sha(body)==row['sha256'],'moved complete body byte identity')
 need(all(owners['before'][name]==owners['after'][name]for name in before_defs if name not in expected_moves),'all other original function owners unchanged')
 expected_added_owners={'r41_mul_forward':'scan3920v1_08','r41_mul_backward':extra_name,'r41_mul_pair_propagate':extra_name}
 need(set(after_defs)-set(before_defs)==set(expected_added_owners)and all(owners['after'][name]==owner for name,owner in expected_added_owners.items()),'exact three added function owners')
 need(set(c['tools'])=={'tools/current_runtime/build.py','tools/stack_budget/inspect_stack.py'},'fixed two tool files')
 def bind_parent(path,digest):
  raw,state=read(path);need(sha(raw)==digest,'source pin');watch[str(path)]=(raw,state);return raw
 _,old_units,old_check=B.check_sources(manifests[src],base,bind_parent);need(old_check==c[src]['source_check'],'complete source checks')
 a.output.mkdir(mode=0o700,parents=True,exist_ok=False)
 for rel,raw in tools.items():outputs[str(a.output/rel)]=write(a.output/rel,raw)
 D=a.output/'tools/current_runtime/source'
 for rel,raw in unit_data.items():outputs[str(D/rel)]=write(D/rel,raw)
 outputs[str(D/'runtime.hepta')]=write(D/'runtime.hepta',transformed);outputs[str(D/'manifest.json')]=write(D/'manifest.json',package['manifest-'+dst+'.json'])
 def bind_target(path,digest):
  raw,state=read(path);need(sha(raw)==digest and outputs[str(path)]==state,'target complete pin and physical identity');return raw
 _,new_units,new_check=B.check_sources(manifests[dst],D,bind_target);need(new_check==c[dst]['source_check'],'complete target checks')
 counts=[sum(sum(f.decode()in part['imports']for f in B.CALL.findall(raw))for ent,raw,part in units)for units in(old_units,new_units)]
 need(counts==[c[src]['external_calls'],c[dst]['external_calls']]and max(counts)<=32768,'unchanged fixed linker call budget')
 expected_outputs=set(c['tools'])|{'tools/current_runtime/source/runtime.hepta','tools/current_runtime/source/manifest.json'}|{'tools/current_runtime/source/'+e['path']for e in target_units.values()}
 actual_outputs={str(Path(path).relative_to(a.output))for path in outputs}
 need(actual_outputs==expected_outputs and len(outputs)==delta[dst+'_file_count'],'exact 47 forward or 46 reverse output membership')
 for path,(raw,state)in watch.items():need(read(path)==(raw,state),'all source bytes and nine fields unchanged')
 for path,state in outputs.items():need(read(path)[1]==state,'all output bytes and nine fields unchanged')
 source_index={'schema':'heptatorch.rankn-mul-pair.source-inputs.r41.v1','files':{str(Path(path).relative_to(a.output)):{k:v for k,v in state.items()if k!='physical'}for path,state in outputs.items()}}
 write(a.output/'SOURCE_INPUTS.json',js(source_index))
 report={'schema':'heptatorch.rankn-mul-pair.apply.r41.v1','status':'PASS','direction':src+'->'+dst,'changed_functions':c['changed_functions'],'added_functions':c['added_functions'],'complete_aggregate_inverse':True,'unchanged_unrelated_bodies':True,'external_calls_before_after':counts,'source_check':new_check,'limits':B.LIMITS,'inputs':{path:state for path,(_,state)in watch.items()},'outputs':outputs,'unit_transition':delta,'source_unit_count':len(source_units),'target_unit_count':len(target_units),'complete_source_file_count':len(outputs),'native_executions':0,'torch_executions':0,'runtime_qualified':False,'full_pytorch_rewrite_complete':False}
 pin=write(a.output/'apply-report.json',js(report));print(json.dumps({'status':'PASS','direction':report['direction'],'report':pin,'functions':target['functions'],'external_calls':counts[-1]},sort_keys=True));return report
if __name__=='__main__':main()
