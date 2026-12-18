#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from generate2960 import *
from scatter2960 import scatter
def main():
 parent=PARENT.read_bytes();assert pin(parent)==dict(bytes=9773569,sha256='9ef8ba587d086047a2a94da125583b330bae302787539e87078e04d953fc257e');before={m[1].decode():m[0]for m in PAT.finditer(parent)};assert len(before)==2954
 admit=before['leafov1_admit'].decode();old='{"function":"leaflayout2849_view_span"}';new='{"function":"leafbounds2960_view_span"}';assert admit.count(old)==1;admit=admit.replace(old,new)
 normalize=before['leafov1_normalize'].decode();old='  branch v29 prepare(s,plan,output,v4,v7,v1) no()\nblock prepare(prepare_s:mutbuf,prepare_plan:u64,prepare_output:u64,prepare_n:u64,prepare_dtype:u64,prepare_extent:u64)';new='  absolute_base_shift:u64 = call(s,view,base) {"function":"leafbounds2960_base_shift"}\n  branch v29 prepare(s,plan,output,v4,v7,v1,absolute_base_shift) no()\nblock prepare(prepare_s:mutbuf,prepare_plan:u64,prepare_output:u64,prepare_n:u64,prepare_dtype:u64,prepare_extent:u64,prepare_shift:u64)';assert normalize.count(old)==1;normalize=normalize.replace(old,new)
 old='  jump loop(prepare_s,prepare_plan,prepare_output,prepare_n,prepare_dtype,v30,v31,v34,v35)';new='  shifted_vector_exists:bool = compare.gt(v34,prepare_shift)\n  shifted_vector_difference:u64 = int.sub.wrap(v34,prepare_shift)\n  shifted_vector_limit:u64 = select(shifted_vector_exists,shifted_vector_difference,v35)\n  jump loop(prepare_s,prepare_plan,prepare_output,prepare_n,prepare_dtype,v30,v31,shifted_vector_limit,v35)';assert normalize.count(old)==1;normalize=normalize.replace(old,new)
 authored={'leafov1_admit':admit.encode(),'leafov1_scatter_seed':scatter().encode(),'leafov1_extent':extent().encode(),'leafov1_normalize':normalize.encode(),'leafbounds2960_view_span':view_span().encode(),'leafbounds2960_base_shift':base_shift().encode()}
 source=parent;patches=[]
 for name in CHANGED:
  old=before[name];alias='leafbounds2960_old_'+name;assert alias not in before;preserved=old.replace(('fn '+name+'(').encode(),('fn '+alias+'(').encode(),1);replacement=preserved+authored[name];assert source.count(old)==1;source=source.replace(old,replacement,1);patches.append((old,replacement))
 suffix=b''.join(authored[name]for name in HELPERS);source+=suffix;inverse=source[:-len(suffix)]
 for old,replacement in reversed(patches):assert inverse.count(replacement)==1;inverse=inverse.replace(replacement,old,1)
 assert inverse==parent
 after={m[1].decode():m[0]for m in PAT.finditer(source)};assert len(after)==2960 and len(re.findall(rb'^fn ',source,re.M))==2960;assert {name for name in before if before[name]!=after[name]}==set(CHANGED)
 out=ROOT/'viewbounds2960-source-v1';out.mkdir(exist_ok=False);(out/'aggregate.hepta').write_bytes(source);(out/'kernels.hepta').write_bytes(b''.join(authored.values()))
 proof=dict(schema='heptatorch.typed-overlap-viewbounds2960.source.v1',status='PASS_COMPLETE2954_PARENT_INVERSE_SOURCE_COMPOSITION_ONLY',parent={**pin(parent),'functions':2954},source={**pin(source),'functions':2960},changed_parent_functions=list(CHANGED),added_functions=sorted(set(after)-set(before)),complete2954_byte_inverse=True,all_other_original_bodies_unchanged=True,all_other_original_top_level_bytes_unchanged=True,original216_failure_case='d5-pair_collision-before_base_scalar-positive_integers',native_executed=False,Torch_executed=False)
 (out/'derivation.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(json.dumps(proof))
if __name__=='__main__':main()
