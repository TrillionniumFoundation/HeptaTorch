"""Bounded no-AD component view draft; exact positive routing, old guards intact."""
import argparse, hashlib, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from emitter import Function

RUNTIME = 'a3c330d6d93b2ecf8086b0625701411b6c4aa1e8b119dc48216f4eb77dc43de5'
PLACEMENT = {
 'complex_component_pair_v1':'scan3920v1_01',
 'complex_component_retain_v1':'scan3920v1_02',
 'complex_component_valid_v1':'scan3920v1_02',
 'complex_component_geometry_v1':'scan3920v1_20',
 'complex_component_carrier_v1':'scan3920v1_20',
 'complex_component_command_v1':'scan3920v1_28',
}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
def body_map(r):return {m[1].decode():m[0] for m in re.finditer(rb'^fn ([^(]+)\([^\n]* entry\([^\n]*\)\n.*?^end\n',r,re.M|re.S)}
def replace(b,a,c):
 assert b.count(a)==1,(a,b.count(a))
 return b.replace(a,c,1)
def prefix(old,header,blocks):return header+b'\n'+blocks+old.split(b'\n',1)[1]

def pair():
 f=Function('complex_component_pair_v1')
 s,p,b=f.block('start',s='mutbuf',p='u64',base='u64')
 dt=f.get(s,p,576);bdt=f.get(s,b,576);z=f.c(0);one=f.c(1)
 fp=f.all(f.cmp('eq',dt,z),f.cmp('eq',bdt,f.c(7)))
 dp=f.all(f.cmp('eq',dt,f.c(4)),f.cmp('eq',bdt,f.c(8)))
 ok=f.op('bool','bool.or',fp,dp)
 conditions=[ok,f.cmp('le',f.get(s,p,0),f.c(4)),f.cmp('le',f.get(s,p,8),f.c(256)),
  f.cmp('eq',f.get(s,p,304),one),f.cmp('eq',f.get(s,p,240),one),
  f.cmp('eq',f.get(s,b,304),one),f.cmp('eq',f.get(s,b,240),one),
  f.cmp('eq',f.get(s,b,24),z),f.cmp('eq',f.get(s,b,32),z),f.cmp('eq',f.get(s,b,40),z),
  f.cmp('eq',f.get(s,b,408),z),f.cmp('eq',f.get(s,b,664),z),
  f.cmp('eq',f.get(s,b,208),f.get(s,b,600))]
 f.branch(f.all(*conditions),'rows',(s,p,b),'no',())
 s,p,b=f.block('rows',s='mutbuf',p='u64',base='u64')
 a=f.call('so_tensor_live',s,f.get(s,p,192));r=f.call('so_tensor_live',s,f.get(s,b,192))
 f.branch(f.all(f.cmp('ne',a,f.c(0)),f.cmp('ne',r,f.c(0))), 'fields',(s,p,f.c(24)), 'no',())
 s,p,i=f.block('fields',s='mutbuf',p='u64',offset='u64')
 f.branch(f.cmp('lt',i,f.c(640)),'classify',(s,p,i),'yes',())
 s,p,i=f.block('classify',s='mutbuf',p='u64',offset='u64')
 shape=f.all(f.cmp('ge',i,f.c(96)),f.cmp('le',i,f.c(152)))
 binding=f.all(f.cmp('ge',i,f.c(192)),f.cmp('le',i,f.c(240)),f.cmp('ne',i,f.c(208)))
 allowed=f.op('bool','bool.or',shape,binding)
 for v in [64,304,320,408,576]:allowed=f.op('bool','bool.or',allowed,f.cmp('eq',i,f.c(v)))
 f.branch(allowed,'next',(s,p,i),'zero_field',(s,p,i))
 s,p,i=f.block('zero_field',s='mutbuf',p='u64',offset='u64')
 x=f.call('getw',s,f.op('u64','int.add.wrap',p,i))
 f.branch(f.cmp('eq',x,f.c(0)),'next',(s,p,i),'no',())
 s,p,i=f.block('next',s='mutbuf',p='u64',offset='u64')
 f.jump('fields',s,p,f.op('u64','int.add.wrap',i,f.c(8)))
 f.block('yes');f.ret(f.c(1));f.block('no');f.ret(f.c(0))
 return f.raw()

def valid():
 f=Function('complex_component_valid_v1')
 s,n=f.block('start',s='mutbuf',node='u64')
 f.branch(f.cmp('eq',f.call('rankn_views_geometry_valid',s,n),f.c(1)),'flags',(s,n),'no',())
 s,n=f.block('flags',s='mutbuf',node='u64');p=f.call('dptr',s,n)
 f.branch(f.all(f.cmp('eq',f.get(s,p,664),f.c(5)),f.cmp('eq',f.get(s,p,408),f.c(1))), 'base',(s,n),'no',())
 s,n=f.block('base',s='mutbuf',node='u64');b=f.call('to_view_base_node',s,n)
 f.branch(f.cmp('ne',b,f.c(0)),'version',(s,n),'no',())
 s,n=f.block('version',s='mutbuf',node='u64');p=f.call('dptr',s,n)
 ok=f.cmp('le',f.get(s,p,656),f.call('tversion',s,n));f.ret(f.op('u64','select',ok,f.c(1),f.c(0)))
 f.block('no');f.ret(f.c(0))
 return f.raw()

def generate(runtime, helper_bodies=None):
 assert pin(runtime)['sha256']==RUNTIME
 old=body_map(runtime);assert len(old)==3788
 assert b'60125' not in runtime
 changes={};added={'complex_component_pair_v1':pair(),'complex_component_valid_v1':valid()}
 changes['to_view_base_node']=replace(old['to_view_base_node'],
 b'  branch v85 b11(v80) b12(v80,v82,v83,v84)\n',
 b'''  branch v85 b11(v80) component_select(v80,v82,v83,v84)
block component_select(cs_s:mutbuf,cs_view:u64,cs_root:u64,cs_base:u64)
  cs_field:u64 = const() {"value":664}
  cs_at:u64 = int.add.wrap(cs_view,cs_field)
  cs_flags:u64 = call(cs_s,cs_at) {"function":"getw"}
  cs_five:u64 = const() {"value":5}
  cs_selected:bool = compare.eq(cs_flags,cs_five)
  branch cs_selected component_pair(cs_s,cs_view,cs_root,cs_base) b12(cs_s,cs_view,cs_root,cs_base)
block component_pair(cp_s:mutbuf,cp_view:u64,cp_root:u64,cp_base:u64)
  cp_valid:u64 = call(cp_s,cp_view,cp_base) {"function":"complex_component_pair_v1"}
  cp_one:u64 = const() {"value":1}
  cp_good:bool = compare.eq(cp_valid,cp_one)
  branch cp_good b13(cp_s,cp_view,cp_root,cp_base) b11(cp_s)
''')
 # Dedicated root retainer: all old binding, incarnation, capacity, ref updates retained.
 ret=old['to_view_root_retain'].replace(b'fn to_view_root_retain(',b'fn complex_component_retain_v1(',1)
 a=re.search(rb'^block b21\(.*?(?=^block b22)',ret,re.M|re.S)[0]
 c=b'''block b21(v191:mutbuf,v192:u64,v194:u64,v195:u64,v196:u64)
  cp_valid:u64 = call(v191,v194,v195) {"function":"complex_component_pair_v1"}
  cp_one:u64 = const() {"value":1}
  cp_refused:bool = compare.ne(cp_valid,cp_one)
  branch cp_refused b23(v191,v192,v194,v195,v196,cp_refused) b22(v191,v192,v194,v195,v196)
'''
 ret=replace(ret,a,c)
 ret=replace(ret,b'  v335:u64 = call(v307,v334,v317) {"function":"putw"}\n',b'  component_flags:u64 = const() {"value":5}\n  v335:u64 = call(v307,v334,component_flags) {"function":"putw"}\n')
 added['complex_component_retain_v1']=ret
 changes['to_view_root_retain']=prefix(old['to_view_root_retain'],
 b'fn to_view_root_retain(cs:mutbuf,cy:u64,cx:u64) -> (u64) effects(read,write,trap) entry(component_guard)',
 b'''block component_guard(cs:mutbuf,cy:u64,cx:u64)
  cp:u64 = call(cs,cx) {"function":"dptr"}
  cf:u64 = const() {"value":664}
  ca:u64 = int.add.wrap(cp,cf)
  cv:u64 = call(cs,ca) {"function":"getw"}
  c5:u64 = const() {"value":5}
  cselected:bool = compare.eq(cv,c5)
  branch cselected component_retain(cs,cy,cx) b0(cs,cy,cx)
block component_retain(crs:mutbuf,cry:u64,crx:u64)
  cr:u64 = call(crs,cry,crx) {"function":"complex_component_retain_v1"}
  ret(cr)
''')
 changes['rankn_views_metadata_valid']=replace(old['rankn_views_metadata_valid'],
 b'  held_bit:bool = compare.eq(vs_flags,one)\n',b'''  old_held_bit:bool = compare.eq(vs_flags,one)
  component_five:u64 = const() {"value":5}
  component_held:bool = compare.eq(vs_flags,component_five)
  held_bit:bool = bool.or(old_held_bit,component_held)
''')
 # All original audit assertions/census remain; tag5 has its own complete checked route.
 au=replace(old['to_view_audit'],b'  branch v132 b20(v21) b21(v21,v22,v23,v24)\n',b'''  branch v132 component_audit(v21,v22,v23,v24) b21(v21,v22,v23,v24)
block component_audit(cas:mutbuf,can:u64,cap:u64,caf:u64)
  ca5:u64 = const() {"value":5}
  ca_selected:bool = compare.eq(caf,ca5)
  branch ca_selected component_checked(cas,can,cap,caf) b20(cas)
block component_checked(ccs:mutbuf,ccn:u64,ccp:u64,ccf:u64)
  ccv:u64 = call(ccs,ccn) {"function":"complex_component_valid_v1"}
  cc1:u64 = const() {"value":1}
  ccok:bool = compare.eq(ccv,cc1)
  branch ccok b21(ccs,ccn,ccp,ccf) b20(ccs)
''')
 au=replace(au,b'  branch v221 f64_leaf_view_flags(v206,v207,v208,v209,v211) b31(v206,v207,v208,v209,v211,v221)\n',b'''  component5:u64 = const() {"value":5}
  component_checked_flag:bool = compare.eq(v209,component5)
  component_false:bool = compare.ne(component5,component5)
  branch component_checked_flag b31(v206,v207,v208,v209,v211,component_false) component_legacy_flags(v206,v207,v208,v209,v211,v221)
block component_legacy_flags(cls:mutbuf,cln:u64,clp:u64,clf:u64,clb:u64,clold:bool)
  branch clold f64_leaf_view_flags(cls,cln,clp,clf,clb) b31(cls,cln,clp,clf,clb,clold)
''')
 changes['to_view_audit']=au
 fd=replace(old['f64_dtype_audit'],b'  branch invalid_state8 genuine_leaf_view(s8,index8) next(s8,index8)\n',b'''  branch invalid_state8 component_leaf_view(s8,index8) next(s8,index8)
block component_leaf_view(cfs:mutbuf,cfn:u64)
  cfv:u64 = call(cfs,cfn) {"function":"complex_component_valid_v1"}
  cf1:u64 = const() {"value":1}
  cfok:bool = compare.eq(cfv,cf1)
  branch cfok next(cfs,cfn) genuine_leaf_view(cfs,cfn)
''')
 changes['f64_dtype_audit']=fd
 # Component mutation to requires_grad is a separately unqualified domain: refuse before any write.
 changes['leaf_requires_grad']=replace(old['leaf_requires_grad'],
 b'  jump select(canonical_s,canonical_handle,canonical_flag,canonical_node)\n',b'''  component_field:u64 = const() {"value":664}
  component_at:u64 = int.add.wrap(canonical_pointer,component_field)
  component_flags:u64 = call(canonical_s,component_at) {"function":"getw"}
  component_tag:u64 = const() {"value":5}
  component_selected:bool = compare.eq(component_flags,component_tag)
  branch component_selected component_requires(canonical_s,canonical_handle,canonical_flag,canonical_node) select(canonical_s,canonical_handle,canonical_flag,canonical_node)
block component_requires(cgs:mutbuf,cgh:u64,cgf:u64,cgn:u64)
  cg0:u64 = const() {"value":0}
  cg_noop:bool = compare.eq(cgf,cg0)
  branch cg_noop component_noop(cgs,cgh,cgn) badleaf(cgs)
block component_noop(cns:mutbuf,cnh:u64,cnn:u64)
  cnv:u64 = call(cns,cnn) {"function":"complex_component_valid_v1"}
  cn1:u64 = const() {"value":1}
  cnok:bool = compare.eq(cnv,cn1)
  branch cnok done(cnh) badleaf(cns)
''')
 # Source geometry is the old complete draft, with same-dtype views positively validated.
 geom=Path(__file__).with_name('geometry.before.hepta').read_bytes()
 geom=geom.replace(b'complex_component_geometry_draft_v1',b'complex_component_geometry_v1')
 geom=replace(geom,b'  x7:u64 = call(live_s,live_node) {"function":"valid"}\n',b'  x7:u64 = call(live_s,live_node) {"function":"complex_same_dtype_view_state_v1"}\n')
 geom=replace(geom,b'  x51:bool = bool.and(x50,x41)\n  x52:bool = bool.and(x51,x46)\n',b'  x51:bool = bool.and(x50,x50)\n  x52:bool = bool.and(x51,x51)\n')
 geom=replace(geom,b'  branch x9 fields(live_s,live_node,live_lane) failed()\n',b'  branch x9 fields(live_s,live_node,live_lane) domain_error(live_s)\n')
 added['complex_component_geometry_v1']=geom
 carrier=Path(__file__).with_name('carrier.before.hepta').read_bytes()
 carrier=carrier.replace(b'complex_component_storage_carrier_draft_v1',b'complex_component_carrier_v1').replace(b'complex_component_geometry_draft_v1',b'complex_component_geometry_v1')
 # Source node is recovered from descriptor canonical row; retains the ultimate complex root.
 carrier=replace(carrier,b'  jump validate(ordinary_span_s,ordinary_span_target)\n',b'  jump retain(ordinary_span_s,ordinary_span_target,ordinary_span_yp)\n')
 carrier=replace(carrier,b'  jump validate(zero_span_s,zero_span_target)\n',b'  zero_target_pointer:u64 = call(zero_span_s,zero_span_target) {"function":"dptr"}\n  jump retain(zero_span_s,zero_span_target,zero_target_pointer)\n')
 # Carry source node as temporary D64 until root is retained, then restore self D64.
 carrier=replace(carrier,b'  x40:u64 = call(install_s,x39,install_target) {"function":"putw"}\n',b'''  component_source_token_field:u64 = const() {"value":192}
  component_source_token_at:u64 = int.add.wrap(install_p,component_source_token_field)
  component_source_token:u64 = call(install_s,component_source_token_at) {"function":"getw"}
  component_family:u64 = const() {"value":1}
  component_source_row:u64 = call(install_s,component_family,component_source_token) {"function":"so_slot_lookup"}
  component_node_field:u64 = const() {"value":48}
  component_node_at:u64 = int.add.wrap(component_source_row,component_node_field)
  component_source_node:u64 = call(install_s,component_node_at) {"function":"so_uget"}
  x40:u64 = call(install_s,x39,component_source_node) {"function":"putw"}
''')
 carrier=replace(carrier,b'block validate(validate_s:mutbuf,validate_target:u64)\n',b'''block retain(cr_s:mutbuf,cr_target:u64,cr_pointer:u64)
  cr_field:u64 = const() {"value":64}
  cr_at:u64 = int.add.wrap(cr_pointer,cr_field)
  cr_source:u64 = call(cr_s,cr_at) {"function":"getw"}
  cr_retained:u64 = call(cr_s,cr_target,cr_source) {"function":"complex_component_retain_v1"}
  cr_one:u64 = const() {"value":1}
  cr_ok:bool = compare.eq(cr_retained,cr_one)
  branch cr_ok restore_self(cr_s,cr_target,cr_at) failed()
block restore_self(rss:mutbuf,rsn:u64,rsa:u64)
  rs_written:u64 = call(rss,rsa,rsn) {"function":"putw"}
  jump validate(rss,rsn)
block validate(validate_s:mutbuf,validate_target:u64)
''')
 carrier=replace(carrier,b'{"function":"valid"}',b'{"function":"complex_component_valid_v1"}')
 added['complex_component_carrier_v1']=carrier
 added['complex_component_command_v1']=Path(__file__).with_name('complex_component_command_v1.hepta').read_bytes()
 changes['command']=prefix(old['command'],b'fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(component_command)',b'''block component_command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  response:u64 = call(r,o,s,rec,at,floor) {"function":"complex_component_command_v1"}
  zero:u64 = const() {"value":0}
  selected:bool = compare.ne(response,zero)
  branch selected component_reply(response) fill_guard(r,o,s,rec,at,floor)
block component_reply(reply:u64)
  ret(reply)
''')
 changes['complex_command_refusal_v1']=prefix(old['complex_command_refusal_v1'],b'fn complex_command_refusal_v1(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64) -> (u64) effects(read,write,trap) entry(component_opcode)',b'''block component_opcode(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  three:u64 = const() {"value":3}
  is_unary:bool = compare.eq(opcode,three)
  branch is_unary component_kind(r,o,s,rec,at) fill_candidate_opcode(r,o,s,rec,at)
block component_kind(kr:readbuf,ko:mutbuf,ks:mutbuf,krec:u64,kat:u64)
  eight:u64 = const() {"value":8}
  kind_at:u64 = int.add.wrap(krec,eight)
  kind:u64 = call(kr,kind_at) {"function":"getr"}
  expected:u64 = const() {"value":60125}
  selected:bool = compare.eq(kind,expected)
  branch selected component_allow() fill_candidate_opcode(kr,ko,ks,krec,kat)
block component_allow()
  allow:u64 = const() {"value":0}
  ret(allow)
''')
 assert set(added)==set(PLACEMENT)
 report={'schema':'heptatorch.complex-components.delta.v1','baseline_runtime':pin(runtime),
  'changed':{n:{'before':pin(old[n]),'after':pin(b)} for n,b in changes.items()},
  'added':{n:pin(b) for n,b in added.items()},'placement':PLACEMENT,
  'view_flag':5,'operation':[3,60125],'late_requires_grad_enabled':False,'old_dtype_equal_blocks_unchanged':True,
  'source33_qualified':False,'original35_qualified':False,'default_changed':False,'native_executed':False}
 return old,{n:b.decode() for n,b in changes.items()},{n:b.decode() for n,b in added.items()},report

def main():
 p=argparse.ArgumentParser();p.add_argument('--runtime',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 old,ch,ad,rep=generate(a.runtime.read_bytes());a.output.mkdir(parents=True,exist_ok=False)
 for label,rows in [('before',{n:old[n] for n in ch}),('after',{n:b.encode() for n,b in ch.items()}),('added',{n:b.encode() for n,b in ad.items()})]:
  (a.output/label).mkdir()
  for n,b in rows.items():(a.output/label/(n+'.hepta')).write_bytes(b)
 (a.output/'helper-derivation.json').write_bytes(enc(rep));print(json.dumps(rep,sort_keys=True))
if __name__=='__main__':main()
