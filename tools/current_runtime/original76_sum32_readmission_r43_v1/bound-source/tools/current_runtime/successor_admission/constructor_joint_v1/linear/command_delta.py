"""Whole current linear source inverse and actual original35 matrix-branch proof."""
import re,hashlib,ast
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError("joint-v6 original35 linear domain: "+m)

def prove(a,h,G,C,session_source):
 raw=a["linear"];old=h["linear"]
 need(a["tensor_dtype"]==h["tensor_dtype"] and a["dptr"]==h["dptr"] and a["getw"]==h["getw"] and a["valid_f32"]==h["valid_f32"],"all old dtype/descriptor readers and F32 validator exact")
 need(a["linear_bias_output_version"]==h["linear_bias_output_version"],"whole existing original output-version helper retained")
 header=raw.splitlines(True)[0];old_header=old.splitlines(True)[0]
 boundary=b"block b0(";left=b"block b15(";right=b"block b16(";continuation=b"block linear_original("
 need(all(raw.count(x)==1 for x in(boundary,left,right,continuation)),"one complete original F32 body and vector branch")
 b0=raw.index(boundary);lo=raw.index(left);hi=raw.index(right);tail=raw.index(continuation)
 need(b0<lo<tail<hi,"entire current linear branch order")
 original_block=raw[tail:hi].replace(continuation,left,1)
 for current,prior in((b"lo_s",b"v134"),(b"lo_x",b"v135"),(b"lo_w",b"v136"),(b"lo_b",b"v137")):
  original_block=re.sub(rb"\b"+current+rb"\b",prior,original_block)
 normalized=old_header+raw[b0:lo]+original_block+raw[hi:]
 need(normalized==old,"entire source-only original linear body recovered byte for byte")
 renamed=original_block.replace(left,continuation,1)
 for prior,current in((b"v134",b"lo_s"),(b"v135",b"lo_x"),(b"v136",b"lo_w"),(b"v137",b"lo_b")):
  renamed=re.sub(rb"\b"+prior+rb"\b",current,renamed)
 need(renamed==raw[tail:hi],"entire original allocation continuation is a pure alpha-renaming")
 old_b0=old.index(boundary);old_lo=old.index(left);old_hi=old.index(right)
 rebuilt=header+raw[len(header):b0]+old[old_b0:old_lo]+raw[lo:tail]+renamed+old[old_hi:]
 need(rebuilt==raw,"whole current function forward round trip, including every unreachable new block")
 state,input,weight,bias=(G.Symbol(x)for x in("original-state","original-matrix","original-weight","original-bias"))
 pointer=G.Symbol("original-input-descriptor");args=(state,input,weight,bias);calls=[]
 def valid(xs):need(xs==(state,input),"exact original input-validation arguments");calls.append(xs);return 1
 def dptr(xs):need(xs==(state,input),"exact original input descriptor");return pointer
 def getw(xs):need(xs==(state,G.add(pointer,576)),"only original dtype");return 0
 vm=G.GuardVM(a,inline={"linear","tensor_dtype"},readers={"dptr":dptr,"getw":getw},delegates={"valid":valid})
 vm.terminal_blocks={("linear","b0")}
 need(vm.run("linear",args)==("unchanged-source-block-boundary","linear","b0",args)and calls==[(state,input)],"actual added F64 prefix reaches the complete original F32 body with identical arguments")
 f64_prefix=vm.evidence();rows=[]
 for b in(0,G.Symbol("arbitrary-original-present-bias",minimum=1)):
  args=(state,input,weight,b)
  def dptr(xs):need(xs==(state,input),"same original matrix");return pointer
  def getw(xs):need(xs==(state,pointer),"only the original rank field");return 2
  vm=G.GuardVM(a,inline={"linear"},readers={"dptr":dptr,"getw":getw})
  vm.terminal_blocks={("linear","linear_original")}
  need(vm.run("linear",args,entry="b15")==("unchanged-source-block-boundary","linear","linear_original",args),"every original matrix bias partition reaches unchanged allocations, with no view/flatten/tensor work")
  rows.append(dict(bias=repr(b),evidence=vm.evidence()))
 text=session_source.decode();tree=ast.parse(text)
 found=[node for node in tree.body if isinstance(node,ast.FunctionDef)and node.name=="network"];need(len(found)==1,"one complete immutable original network case")
 network=ast.get_source_segment(text,found[0]);calls=[node for node in ast.walk(found[0])if isinstance(node,ast.Call)and isinstance(node.func,ast.Attribute)and node.func.attr=="linear"and isinstance(node.func.value,ast.Name)and node.func.value.id=="p"]
 need(len(calls)==2 and "for _ in range(24):"in network and "nx, nt = p.tensor(data), p.tensor(target)"in network,"complete original two matrix calls in all24 network iterations")
 need("data = torch.tensor([[-2., -1.], [-1., 1.], [0., -1.], [1., 1.], [2., 0.], [3., 1.]])"in network and "torch.randn((4, 2)"in network and "torch.randn((1, 4)"in network,"the fixed original matrix geometry constructors")
 need("p.linear(p.unary(15, p.linear(nx, ids[0], ids[1])), ids[2], ids[3])"in network,"complete ordered original matrix calls and intervening original tanh")
 return normalized,dict(status="PASS_CURRENT_LINEAR_SOURCE_ON_EXACT_ORIGINAL35_MATRIX_DOMAIN",actual_sha256=sha(raw),canonical_sha256=sha(old),whole_source_inverse_exact=True,whole_source_forward_round_trip_exact=True,
  complete_new_F64_prefix=f64_prefix,complete_matrix_bias_partitions=rows,unchanged_bias_version_helper_sha256=sha(a["linear_bias_output_version"]),original_session_source_sha256=sha(session_source),complete_original_network_sha256=sha(network.encode()),
  original_linear_calls=48,original_iterations=24,required_actual_input_dtype=0,required_actual_input_rank=2,required_actual_network_matrix_shapes=[[6,2],[6,4]],original_full35_frame_journal_counts_and_allocation_equations_unchanged=True,
  original_all48_actual_linear_matrix_inputs_must_be_physically_checked=True,original_native_numeric_owner_and_journal_gates_still_required=True,
  tensor_computation_executed=False,numerical_expected_values_computed=False,native_executed=False,numerical_qualification=False)
