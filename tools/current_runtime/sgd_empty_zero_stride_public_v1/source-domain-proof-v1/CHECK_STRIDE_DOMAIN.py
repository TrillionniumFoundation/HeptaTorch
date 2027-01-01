#!/usr/bin/env python3
"""Whole-source inverse and exact u64 stride-guard domain proof, no VM execution."""
import argparse,gzip,hashlib,importlib.util,json,resource,re,signal,time
from pathlib import Path
U64=1<<64;MAX=(1<<63)-1
def need(x,m):
    if not x:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def funcs(b):return {m[1].decode():m[0].decode() for m in re.finditer(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",b,re.M)}
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--source",type=Path,required=True);ap.add_argument("--vm",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
    signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError("15-second source checker")));signal.alarm(15)
    start=time.monotonic();a.output.mkdir(parents=True,exist_ok=False)
    before=gzip.decompress((a.source/"runtime.CP151.hepta.gz").read_bytes())
    after=gzip.decompress((a.source/"runtime.zero-stride-candidate.hepta.gz").read_bytes())
    need((len(before),pin(before)["sha256"])==(15674964,"ee60db8a9d188540dea6ab39c65a09a91ea0697a37271a01a4fa092a84de95e2"),"full CP151 input")
    need((len(after),pin(after)["sha256"])==(15674964,"6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd"),"full candidate input")
    old,new=funcs(before),funcs(after)
    need(len(old)==len(new)==4483 and set(old)==set(new),"whole runtime population")
    need([n for n in old if old[n]!=new[n]]==["tb221_contiguous"],"only one whole body changed")
    o,n=old["tb221_contiguous"],new["tb221_contiguous"]
    lhs="  b43:bool = compare.gt(b41,b42)\n";rhs="  b43:bool = compare.ge(b41,b42)\n"
    need(o.count(lhs)==1 and o.replace(lhs,rhs)==n and n.count(rhs)==1 and n.replace(rhs,lhs)==o,"whole function forward/inverse")
    need(before.count(o.encode())==1 and before.replace(o.encode(),n.encode())==after and after.replace(n.encode(),o.encode())==before,"whole runtime inverse")
    vmraw=a.vm.read_bytes()
    need((len(vmraw),pin(vmraw)["sha256"])==(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),"unchanged complete parser/interpreter")
    spec=importlib.util.spec_from_file_location("fixed_original_source_parser",a.vm);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    def compare(kind,left,right):
        lo,hi=left;rl,rh=right
        if kind=="ge":return True if lo>=rh else False if hi<rl else None
        if kind=="gt":return True if lo>rh else False if hi<=rl else None
        if kind=="le":return True if hi<=rl else False if lo>rh else None
        if kind=="lt":return True if hi<rl else False if lo>=rh else None
        if kind=="eq":return True if lo==hi==rl==rh else False if hi<rl or rh<lo else None
        if kind=="ne":
            e=compare("eq",left,right);return None if e is None else not e
        raise AssertionError("unrecognized exact comparison")
    def domain(body):
        parsed=m.parse(body);axis=parsed["blocks"]["axis"]["code"]
        need(axis[-1]==("branch","b46","ok47",["b34","b35","b36","b37"],"zero",[]),"exact control consumer")
        need(axis[3][0]=="op" and axis[3][1]==[["b41","u64"]] and axis[3][2]=="call","actual source-loaded u64")
        pure=axis[4:-1];need(len(pure)==5,"complete five-op guard")
        cuts={0,U64}
        for ins in pure:
            need(ins[0]=="op","pure expression")
            if ins[2]=="const":
                c=ins[4]["value"];need(type(c) is int and 0<=c<U64,"u64 constant")
                cuts.add(c);cuts.add(c+1)
        cuts=sorted(cuts);proof=[];accepted=[]
        for lo,end in zip(cuts,cuts[1:]):
            if lo==end:continue
            hi=end-1;env={"b41":(lo,hi)}
            for _,outs,op,args,attrs in pure:
                need(len(outs)==1,"single typed result")
                name,ty=outs[0]
                if op=="const":need(ty=="u64","const type");v=(attrs["value"],attrs["value"])
                elif op.startswith("compare."):
                    need(ty=="bool","comparison result");v=compare(op[8:],env[args[0]],env[args[1]])
                    need(type(v) is bool,"uniform exact interval truth; no endpoint extrapolation")
                elif op in ("bool.and","bool.or"):
                    need(ty=="bool" and all(type(env[x]) is bool for x in args),"boolean operands")
                    v=(env[args[0]] and env[args[1]]) if op=="bool.and" else (env[args[0]] or env[args[1]])
                else:raise AssertionError("unsupported predicate opcode")
                env[name]=v
            truth=env["b46"];proof.append({"lo":str(lo),"hi":str(hi),"volume":str(end-lo),"admitted":truth})
            if truth:
                if accepted and accepted[-1][1]+1==lo:accepted[-1][1]=hi
                else:accepted.append([lo,hi])
        need(sum(int(x["volume"]) for x in proof)==U64,"exact disjoint full 64-bit coverage")
        return accepted,proof,pure
    old_domain,old_proof,old_ops=domain(o);new_domain,new_proof,new_ops=domain(n)
    need(old_domain==[[1,MAX]] and new_domain==[[0,MAX]],"exact only-zero addition; original signed upper bound retained")
    mutants=[
        ("lower_le",rhs,"  b43:bool = compare.le(b41,b42)\n"),
        ("exclude_zero",'  b42:u64 = const() {"value":0}\n','  b42:u64 = const() {"value":1}\n'),
        ("admit_signed_negative",'  b44:u64 = const() {"value":9223372036854775807}\n','  b44:u64 = const() {"value":9223372036854775808}\n'),
        ("drop_signed_max","  b45:bool = compare.le(b41,b44)\n","  b45:bool = compare.lt(b41,b44)\n"),
        ("or_bypass","  b46:bool = bool.and(b43,b45)\n","  b46:bool = bool.or(b43,b45)\n")]
    negative=[]
    for label,needle,repl in mutants:
        need(n.count(needle)==1,"real source mutant unique")
        body=n.replace(needle,repl);got,proof,ops=domain(body)
        need(got!=[[0,MAX]],"actual semantic mutant rejection")
        negative.append({"label":label,"full_body":body,"domain":[[str(x),str(y)] for x,y in got],"complete_partition":proof,"rejected":True})
    nonempty=old["u1555_rankn_typed_view_vjp_base_contiguous"]
    needed=[
        '  av6:u64 = const() {"value":1}\n',
        '  av28:bool = compare.gt(av24,av27)\n',
        '  av30:bool = compare.eq(av24,av19)\n',
        '  av31:bool = compare.eq(av26,av18)\n',
        '  av32:bool = bool.or(av30,av31)\n',
        '  av33:bool = bool.and(av28,av32)\n',
        '  av40:u64 = const() {"value":262144}\n',
        '  av41:u64 = int.div.checked(av40,av39)\n',
        '  av42:bool = compare.le(av38,av41)\n',
        '  av49:u64 = int.mul.wrap(av47,av48)\n']
    need(all(nonempty.count(x)==1 for x in needed),"full original nonempty stride invariant source")
    np=m.parse(nonempty)
    need(np["blocks"]["start"]["code"][-1]==("jump","loop",["av0","av4","av5","av3","av6"]),"initial expected stride is one")
    need(np["blocks"]["ok1"]["code"][-1]==("jump","loop",["av43","av44","av45","av46","av49"]),"whole next-iteration product transfer")
    need(np["blocks"]["ok0"]["code"][-1]==("branch","av42","ok1",["av34","av35","av36","av37","av38","av39"],"bad",[]),"division bound dominates multiplication")
    direct=[name for name,body in old.items() if '"function":"tb221_contiguous"' in body]
    need(direct==["tb221_leaf_valid","tb221_contains"],"all direct caller population")
    boundary={name:old[name] for name in ["tb221_leaf_valid","tb221_contains","te_contiguous","te_empty_contiguous","u1555_rankn_typed_view_vjp_base_contiguous","tsgd229_step","tsgd229_update","ua_frame_family","entry"]}
    need(all(old[name]==new[name] for name in boundary),"all complete caller/semantic boundary functions unchanged")
    invariant={
       "scope":"For successfully source-admitted nonempty geometry; valid accessible immutable metadata assumed by the original callers.",
       "start_product":1,"dimension_lower":1,"product_upper":262144,
       "induction":"Original guard product <= floor(262144 / dimension) with dimension >= 1 dominates multiplication; next product remains in [1,262144], so u64 wrap is inactive.",
       "zero_stride_implication":"Since expected stride is always positive, the original (dimension==1 OR stride==expected) can accept stride==0 only when dimension==1.",
       "address_contribution":"The only legal index of a size-one axis is zero, so index*zero is zero and does not create an additional addressed element.",
       "empty_branch":"Unchanged te_contiguous requires count==0 and (storage_length OR storage_offset)==0 before te_empty_contiguous; no tensor element is addressed.",
       "contains":"Unchanged tb221_contains additionally requires same storage and dtype, even offsets, nonnegative difference/2 within base numel, and view numel within the remaining extent.",
       "not_proved":["Arbitrary malformed Owner safety","Full Owner allocation/rollback","All SGD numeric behavior","Native binary equivalence","PyTorch universal contract"]}
    proof={"schema":"heptatorch.sgd-zero-stride.full-source-and-u64-guard-proof.v1",
        "before_runtime":pin(before),"after_runtime":pin(after),"original_VM":pin(vmraw),
        "all_functions":4483,"unchanged_functions":4482,"complete_source_inverse":True,
        "before_function":o,"after_function":n,"before_ops":old_ops,"after_ops":new_ops,
        "old_partition":old_proof,"new_partition":new_proof,"newly_admitted_exact_values":["0"],
        "exact_full_domain_volume":str(U64),"negative_controls":negative,
        "complete_direct_callers":direct,"complete_boundary_sources":boundary,
        "source_invariant":invariant,"VM_run_called":False,"native_executed":False,"qualified":False}
    raw=enc(proof);z=gzip.compress(raw,compresslevel=9,mtime=0);need(gzip.decompress(z)==raw,"proof complete compressed readback")
    (a.output/"COMPLETE_PROOF.json.gz").write_bytes(z)
    report={"status":"PASS_WHOLE_SOURCE_INVERSE_AND_EXACT_U64_GUARD_DOMAIN","proof":pin(raw),"proof_gzip":pin(z),
            "all_functions":4483,"unchanged_functions":4482,"u64_domain":str(U64),"mutants_rejected":5,
            "elapsed_seconds":time.monotonic()-start,"limits":{"CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),"AS":list(resource.getrlimit(resource.RLIMIT_AS)),"alarm_seconds":15},
            "no_model_execution":True,"native_executed":False,"full_qualification":False}
    (a.output/"REPORT.json").write_bytes(enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
