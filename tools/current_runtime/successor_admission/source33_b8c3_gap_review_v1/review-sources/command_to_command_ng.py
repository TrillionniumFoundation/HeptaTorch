"""Actual NG to_command control flow on the complete original dtype domain.

The current function is traced as compiled. Its complete predecessor is retained
only as an explicitly separate source subject and a whole-function inverse.
"""
import hashlib,itertools,sys

SOURCE='0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3'
PREVIOUS='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'
CANONICAL='aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
OLD=b'''  as_strided_opcode:u64 = const() {"value":111}
  other_f64_command:bool = compare.ne(v19,as_strided_opcode)
  rejected_f64:bool = bool.and(v45,other_f64_command)
  rejected_half:bool = bool.and(v84,other_f64_command)
  v85:bool = bool.or(rejected_f64,rejected_half)
  branch v85 b3(v15,v14,v17,v19) b4(v13,v14,v15,v16,v17,v18)
'''
NEW=b'''  f64_reshape_opcode:u64 = const() {"value":113}
  is_reshape_command:bool = compare.eq(v19,f64_reshape_opcode)
  is_f64_reshape_command:bool = bool.and(v45,is_reshape_command)
  branch is_f64_reshape_command f64_untracked_reshape(v13,v14,v15,v16,v17,v18,v19,v20) original_dtype_gate(v13,v14,v15,v16,v17,v18,v19,v45,v84)
block f64_untracked_reshape(fr_input:readbuf,fr_output:mutbuf,fr_state:mutbuf,fr_command:u64,fr_cursor:u64,fr_floor:u64,fr_opcode:u64,fr_node:u64)
  fr_descriptor:u64 = call(fr_state,fr_node) {"function":"dptr"}
  fr_requires_field:u64 = const() {"value":32}
  fr_requires_address:u64 = int.add.wrap(fr_descriptor,fr_requires_field)
  fr_requires:u64 = call(fr_state,fr_requires_address) {"function":"getw"}
  fr_zero:u64 = const() {"value":0}
  fr_untracked:bool = compare.eq(fr_requires,fr_zero)
  branch fr_untracked b4(fr_input,fr_output,fr_state,fr_command,fr_cursor,fr_floor) b3(fr_state,fr_output,fr_cursor,fr_opcode)
block original_dtype_gate(og_input:readbuf,og_output:mutbuf,og_state:mutbuf,og_command:u64,og_cursor:u64,og_floor:u64,og_opcode:u64,og_f64:bool,og_half:bool)
  as_strided_opcode:u64 = const() {"value":111}
  other_f64_command:bool = compare.ne(og_opcode,as_strided_opcode)
  rejected_f64:bool = bool.and(og_f64,other_f64_command)
  rejected_half:bool = bool.and(og_half,other_f64_command)
  v85:bool = bool.or(rejected_f64,rejected_half)
  branch v85 b3(og_state,og_output,og_cursor,og_opcode) b4(og_input,og_output,og_state,og_command,og_cursor,og_floor)
'''

def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=sha(b))
def need(ok,message):
 if not ok:raise ValueError('NG actual to_command original domain: '+message)

def prove(source,previous,canonical,C):
 need(__debug__ and not sys.flags.optimize,'all source assertions enabled')
 need((sha(source),sha(previous),sha(canonical))==(SOURCE,PREVIOUS,CANONICAL),'three complete immutable source identities')
 A,O,H=(C.functions(x)for x in(source,previous,canonical))
 actual,old=A['to_command'],O['to_command']
 need(actual.count(NEW)==1 and old.count(OLD)==1,'one complete declared F64 reshape extension')
 need(actual.replace(NEW,OLD,1)==old,'every byte outside the explicit whole-block inverse is unchanged')
 need(old.replace(OLD,NEW,1)==actual,'complete forward reconstruction also exact')
 for name in('getr','scalar_peek_public','tensor_dtype','f64_previous_to_command'):
  need(A[name]==O[name],'complete unchanged delegation/lookup function '+name)
 historical_proof=C.to_command_routes(old,H['to_command'])
 need(historical_proof['cases']==192,'entire original 192-case route partition retained separately')
 guard=NEW.decode().splitlines(keepends=True)[:3]
 selector=[]
 for flag,opcode in itertools.product((False,True),(0,112,113,114,(1<<64)-1)):
  values,literals=C.pure(guard,{'v45':flag,'v19':opcode})
  need(literals==[113] and values['is_f64_reshape_command'] is(flag and opcode==113),'complete literal-bound selector truth partition')
  selector.append(dict(dtype_equals4=flag,opcode=opcode,selected=values['is_f64_reshape_command']))
 args=tuple(('argument',i)for i in range(6));node=('resolved-original-node',)
 facts=[]
 for opcode,dtype,resolved,target_dtype in itertools.product(range(108,120),range(4),(False,True),(0,1)):
  def reader(target,operands):
   if target=='getr':
    need(operands[0]==args[0],'original request buffer')
    fields={args[3]:opcode,C.add(args[3],8):('original-token',),C.add(args[3],40):target_dtype}
    need(operands[1]in fields,'only original request fields may be read before delegation')
    return True,fields[operands[1]]
   if target=='scalar_peek_public':
    need(operands==(args[2],('original-token',)),'complete unchanged input-token lookup arguments')
    return True,node if resolved else 0
   if target=='tensor_dtype':
    need(resolved and operands==(args[2],node),'only the resolved original node dtype is inspected')
    return True,dtype
   return False,None
  target,operands,path=C.trace(actual,args,reader)
  old_target,old_operands,old_path=C.trace(old,args,reader)
  need(target==old_target=='f64_previous_to_command' and operands==old_operands==args,'same complete six-argument delegation and original return')
  need(path['reads']==old_path['reads'],'every prefix read and lookup argument remains exactly original')
  need('f64_untracked_reshape'not in path['blocks'],'new F64 reshape-only branch is unreachable in every original dtype case')
  facts.append(dict(opcode=opcode,dtype=dtype,resolved=resolved,target_dtype_equals1=bool(target_dtype),actual_path=path,previous_path=old_path))
 need(len(facts)==192,'complete original command/dtype/token/target partition')
 return dict(schema='heptatorch.ng3951.to-command-original-domain.v1',status='PASS_ACTUAL_COMPLETE_192_ORIGINAL_ROUTES',
  source_sha256=SOURCE,previous_sha256=PREVIOUS,canonical_sha256=CANONICAL,
  actual_function=pin(actual),previous_function=pin(old),complete_function_inverse=dict(actual=NEW.decode(),previous=OLD.decode(),inverse_exact=True,forward_exact=True),
  original_dtype_domain=[0,1,2,3],original_opcodes=list(range(108,120)),unresolved_tokens_preserved=True,
  target_dtype_partition='equals1 versus all other unsigned64 values',parameter_count=6,argument_order_preserved=True,
  cases=len(facts),facts=facts,F64_reshape_selector=selector,original_helper_proof=historical_proof,
  additional_writes_or_allocations=False,actual_body_substituted=False,native_executed=False,
  F64_reshape_execution_claimed=False,F64_sum_argument_proof_is_separate=True,original_numeric_and_owner_assertions_still_required=True)
