#!/usr/bin/env python3
"""Extend three existing HIA bodies for exact ConstantLR; no new declaration."""
import argparse,hashlib,json,re,resource,signal,time,types
from pathlib import Path
ROOT=Path('/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1')
PARENT=ROOT/'linear-lr-v1/generator-process-v1/result/PATCH.json'
EMITTER=ROOT/'GENERATE_STEPLR_HIA.v2.py'
PARENT_PIN=(111382,'c616067547ad3973a4a8f98627006708d5b907391aed98e1f9e588d3bdd3bc8a')
EMITTER_PIN=(21867,'016f2b62de3c1b0a5bccf9140b287f78675098f09939255aa757e8d5d767eae6')
ONE=0x3ff0000000000000
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def fixed(p,want):
 b=p.read_bytes();assert(len(b),pin(b)['sha256'])==want;return b
def value_prefix(Fn,original):
 ps=[('o','mutbuf'),('at','u64'),('mode','u64'),('epoch','u64'),('iters','u64'),('iters_kind','u64'),('initial','u64'),('factor','u64'),('factor_kind','u64'),('end','u64'),('end_kind','u64'),('current','u64'),('current_kind','u64'),('base','u64'),('base_kind','u64')]
 f=Fn('linearlr_value_v1',ps);p=f.block('start')
 args=lambda p:[p[n]for n,_ in ps]
 f.branch(f.op('compare.le',(p['mode'],f.c(1)),'bool'),'original_start',args(p),'constant_select',args(p))
 p=f.block('constant_select');f.call('putw',p['o'],p['at'],f.c(0))
 f.branch(f.eq(p['mode'],f.c(2)),'constant_chain',args(p),'constant_closed',args(p))
 p=f.block('constant_chain');f.branch(f.eq(p['epoch'],f.c(0)),'constant_scale',[p['o'],p['at'],p['current'],p['current_kind'],p['factor'],p['factor_kind']],'constant_later',args(p))
 scale=[('o','mutbuf'),('at','u64'),('rate','u64'),('rate_kind','u64'),('coefficient','u64'),('coefficient_kind','u64')]
 p=f.block('constant_scale',scale);f.ret(f.call('linearlr_typed_multiply_v1',*[p[n]for n,_ in scale]))
 p=f.block('constant_later');cmp=f.call('linearlr_compare_v1',p['epoch'],p['iters'],p['iters_kind'])
 f.branch(f.eq(cmp,f.c(0)),'constant_reciprocal',[p['o'],p['at'],p['current'],p['current_kind'],p['factor'],p['factor_kind']],'constant_unchanged',[p['o'],p['at'],p['current'],p['current_kind']])
 p=f.block('constant_unchanged',[('o','mutbuf'),('at','u64'),('rate','u64'),('kind','u64')]);f.call('putw',p['o'],f.op('int.add.wrap',(p['at'],f.c(8))),p['kind']);f.ret(p['rate'])
 p=f.block('constant_reciprocal',scale);fac=f.call('linearlr_scalar_f64_v1',p['coefficient'],p['coefficient_kind']);ab=f.op('bit.and',(fac,f.c((1<<63)-1)))
 f.branch(f.eq(ab,f.c(0)),'constant_divzero',[p['o'],p['at']],'constant_divide',[p['o'],p['at'],p['rate'],p['rate_kind'],fac])
 p=f.block('constant_divzero',[('o','mutbuf'),('at','u64')]);f.call('putw',p['o'],p['at'],f.c(7));f.ret(f.c(0))
 p=f.block('constant_divide',[('o','mutbuf'),('at','u64'),('rate','u64'),('rate_kind','u64'),('factor','u64')]);coefficient=f.call('linearlr_div64_v1',f.c(ONE),p['factor'])
 f.jump('constant_scale',p['o'],p['at'],p['rate'],p['rate_kind'],coefficient,f.c(0))
 p=f.block('constant_closed');cmp=f.call('linearlr_compare_v1',p['epoch'],p['iters'],p['iters_kind']);ge=f.orb(f.eq(cmp,f.c(0)),f.eq(cmp,f.c(2)));flag=f.select(ge,f.c(1),f.c(0))
 tail=[p['o'],p['at'],p['base'],p['base_kind'],p['factor'],flag]
 f.branch(f.eq(p['factor_kind'],f.c(0)),'constant_closed_float',tail,'constant_closed_integer',tail)
 cp=[('o','mutbuf'),('at','u64'),('base','u64'),('base_kind','u64'),('factor','u64'),('flag','u64')]
 p=f.block('constant_closed_float',cp);delta=f.call('linearlr_sub64_v1',f.c(ONE),p['factor']);flag=f.select(f.eq(p['flag'],f.c(1)),f.c(ONE),f.c(0));scaled=f.call('steplr_mul64_v1',flag,delta);coefficient=f.call('linearlr_add64_v1',p['factor'],scaled)
 f.jump('constant_scale',p['o'],p['at'],p['base'],p['base_kind'],coefficient,f.c(0))
 p=f.block('constant_closed_integer',cp);delta=f.op('int.sub.wrap',(f.c(1),p['factor']));scaled=f.op('int.mul.wrap',(p['flag'],delta));coefficient=f.op('int.add.wrap',(p['factor'],scaled))
 f.jump('constant_scale',p['o'],p['at'],p['base'],p['base_kind'],coefficient,f.c(1))
 head=f.body();head=re.sub(r'\b([pv][0-9]+)\b',r'constant_\1',head);head=head.replace('entry(start)','entry(constant_dispatch)').replace('block start(','block constant_dispatch(').replace('original_start(','start(')
 assert head.endswith('end\n');prefix=head[:-4];old_header,old_blocks=original.split('\n',1);candidate=prefix+old_blocks
 assert candidate.endswith(old_blocks)and old_header+'\n'+candidate[len(prefix):]==original
 return candidate,dict(kind='complete_original_blocks_retained_after_new_dispatch',complete_original_header=old_header,complete_added_prefix=prefix,whole_original_blocks_equal=True)
def header_extra(original):
 old='  ret(v56)\nend\n'
 new='''  branch v53 constant_header_existing(v56) constant_header_extra(p1,p2,v6,v9,v40,v52)
block constant_header_existing(constant_header_result:u64)
  ret(constant_header_result)
block constant_header_extra(constant_header_r:readbuf,constant_header_rec:u64,constant_header_kind:u64,constant_header_word:u64,constant_header_end:bool,constant_header_tail:bool)
  constant_header_offset:u64 = const() {"value":16}
  constant_header_address:u64 = int.add.wrap(constant_header_rec,constant_header_offset)
  constant_header_mode:u64 = call(constant_header_r,constant_header_address) {"function":"getr"}
  constant_header_two:u64 = const() {"value":2}
  constant_header_three:u64 = const() {"value":3}
  constant_header_zero:u64 = const() {"value":0}
  constant_header_one:u64 = const() {"value":1}
  constant_header_chain:bool = compare.eq(constant_header_mode,constant_header_two)
  constant_header_closed:bool = compare.eq(constant_header_mode,constant_header_three)
  constant_header_mode_ok:bool = bool.or(constant_header_chain,constant_header_closed)
  constant_header_kind_nonzero:bool = compare.ne(constant_header_kind,constant_header_zero)
  constant_header_kind_bounded:bool = compare.le(constant_header_kind,constant_header_two)
  constant_header_kind_ok:bool = bool.and(constant_header_kind_nonzero,constant_header_kind_bounded)
  constant_header_is_zero:bool = compare.eq(constant_header_word,constant_header_zero)
  constant_header_zero_factor:bool = bool.and(constant_header_kind_ok,constant_header_is_zero)
  constant_header_other_ok:bool = bool.and(constant_header_end,constant_header_tail)
  constant_header_selected:bool = bool.and(constant_header_mode_ok,constant_header_zero_factor)
  constant_header_all:bool = bool.and(constant_header_selected,constant_header_other_ok)
  constant_header_out:u64 = select(constant_header_all,constant_header_one,constant_header_zero)
  ret(constant_header_out)
end
'''
 assert original.count(old)==1;after=original.replace(old,new);assert after.replace(new,old)==original
 return after,dict(kind='old_success_first_new_mode_integer_zero_only',before=old,after=new,occurrences=1,old_success_branch_retains_original_return=True,extra_mode_read_after_original_public_bounds=True)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);cpu,start=time.process_time(),time.monotonic();assert not a.output.exists();a.output.mkdir(parents=True)
 pb=fixed(PARENT,PARENT_PIN);eb=fixed(EMITTER,EMITTER_PIN);d=json.loads(pb);m=types.ModuleType('constant_fixed_emitter');m.__file__=str(EMITTER);exec(compile(eb,str(EMITTER),'exec'),m.__dict__)
 originals={n:d['additions'][n]for n in('linearlr_command_v1','linearlr_header_valid_v1','linearlr_value_v1')};changed={};relations=[]
 command=originals['linearlr_command_v1'];edits=[('  v91:u64 = const() {"value":1}\n  v92:bool = compare.le(v85,v91)','  v91:u64 = const() {"value":3}\n  v92:bool = compare.le(v85,v91)',1),('  v138:u64 = const() {"value":2}\n  v139:bool = compare.ge(p122,v138)','  v138:u64 = const() {"value":4}\n  v139:bool = compare.ge(p122,v138)',1),('  v240:u64 = const() {"value":2}\n  v241:bool = compare.ge(p232,v240)','  v240:u64 = const() {"value":4}\n  v241:bool = compare.ge(p232,v240)',1)]
 for x,y,n in edits:assert command.count(x)==n;command=command.replace(x,y)
 rev=command
 for x,y,n in reversed(edits):assert rev.count(y)==n;rev=rev.replace(y,x)
 assert rev==originals['linearlr_command_v1'];changed['linearlr_command_v1']=command
 relations.append(dict(name='linearlr_command_v1',kind='three_mode_constants_only',edits=[dict(before=x,after=y,occurrences=n)for x,y,n in edits],whole_inverse_equal=True))
 changed['linearlr_header_valid_v1'],r=header_extra(originals['linearlr_header_valid_v1']);relations.append(dict(name='linearlr_header_valid_v1',**r))
 changed['linearlr_value_v1'],r=value_prefix(m.Fn,originals['linearlr_value_v1']);relations.append(dict(name='linearlr_value_v1',**r))
 for n,b in changed.items():
  assert b.startswith('fn '+n+'(')and b.endswith('end\n');put(a.output/(n+'.before.hepta'),originals[n].encode());put(a.output/(n+'.after.hepta'),b.encode())
  defs=re.findall(r'(?m)^block ([A-Za-z_][A-Za-z_0-9]*)\(',b);assert len(defs)==len(set(defs)),n
 patch=dict(schema='heptatorch.constantlr.three-complete-body.patch.v1',original_linear_generator_patch=pin(pb),fixed_emitter=pin(eb),changed={n:dict(before=originals[n],after=changed[n],before_pin=pin(originals[n].encode()),after_pin=pin(changed[n].encode()))for n in changed},additions={},relations=relations,protocol=dict(opcode=61131,version=3,original_modes=[0,1],new_modes={'2':'ConstantLR current-rate chain','3':'ConstantLR ordered closed form'},reply_version_unchanged=3,counter_operations='original version2 modes2/3/4'),scope=dict(no_new_HIA_function_or_import=True,unit26_full_bytes_unchanged=True,old_LinearLR_modes_and_blocks_unchanged=True,native_reciprocal_is_direct_division=True,no_log_exp_power_substitution=True,closed_form_integer_and_float_types_preserved=True,all14_caps_unchanged=True,model_native_Torch_executed=False,full_Owner=False))
 put(a.output/'PATCH.json',enc(patch));report=dict(status='PASS_HIA_SOURCE_GENERATED_ONLY',changed_functions=sorted(changed),new_functions=0,originals={n:pin(v.encode())for n,v in originals.items()},candidates={n:pin(v.encode())for n,v in changed.items()},CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 assert report['CPU_seconds']<=10 and report['wall_seconds']<=15;put(a.output/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
