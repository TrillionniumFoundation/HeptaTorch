#!/usr/bin/env python3
"""Freeze a pure unit-placement delta over the exact v19 recovery-r2 runtime."""
import argparse,base64,collections,copy,gzip,hashlib,io,json,os,sys,tarfile,types
from pathlib import Path

RUNTIME_SHA='d74470e6a7f7213839935413eea7a3fd8d64b213e4b029195f957b040c977eee'
MANIFEST_BEFORE_SHA='5d6b5b280cc218f4f436da33b3f06a56f211b9958e5fda2cbd01e5b5781ac3f0'
MANIFEST_AFTER_SHA='b02d2a50e6c342e738384af5e804715fcae9f566ba8392466eceebf17a441d4d'
PLAN_PINS={
 'search-04/moves.json':(550557,'d5d342ffe2b52dfcbba97dd559bba21d85b47237ba4f99640b38eb83cbe6fe55'),
 'search-04/unit-layout.json':(131416,'5ffaa6d40dfef9e6bfa20fdf4f98f6d88b2a827c02a477144386c7611ece2e43'),
 'search-04/manifest-after.json':(7992,MANIFEST_AFTER_SHA),
 'search-04/report.json':(88812,'dab46e1788e07b916f7bfec28644aa6469a6a4d6ea0b2d1737fbe6c67ade6f89'),
 'search04.py':(17147,'4942c47611307f05bf2e8deb2b367904b51603b3ce03fb3523aa77b26cd2073a'),
 'verify_plan.py':(4702,'88d69f7788269ccc0ff4b5bb3f5810c0568327a0fe0ecf4326a957c21bafd2a8'),
 'independent-verify/verify-report.json':(64804,'6a625dbbb7a07171e30fbc8d2954605cf6595b4806d8fda7515c480904c8cd1b'),
}
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('ascii')
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,'use -I -S -B')
 p=argparse.ArgumentParser()
 for n in ('repository','basis','plan-root','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(all(x.is_absolute()for x in(a.repository,a.basis,a.plan_root,a.output))and not a.output.exists(),'fresh absolute package')
 os.umask(0o077)
 parent=a.repository/'tools/current_runtime/rankn_f64_complex_joint_r41_v1'
 index_raw=(parent/'INPUTS.json').read_bytes();raw=(parent/'apply.py').read_bytes()
 need(sha(index_raw)=='d40dae1be8e46854eedf206cf0eea121e528dd785683325254465c88a9bc4230','fixed v19 package index')
 need(sha(raw)=='006bfdd497bd5b709479f683818c776d149c2b40481958fd2f47ff845b443283','fixed static engine')
 A=types.ModuleType('fixed_v19_static_engine');A.__file__=str(parent/'apply.py');exec(compile(raw,A.__file__,'exec'),A.__dict__)
 watch={}
 def read(path,digest=None):
  b,s=A.read(path);need(digest is None or sha(b)==digest,'input SHA '+str(path))
  if str(path)in watch:need(watch[str(path)]==(b,s),'repeat input identity '+str(path))
  watch[str(path)]=(b,s);return b
 read(parent/'INPUTS.json',sha(index_raw));read(parent/'apply.py',sha(raw))
 old_contract=json.loads(read(parent/'CONTRACT.json','47101f83d89386266d555f774794e20cacb4a2d0a38753130212bdfb6adda624'))
 generator=read(Path(__file__).resolve())
 plans={}
 for rel,(size,digest)in PLAN_PINS.items():
  b=read(a.plan_root/rel,digest);need(len(b)==size,'plan bytes '+rel);plans[rel]=b
 prior=json.loads(plans['search-04/report.json']);verified=json.loads(plans['independent-verify/verify-report.json'])
 need(prior['external_calls_before']==32764 and prior['external_calls_after']==32068 and prior['net_moved_functions']==941,'frozen plan result')
 need(verified['status']=='PASS_INDEPENDENT_IN_MEMORY_REPLAY'and len(verified['steps'])==222 and verified['external_calls']==32068,'independent plan replay')
 tools={}
 for rel,pin in old_contract['tools'].items():
  b=read(a.basis/rel,pin['sha256']);need(len(b)==pin['bytes'],'tool complete bytes');tools[rel]=b
 bp=a.basis/'tools/current_runtime/build.py';B=types.ModuleType('fixed_builder');B.__file__=str(bp);exec(compile(tools['tools/current_runtime/build.py'],str(bp),'exec'),B.__dict__)
 need(B.LIMITS==old_contract['limits']and len(B.LIMITS)==14,'fourteen original limits')
 sr=a.basis/'tools/current_runtime/source';before_raw=read(sr/'manifest.json',MANIFEST_BEFORE_SHA);before=json.loads(before_raw)
 runtime,units,before_check=B.check_sources(before,sr,read)
 need(sha(runtime)==RUNTIME_SHA and len(units)==42,'complete exact v19 runtime and units')
 parsed=B.parse_source(runtime);defs=parsed['definitions'];need(len(defs)==3964,'complete core function count')
 target_layout=json.loads(plans['search-04/unit-layout.json']);target_owner={}
 core_names={e['name']for e,_,_ in units if e['name']not in B.SUPPORT}
 need(set(target_layout)==core_names and len(core_names)==40,'all core unit membership')
 for unit,names in target_layout.items():
  need(names and len(names)==len(set(names)),'unique ordered functions in '+unit)
  for name in names:need(name in defs and name not in target_owner,'one target core owner');target_owner[name]=unit
 need(set(target_owner)==set(defs),'complete target core ownership')
 providers={};old_owner={};body_index={}
 for ent,b,up in units:
  for name in up['exports']:
   need(name not in providers,'unique original global provider')
   providers[name]=(ent['name'],up['definitions'][name])
  if ent['name']not in B.SUPPORT:
   for name,body in up['definitions'].items():
    need(name not in old_owner and defs[name]==body,'unchanged complete original core function')
    old_owner[name]=ent['name'];body_index[name]={'bytes':len(body),'sha256':sha(body),'before':ent['name'],'after':target_owner[name]}
 need(set(old_owner)==set(defs),'complete original ownership')
 next_providers={name:(target_owner.get(name,owner),body)for name,(owner,body)in providers.items()}
 data={before['runtime']['path']:runtime};after=copy.deepcopy(before);after.pop('expected_native_sha256',None);changed_units=[]
 for i,(ent,b,up)in enumerate(units):
  unit=ent['name']
  if unit in B.SUPPORT:new=b
  else:
   names=target_layout[unit];local=set(names);imports=set()
   for name in names:
    for call in B.CALL.findall(defs[name]):
     callee=call.decode('ascii')
     if callee not in local:
      need(callee in next_providers and next_providers[callee][0]!=unit,'resolved exact external provider')
      imports.add(callee)
   if names==list(up['definitions'])and imports==set(up['imports']):new=b
   else:
    hdr=b.split(b'\n',1)[0]+b'\nexports('+','.join(names).encode('ascii')+b')\n'
    exts=b''.join(next_providers[n][1].split(b'\n',1)[0].split(b' entry(',1)[0]+b' external()\n'for n in sorted(imports))
    new=hdr+exts+b''.join(defs[n]for n in names)
  data[ent['path']]=new;after['units'][i]['sha256']=sha(new)
  if new!=b:
   after['units'][i].pop('expected_object_sha256',None);changed_units.append(unit)
 need(js(after)==plans['search-04/manifest-after.json'],'entire frozen target manifest including original metadata')
 def memory(path,digest):
  b=data[str(path.relative_to(sr))];need(sha(b)==digest,'target source pin');return b
 same,new_units,after_check=B.check_sources(after,sr,memory);need(same==runtime,'whole aggregate exact bytes')
 new_defs={n:b for e,_,up in new_units if e['name']not in B.SUPPORT for n,b in up['definitions'].items()}
 need(new_defs==defs,'all 3964 whole function bodies exact')
 def census(us):return sum(sum(n.decode('ascii')in up['imports']for n in B.CALL.findall(b))for _,b,up in us)
 need([census(units),census(new_units)]==[32764,32068],'complete source call-site census')
 # Independent owner replay also preserves function ordering by appending moves in recorded order.
 owners=dict(old_owner);groups={e['name']:list(up['definitions'])for e,_,up in units if e['name']not in B.SUPPORT}
 edges=[]
 for ent,b,up in units:
  for name,body in up['definitions'].items():
   for callee,count in collections.Counter(c.decode('ascii')for c in B.CALL.findall(body)).items():
    local=callee in up['definitions'];resolved=ent['name']if local else providers[callee][0]
    edges.append((name if ent['name']not in B.SUPPORT else None,ent['name'],callee if resolved not in B.SUPPORT else None,resolved,count))
 def owner_calls():
  return sum(w for caller,ou,callee,ov,w in edges if owners.get(caller,ou)!=owners.get(callee,ov))
 moves=json.loads(plans['search-04/moves.json']);steps=[];current=owner_calls();need(current==32764,'independent initial owner census')
 for i,step in enumerate(moves['ordered_steps']):
  need(current==step['before_calls'],'recorded step initial count')
  for move in step['moves']:
   name=move['function'];need(owners[name]==move['before']and body_index[name]['bytes']==move['bytes']and body_index[name]['sha256']==move['sha256'],'recorded whole-function move')
   groups[move['before']].remove(name);groups[move['after']].append(name);owners[name]=move['after']
  current=owner_calls();need(current==step['after_calls']and current<=32768,'recorded intermediate call count')
  steps.append({'step':i,'calls':current,'moved':len(step['moves'])})
 need(len(steps)==222 and current==32068 and owners==target_owner and groups==target_layout,'222-step complete layout inverse witness')
 need(sum(old_owner[n]!=target_owner[n]for n in defs)==941,'net 941 moved functions')
 states={};layouts={}
 first=next(iter(defs.values()));header=runtime[:runtime.index(first)]
 for side,mr,us,check,calls in [('before',before_raw,units,before_check,32764),('after',js(after),new_units,after_check,32068)]:
  layouts[side]={}
  for ent,b,up in us:
   name=ent['name']
   if name in B.SUPPORT:layouts[side][name]={'support':True}
   else:
    names=list(up['definitions']);prefix=b[:b.index(up['definitions'][names[0]])]
    need(prefix+b''.join(defs[n]for n in names)==b,'complete unit split')
    layouts[side][name]={'prefix':prefix.decode('ascii'),'definitions':names}
  states[side]={'manifest':{'bytes':len(mr),'sha256':sha(mr)},'runtime':{'bytes':len(runtime),'sha256':sha(runtime)},'runtime_header':header.decode('ascii'),'function_order':list(defs),'source_check':check,'external_calls':calls}
 contract={'schema':'heptatorch.rankn-capacity.exact-transform.r41.v1','tools':{rel:{'bytes':len(b),'sha256':sha(b)}for rel,b in tools.items()},'limits':B.LIMITS,'changed_functions':[],'added_functions':[],'before':states['before'],'after':states['after'],'placement_only':True,'native_semantics_changed':False}
 applier=raw.replace(b'rankn-f64-complex-joint',b'rankn-capacity').replace(b'Exact reversible cumulative rank-N F64 and complex source transform.',b'Exact reversible pure unit-placement capacity source transform.')
 anchor=b" src,dst=('after','before')if a.reverse else('before','after')"
 guard=b" need(c['placement_only'] and not c['native_semantics_changed'] and c['changed_functions']==c['added_functions']==[],'pure placement contract')\n need(c['before']['runtime']==c['after']['runtime'] and c['before']['function_order']==c['after']['function_order'] and c['before']['runtime_header']==c['after']['runtime_header'],'identical complete aggregate contract')\n need([c[s]['external_calls'] for s in ('before','after')]==[32764,32068],'fixed placement call census')\n"
 need(applier.count(anchor)==1,'one pure placement guard location');applier=applier.replace(anchor,guard+anchor)
 files={'apply.py':applier,'CONTRACT.json':js(contract),'functions.json':js({}),'manifest-before.json':before_raw,'manifest-after.json':js(after),'unit-layout.json.gz.b64':base64.encodebytes(gzip.compress(js(layouts),mtime=0))}
 need(set(files)==A.FILES,'six fixed static payload files')
 inputs={'schema':'heptatorch.rankn-capacity.package-inputs.r41.v1','files':{n:{'bytes':len(b),'sha256':sha(b)}for n,b in files.items()}}
 for name,b in files.items():A.write(a.output/name,b)
 A.write(a.output/'INPUTS.json',js(inputs));A.write(a.output/'freeze.py',generator)
 for path,(b,s)in watch.items():need(A.read(Path(path))==(b,s),'all frozen input bytes and nine physical fields unchanged')
 proof={'schema':'heptatorch.rankn-capacity.static-proof.r41.v1','status':'PASS_STATIC_SOURCE_ONLY','runtime':states['before']['runtime'],'manifest_before':states['before']['manifest'],'manifest_after':states['after']['manifest'],'functions':3964,'units':42,'core_units':40,'support_units_unchanged':True,'changed_unit_files':changed_units,'function_body_changes':0,'global_abi_changes':0,'net_moved_functions':941,'calls_before_after':[32764,32068],'freed_slots':696,'remaining_slots':700,'step_replay':steps,'body_index':body_index,'limits':B.LIMITS,'tools':contract['tools'],'source_checks':{'before':before_check,'after':after_check},'inputs':{path:s for path,(_,s)in watch.items()},'static_files':inputs['files'],'native_executions':0,'cold_build_performed':False,'runtime_qualified':False,'full_pytorch_rewrite_complete':False}
 proofraw=js(proof);A.write(a.output/'PROOF.json',proofraw)
 archive_members={**{'plan/'+name:b for name,b in plans.items()},'PROOF.json':proofraw,'freeze.py':generator}
 index=js({name:{'bytes':len(b),'sha256':sha(b)}for name,b in archive_members.items()});archive_members['INDEX.json']=index
 stream=io.BytesIO()
 with tarfile.open(fileobj=stream,mode='w:xz',preset=6)as tf:
  for name,b in sorted(archive_members.items()):
   ent=tarfile.TarInfo(name);ent.size=len(b);ent.mode=0o600;ent.mtime=0;tf.addfile(ent,io.BytesIO(b))
 archive=stream.getvalue()
 with tarfile.open(fileobj=io.BytesIO(archive),mode='r:xz')as tf:
  need(len(tf.getmembers())==len(archive_members),'all proof members')
  for ent in tf.getmembers():need(ent.isfile()and tf.extractfile(ent).read()==archive_members[ent.name],'complete proof archive readback')
 A.write(a.output/'source-proof.tar.xz',archive)
 result={'status':'PASS_STATIC_PACKAGE_ONLY','INPUTS':{'bytes':len(js(inputs)),'sha256':sha(js(inputs))},'manifest_after':states['after']['manifest'],'runtime':states['after']['runtime'],'functions':3964,'units':42,'calls_before_after':[32764,32068],'remaining_slots':700,'proof':{'bytes':len(proofraw),'sha256':sha(proofraw)},'proof_archive':{'bytes':len(archive),'sha256':sha(archive)},'native_executions':0}
 A.write(a.output/'freeze-report.json',js(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
