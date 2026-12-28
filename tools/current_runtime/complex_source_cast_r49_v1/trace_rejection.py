#!/usr/bin/env python3
"""Trace the exact pre-allocation rejection, keeping Owner validation out of scope."""
import argparse,hashlib,json,re,sys,types
from pathlib import Path
P=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
 ap=argparse.ArgumentParser();ap.add_argument('--assembly',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();assert not a.output.exists()
 raw=(P/'MODEL.py').read_bytes();M=types.ModuleType('_complex_rejection_model');M.__file__=str(P/'MODEL.py');exec(compile(raw,M.__file__,'exec'),M.__dict__);V=M.load_vm()
 index=json.loads((P/'PARENT_SOURCE_INDEX.json').read_bytes());rp='tools/current_runtime/source/runtime.hepta';runtime=(a.assembly/'source82'/rp).read_bytes();assert pin(runtime)=={k:index['source82'][rp][k]for k in('bytes','sha256')}
 F={m[1]:m[0]for m in re.finditer(r'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n',runtime.decode(),re.M|re.S)}
 spec=json.loads((P/'PATCH_SPEC.json').read_bytes());row=spec['functions']['cast_public_to_copy_r48_v1'];assert F['cast_public_to_copy_r48_v1']==row['before']['text']
 results=[]
 for source,target,rank,mode in ((7,8,0,0),(8,7,4,1),(7,7,1,0),(8,8,2,1)):
  memory={10000:rank,10576:source,10032:1,4080:0};events=[]
  def external(name,args):
   events.append(dict(function=name,arguments=args))
   if name=='valid':assert args==['s',11];return 1
   if name=='dptr':assert args==['s',11];return 10000
   if name in('getw','r43_local_getw_silu_inplace_f32_forward_v1'):assert args[0]=='s'and args[1]in memory;return memory[args[1]]
   if name=='tensor_dtype':assert args==['s',11];return source
   if name=='normalization_cast_complex_type_r47_v1':return args[0]in(7,8,13)
   if name in('to_copy_tensor','half_cast_admit'):return V.VM(F[name],external).run(args)['value']
   if name=='terror':assert args==['s',5];return 0
   raise AssertionError(('unmodelled call',name,args))
  result=V.VM(row['before']['text'],external).run(['s',11,target,mode]);assert result['value']==0 and events[-1]==dict(function='terror',arguments=['s',5])
  assert not any(e['function']in('normalization_cast_graph_r46_v1','normalization_cast_allocate_r46_v1','normalization_cast_copy_into_r46_v1')for e in events)
  results.append(dict(source=source,target=target,rank=rank,mode=mode,requires_grad=1,grad_mode=0,status=5,result=0,actual_HIA_functions_executed=['cast_public_to_copy_r48_v1','to_copy_tensor','half_cast_admit'],calls=events))
 names=['cast_public_to_copy_r48_v1','to_copy_tensor','half_cast_admit','normalization_cast_graph_r46_v1','normalization_cast_local_r46_v1','normalization_cast_dense_header_r46_v1','normalization_cast_guard_tensor_row_valid_r46_v1','normalization_cast_guard_metadata_valid_r46_v1','normalization_cast_guard_reference_counts_r46_v1','normalization_cast_allocate_r46_v1','normalization_cast_copy_into_r46_v1','normalization_cast_complex_lanes_r47_v1','normalization_cast_lane_value_r47_v1','record','normalization_cast_assign_r46_v1','normalization_cast_add_into_r46_v1','retained_enable']
 report=dict(schema='r49.complex-source-cast.preallocation-attribution.v1',status='PASS_EXACT_PREALLOCATION_STATUS5_ATTRIBUTION',source_index=pin((P/'PARENT_SOURCE_INDEX.json').read_bytes()),runtime=pin(runtime),function_bodies={n:pin(F[n].encode())for n in names},only_patch_function='cast_public_to_copy_r48_v1',traces=results,descriptor_reads='Explicit synthetic rank/dtype/requires-grad/grad-mode values matching the public leaf test population.',Owner_validator_execution_claimed=False,conversion_kernel_execution_claimed=False,native_execution_claimed=False)
 a.output.write_bytes(enc(report));print(json.dumps(dict(status=report['status'],traces=len(results),full_function_bindings=len(names),report=str(a.output)),sort_keys=True))
if __name__=='__main__':main()
