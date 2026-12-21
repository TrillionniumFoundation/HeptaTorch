#!/usr/bin/env python3
"""One complete HIA function replacement; retain the original native limits."""
import argparse,hashlib,json,os,stat,types
from pathlib import Path
OLD_RUNTIME='35fce1ae3495b512a0315de1bb6aaeb727244bff967f48aa5867063238905f88'
OLD_MANIFEST='05a0bf78275da45122ed3e1f3376b927f0746a90a72348c2ebb90006f5e877bc'
OLD_BODY='59704acd6722e06d079350b829354538760b52e26c5c30817cda3f2c703cc9b7'
BUILDER='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
INSPECTOR='71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'
FUNCTION='complex_scalar_binary_forward_v1'
KEYS=('s','op','real','out','reverse','width','sr','si','count','i')
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);assert p.read_bytes()==b
def argv(stem):return ','.join(stem+'_'+k for k in KEYS)
def header(name,stem,extras=()):
 return 'block '+name+'('+','.join(stem+'_'+k+':'+('mutbuf'if k=='s'else'u64')for k in KEYS)+''.join(','+stem+'_'+x+':u64'for x in extras)+')\n'
def call(name,args):return 'call('+args+') {"function":"'+name+'"}'
def build_body(old):
 t=old.decode();start=t.index('block element(');end=t.index('block done(',start);original=t[start:end];L=[]
 def emit(s):L.append('  '+s+'\n')
 def constant(n,v):emit(n+':u64 = const() {"value":'+str(v)+'}')
 def operation(n,typ,rhs):emit(n+':'+typ+' = '+rhs)
 L.append(header('element','element'));constant('ieee_e_one',1);constant('ieee_e_two',2)
 operation('ieee_e_add','bool','compare.eq(element_op,ieee_e_one)');operation('ieee_e_sub','bool','compare.eq(element_op,ieee_e_two)');operation('ieee_e_alpha','bool','bool.or(ieee_e_add,ieee_e_sub)')
 emit('branch ieee_e_alpha ieee_alpha('+argv('element')+') ieee_nonalpha('+argv('element')+')')
 L.append(header('ieee_nonalpha','na'));constant('ieee_na_four',4);constant('ieee_na_one',1)
 operation('ieee_na_div','bool','compare.eq(na_op,ieee_na_four)');operation('ieee_na_rev','bool','compare.eq(na_reverse,ieee_na_one)');operation('ieee_na_rdiv','bool','bool.and(ieee_na_div,ieee_na_rev)')
 emit('branch ieee_na_rdiv ieee_reciprocal('+argv('na')+') ieee_original('+argv('na')+')')
 L.append(header('ieee_alpha','al'))
 for n,v in [('zero',0),('one',1),('two',2),('three',3),('four',4),('pos32',1065353216),('pos64',4607182418800017408),('neg32',3212836864),('neg64',13830554455654793216)]:constant('ieee_al_'+n,v)
 for n,rhs in [('sub','compare.eq(al_op,ieee_al_two)'),('reverse','compare.eq(al_reverse,ieee_al_one)'),('rsub','bool.and(ieee_al_sub,ieee_al_reverse)'),('single','compare.eq(al_width,ieee_al_four)')]:operation('ieee_al_'+n,'bool',rhs)
 for n,rhs in [('pos','select(ieee_al_single,ieee_al_pos32,ieee_al_pos64)'),('neg','select(ieee_al_single,ieee_al_neg32,ieee_al_neg64)'),('coefficient','select(ieee_al_sub,ieee_al_neg,ieee_al_pos)'),('x',call('tget','al_s,al_real,al_i')),('lr','select(ieee_al_rsub,al_sr,ieee_al_x)'),('li','select(ieee_al_rsub,al_si,ieee_al_zero)'),('rr','select(ieee_al_rsub,ieee_al_x,al_sr)'),('ri','select(ieee_al_rsub,ieee_al_zero,al_si)')]:operation('ieee_al_'+n,'u64',rhs)
 for part,n in [('zero','r'),('one','i')]:operation('ieee_al_scaled_'+n,'u64',call('complex_scalar_lane_v1','ieee_al_three,al_width,ieee_al_coefficient,ieee_al_zero,ieee_al_rr,ieee_al_ri,ieee_al_'+part))
 for part,n in [('zero','r'),('one','i')]:operation('ieee_al_result_'+n,'u64',call('complex_scalar_lane_v1','ieee_al_one,al_width,ieee_al_lr,ieee_al_li,ieee_al_scaled_r,ieee_al_scaled_i,ieee_al_'+part))
 emit('jump ieee_store('+argv('al')+',ieee_al_result_r,ieee_al_result_i)')
 L.append(header('ieee_reciprocal','rc'));operation('ieee_rc_x','u64',call('tget','rc_s,rc_real,rc_i'));constant('ieee_rc_four',4);operation('ieee_rc_single','bool','compare.eq(rc_width,ieee_rc_four)')
 emit('branch ieee_rc_single ieee_reciprocal32('+argv('rc')+',ieee_rc_x) ieee_reciprocal64('+argv('rc')+',ieee_rc_x)')
 for width,one,helper in [(32,1065353216,'divf'),(64,4607182418800017408,'div64')]:
  stem='r'+str(width);L.append(header('ieee_reciprocal'+str(width),stem,('x',)));constant('ieee_'+stem+'_one',one);operation('ieee_'+stem+'_value','u64',call(helper,'ieee_'+stem+'_one,'+stem+'_x'));emit('jump ieee_reciprocal_product('+argv(stem)+',ieee_'+stem+'_value)')
 L.append(header('ieee_reciprocal_product','rp',('value',)))
 for n,v in [('zero',0),('one',1),('three',3)]:constant('ieee_rp_'+n,v)
 for part,n in [('zero','r'),('one','i')]:operation('ieee_rp_'+n,'u64',call('complex_scalar_lane_v1','ieee_rp_three,rp_width,rp_value,ieee_rp_zero,rp_sr,rp_si,ieee_rp_'+part))
 emit('jump ieee_store('+argv('rp')+',ieee_rp_r,ieee_rp_i)')
 L.append(header('ieee_store','st',('r','j')))
 operation('ieee_st_address','u64',call('taddr','st_s,st_out,st_i'));operation('ieee_st_first','u64',call('typed_store','st_s,ieee_st_address,st_width,st_r'));operation('ieee_st_imaginary','u64','int.add.wrap(ieee_st_address,st_width)');operation('ieee_st_second','u64',call('typed_store','st_s,ieee_st_imaginary,st_width,st_j'));constant('ieee_st_one',1);operation('ieee_st_next','u64','int.add.wrap(st_i,ieee_st_one)')
 emit('jump loop(st_s,st_op,st_real,st_out,st_reverse,st_width,st_sr,st_si,st_count,ieee_st_next)')
 renamed=original.replace('block element(','block ieee_original(').replace('element_','original_');assert renamed.replace('block ieee_original(','block element(').replace('original_','element_')==original;L.append(renamed)
 new=(t[:start]+''.join(L)+t[end:]).encode();assert new[:start]==old[:start]and new[new.index(b'block done('):]==old[end:]
 return new,original.encode(),renamed.encode(),dict(prefix_bytes=start,suffix_bytes=len(old)-end)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--basis',type=Path,required=True);ap.add_argument('--toolchain',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 assert __debug__;C=a.basis.resolve(strict=True);S=C/'tools/current_runtime/source';O=a.output;O.mkdir(parents=True,exist_ok=False);D=O/'candidate';ledger={};raws={}
 def read(p,pin=None):
  before=ident(p);raw=p.read_bytes();assert ident(p)==before
  if pin:assert sha(raw)==pin,(p,sha(raw),pin)
  ledger[str(p)]=dict(bytes=len(raw),sha256=sha(raw),physical=before);raws[str(p)]=raw;return raw
 br=read(C/'tools/current_runtime/build.py',BUILDER);B=types.ModuleType('original_builder');B.__file__=str(C/'tools/current_runtime/build.py');exec(compile(br,B.__file__,'exec'),B.__dict__)
 mr=read(S/'manifest.json',OLD_MANIFEST);m=json.loads(mr);runtime,units,before_summary=B.check_sources(m,S,read);assert sha(runtime)==OLD_RUNTIME
 olddefs=B.parse_source(runtime)['definitions'];old=olddefs[FUNCTION];assert sha(old)==OLD_BODY;new,old_element,renamed_element,geometry=build_body(old);newruntime=runtime.replace(old,new)
 assert runtime.count(old)==1 and newruntime.count(new)==1 and newruntime.replace(new,old)==runtime
 parsed=B.parse_source(newruntime);newdefs=parsed['definitions'];assert olddefs.keys()==newdefs.keys();assert [n for n in olddefs if olddefs[n]!=newdefs[n]]==[FUNCTION]
 for path,raw in [('before/'+FUNCTION+'.hepta',old),('after/'+FUNCTION+'.hepta',new),('original-element.hepta',old_element),('original-branch-alpha-renamed.hepta',renamed_element)]:save(O/'delta'/path,raw)
 m['name']+='-ieee640-operation-order-v1';m['runtime'].update(sha256=sha(newruntime),**{k:parsed[k]for k in('functions','blocks','instructions')});assert 'expected_native_sha256'not in m
 save(D/'tools/current_runtime/build.py',br,stat.S_IMODE((C/'tools/current_runtime/build.py').stat().st_mode));save(D/'tools/stack_budget/inspect_stack.py',read(C/'tools/stack_budget/inspect_stack.py',INSPECTOR));save(D/'tools/current_runtime/source/runtime.hepta',newruntime)
 unitrows=[];changed=[]
 for entry,raw,u in units:
  updated=raw;declaration=b''
  if FUNCTION in u['definitions']:
   assert entry['name']=='scan3920v1_19'and raw.count(old)==1;updated=raw.replace(old,new)
   for callee in sorted(set(B.CALL.findall(new))-set(B.CALL.findall(old))):
    name=callee.decode()
    if name in u['signatures']:continue
    assert name=='div64';head=B.HEADER.match(olddefs[name]);assert head and head[5].startswith(b'entry(')
    declaration=head[0][:head[0].rfind(b'entry(')]+b'external()\n';at=updated.index(b'\nfn ')+1;updated=updated[:at]+declaration+updated[at:]
   restored=updated.replace(new,old)
   if declaration:assert restored.count(declaration)==1;restored=restored.replace(declaration,b'',1)
   assert restored==raw;changed.append(entry['name'])
   for path,value in [('unit19.before.hepta',raw),('unit19.after.hepta',updated),('div64-import.hepta',declaration)]:save(O/'delta'/path,value)
  v=B.parse_source(updated,unit=True);entry['sha256']=sha(updated)
  if updated!=raw:assert 'expected_object_sha256'not in entry
  save(D/'tools/current_runtime/source'/entry['path'],updated)
  unitrows.append(dict(name=entry['name'],old_sha256=sha(raw),sha256=sha(updated),bytes=len(updated),functions=v['functions'],signatures=len(v['signatures']),blocks=v['blocks'],instructions=v['instructions'],external_calls=sum(g.decode()not in v['definitions']for b in v['definitions'].values()for g in B.CALL.findall(b))))
 assert changed==['scan3920v1_19'];newmr=enc(m);save(D/'tools/current_runtime/source/manifest.json',newmr);save(O/'delta/manifest.before.json',mr);save(O/'delta/manifest.after.json',newmr)
 def reread(p,pin=None):
  raw=p.read_bytes()
  if pin:assert sha(raw)==pin
  return raw
 rebuilt,validated,summary=B.check_sources(m,D/'tools/current_runtime/source',reread);assert rebuilt==newruntime and len(validated)==31;external=sum(r['external_calls']for r in unitrows);assert external<=32768
 for tool,pin in [('stack-module-compiler',B.COMPILER),('stack-linker-session',B.LINKER)]:save(O/'toolchain'/tool,read(a.toolchain/tool,pin),0o500)
 for p,row in ledger.items():assert ident(Path(p))==row['physical']and Path(p).read_bytes()==raws[p]
 save(O/'inputs-before-after.json',enc(ledger));save(O/'delta/source-change.json',enc(dict(function=FUNCTION,old=dict(bytes=len(old),sha256=sha(old)),new=dict(bytes=len(new),sha256=sha(new)),old_source_sha256=sha(runtime),source_sha256=sha(newruntime),old_manifest_sha256=sha(mr),manifest_sha256=sha(newmr),whole_source_inverse=True,whole_unit_inverse=True,unchanged_prefix_suffix=True,old_ordinary_branch_alpha_renamed_only=True,all_other3769_bodies_unchanged=True,unchanged_lane_sha256=sha(olddefs['complex_scalar_lane_v1']),changed_units=changed,limits=B.LIMITS,**geometry)))
 report=dict(status='PASS_COMPLETE_ONE_FUNCTION_SOURCE',source_sha256=sha(newruntime),manifest_sha256=sha(newmr),functions=len(newdefs),units=unitrows,external_calls=external,limits=B.LIMITS,whole_source_inverse=True,whole_unit_inverse=True,all_other_functions_unchanged=True,all_inputs_physically_unchanged=True,source33_qualified=False,original35_qualified=False,default_promoted=False,native_compiled=False,native_executed=False,torch_executed=False)
 save(O/'source-report.json',enc(report));print(json.dumps({k:report[k]for k in('status','source_sha256','manifest_sha256','functions','external_calls')},sort_keys=True),flush=True)
if __name__=='__main__':main()
