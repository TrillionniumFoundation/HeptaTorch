#!/usr/bin/env python3
"""Derive the new typed HIA generator, retaining complete source inverses."""
import ast,hashlib,json,re,resource,signal,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parent
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def dump(x):return (json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
def write(p,b):
    with p.open('xb') as f:f.write(b);f.flush()
    assert p.read_bytes()==b
def derive(before,edits):
    out=before
    for a,b in edits:
        assert out.count(a)==1,(a,out.count(a));out=out.replace(a,b)
    inverse=out
    for a,b in reversed(edits):assert inverse.count(b)==1;inverse=inverse.replace(b,a)
    assert inverse==before
    return out,{'before':before,'after':out,'edits':[{'before':a,'after':b,'occurrences':1}for a,b in edits],'whole_inverse_equal':True}
def main():
    resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
    original=(R/'GENERATE_STEPLR_HIA.v2.py').read_bytes();assert pin(original)=={'bytes':21867,'sha256':'016f2b62de3c1b0a5bccf9140b287f78675098f09939255aa757e8d5d767eae6'}
    extra=(R/'STEPLR_INTEGER_BUILDERS.v1.py').read_text()+'\n'+(R/'STEPLR_TYPED_VALUES.v1.py').read_text()+'\n'
    ast.parse(extra)
    bodies='[floor_magnitude(),power(),typed_value(Fn),state(),typed_values_loop(Fn),typed_command(Fn),big_multiply(Fn),big_power(Fn),big_to_float(Fn),signed_multiply(Fn),typed_multiply(Fn),big_times_signed(Fn)]'
    maths=['steplr_big_multiply_v1','steplr_big_power_v1','steplr_big_to_f64_v1','steplr_big_times_i64_v1']
    placement="{n:('f64_normalization_math_r46_v1.hepta'if n in "+repr(maths)+" else 'scan3920v1_26.hepta')for n in add}"
    edits=[('def main():',extra+'\ndef main():'),('[floor_magnitude(),power(),value(),state(),values_loop(),command()]',bodies),("placements={n:'scan3920v1_26.hepta'for n in add}",'placements='+placement),('opcode=OPCODE,version=1','opcode=OPCODE,version=2'),("payload='u64 count, followed by count pairs of current-lr and base-lr binary64 words'","payload='u64 count, gamma-kind; then count records current-kind/current-word/base-kind/base-word; kinds float=0,signed64-int=1,bool=2'"),("reply='value=1; payload signed_epoch_word, step_count, semantic_error, count, binary64 lr words'","reply='value=2; payload signed_epoch_word,step_count,semantic_error,count; then kind/word result pairs; 1056-byte disjoint reply scratch excluded from reply extent'"),("'4':'bounded counter overflow'","'4':'bounded counter overflow','5':'integer coefficient too large to convert to binary64','6':'integer result exceeds explicit signed64 scope'"),('signed64_epoch_and_period=True','signed64_epoch_and_period=True,signed64_integer_inputs_and_outputs=True,integer_gamma_nonnegative_power_uses_exact_1024bit_limb_arithmetic=True,integer_coefficient_to_binary64_is_RN_ties_even=True,arbitrary_size_integer_LRs_not_added=True')]
    generated,relation=derive(original.decode(),edits);ast.parse(generated);write(R/'GENERATE_STEPLR_HIA.v3.py',generated.encode());write(R/'GENERATOR_TYPED_RELATION.v3.json',dump(relation))
    module={'__name__':'prepared_generator'};exec(compile(generated,str(R/'GENERATE_STEPLR_HIA.v3.py'),'exec'),module)
    saved=sys.argv;sys.argv=[str(R/'GENERATE_STEPLR_HIA.v3.py'),'--runtime','/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1/actual-source-v1/result/package/source82/tools/current_runtime/source/runtime.hepta','--output',str(R/'source-v3/patch')]
    try:module['main']()
    finally:sys.argv=saved
    patch=(R/'source-v3/patch/PATCH.json').read_bytes();j=json.loads(patch);added=set(j['additions']);assert len(added)==13
    old=(R/'CONSTRUCT_STEPLR113.v2.py').read_text();oldpin="PATCH_PIN={'bytes': 97852, 'sha256': '86558c6bf05e4d78870a672228761de41f395c9b068b06f738cd244a7d9a2205'}"
    addedline=next(x for x in old.splitlines()if x.startswith('ADDED='));touchedline=next(x for x in old.splitlines()if x.startswith('TOUCHED='))
    es=[(oldpin,'PATCH_PIN='+repr(pin(patch))),("NAME='current4641-native-steplr-v1'","NAME='current4647-native-steplr-typed-v1'"),(addedline,'ADDED='+repr(added)),(touchedline,"TOUCHED={'scan3920v1_24.hepta','scan3920v1_26.hepta','scan3920v1_28.hepta','f64_normalization_math_r46_v1.hepta'}"),("{n:'scan3920v1_26.hepta'for n in ADDED}","{n:('f64_normalization_math_r46_v1.hepta'if n in "+repr(maths)+" else 'scan3920v1_26.hepta')for n in ADDED}"),('exact two old and seven new bodies','exact two old and thirteen new bodies'),('seven exact helper placements','thirteen exact helper placements'),('only three complete source units changed','only four complete source units changed'),('exact six changed source members','exact seven changed source members'),('all_other61_units_byte_identical=True','all_other60_units_byte_identical=True')]
    new,rel=derive(old,es);ast.parse(new);write(R/'CONSTRUCT_STEPLR113.v3.py',new.encode());write(R/'CONSTRUCTOR_TYPED_RELATION.v3.json',dump(rel))
    old=(R/'RUN_STEPLR_SOURCE_ONCE.v2.py').read_text();new,rel=derive(old,[('actual-source-v2','actual-source-v3'),('CONSTRUCT_STEPLR113.v2.py','CONSTRUCT_STEPLR113.v3.py'),('source-v2/patch/PATCH.json','source-v3/patch/PATCH.json')]);ast.parse(new);write(R/'RUN_STEPLR_SOURCE_ONCE.v3.py',new.encode());write(R/'OUTER_TYPED_RELATION.v3.json',dump(rel))
    print(json.dumps({'status':'PASS_PREPARED_TYPED_HIA_SOURCE','new_functions':len(added),'patch':pin(patch),'generator':pin(generated.encode()),'native_VM_Torch_executed':False}))
if __name__=='__main__':main()
