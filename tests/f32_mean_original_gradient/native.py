#!/usr/bin/env python3
"""Actual native operations with explicit types and deferred original assertions."""
import argparse
import inspect
import json
from pathlib import Path
import struct
import sys
import types
import unittest
from common import *
from selection import native_method,original_location
SUITE=Path(__file__).resolve().parent
ROOT=SUITE.parents[1]
L=OWNER=a=None
N=True

def err(e):return dict(type=type(e).__name__,message=str(e))

def snap(t,graph=False):
 if t is None:return None
 b=t.to_bytes()if N else bytes(t.detach().contiguous().reshape(-1).view(L.uint8).tolist())
 r=dict(raw=b.hex(),shape=list(t.shape),stride=list(t.stride()),offset=t.storage_offset(),dtype=str(t.dtype),requires_grad=bool(t.requires_grad),is_leaf=bool(t.is_leaf),version=t._version)
 if graph:
  try:
   g=t.grad_fn;h=t.grad_fn;r["grad_fn"]=dict(name=None if g is None else type(g).__name__,same_object=g is h)
  except Exception as e:r["grad_fn_error"]=err(e)
 return r

def replay(D):
 src=D/"native";dst=D/"replay";raw=(src/"requests.frames.bin").read_bytes();at=0;count=0
 with OWNER.replay_type(L.NativeSession)(a.native,expected_sha256=a.expected,trace_directory=dst,timeout=10)as s:
  while at<len(raw):
   magic,n=struct.unpack_from("<8sQ",raw,at);assert magic==b"HTOWNR01"and at+16+n<=len(raw);body=raw[at+16:at+16+n];at+=16+n
   try:s.exchange(body)
   except L.NativeError:pass
   count+=1
 for name in("requests.frames.bin","responses.frames.bin"):assert(src/name).read_bytes()==(dst/name).read_bytes()
 r=json.loads((dst/"full-owner-replay.json").read_bytes());assert r["status"]=="PASS"
 return dict(frames=count,owner_reads=r["reads"],all_wire_bytes_equal=True)


class F32DTypeTransport:
    is_complex=False
    def __init__(self,native):self.native=native
    def __str__(self):return str(self.native)

class Context:
    def __init__(self,L,s,collector,path):
        self.L,self.s,self.collector,self.path=L,s,collector,path
        self.dtype=F32DTypeTransport(L.float32);self.ids={};self.proxies={};self.events=[];self.clears=[]
        self.role=None
    def wrap(self,v):
        require(isinstance(v,self.L.Tensor),"actual native public Tensor")
        if id(v) not in self.proxies:self.proxies[id(v)]=NativeTensorTransport(self,v)
        return self.proxies[id(v)]
    def snapshot(self,v):
        v=v.native if isinstance(v,NativeTensorTransport) else v
        require(isinstance(v,self.L.Tensor) and v.dtype is self.L.float32,"actual native F32")
        full=snap(v)
        require(len(full["shape"])<=4 and all(0<=x<=262144 for x in full["shape"])
            and len(bytes.fromhex(full["raw"]))<=4*262144,"bounded native F32")
        return {k:full[k] for k in ("raw","shape","dtype","requires_grad")}
    def operand(self,v):
        return {"tensor":self.snapshot(v)} if isinstance(v,NativeTensorTransport) else {"literal":pack(v)}
    def location(self):
        r=original_location(inspect.currentframe().f_back,self.path,self.ids)
        require(r is not None,"original method is actual caller");return r
    def forward(self,role,target,v,*args,**kwargs):
        require(isinstance(v,NativeTensorTransport),"original input transport")
        loc=self.location();before=self.snapshot(v);label="%s-%d-%d"%(role,loc["sample"],len(self.events))
        self.collector.capture("before-"+label)
        result=self.wrap(target(v.native,*args,**kwargs))
        require(self.snapshot(v)==before,"complete original input unchanged")
        self.events.append({"kind":"forward",**loc,"role":role,"args":pack(args),"kwargs":pack(kwargs),
            "input":before,"result":self.snapshot(result)})
        self.role=role;self.collector.capture("after-"+label);return result

class NativeTensorTransport:
    """A public-client delegate, not an oracle Tensor or synthetic autograd node."""
    def __init__(self,c,v):self.c,self.native=c,v
    @property
    def dtype(self):
        require(self.native.dtype is self.c.L.float32,"actual F32 dtype");return self.c.dtype
    @property
    def grad(self):
        v=self.native.grad;return None if v is None else self.c.wrap(v)
    @grad.setter
    def grad(self,v):
        loc=self.c.location();self.native.grad=None if v is None else v.native
        self.c.clears.append({**loc,"assigned_none":v is None})
    def sum(self,*args,**kwargs):return self.c.wrap(self.native.sum(*args,**kwargs))
    def backward(self,*args,**kwargs):
        require(args==() and kwargs=={},"original omitted backward arguments")
        c=self.c;loc=c.location();row={"kind":"backward",**loc,"role":c.role,"sum":c.snapshot(self),
            "gradient_is_none":True,"retain_graph":None,"create_graph":False}
        c.collector.capture("before-backward-%d-%s"%(loc["sample"],c.role))
        # No seed or hand-computed gradient. The public client's own default is
        # retain_graph=False; the original call supplies no arguments.
        self.native.backward()
        c.events.append(row);c.collector.capture("after-backward-%d-%s"%(loc["sample"],c.role))
    def abs(self):return self.c.wrap(self.c.L.abs(self.native))
    def clone(self):return self.c.wrap(self.native.clone())
    def detach(self):return self.c.wrap(self.native.detach())
    def requires_grad_(self,flag=True):self.native.requires_grad_(flag);return self
    def data_ptr(self):
        target=getattr(self.native,"data_ptr",None)
        require(callable(target),"executed data_ptr branch requires real native API, never a manufactured address")
        return target()

class DeferredNativeAssertions:
    """Transport recorder only; actual numerical assertions run in strict reference."""
    def __init__(self,c):self.c=c;self.std=unittest.TestCase()
    def assertEqual(self,x,y,msg=None,**kwargs):
        require(set(kwargs)<=set(ASSERT_DEFAULTS)-{"msg"},"original assertion keywords")
        self.c.events.append({"kind":"assertEqual",**self.c.location(),"x":self.c.operand(x),"y":self.c.operand(y),
            "options":pack(dict(ASSERT_DEFAULTS,msg=msg,**kwargs))})
    def assertRaises(self,*args,**kwargs):return self.std.assertRaises(*args,**kwargs)
    def assertTrue(self,*args,**kwargs):return self.std.assertTrue(*args,**kwargs)

class BoundNativeMeanVariants:
    def __init__(self,c,contract,samples):
        validate_variant_contract(contract);self.c,self.contract,self.samples=c,contract,samples
        self.method_variant=self.method;self.inplace_variant=None;self.operator_variant=None
        self.inplace_operator_variant=None;self.aliases=()
        self.test_conjugated_samples=contract["test_conjugated_samples"]
        self.supports_inplace_autograd=contract["supports_inplace_autograd"]
    def __call__(self,v,*a,**k):return self.c.forward("function",self.c.L.mean,v,*a,**k)
    def method(self,v,*a,**k):return self.c.forward("method",self.c.L.Tensor.mean,v,*a,**k)
    def supported_backward_dtypes(self,device):
        require(device=="cpu" and self.contract["selected_backward_supported"],"original selected backward support")
        return (self.c.dtype,)
    def sample_inputs(self,device,dtype,**kwargs):
        require(device=="cpu" and dtype is self.c.dtype
            and kwargs=={"requires_grad":True,"include_conjugated_inputs":False},"original sample_inputs arguments")
        return iter(self.samples)

def cpu_device(value):
    require(value=="cpu","original CPU selection");return types.SimpleNamespace(type="cpu")

def main():
    global L,OWNER,a
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--binding",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    binding=json.loads(a.binding.read_bytes());q=binding["request"]
    fixed,files,S,K=check_inputs(q,ROOT,SUITE);capture=json.loads(read_pin(binding["capture_report"]))
    require(capture["status"]=="OBSERVED_ORIGINAL_MEAN_GRADIENT_REFERENCE"
        and capture["original"]["status"]=="PASS_ORIGINAL_TORCH_METHOD","complete original strict capture")
    observed=capture["original"];verify_sample_specs(observed["samples"],fixed)
    check_complete_trace(observed["events"]);validate_variant_contract(observed["variant_contract"])
    require(Path.cwd().resolve()==ROOT and sys.flags.dont_write_bytecode and not sys.flags.optimize,"exact native -B/cwd")
    a.native,a.expected=q["native"]["path"],q["native"]["sha256"]
    out=a.output.resolve();require(not out.exists(),"fresh native output");out.mkdir(parents=True)
    sys.path.insert(0,q["client_root"]);import heptatorch
    L=heptatorch
    require(Path(L.__file__).resolve()==Path(q["client_root"]).resolve()/"heptatorch/__init__.py","actual bound client")
    p=SUITE/"owner/owner_observer.py";OWNER=types.ModuleType("fixed_original_mean_gradient_owner");OWNER.__file__=str(p)
    exec(compile(p.read_bytes(),str(p),"exec"),OWNER.__dict__)
    report={"schema":"heptatorch.fixed-mean-variant-gradient.native.v1","status":"RUNNING",
        "capture_report":binding["capture_report"],"source":q["source"],"cold":q["cold"],"native":q["native"],
        "Torch_executed":False,"numerical_assertions_deferred_to_original_strict_comparer":True,
        "graph_identity_or_next_functions_qualified":False}
    D=out/"method";D.mkdir();ledger=[];s=collector=None
    try:
        s=L.TensorSession(a.native,expected_sha256=a.expected,trace_directory=D/"native",timeout=10)
        wrap=s._wrap
        def traced(response,*,rankn=False):
            v=wrap(response,rankn=rankn);ledger.append(v);return v
        s._wrap=traced;collector=OWNER.Collector(s.native,D/"native"/"owners")
        path=SUITE/"original/test_ops.py";c=Context(L,s,collector,path);roots={};samples=[]
        for row in observed["samples"]:
            g=row["storage_group"]
            if g not in roots:
                v=row["input"];roots[g]=s.from_bytes(bytes.fromhex(v["raw"]),v["shape"],dtype=L.float32,requires_grad=True)
                if len(roots)==1:collector.bind_root(roots[g]._handle)
            # Preserve the four original shared bases and twenty detached leaves.
            v=c.wrap(roots[g].detach().requires_grad_(True))
            require(c.snapshot(v)==row["input"] and list(v.native.stride())==row["stride"]
                and v.native.storage_offset()==row["storage_offset"],"complete original input/layout/flags")
            c.ids[id(v)]=row["index"]
            samples.append(types.SimpleNamespace(input=v,args=unpack(row["args"]),kwargs=unpack(row["kwargs"]),
                output_process_fn_grad=None,broadcasts_input=False))
        collector.capture("all-original-samples-created")
        backend=types.SimpleNamespace(Tensor=NativeTensorTransport,device=cpu_device,clone=lambda v:v.clone())
        method,selection=native_method(path.read_bytes(),path,backend,(SUITE/"original/clone_input_helper.py.txt").read_bytes())
        op=BoundNativeMeanVariants(c,observed["variant_contract"],samples)
        method(DeferredNativeAssertions(c),"cpu",c.dtype,op)
        check_complete_trace(c.events)
        require(semantic_projection(c.events)==semantic_projection(observed["events"]),"every original event/order/argument")
        require(len(c.clears)==40 and all(x["assigned_none"] for x in c.clears),"all actual grad=None assignments")
        report.update(status="OBSERVED_NATIVE_MEAN_GRADIENT_METHOD",selection=selection,actual_grad_clear_calls=c.clears)
        report["original"]={"status":"OBSERVED_WITH_ASSERTIONS_DEFERRED","method":METHOD,
            "variant_contract":observed["variant_contract"],"samples":observed["samples"],"events":c.events}
        report["type_bridge"]={"numerical_operations":"actual public Tensor only","dtype_is_complex":"actual F32 identity",
            "TestCase_substitute_used_for_reference":False,"synthetic_autograd_or_gradients":False,
            "data_ptr_not_manufactured":True}
    except BaseException as e:
        report.update(status="NATIVE_METHOD_FAILED",error=error_record(e))
        if "c" in locals():report["partial_events"]=c.events
    finally:
        if s is not None:
            try:
                for v in reversed(ledger):
                    if not v._released:v.release()
                report["audit"]=s.audit();require(collector is not None,"actual Owner")
                report["owner"]=collector.finish_after_release()
            except BaseException as e:report.update(status="NATIVE_METHOD_FAILED",cleanup_error=error_record(e))
            finally:
                try:s.close()
                except BaseException as e:report.update(status="NATIVE_METHOD_FAILED",close_error=error_record(e))
            try:report["replay"]=replay(D)
            except BaseException as e:report.update(status="NATIVE_METHOD_FAILED",replay_error=error_record(e))
    foreign=[n for n in sys.modules if n=="torch" or n.startswith("torch.") or n=="numpy" or n.startswith("numpy.")]
    require(not foreign,"native execution/replay import no numerical oracle")
    report["native_imported_oracle_modules"]=foreign;check_inputs(q,ROOT,SUITE);put(out/"report.json",report)
    print(json.dumps({"status":report["status"],"events":len(report.get("original",{}).get("events",[])),
        "error":report.get("error")},sort_keys=True),flush=True)
    return 0 if report["status"]=="OBSERVED_NATIVE_MEAN_GRADIENT_METHOD" else 1

if __name__=="__main__":raise SystemExit(main())
