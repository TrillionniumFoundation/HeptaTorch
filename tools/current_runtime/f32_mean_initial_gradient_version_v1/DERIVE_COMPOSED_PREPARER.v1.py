#!/usr/bin/env python3
"""Exact additive derivation of the frozen broadcast complete113 preparer."""
import ast,hashlib,json
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
OUT=B/'owner/f32-mean-initial-gradient-version-v1/composition-v1'
OLD=B/'precision/f32-broadcast-sum-order-v1/PREPARE_COMPLETE113.py'
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 before=OLD.read_bytes();need(pin(before)==dict(bytes=9885,sha256='1a6bd81d2c6950bbd143e2edc294abb7491378d6a3b2a1118e3f06951df9f72d',git_blob_sha='042f45aab3f0d3acd65a8a697735a6a263fd52e9'),'frozen complete original controller')
 edits=[]
 def edit(old,new):edits.append(dict(before=old,after=new,occurrences=1))
 edit('"""New source identity: exact three private clones and one scoped reduce patch."""','"""New complete b7 + broadcast sum + mean owned-gradient source identity."""')
 edit("for n in('package','entry','patch','output'):","for n in('package','entry','patch','mean-patch','output'):")
 edit("ap.add_argument('--patch-sha256',required=True);q=ap.parse_args();", "ap.add_argument('--patch-sha256',required=True);ap.add_argument('--mean-sha256',required=True);q=ap.parse_args();")
 edit("schema='heptatorch.F32.broadcast-row-sum.complete113-source.v1'","schema='heptatorch.F32.broadcast-row-and-mean.complete113-source.v1'")
 edit("  c=E.load(q.package);report['parent_source_check']=E.check(c);need(len(c['data'])==113 and pin(c['data'][ROOT])==RUNTIME,'whole original113')\n", """  c=E.load(q.package);report['parent_source_check']=E.check(c);need(len(c['data'])==113 and pin(c['data'][ROOT])==RUNTIME,'whole original113')
  mb,mv=E.read(q.mean_patch,dict(bytes=59903,sha256=q.mean_sha256));mp=E.parse(mb)
  need(pin(mb)==dict(bytes=59903,sha256='bf9953f9fce8a8a260885f08097c4bd9c0883b911bbdb1037152baa6b14be12d'),'fixed complete mean patch')
  mean_name='expm1_previous_incoming_describe';mean_unit='source82/tools/current_runtime/source/units/scan3920v1_02.hepta'
  need(list(mp['changed'])==[mean_name] and mp['additions']=={} and mp['unit']==mean_unit,'one complete independent mean body')
  mean_change=mp['changed'][mean_name];mean_before=mean_change['before'].encode();mean_after=mean_change['after'].encode();mean_old_unit=c['data'][mean_unit]
  need(whole(c['data'][ROOT],mean_name)==mean_before and whole(mean_old_unit,mean_name)==mean_before,'exact mean parent body in b7 runtime and unit')
  need(pin(mean_before)=={k:mean_change['before_pin'][k]for k in ('bytes','sha256')}and pin(mean_after)=={k:mean_change['after_pin'][k]for k in ('bytes','sha256')},'both complete mean body pins')
  v=mean_before
  for x in mp['edits']:v=one(v,x['before'].encode(),x['after'].encode())
  need(v==mean_after and mean_after.count(b' = ')==mean_before.count(b' = ')+3,'complete mean three-op forward')
  for x in reversed(mp['edits']):v=one(v,x['after'].encode(),x['before'].encode())
  need(v==mean_before and mean_before.splitlines()[0]==mean_after.splitlines()[0],'complete mean inverse and ABI')
  need([x for x in mean_before.splitlines()if b' = call('in x]==[x for x in mean_after.splitlines()if b' = call('in x],'complete mean calls/effects unchanged')
  mean_new_unit=one(mean_old_unit,mean_before,mean_after)
  need(pin(mean_old_unit)=={k:mp['unit_before'][k]for k in ('bytes','sha256')}and pin(mean_new_unit)=={k:mp['unit_after'][k]for k in ('bytes','sha256')},'complete fixed mean unit inverse')
""")
 edit("  heads=lambda x:re.findall(rb'^fn [^\\n]+',x,re.M);", "  newraw=one(newraw,mean_before,mean_after)\n  need(newraw[:-len(tail)].replace(mean_after,mean_before).replace(a,b)==c['data'][ROOT],'complete combined runtime reverse')\n  heads=lambda x:re.findall(rb'^fn [^\\n]+',x,re.M);")
 edit("need(counts==p['expected_counts'],'whole independent population')","need(counts==dict(p['expected_counts'],instructions=p['expected_counts']['instructions']+3),'whole independent combined population')")
 edit("m['name']='current4671-public-f32-broadcast-row-sum-v1'","m['name']='current4671-public-constant-broadcast-mean-v1'")
 edit("   if 'source82/tools/current_runtime/source/'+row['path']==unit:row['sha256']=pin(newunit)['sha256'];touched.append(row['name'])\n", "   if 'source82/tools/current_runtime/source/'+row['path']==unit:row['sha256']=pin(newunit)['sha256'];touched.append(row['name'])\n   if 'source82/tools/current_runtime/source/'+row['path']==mean_unit:row['sha256']=pin(mean_new_unit)['sha256'];touched.append(row['name'])\n")
 edit("need(len(touched)==1,'exact one changed unit');changes={ROOT:newraw,unit:newunit,MANIFEST:enc(m)};", "need(len(touched)==2,'exact two disjoint changed units');changes={ROOT:newraw,unit:newunit,mean_unit:mean_new_unit,MANIFEST:enc(m)};")
 edit("schema='heptatorch.F32.broadcast-row-sum.source-derivation.v1'","schema='heptatorch.F32.broadcast-row-and-mean.source-derivation.v1'")
 edit("changed_functions=['reduce'],added_private_functions=newnames,scope=p['scope'],", "changed_functions=['reduce',mean_name],added_private_functions=newnames,scope=p['scope'],mean_patch=pin(mb),mean_scope=mp['semantic_scope'],")
 edit("len(unchanged)==109", "len(unchanged)==108")
 edit("'all109 unchanged and four exact complete edits'", "'all108 unchanged and five exact complete edits'")
 edit("last,lastv=E.read(q.patch,pin(pb));need(last==pb and lastv==pv and q.entry.read_bytes()==eraw,'whole fixed controls unchanged')", "last,lastv=E.read(q.patch,pin(pb));mlast,mlastv=E.read(q.mean_patch,pin(mb));need(last==pb and lastv==pv and mlast==mb and mlastv==mv and q.entry.read_bytes()==eraw,'whole fixed controls unchanged')")
 edit("schema='heptatorch.F32.broadcast-row-sum.complete-source-inverses.v1',patch=p,", "schema='heptatorch.F32.broadcast-row-and-mean.complete-source-inverses.v1',patch=p,mean_patch=mp,mean_unit=mean_unit,mean_unit_before=mean_old_unit.decode(),mean_unit_after=mean_new_unit.decode(),")
 edit("original_functions_other_than_reduce_wholly_unchanged=True", "original_functions_other_than_two_patched_bodies_wholly_unchanged=True")
 edit("unit=pin(newunit),source_counts=counts", "unit=pin(newunit),mean_unit=pin(mean_new_unit),source_counts=counts")
 edit("parent_input_versions=c['versions'],candidate_input_versions=nc['versions']", "parent_input_versions={k:list(map(str,v))for k,v in c['versions'].items()},candidate_input_versions={k:list(map(str,v))for k,v in nc['versions'].items()}")
 after=before.decode()
 for e in edits:
  need(after.count(e['before'])==1,'unique complete derivation edit: '+e['before'][:70]);after=after.replace(e['before'],e['after'])
 check=after
 for e in reversed(edits):
  need(check.count(e['after'])==1,'unique inverse edit');check=check.replace(e['after'],e['before'])
 need(check.encode()==before,'whole controller inverse');ast.parse(after)
 OUT.mkdir(exist_ok=False)
 raw=after.encode();(OUT/'PREPARE_COMPLETE113.v1.py').write_bytes(raw)
 rel=dict(schema='heptatorch.mean-broadcast.complete-controller-inverse.v1',before=before.decode(),after=after,edits=edits,before_pin=pin(before),after_pin=pin(raw),AST_parsed_only=True,original_resource_and_source_algorithms_unchanged=True)
 (OUT/'COMPLETE_CONTROLLER_RELATION.json').write_bytes(enc(rel));print(json.dumps(dict(controller=pin(raw),edits=len(edits))))
if __name__=='__main__':main()
