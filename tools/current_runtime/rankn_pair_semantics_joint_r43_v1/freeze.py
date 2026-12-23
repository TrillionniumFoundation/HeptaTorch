#!/usr/bin/env python3
"""Freeze the exact published V27 v4 -> V30 source transform, without changing target bytes."""
import argparse,base64,difflib,gzip,hashlib,json,re,sys,types
from pathlib import Path
BEFORE_RUNTIME={'bytes':13141406,'sha256':'876a5596e3c3116680f49afcc75ad32372ea4778d921a92626669d9a6c6660aa'}
BEFORE_MANIFEST={'bytes':8168,'sha256':'eb0b8b5f83681caab1553e9e9575ff057388b3c8dd7bd2aa2002b1428a05f706'}
AFTER_RUNTIME={'bytes':13151876,'sha256':'372fbff2a251633be2d34751c8011e9485ceb75e794ef503aeae8060a4337751'}
AFTER_MANIFEST={'bytes':8174,'sha256':'a1633595113748a36ca6c01e901681d16276660fc4f6bb1006c6d8fcf61aed00'}
BUILDER='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
APPLIER='006bfdd497bd5b709479f683818c776d149c2b40481958fd2f47ff845b443283'
SCHEMA='heptatorch.rankn-pair-semantics-joint'
CHANGED=['retained_query','r41_selfmul_forward','r41_mul_forward','r41_selfmul_parent','r41_selfmul_backward','r41_mul_pair_propagate','f64binary_broadcast_forward_v1','ranknf64legacy3_previous_unary']
TOOLS=('tools/current_runtime/build.py','tools/stack_budget/inspect_stack.py')
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return {'bytes':len(b),'sha256':sha(b)}
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('ascii')
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,'use unoptimized -I -S -B')
 p=argparse.ArgumentParser();p.add_argument('--basis',type=Path,required=True);p.add_argument('--target',type=Path,required=True);p.add_argument('--package-output',type=Path,required=True);a=p.parse_args()
 roots=(a.basis,a.target,a.package_output)
 need(all(x.is_absolute()for x in roots)and not a.package_output.exists(),'absolute roots and fresh package output')
 for i,x in enumerate(roots):
  for y in roots[i+1:]:need(x!=y and x not in y.parents and y not in x.parents,'disjoint roots')
 P=Path(__file__).resolve().parent
 ap=P.parent/'rankn_f64_complex_joint_r41_v1/apply.py';ar=ap.read_bytes();need(sha(ar)==APPLIER,'fixed generic applier pin')
 A=types.ModuleType('fixed_io');A.__file__=str(ap);exec(compile(ar,str(ap),'exec'),A.__dict__);watch={}
 def read(path,digest=None):
  raw,state=A.read(path)
  if isinstance(digest,str):need(sha(raw)==digest,'fixed digest '+str(path))
  elif digest is not None:need(pin(raw)=={k:digest[k]for k in('bytes','sha256')},'whole pin '+str(path))
  key=str(path)
  if key in watch:need(watch[key]==(raw,state),'stable repeated input '+key)
  watch[key]=(raw,state);return raw
 read(ap,APPLIER);read(Path(__file__).resolve())
 br=read(a.basis/TOOLS[0],BUILDER);B=types.ModuleType('fixed_builder');B.__file__=str(a.basis/TOOLS[0]);exec(compile(br,B.__file__,'exec'),B.__dict__)
 data={};tool_bytes={}
 for side,root,mp,rp,wanted_calls in [('before',a.basis,BEFORE_MANIFEST,BEFORE_RUNTIME,32173),('after',a.target,AFTER_MANIFEST,AFTER_RUNTIME,32189)]:
  sr=root/'tools/current_runtime/source';mr=read(sr/'manifest.json',mp);manifest=json.loads(mr)
  aggregate,units,check=B.check_sources(manifest,sr,read);need(pin(aggregate)==rp,'frozen aggregate '+side)
  parsed=B.parse_source(aggregate);need(parsed['functions']==3968,'fixed whole function count')
  need(len(units)==43,'fixed 43-unit source')
  calls=sum(sum(c.decode('ascii')in u['imports']for c in B.CALL.findall(raw))for _,raw,u in units)
  census=sum(sum(c.decode('ascii')in u['imports']for c in re.findall(rb'"function":"([^"]+)"',raw))for _,raw,u in units)
  need(calls==census==wanted_calls and calls<=32768,'independent unchanged linker call limit '+side)
  owned={};budgets={};layouts={}
  for entry,raw,u in units:
   unit=entry['name'];budgets[unit]={'functions':len(u['definitions']),'functions_remaining':256-len(u['definitions']),'imports':len(u['imports']),'signatures':len(u['signatures']),'signatures_remaining':256-len(u['signatures']),'instructions':u['instructions'],'instructions_remaining':8192-u['instructions'],'blocks':u['blocks'],'blocks_remaining':2560-u['blocks'],'source_bytes':len(raw),'source_bytes_remaining':1048576-len(raw)}
   need(min(budgets[unit][k]for k in('functions_remaining','signatures_remaining','instructions_remaining','blocks_remaining','source_bytes_remaining'))>=0,'original unit source limits')
   if unit in B.SUPPORT:layouts[unit]={'support':True}
   else:
    names=list(u['definitions']);need(names,'nonempty core unit')
    prefix=raw[:raw.index(u['definitions'][names[0]])]
    need(prefix+b''.join(parsed['definitions'][n]for n in names)==raw,'whole unit reconstruction')
    layouts[unit]={'prefix':prefix.decode('ascii'),'definitions':names}
    for n in names:need(n not in owned,'single function owner');owned[n]=unit
  need(set(owned)==set(parsed['definitions']),'complete unique ownership')
  for name,body in parsed['definitions'].items():
   names=[]
   for line in body.splitlines():
    if line.startswith(b'block '):names.extend(x.strip().split(b':',1)[0]for x in line.split(b'(',1)[1].rsplit(b')',1)[0].split(b',')if x.strip())
    elif b' = 'in line:names.extend(x.strip().split(b':',1)[0]for x in line.split(b' = ',1)[0].split(b',')if x.strip())
   names=[n for n in names if n!=b'_'];need(len(names)==len(set(names)),'whole-function unique SSA '+side+'/'+name)
  first=next(iter(parsed['definitions'].values()));header=aggregate[:aggregate.index(first)]
  need(header+b''.join(parsed['definitions'].values())==aggregate,'complete aggregate ordered reconstruction')
  source_index=json.loads(read(root/'SOURCE_INPUTS.json'));expected=set(TOOLS)|{'tools/current_runtime/source/'+entry['path']for entry,_,_ in units}|{'tools/current_runtime/source/runtime.hepta','tools/current_runtime/source/manifest.json'}
  need(set(source_index['files'])==expected and len(expected)==47,'complete original 47-file membership')
  outputs={rel:pin(read(root/rel,source_index['files'][rel]))for rel in sorted(expected)}
  for rel in TOOLS:
   raw=read(root/rel)
   if side=='before':tool_bytes[rel]=raw
   else:need(tool_bytes[rel]==raw,'unchanged complete tool '+rel)
  data[side]={'root':root,'manifest_raw':mr,'manifest':manifest,'runtime':aggregate,'units':units,'parsed':parsed,'check':check,'calls':calls,'owners':owned,'budgets':budgets,'layouts':layouts,'header':header,'files':outputs}
 old,new=data['before'],data['after']
 need(list(old['parsed']['definitions'])==list(new['parsed']['definitions']),'all existing functions and aggregate order unchanged')
 need(old['parsed']['signatures']==new['parsed']['signatures'],'every original function ABI unchanged')
 need(old['owners']==new['owners'],'every function owner unchanged; zero hidden moves')
 need([e['name']for e,_,_ in old['units']]==[e['name']for e,_,_ in new['units']],'complete stable unit order')
 need({e['name']:e['path']for e,_,_ in old['units']}=={e['name']:e['path']for e,_,_ in new['units']},'complete stable unit paths')
 actual=[n for n,b in old['parsed']['definitions'].items()if new['parsed']['definitions'][n]!=b]
 need(set(actual)==set(CHANGED)and len(actual)==8,'exact eight cumulative changed whole functions')
 functions={};derivations={}
 for name in CHANGED:
  before=old['parsed']['definitions'][name];after=new['parsed']['definitions'][name]
  functions[name]={side:{'text':b.decode('ascii'),**pin(b)}for side,b in [('before',before),('after',after)]}
  al,bl=before.splitlines(keepends=True),after.splitlines(keepends=True);hunks=[]
  for tag,i,j,k,l in difflib.SequenceMatcher(None,al,bl,autojunk=False).get_opcodes():
   if tag!='equal':hunks.append({'before_start':i,'before_end':j,'after_start':k,'after_end':l,'before':b''.join(al[i:j]).decode('ascii'),'after':b''.join(bl[k:l]).decode('ascii')})
  rebuilt=list(al)
  for h in reversed(hunks):need(b''.join(rebuilt[h['before_start']:h['before_end']]).decode('ascii')==h['before'],'exact hunk input');rebuilt[h['before_start']:h['before_end']]=h['after'].encode('ascii').splitlines(keepends=True)
  need(b''.join(rebuilt)==after,'whole hunk forward '+name)
  restored=list(bl)
  for h in reversed(hunks):need(b''.join(restored[h['after_start']:h['after_end']]).decode('ascii')==h['after'],'exact hunk reverse input');restored[h['after_start']:h['after_end']]=h['before'].encode('ascii').splitlines(keepends=True)
  need(b''.join(restored)==before,'whole hunk inverse '+name)
  derivations[name]={'before':pin(before),'after':pin(after),'owner':old['owners'][name],'hunks':hunks,'whole_forward_and_inverse_verified':True}
 inverse=dict(new['parsed']['definitions'])
 for name in CHANGED:inverse[name]=old['parsed']['definitions'][name]
 need(old['header']+b''.join(inverse.values())==old['runtime'],'complete aggregate byte inverse')
 for (oe,ob,ou),(ne,nb,nu)in zip(old['units'],new['units']):
  if oe['name']in B.SUPPORT:need(ob==nb,'complete unchanged support unit')
 states={}
 for side,item in data.items():
  states[side]={'manifest':pin(item['manifest_raw']),'runtime':pin(item['runtime']),'runtime_header':item['header'].decode('ascii'),'function_order':list(item['parsed']['definitions']),'source_check':item['check'],'external_calls':item['calls']}
 scope={'basis':'published V27 v4 exact 47 source/tool files','target':'frozen V30 exact 47 source/tool files','all_target_manifest_bytes_preserved':True,'intermediate_v28_v29_source_packages_required_to_apply':False,'all_3968_function_ABIs_and_owners_unchanged':True,'unchanged_complete_function_bodies':3960,'changed_function_names':CHANGED,'added_functions':[],'removed_functions':[],'native_execution_in_packager':False,'full_pytorch_rewrite_complete':False}
 contract={'schema':SCHEMA+'.exact-transform.r43.v1','tools':{rel:pin(b)for rel,b in tool_bytes.items()},'limits':B.LIMITS,'changed_functions':CHANGED,'added_functions':[],'before':states['before'],'after':states['after'],'scope':scope}
 applier=ar;edits=[(b'rankn-f64-complex-joint',b'rankn-pair-semantics-joint'),(b'.r41.v1',b'.r43.v1'),(b'Exact reversible cumulative rank-N F64 and complex source transform.',b'Exact reversible published V27 v4 to V30 pair-semantics source transform.')]
 for a0,b0 in edits:need(a0 in applier and b0 not in applier,'exact generic metadata replacement');applier=applier.replace(a0,b0)
 applier_inverse=applier
 for a0,b0 in reversed(edits):applier_inverse=applier_inverse.replace(b0,a0)
 need(applier_inverse==ar,'fixed generic applier whole byte inverse')
 files={'apply.py':applier,'CONTRACT.json':js(contract),'functions.json':js(functions),'manifest-before.json':old['manifest_raw'],'manifest-after.json':new['manifest_raw'],'unit-layout.json.gz.b64':base64.encodebytes(gzip.compress(js({s:d['layouts']for s,d in data.items()}),mtime=0))}
 need(set(files)==A.FILES,'fixed exact six static files')
 for path,original in watch.items():need(A.read(Path(path))==original,'all source bytes and nine physical fields unchanged')
 a.package_output.mkdir(parents=True,exist_ok=False)
 written={name:A.write(a.package_output/name,raw)for name,raw in files.items()}
 index={'schema':SCHEMA+'.package-inputs.r43.v1','files':{name:pin(raw)for name,raw in files.items()}}
 written['INPUTS.json']=A.write(a.package_output/'INPUTS.json',js(index))
 derivation={'schema':SCHEMA+'.complete-derivation.r43.v1','status':'PASS_WHOLE_BODY_HUNKS_AND_GENERIC_APPLIER_INVERSE','functions':derivations,'applier':{'original':pin(ar),'after':pin(applier),'literal_metadata_replacements':[[a0.decode('ascii'),b0.decode('ascii')]for a0,b0 in edits],'complete_byte_inverse':True}}
 A.write(a.package_output/'FUNCTION_DERIVATION.json',js(derivation))
 changed_units=[oe['name']for (oe,ob,_),(ne,nb,_)in zip(old['units'],new['units'])if ob!=nb]
 report={'schema':SCHEMA+'.freeze-proof.r43.v1','status':'PASS_EXACT_FROZEN_SOURCE_AND_STATIC_PACKAGE','basis':str(a.basis),'target':str(a.target),'package':str(a.package_output),'products':states,'unchanged_complete_function_bodies':3960,'changed_functions':CHANGED,'added_functions':[],'removed_functions':[],'all_complete_ABIs_equal':True,'all_complete_owners_equal':True,'all_3968_functions_unique_SSA_both_sides':True,'complete_aggregate_inverse':True,'changed_units':changed_units,'original_fourteen_limits':B.LIMITS,'complete_source_checks':{s:d['check']for s,d in data.items()},'complete_unit_resource_budgets':{s:d['budgets']for s,d in data.items()},'module_dag_unchanged':old['check']['module_dependencies']==new['check']['module_dependencies'],'independent_external_calls_before_after':[old['calls'],new['calls']],'expected_source_files':{s:d['files']for s,d in data.items()},'exact_target_manifest_preserved':True,'fixed_generic_applier_whole_inverse':True,'native_executions':0,'torch_executions':0,'new_runtime_qualification_claimed':False,'inputs':{path:state for path,(_,state)in watch.items()},'outputs':written}
 A.write(a.package_output/'freeze-report.json',js(report))
 for path,original in watch.items():need(A.read(Path(path))==original,'source identities unchanged after output')
 for name,state in written.items():need(A.read(a.package_output/name)[1]==state,'package identities unchanged after output')
 print(json.dumps({'status':report['status'],'basis_runtime':states['before']['runtime'],'target_runtime':states['after']['runtime'],'target_manifest':states['after']['manifest'],'changed_functions':CHANGED,'unchanged_functions':3960,'functions':3968,'units':43,'source_files_per_side':47,'calls':report['independent_external_calls_before_after'],'remaining_calls':32768-new['calls'],'changed_units':changed_units,'module_dag_unchanged':report['module_dag_unchanged'],'formal_files':{n:{k:v for k,v in state.items()if k!='physical'}for n,state in written.items()}},sort_keys=True))
if __name__=='__main__':main()
