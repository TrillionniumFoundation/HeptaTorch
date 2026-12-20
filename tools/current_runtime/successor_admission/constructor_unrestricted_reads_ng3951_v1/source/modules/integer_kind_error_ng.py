"""Whole integer dtype gate: operation outside 1..7 leaves a nonzero error."""
import itertools
from _heptatorch_original_command_v1_common import need,sha
from _heptatorch_original_command_v1_lemmas import readonly_closure

def prove(a,G):
 readonly=readonly_closure(a,'tensor_dtype',G);rows=[]
 domains=((0,0),(1,1),(2,2),(3,G.U64_MAX))
 for operation_domain,left_domain,right_domain,clean in itertools.product(((0,0),(8,G.U64_MAX)),domains,domains,(False,True)):
  def word(name,interval):return interval[0]if interval[0]==interval[1]else G.Symbol(name,minimum=interval[0],maximum=interval[1])
  state=G.Symbol('same-state');left=G.Symbol('left-node');right=G.Symbol('right-node');operation=word('operation',operation_domain)
  error=[0 if clean else G.Symbol('preexisting-error',minimum=1)];calls=[];writes=[]
  def tensor_dtype(args):
   need(args[0]==state and args[1]in(left,right),'complete same-state dtype arguments')
   domain=left_domain if args[1]==left else right_domain;calls.append(('tensor_dtype',repr(args)))
   return word('left-dtype'if args[1]==left else'right-dtype',domain)
  def getw(args):need(args==(state,0),'only original error word read');return error[0]
  def putw(args):need(args==(state,0,7),'only exact unsupported-operation error write');error[0]=7;writes.append(args);return 0
  vm=G.GuardVM(a,inline={'integer_result_dtype','terror'},readers={'getw':getw},delegates={'tensor_dtype':tensor_dtype,'putw':putw})
  result=vm.run('integer_result_dtype',(state,operation,left,right))
  need(result==0 and G.compare('gt',error[0],0)is True and len(writes)==int(clean),'all unsupported operations preserve or establish a nonzero error')
  rows.append(dict(operation_domain=list(operation_domain),left_dtype_domain=list(left_domain),right_dtype_domain=list(right_domain),initial_error_clean=clean,result=0,final_error_nonzero=True,evidence=vm.evidence()))
 need(len(rows)==64,'entire bad-operation/dtype/error partition')
 return dict(status='PASS_INTEGER_BAD_OPERATION_FORCES_NONZERO_ERROR',cases=64,rows=rows,allowed_operation_domain=[[1,7]],actual_integer_result_dtype_sha256=sha(a['integer_result_dtype']),actual_terror_sha256=sha(a['terror']),complete_tensor_dtype_read_only_closure=readonly,actual_owner_address_and_trap_observations_required=True,native_executed=False)
