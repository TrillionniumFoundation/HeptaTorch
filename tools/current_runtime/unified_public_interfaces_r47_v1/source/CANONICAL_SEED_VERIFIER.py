"""Verify exact canonical seed-error scope and rejection semantics without a native stub fallback."""
import ast,hashlib,threading,types
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def verify(edit,donor):
 old=edit["before"].encode();new=edit["after"].encode()
 assert pin(old)==dict(bytes=781,sha256="6584585f614781cdf1a6d86a93949c0e288d17fd3d8516f1ea49b4daae4d4a35")
 assert pin(new)==dict(bytes=2007,sha256="d622b667d581ef31ce379279f20bb17111ddd8d16c0c5b63d1240ecde43b837e")
 a=ast.parse("class Tensor:\n"+old.decode());b=ast.parse("class Tensor:\n"+new.decode())
 handlers=[n for n in ast.walk(b)if isinstance(n,ast.ExceptHandler)]
 assert len(handlers)==1 and len(handlers[0].body)==3
 seed_branch=handlers[0].body.pop(1)
 assert isinstance(seed_branch,ast.If)and ast.dump(a,include_attributes=False)==ast.dump(b,include_attributes=False)
 donor_ast=ast.parse("class Tensor:\n"+donor["after"]["whole_utf8"])
 expected=[n.value for n in ast.walk(donor_ast)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="seed_failure_message"for t in n.targets)and isinstance(n.value,ast.JoinedStr)]
 messages=[n.exc.args[0]for n in ast.walk(seed_branch)if isinstance(n,ast.Raise)and isinstance(n.exc,ast.Call)]
 assert len(expected)==len(messages)==2
 assert [ast.dump(x,include_attributes=False)for x in expected]==[ast.dump(x,include_attributes=False)for x in messages]
 class NativeError(Exception):
  def __init__(self,status):self.status=status;super().__init__("native status "+str(status))
 dtypes={name:types.SimpleNamespace(name=name)for name in("float32","float64","complex32","complex64","complex128")}
 ns=dict(NativeError=NativeError,_flag=lambda v,n:bool(v),**dtypes)
 exec(compile("class Tensor:\n"+new.decode(),"<canonical-seed-method>","exec"),ns)
 changed=ns["Tensor"].backward
 cases=[]
 for status in(0,2,12,13):
  for has_seed in(False,True):
   for out_dtype in("float32","float64"):
    for rank in(4,5):
     for shape_matches in(False,True):
      for grad_dtype in dtypes:
       calls=[];reads=[];native_error=NativeError(status);shape=(1,)*rank;gshape=shape if shape_matches else(2,)*rank
       output=types.SimpleNamespace(dtype=dtypes[out_dtype],shape=shape)
       grad=types.SimpleNamespace(dtype=dtypes[grad_dtype],shape=gshape)
       def command(*args):
        calls.append(args)
        if status:raise native_error
       session=types.SimpleNamespace(_gate=threading.RLock(),native=types.SimpleNamespace(command=command))
       obj=types.SimpleNamespace(_session=session);gradient=types.SimpleNamespace(_session=session)if has_seed else None
       session._handle=lambda t:101 if t is obj else 202
       def metadata_out():reads.append("output");return output
       def metadata_grad():reads.append("gradient");return grad
       obj.metadata=metadata_out
       if has_seed:gradient.metadata=metadata_grad
       result=None
       try:changed(obj,gradient,retain_graph=True)
       except Exception as err:result=err
       assert calls==[(57,101,202 if has_seed else 0,True)]
       applicable=status==2 and has_seed and out_dtype=="float64"and rank>4
       assert reads==(["output","gradient"]if applicable else["output"]if status==2 and has_seed else[])
       if status==0:assert result is None
       elif status==12:assert type(result)is RuntimeError and str(result)=="element 0 of tensors does not require grad and does not have a grad_fn"
       elif applicable and not shape_matches:
        assert type(result)is RuntimeError and str(result)=="Mismatch in shape: grad_output[0] has a shape of torch.Size("+str(list(gshape))+") and output[0] has a shape of torch.Size("+str(list(shape))+")."
       elif applicable and grad_dtype.startswith("complex"):
        assert type(result)is RuntimeError and str(result)=="For complex Tensors, both grad_output and output are required to have the same dtype. Mismatch in dtype: grad_output[0] has a dtype of torch."+grad_dtype+" and output[0] has a dtype of torch.float64."
       else:assert result is native_error
       cases.append(dict(status=status,seed=has_seed,output_dtype=out_dtype,rank=rank,shape_matches=shape_matches,gradient_dtype=grad_dtype,metadata_reads=reads,translated=result is not None and result is not native_error))
 return dict(status="PASS_EXACT_CANONICAL_SEED_ERROR_SCOPE_AND_CONTROL_CHECKS",method_before=pin(old),method_after=pin(new),matching_diagnostic_expressions_identical=True,original_command57_and_arguments_preserved=True,shape_rejection_precedes_complex_dtype=True,control_cases=cases,native_executed=False,Torch_executed=False)
