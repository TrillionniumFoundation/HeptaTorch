#!/usr/bin/env python3
"""Compose frozen alpha-block capacity and complex retained-gradient HIA sources."""
import argparse,copy,hashlib,json,re,sys,time,traceback,types,zlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
PACKAGES=HERE.parent
ALPHA=PACKAGES/'alpha_block_capacity_source_r47_v1'
RETAINED=PACKAGES/'complex_tocopy_retained_gradient_r47_v1'
GROUPS=(('source82','source82',82),('client14','client14',14),('canonical_client14','canonical-client14',14))
RP='tools/current_runtime/source/runtime.hepta'
MP='tools/current_runtime/source/manifest.json'
BP='tools/current_runtime/build.py'
PREFIX='tools/current_runtime/source'
STATUS='PASS_ALPHA_COMPLEX_RETAINED_COMPOSED_SOURCE_ONLY'
EXPECTED_COUNTS={'functions':4455,'blocks':44236,'instructions':210532}
ALLOWED_EXCLUSIONS={'rankn_cast_ad_header_r46_v1','normalization_cast_local_r46_v1','native_f32_nograd_fill_admit_v1'}
BUILDER={'bytes':18797,'sha256':'7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'}
def require(condition,message):
 if not condition:raise ValueError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def ident(row):return {k:row[k]for k in ('bytes','sha256')}
def encode(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def unique(pairs):
 result={}
 for key,value in pairs:require(key not in result,'duplicate JSON key: '+key);result[key]=value
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def load_module(name,path,raw):
 module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
 exec(compile(raw,str(path),'exec'),module.__dict__);return module
def replace_once(raw,before,after,label):
 require(before and raw.count(before)==1,'unique whole preimage: '+label)
 result=raw.replace(before,after,1)
 require(result.count(after)==1 and result.replace(after,before,1)==raw,'exact whole inverse: '+label)
 return result
def apply_feature(files,spec,reverse=False):
 """Replace exactly three complete functions and the one declared import."""
 result=dict(files);functions=list(spec['functions']);declarations=list(spec['owner_exact_edits'])
 if reverse:functions.reverse();declarations.reverse()
 source,target=('after','before')if reverse else('before','after')
 def bodies():
  for row in functions:
   old=row['whole_'+source].encode('ascii');new=row['whole_'+target].encode('ascii')
   require(pin(old)==row[source] and pin(new)==row[target],'complete retained body identity: '+row['name'])
   for name in (RP,row['owner']):
    require(name in result,'retained owner missing: '+name)
    result[name]=replace_once(result[name],old,new,name+':'+row['name'])
 def imports():
  for row in declarations:
   name=row['owner'];result[name]=replace_once(result[name],row[source].encode('ascii'),row[target].encode('ascii'),name+':import')
 if reverse:imports();bodies()
 else:bodies();imports()
 return result
def rewrite_bodies(raw,builder,replacements,original):
 parsed=builder.parse_source(raw,unit=raw.splitlines()[1].startswith(b'exports('));pieces=[];position=0
 for match in builder.HEADER.finditer(raw):
  name=match[1].decode()
  if match[5]==b'external()'or name not in replacements:continue
  body=parsed['definitions'][name];require(body==original[name],'exact capacity body: '+name)
  start,end=match.start(),match.start()+len(body)
  require(start>=position and raw[start:end]==body,'complete capacity function range')
  pieces.extend((raw[position:start],replacements[name]));position=end
 pieces.append(raw[position:]);return b''.join(pieces)
def body_counts(raw):return {'blocks':len(re.findall(rb'^block ',raw,re.M)),'instructions':len(re.findall(rb'^  .+ = ',raw,re.M))}
def invoke(module,argv):
 previous=sys.argv
 try:sys.argv=argv;return module.main()
 finally:sys.argv=previous

def run(args):
 require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,'use python3 -I -S -B with assertions enabled')
 base,ip,out=args.base_assembly.absolute(),args.base_index.absolute(),args.output.absolute()
 require(base.is_dir()and not out.exists()and base!=out and base not in out.parents and out not in base.parents and HERE not in out.parents,'fresh separate output')
 dependencies=parse((HERE/'DEPENDENCIES.json').read_bytes());inputs={}
 for name,expected in dependencies['files'].items():
  relative=Path(name);require(not relative.is_absolute()and '..'not in relative.parts and str(relative)==name,'relative dependency path')
  path=PACKAGES/relative;require(not any(p.is_symlink()for p in(path,*path.parents)),'symlink dependency')
  raw=path.read_bytes();require(pin(raw)==expected,'pinned dependency changed: '+name);inputs[path]=raw
 def module(name,relative):
  path=PACKAGES/relative;return load_module(name,path,inputs[path])
 common=module('_alpha_retained_common','alpha_block_capacity_source_r47_v1/original/COMMON_SOURCE.original.py')
 read,write=common.read,common.write;input_index_raw=read(ip);out.mkdir(parents=True)
 report=dict(schema='r47.alpha-complex-retained.source-report.v1',status='STARTING',started_time_ns=time.time_ns(),compiler_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None,full_SOURCE_admission=None,old_native_qualification_transferred=False)
 def compressed(name,value):
  raw=encode(value);packed=zlib.compress(raw,9);require(zlib.decompress(packed)==raw,'lossless source proof')
  return dict(codec='zlib',file=write(out/name,packed),decoded=pin(raw))
 try:
  alpha=module('_alpha_retained_capacity','alpha_block_capacity_source_r47_v1/SOURCE.py')
  code=invoke(alpha,[str(ALPHA/'SOURCE.py'),'--base-assembly',str(base),'--base-index',str(ip),'--output',str(out/'capacity')])
  require(code==0,'original frozen capacity entry must pass')
  capacity_report=parse(read(out/'capacity/REPORT.json'))
  require(capacity_report['status']=='PASS_ALPHA_EQUIVALENT_BLOCK_CAPACITY_SOURCE_ONLY'and all(capacity_report[k]for k in('all64_original14_passed','all_functions_and64_native_ssa_passed','all_declarations_unique')),'original complete capacity gate')
  verifier=module('_alpha_retained_original_package','complex_tocopy_retained_gradient_r47_v1/VERIFY_PACKAGE.py')
  invoke(verifier,[str(RETAINED/'VERIFY_PACKAGE.py')])
  spec=parse(inputs[RETAINED/'source/PATCH_SPEC.json']);evidence=parse(inputs[RETAINED/'source/SOURCE_EVIDENCE.json'])
  independent=module('_alpha_retained_independent','complex_tocopy_retained_gradient_r47_v1/source/INDEPENDENT_VERIFY.py')
  feature_proof=independent.verify(spec,evidence)
  parent=parse(read(ALPHA/'PARENT_SOURCE_INDEX.json'));capacity_index=parse(read(out/'capacity/STATIC_SOURCE_INDEX.json'))
  before,capacity={},{}
  for group,directory,count in GROUPS:
   require(len(parent[group])==len(capacity_index[group])==count and set(parent[group])==set(capacity_index[group]),'all110 exact members')
   before[group],capacity[group]={},{}
   for name,expected in parent[group].items():
    old=read(base/directory/name);new=read(out/'capacity/candidate'/directory/name)
    require(pin(old)==ident(expected)and pin(new)==ident(capacity_index[group][name]),'all110 physical input identities')
    before[group][name],capacity[group][name]=old,new
  require(pin(before['source82'][BP])==BUILDER,'original builder identity')
  builder=load_module('_alpha_retained_builder',base/'source82'/BP,before['source82'][BP])
  require(builder.LIMITS==parent['limits']==capacity_index['limits'],'all14 original limits')
  def source_reader(path,digest=None):
   raw=read(path);require(digest is None or pin(raw)['sha256']==digest,'source digest');return raw
  manifest=parse(capacity['source82'][MP])
  old_runtime,old_units,old_summary=builder.check_sources(parse(before['source82'][MP]),base/'source82'/PREFIX,source_reader)
  cap_runtime,cap_units,cap_summary=builder.check_sources(manifest,out/'capacity/candidate/source82'/PREFIX,source_reader)
  oldp,capp=builder.parse_source(old_runtime),builder.parse_source(cap_runtime)
  all_capacity=set(capacity_report['changed_functions']);excluded=set(args.exclude_capacity_function)
  require(len(excluded)==len(args.exclude_capacity_function)and excluded<=ALLOWED_EXCLUSIONS and excluded<=all_capacity,'explicit permitted capacity exclusions')
  active=all_capacity-excluded;features={row['name']for row in spec['functions']}
  require(len(all_capacity)==272 and len(features)==3 and not all_capacity&features,'disjoint272/3 original function populations')
  require(features<=set(capacity_report['excluded_functions']),'feature exclusions retained')
  paths={PREFIX+'/'+entry['path']for entry,raw,unit in old_units}|{RP};expected=dict(EXPECTED_COUNTS);exclusions=[]
  for name in sorted(excluded):
   old,compact=oldp['definitions'][name],capp['definitions'][name];a,b=body_counts(old),body_counts(compact);delta={k:a[k]-b[k]for k in a}
   require(delta['blocks']>0 and delta['instructions']>=0,'positive exclusion cost')
   for key,value in delta.items():expected[key]+=value
   exclusions.append(dict(function=name,original=pin(old),capacity=pin(compact),restored_delta=delta))
  if excluded:
   replacements={name:oldp['definitions'][name]for name in excluded}
   for name in paths:capacity['source82'][name]=rewrite_bodies(capacity['source82'][name],builder,replacements,capp['definitions'])
   capp=builder.parse_source(capacity['source82'][RP])
  for row in spec['functions']:require(oldp['definitions'][row['name']]==capp['definitions'][row['name']]==row['whole_before'].encode('ascii'),'excluded whole feature preimage')
  after={group:dict(files)for group,files in capacity.items()};after['source82']=apply_feature(capacity['source82'],spec)
  require(apply_feature(after['source82'],spec,reverse=True)==capacity['source82'],'complete feature inverse')
  replacements={name:capp['definitions'][name]for name in active};alternate=apply_feature(before['source82'],spec)
  for name in paths:alternate[name]=rewrite_bodies(alternate[name],builder,replacements,oldp['definitions'])
  require(all(raw==alternate[name]for name,raw in after['source82'].items()if name!=MP),'both capacity/feature application orders identical')
  finalp=builder.parse_source(after['source82'][RP]);require(finalp['signatures']==oldp['signatures'],'all4455 aggregate ABIs unchanged')
  require({key:finalp[key]for key in expected}==expected,'exact combined source counts')
  replacements={row['name']:row['whole_after'].encode('ascii')for row in spec['functions']}
  require(all(finalp['definitions'][name]==replacements.get(name,body)for name,body in capp['definitions'].items()),'all untouched bodies exact')
  final_manifest=copy.deepcopy(manifest);require('expected_native_sha256'not in final_manifest,'no inherited native result')
  final_manifest['name']='current97_alpha_complex_retained_r47_v1'
  final_manifest['runtime'].update(sha256=pin(after['source82'][RP])['sha256'],**expected)
  for row in final_manifest['units']:
   require('expected_object_sha256'not in row,'no inherited object result');row['sha256']=pin(after['source82'][PREFIX+'/'+row['path']])['sha256']
  after['source82'][MP]=encode(final_manifest);candidate=out/'candidate';endpoints={}
  for group,directory,count in GROUPS:
   endpoints[group]={}
   for name,raw in after[group].items():
    require(group=='source82'or raw==before[group][name],'all28 clients unchanged');endpoints[group][name]=write(candidate/directory/name,raw)
  runtime,units,summary=builder.check_sources(final_manifest,candidate/'source82'/PREFIX,source_reader)
  require(len(units)==64 and runtime==after['source82'][RP],'complete64 source gate');added_imports=[]
  for previous,current in zip(cap_units,units):
   oe,ob,ou=previous;ne,nb,nu=current
   require(oe['name']==ne['name']and oe['path']==ne['path'],'original unit order/ownership')
   require(nu['exports']==ou['exports']and set(ou['imports'])<=set(nu['imports']),'original exports/imports preserved')
   require(all(nu['imports'][n]==sig for n,sig in ou['imports'].items()),'original ABIs')
   for name in set(nu['imports'])-set(ou['imports']):
    require(name=='complex_ad_add_into_r46_v1'and PREFIX+'/'+ne['path']in spec['owners']and nu['imports'][name]==finalp['signatures'][name],'only exact donor import')
    added_imports.append(dict(unit=ne['name'],function=name))
  require(len(added_imports)==1,'one existing-function import')
  guard=module('_alpha_retained_ssa','alpha_block_capacity_source_r47_v1/original/NATIVE_SSA_CAPACITY_GUARD.py')
  declarations=module('_alpha_retained_unique','alpha_block_capacity_source_r47_v1/original/SSA_DECLARATION_UNIQUENESS.py')
  ssa=guard.verify(builder,runtime,units,inputs[ALPHA/'original/SSA_CHECK.original.py'],inputs[ALPHA/'original/SSA_PROFILE.json'])
  uniqueness=declarations.scan(builder,runtime,units)
  require(ssa['status']=='PASS_ORIGINAL_NATIVE_SSA_CAPACITY'and ssa['maximum_highest_slot']<=2047,'original native SSA capacity')
  require(uniqueness['status']=='PASS_COMPLETE_DECLARATION_UNIQUENESS'and uniqueness['aggregate_functions']==4455 and uniqueness['unit_function_instances']==4483,'all aggregate and unit declarations unique')
  external=sum(sum(name.decode()in unit['imports']for name in builder.CALL.findall(raw))for entry,raw,unit in units)
  index=dict(schema='r47.alpha-complex-retained-source.v1',status=STATUS,**expected,external_calls=external,unit_count=64,limits=builder.LIMITS,parent_index=dict(path=str(ip),**pin(input_index_raw)),actual_source=True,actual_cold=None,actual_native=None,**endpoints)
  inverse_sources=apply_feature(after['source82'],spec,reverse=True);replacements={name:oldp['definitions'][name]for name in active}
  for name in paths:inverse_sources[name]=rewrite_bodies(inverse_sources[name],builder,replacements,capp['definitions'])
  restored_manifest=copy.deepcopy(final_manifest);old_manifest=parse(before['source82'][MP])
  restored_manifest['name']=old_manifest['name'];restored_manifest['runtime']=copy.deepcopy(old_manifest['runtime'])
  for new,old in zip(restored_manifest['units'],old_manifest['units']):
   require({k:v for k,v in new.items()if k!='sha256'}=={k:v for k,v in old.items()if k!='sha256'},'only unit digest changes');new['sha256']=old['sha256']
  inverse_sources[MP]=encode(restored_manifest);require(inverse_sources==before['source82'],'all82 exact inverse to41fa')
  inverse=dict(schema='r47.alpha-complex-retained.complete110-inverse.v1',before_index=parent,frozen_capacity_index=capacity_index,after_index=index,groups={})
  for group,directory,count in GROUPS:
   inverse['groups'][group]={}
   for name,raw in before[group].items():
    final=after[group][name];inverse['groups'][group][name]=dict(before=pin(raw),after=pin(final),before_utf8=raw.decode(),after_utf8=final.decode())
    require(read(base/directory/name)==raw,'all110 parent files unchanged');require(read(candidate/directory/name)==final,'all110 final output readback')
  require(read(ip)==input_index_raw,'input index unchanged')
  require(all(read(path)==raw for path,raw in inputs.items()),'all dependencies unchanged')
  require(not any(n=='torch'or n.startswith('torch.')for n in sys.modules),'no Torch import')
  report.update(status=STATUS,source_index=write(out/'STATIC_SOURCE_INDEX.json',index),assembly=str(candidate),capacity_report=dict(path=str(out/'capacity/REPORT.json'),**pin(read(out/'capacity/REPORT.json'))),
   feature_projection=write(out/'FEATURE_SOURCE_PROOF.json',feature_proof),complete_inverse=compressed('COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib',inverse),
   native_ssa_proof=compressed('ORIGINAL_NATIVE_SSA_ALL_FUNCTIONS.json.zlib',ssa),declaration_uniqueness=compressed('COMPLETE_DECLARATION_UNIQUENESS.json.zlib',uniqueness),
   module_proof=write(out/'ORIGINAL64_ABI_AND_DAG_PROOF.json',dict(before=old_summary,frozen_capacity=cap_summary,after=summary,added_imports=added_imports,limits=builder.LIMITS)),
   original_capacity_functions=sorted(all_capacity),capacity_functions=sorted(active),explicit_capacity_exclusions=exclusions,feature_functions=sorted(features),overlapping_functions=[],unchanged_function_count=4455-len(active)-3,
   original_capacity_exclusions=capacity_report['excluded_functions'],both_application_orders_equal=True,all82_forward_inverse=True,all28_clients_unchanged=True,
   all64_original14_passed=True,all_functions_and64_native_ssa_passed=True,all_declarations_unique=True,original_native_ssa_limit=2047,
   counts=dict(**expected,external_calls=external,unit_count=64),limits=builder.LIMITS,actual_linked_image_bytes=None,inputs={str(path):pin(raw)for path,raw in inputs.items()})
 except BaseException as error:report.update(status='FAIL_ALPHA_COMPLEX_RETAINED_COMPOSED_SOURCE_ONLY',error=dict(type=type(error).__name__,text=str(error),traceback=traceback.format_exc()))
 report['finished_time_ns']=time.time_ns();receipt=write(out/'REPORT.json',report)
 write(out/'HANDOFF.json',dict(schema='r47.alpha-complex-retained.handoff.v1',status=report['status'],report=receipt,source_index=report.get('source_index'),assembly=report.get('assembly'),actual_cold=None,actual_native=None))
 print(json.dumps(dict(status=report['status'],report=receipt),sort_keys=True));return 0 if report['status']==STATUS else 1

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--base-assembly',type=Path,required=True);parser.add_argument('--base-index',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
 parser.add_argument('--exclude-capacity-function',action='append',default=[],choices=sorted(ALLOWED_EXCLUSIONS),help='restore exact41fa body for an explicit overlapping feature')
 return run(parser.parse_args())
if __name__=='__main__':raise SystemExit(main())
