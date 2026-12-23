#!/usr/bin/env python3
"""Freeze the exact cumulative leaf-self-multiply source and one whole-function move."""
import argparse,base64,gzip,hashlib,json,sys,types
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('ascii')
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'use -I -S -B')
 p=argparse.ArgumentParser();p.add_argument('--basis',type=Path,required=True);p.add_argument('--candidate',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 need(a.output.is_absolute()and not a.output.exists(),'fresh output')
 package=Path(__file__).resolve().parent;parent=package.parent/'rankn_f64_complex_joint_r41_v1'
 index=json.loads((parent/'INPUTS.json').read_bytes());raw=(parent/'apply.py').read_bytes()
 need(sha(raw)==index['files']['apply.py']['sha256']=='006bfdd497bd5b709479f683818c776d149c2b40481958fd2f47ff845b443283','fixed published applier pin')
 A=types.ModuleType('fixed_applier');A.__file__=str(parent/'apply.py');exec(compile(raw,A.__file__,'exec'),A.__dict__)
 watch={}
 def read(p,digest=None):
  b,s=A.read(p);need(digest is None or sha(b)==digest,'exact source pin')
  if str(p)in watch:need(watch[str(p)]==(b,s),'repeat input')
  watch[str(p)]=(b,s);return b
 br=read(a.basis/'tools/current_runtime/build.py','7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46')
 B=types.ModuleType('fixed_builder');B.__file__=str(a.basis/'tools/current_runtime/build.py');exec(compile(br,B.__file__,'exec'),B.__dict__)
 states={};layouts={};runtimes={};manifest_raws={};parsed={}
 read(parent/'apply.py','006bfdd497bd5b709479f683818c776d149c2b40481958fd2f47ff845b443283');read(parent/'INPUTS.json');read(Path(__file__).resolve())
 patch=json.loads(read(package/'PATCH.json','4f68d65de5e08a993643a24b4d7637dc19a0eb438738fa8eaefc96d1147de40f'));pins={'before':patch['before_runtime_sha256'],'after':'e57ca5847fb9d2933957cc4711c291e003981176a345020c5a6ddaff2a7a70fb'}
 for side,tree in (('before',a.basis),('after',a.candidate)):
  sr=tree/'tools/current_runtime/source';mr=read(sr/'manifest.json');manifest=json.loads(mr);runtime,units,check=B.check_sources(manifest,sr,read)
  need(sha(runtime)==pins[side],'exact aggregate '+side);rp=B.parse_source(runtime);parsed[side]=rp;runtimes[side]=runtime;manifest_raws[side]=mr
  first=next(iter(rp['definitions'].values()));head=runtime[:runtime.index(first)]
  layouts[side]={}
  for entry,b,up in units:
   n=entry['name']
   if n in B.SUPPORT:layouts[side][n]={'support':True}
   else:
    fs=list(up['definitions']);prefix=b[:b.index(up['definitions'][fs[0]])]
    need(prefix+b''.join(rp['definitions'][f]for f in fs)==b,'exact unit split')
    layouts[side][n]={'prefix':prefix.decode('ascii'),'definitions':fs}
  calls=sum(sum(n.decode()in up['imports']for n in B.CALL.findall(b))for _,b,up in units)
  states[side]={'manifest':{'bytes':len(mr),'sha256':sha(mr)},'runtime':{'bytes':len(runtime),'sha256':sha(runtime)},'runtime_header':head.decode('ascii'),'function_order':list(rp['definitions']),'source_check':check,'external_calls':calls}
 old=parsed['before']['definitions'];new=parsed['after']['definitions'];need(old.keys()==new.keys(),'no new/removed functions')
 changed=[n for n in old if old[n]!=new[n]]
 need(set(changed)=={'r41_selfmul_parent','r41_selfmul_backward','native_f32_nograd_fill_admit_v1'},'exact three complete leaf-selfmul functions')
 need(parsed['before']['signatures']==parsed['after']['signatures'],'all function ABI unchanged')
 for n in changed:
  need(old[n]==patch['functions'][n]['before'].encode('ascii')and new[n]==patch['functions'][n]['after'].encode('ascii'),'complete patch bodies '+n)
  need(read(package/'patch/before'/(n+'.hepta'))==old[n]and read(package/'patch/after'/(n+'.hepta'))==new[n],'complete upstream before and after bytes '+n)
 inverse=runtimes['after']
 for n in changed:need(inverse.count(new[n])==1,'unique complete inverse');inverse=inverse.replace(new[n],old[n],1)
 need(inverse==runtimes['before'],'complete aggregate inverse')
 for side in ('before','after'):
  for name,body in parsed[side]['definitions'].items():
   names=[]
   for line in body.splitlines():
    if line.startswith(b'block '):names.extend(x.strip().split(b':',1)[0]for x in line.split(b'(',1)[1].rsplit(b')',1)[0].split(b',')if x.strip())
    elif b' = 'in line:names.extend(x.strip().split(b':',1)[0]for x in line.split(b' = ',1)[0].split(b',')if x.strip())
   names=[n for n in names if n!=b'_'];need(len(names)==len(set(names)),'complete SSA '+side+' '+name)
 owners={side:{fn:unit for unit,entry in layouts[side].items()if not entry.get('support')for fn in entry['definitions']}for side in ('before','after')}
 need(set(owners['before'])==set(old)==set(owners['after']),'complete function ownership census')
 moves=[{'function':n,'before':owners['before'][n],'after':owners['after'][n]}for n in old if owners['before'][n]!=owners['after'][n]]
 need(moves==[{'function':'native_f32_nograd_fill_admit_v1','before':'scan3920v1_21','after':'resize_inplace_storage_v1'}],'exact one whole-function move')
 functions={n:{side:{'text':parsed[side]['definitions'][n].decode('ascii'),'bytes':len(parsed[side]['definitions'][n]),'sha256':sha(parsed[side]['definitions'][n])}for side in ('before','after')}for n in changed}
 tools={}
 for rel in ('tools/current_runtime/build.py','tools/stack_budget/inspect_stack.py'):
  before=read(a.basis/rel);after=read(a.candidate/rel);need(before==after,'unchanged tool');tools[rel]={'bytes':len(before),'sha256':sha(before)}
 need([states[s]['external_calls']for s in ('before','after')]==[32063,32067],'whole external call counts')
 contract={'schema':'heptatorch.rankn-leaf-selfmul.exact-transform.r41.v1','tools':tools,'limits':B.LIMITS,'changed_functions':changed,'added_functions':[],'whole_function_moves':moves,'before':states['before'],'after':states['after'],'scope':{'dtype':'float64','rank_min':5,'rank_max':64,'numel_min':1,'numel_max':256,'tracked_leaf_or_supported_view_parent':True,'all_three_complete_replacements_equal_upstream_bytes':True,'one_whole_candidate_body_move_without_additional_edits':True,'all_other_3961_complete_functions_unchanged':True,'existing_descriptor_shape_and_finite_validators_unchanged':True,'v22_actual_stride_reduction_unchanged':True,'v23_tracked_view_seed_validator_unchanged':True,'existing_selfmul_two_edge_rounding_unchanged':True,'saved_version_error_side_effect_gap_remains_open':True}}
 applier=raw.replace(b'rankn-f64-complex-joint',b'rankn-leaf-selfmul').replace(b'Exact reversible cumulative rank-N F64 and complex source transform.',b'Exact reversible leaf-self-multiply cumulative source transform.')
 files={'apply.py':applier,'CONTRACT.json':js(contract),'functions.json':js(functions),'manifest-before.json':manifest_raws['before'],'manifest-after.json':manifest_raws['after'],'unit-layout.json.gz.b64':base64.encodebytes(gzip.compress(js(layouts),mtime=0))}
 need(set(files)==A.FILES,'six indexed static files')
 for n,b in files.items():A.write(a.output/n,b)
 inputs={'schema':'heptatorch.rankn-leaf-selfmul.package-inputs.r41.v1','files':{n:{'bytes':len(b),'sha256':sha(b)}for n,b in files.items()}}
 A.write(a.output/'INPUTS.json',js(inputs))
 for p,(b,s)in watch.items():need(A.read(Path(p))==(b,s),'all input bytes and nine fields unchanged')
 A.write(a.output/'freeze-report.json',js({'status':'PASS_STATIC_PACKAGE_ONLY','inputs':{p:s for p,(_,s)in watch.items()},'files':inputs['files'],'changed_functions':changed,'added_functions':[],'functions':3964,'units':42,'calls_before_after':[32063,32067],'whole_function_moves':moves,'complete_ssa_functions_before_after':[3964,3964],'unchanged_complete_bodies':3961,'complete_aggregate_inverse':True,'native_executions':0}))
 print(json.dumps({'status':'PASS_STATIC_PACKAGE_ONLY','INPUTS':{'bytes':len(js(inputs)),'sha256':sha(js(inputs))},'manifest_after':states['after']['manifest']},sort_keys=True))
if __name__=='__main__':main()
