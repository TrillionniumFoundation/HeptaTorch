"""Compare whole reexecuted parent admission, preserving one explicit timing trace.

No source, image, object, physical input, movement, or capacity field is variable.
Both complete reports and both complete traces remain independently identified.
"""
import hashlib,json,math
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def compare_parent(actual,original_raw):
 original=json.loads(original_raw);need(encode(original)==original_raw,'complete canonical original parent bytes')
 need('audit'not in actual and original.get('audit')==dict(process_attempts=0,Torch_import_attempts=0),
      'original standalone audit and exact parent API boundary')
 observed=dict(actual,audit=dict(process_attempts=0,Torch_import_attempts=0));actual_raw=encode(observed)
 before=original['complete_repair']['refinement_trace'];after=observed['complete_repair']['refinement_trace']
 need(type(before)is str and type(after)is str,'two complete timing traces')
 before_lines=before.splitlines(keepends=True);after_lines=after.splitlines(keepends=True)
 need(len(before_lines)==len(after_lines)>0,'complete same original refinement trace population')
 rows=[];last_moves=0;last_calls=32768;old_elapsed=new_elapsed=-1.0
 for ordinal,(old,new)in enumerate(zip(before_lines,after_lines,strict=True)):
  b=json.loads(old);a=json.loads(new)
  need(set(a)==set(b)=={'moves','calls','elapsed'},'exact three trace fields')
  need(old==json.dumps(b)+'\n'and new==json.dumps(a)+'\n','complete original trace serialization')
  for v in(a,b):
   need(type(v['moves'])is int and type(v['calls'])is int,'integer trace movement and call counts')
   need(type(v['elapsed'])in(int,float)and math.isfinite(v['elapsed'])and 0<=v['elapsed']<=1200,
        'actual finite trace time within unchanged phase limit')
  need(a['moves']==b['moves']==last_moves+16 and 0<=a['calls']==b['calls']<=last_calls,
       'every original selected movement and external call count unchanged')
  need(b['elapsed']>=old_elapsed and a['elapsed']>=new_elapsed,'both actual monotonic trace intervals')
  restored=dict(a);restored['elapsed']=b['elapsed'];need(json.dumps(restored)+'\n'==old,'whole trace line inverse')
  restored['elapsed']=a['elapsed'];need(json.dumps(restored)+'\n'==new,'whole trace line forward reproduction')
  rows.append(dict(ordinal=ordinal,moves=a['moves'],calls=a['calls'],original_elapsed=b['elapsed'],reexecuted_elapsed=a['elapsed']))
  last_moves,last_calls,old_elapsed,new_elapsed=a['moves'],a['calls'],b['elapsed'],a['elapsed']
 back=json.loads(actual_raw);back['complete_repair']['refinement_trace']=before
 need(encode(back)==original_raw,'all other complete parent fields and canonical bytes unchanged')
 back['complete_repair']['refinement_trace']=after
 need(encode(back)==actual_raw,'whole actual parent report forward reproduction')
 return dict(status='PASS_COMPLETE_PARENT_REEXECUTION_WITH_EXPLICIT_ACTUAL_TRACE_TIMINGS',
  original_parent=pin(original_raw),reexecuted_parent=pin(actual_raw),
  allowed_structure=['complete_repair','refinement_trace','each_json_line','elapsed'],
  original_trace=before,reexecuted_trace=after,original_trace_pin=pin(before.encode()),reexecuted_trace_pin=pin(after.encode()),
  rows=rows,whole_original_inverse=True,whole_reexecuted_forward=True,all_other_fields_identical=True,
  source_object_image_physical_and_math_fields_variable=False,numerical_qualification_granted=False)
