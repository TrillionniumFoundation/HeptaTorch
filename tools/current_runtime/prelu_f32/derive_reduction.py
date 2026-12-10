"""Derive reduction HIA bodies from the complete unchanged parent summation bodies."""
from pathlib import Path
import hashlib,json,re
HERE=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def once(text,a,b):
 assert a!=b and text.count(a)==1,(a,text.count(a));return text.replace(a,b,1)
def context(text,new_name,old_name):
 text=once(text,'fn '+old_name+'(','fn '+new_name+'(')
 lines=text.splitlines();out=[];ctx=None
 for line in lines:
  if line.startswith('fn '):
   line=once(line,') ->',',entry_channel:u64,entry_order:u64) ->')
  if line.startswith('block '):
   match=re.fullmatch(r'block (\w+)\((.*?)\)',line);block=match[1]
   ctx=(('entry_channel','entry_order') if block=='b0' else (block+'_channel',block+'_order'))
   line=line[:-1]+','+','.join(n+':u64' for n in ctx)+')'
  if line.strip().startswith(('jump ','branch ')):
   line=re.sub(r'(\w+)\(([^)]*)\)',lambda m:m[1]+'('+m[2]+','+','.join(ctx)+')',line)
  if '"function":"to_sum_lane0"' in line or '"function":"to_sum_value1"' in line:
   target='native_prelu_reduce_cascade' if '"function":"to_sum_lane0"' in line else 'native_prelu_reduction_element'
   line=re.sub(r'call\(([^)]*)\)',lambda m:'call('+m[1]+','+','.join(ctx)+')',line)
   line=line.replace('"function":"to_sum_lane0"','"function":"'+target+'"').replace('"function":"to_sum_value1"','"function":"'+target+'"')
  out.append(line)
 return '\n'.join(out)+'\n'
def derive(original_lane,original_row):
 lane=original_lane
 for name,count in (('v16','v9'),('v51','v43'),('v82','v67')):
  lane=once(lane,name+':u64 = const() {"value":16}',name+':u64 = call('+count+') {"function":"native_prelu_reduce_level_step"}')
 lane=once(lane,'  v86:u64 = const() {"value":240}',
  '  level_one:u64 = const() {"value":1}\n  v86:u64 = call(v67,level_one) {"function":"native_prelu_reduce_level_mask"}')
 lane=once(lane,'  v113:u64 = const() {"value":3840}',
  '  level_two:u64 = const() {"value":2}\n  v113:u64 = call(v92,level_two) {"function":"native_prelu_reduce_level_mask"}')
 start=lane.index('block b15(')
 lane=lane[:start]+'''block b15(v183:mutbuf,sum_tensor:u64,sum_index:u64,v188:u64,v189:u64,v190:u64,v191:u64)
  first:u64 = call(v188,v189) {"function":"to_sum_first_add"}
  second:u64 = call(first,v190) {"function":"to_sum_first_add"}
  result:u64 = call(second,v191) {"function":"to_sum_first_add"}
  ret(result)
end
'''
 lane=context(lane,'native_prelu_reduce_cascade','to_sum_lane0')
 row=original_row
 row=context(row,'native_prelu_reduce_row','to_sum_row0')
 raw=(lane+row).encode()
 record=dict(status='SOURCE_DERIVATION_ONLY',native_execution_performed=False,
  parent_lane_sha256=sha(original_lane.encode()),parent_row_sha256=sha(original_row.encode()),
  candidate_lane_sha256=sha(lane.encode()),candidate_row_sha256=sha(row.encode()),
  file_sha256=sha(raw),changes=['Separate reduction coordinate lookup with channel and memory-order arguments',
  'Dynamic four-level cascade chunk size from the pinned primary SumKernel formula',
  'No axis-recursive partial reduction; exact coalesced reduction block selection belongs to the caller',
  'The first NaN-payload fold no longer uses the old axis-dependent heuristic; payload identity is not a reduction contract'])
 return lane.encode(),row.encode(),record
