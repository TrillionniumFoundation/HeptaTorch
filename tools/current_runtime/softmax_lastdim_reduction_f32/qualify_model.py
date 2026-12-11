#!/usr/bin/env python3
"""Independent pinned-Torch topology and actual-HIA reducer qualification."""
import argparse, ast, copy, fcntl, hashlib, importlib.util, json, os, struct, sys
from pathlib import Path

def sha(raw): return hashlib.sha256(raw).hexdigest()
def load(path,name):
    raw=path.read_bytes()
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module,raw
def dump(path,value): path.write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--workspace",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    assert sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
    assert "torch" not in sys.modules
    assert os.environ.get("ATEN_CPU_CAPABILITY")=="avx2"
    B=a.workspace.resolve(); R=B/"HeptaTorch"; O=a.output.resolve()
    O.mkdir(parents=True,exist_ok=False)
    here=Path(__file__).resolve().parent
    project,project_raw=load(here/"project.py","reduction_project")
    parent=project.read(B/"softmax-normalization-draft-v1/aggregate.hepta",project.PARENT)
    candidate=project.construct(parent)
    assert project.recover_parent(candidate)==parent
    lock=(B/"native-activation-oracle-v1/strict-oracle.lock").open("a")
    fcntl.flock(lock,fcntl.LOCK_EX)
    custody,custody_raw=load(R/"tests/pinned_reference_custody.py","reduction_custody")
    assert sha(custody_raw)=="fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
    anchor=custody.wheel_anchor(R)
    site=B/"native-activation-oracle-v1/oracle/lib/python3.12/site-packages"
    before=custody._installation_observation(R,site,anchor)
    assert len(before)==12567
    import torch
    torch.set_num_threads(1); torch.set_num_interop_threads(1)
    assert torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
    assert torch.backends.cpu.get_cpu_capability()=="AVX2"
    def words(t):
        return [x&0xffffffff for x in t.detach().contiguous().view(torch.int32).reshape(-1).tolist()]
    def tensor(values):
        return torch.tensor([w if w<0x80000000 else w-0x100000000 for w in values],dtype=torch.int32).view(torch.float32)
    def word(value): return struct.unpack("<I",struct.pack("<f",value))[0]
    def nan(value): return value&0x7fffffff>0x7f800000
    def reference_reduce(values):
        # Direct transcription of pinned functional_base.h using pinned Torch
        # float32 vector addition, without HIA arithmetic or torch.sum.
        n=len(values)
        if not n:return 0
        source=tensor(values)
        if n<8:
            acc=torch.zeros(8,dtype=torch.float32);acc[:n]=source
            for i in range(1,n):
                nxt=torch.zeros(8,dtype=torch.float32);nxt[0]=source[i]
                acc=acc+nxt
            return words(acc)[0]
        acc=source[:8].clone();d=8
        while d<n-(n%8):
            acc=acc+source[d:d+8];d+=8
        if n-d>0:
            tail=torch.zeros(8,dtype=torch.float32);tail[:n-d]=source[d:]
            summed=acc+tail;acc[:n-d]=summed[:n-d]
        acc=acc+acc[torch.tensor([4,5,6,7,0,1,2,3])]
        acc=acc+acc[torch.tensor([2,3,0,1,6,7,4,5])]
        acc=acc+acc[torch.tensor([1,0,3,2,5,4,7,6])]
        return words(acc)[0]
    engine_path=B/"continuation-inputs/model-rrelu-saved-order-entry-v4.py"
    m,engine_raw=load(engine_path,"reduction_hia_model")
    assert sha(engine_raw)=="9d28371731ef4310ef5c43fe2e86d7da043abbc2ffa19e18555f37bb61a80894"
    original=next(x for x in ast.parse(engine_raw).body if isinstance(x,ast.FunctionDef) and x.name=="make_engine")
    changed=copy.deepcopy(original)
    assert [x.arg for x in changed.args.args]==["raw","before","request","O"]
    changed.args.args.append(ast.arg(arg="expected_functions"))
    sites=[x for x in ast.walk(changed) if isinstance(x,ast.Compare) and ast.unparse(x)=="len(bodies) == 1177"]
    assert len(sites)==1
    sites[0].comparators[0]=ast.Name(id="expected_functions",ctx=ast.Load())
    inverse=copy.deepcopy(changed);inverse.args.args.pop()
    back=[x for x in ast.walk(inverse) if isinstance(x,ast.Compare) and ast.unparse(x)=="len(bodies) == expected_functions"]
    assert len(back)==1
    back[0].comparators[0]=ast.Constant(value=1177)
    assert ast.dump(inverse,include_attributes=False)==ast.dump(original,include_attributes=False)
    adapter=ast.fix_missing_locations(ast.Module(body=[changed],type_ignores=[]))
    (O/"engine-adapter.py").write_text(ast.unparse(adapter)+"\n")
    exec(compile(adapter,str(O/"engine-adapter.py"),"exec"),m.__dict__)
    transcript=m.transcript();owner=m.owner(transcript[17][0],"before");template=transcript[17][1]
    e=m.make_engine(candidate,owner,template,O,1235)
    def hia_reduce(values):
        data=b"".join(struct.pack("<I",w) for w in values)
        e["buffers"][2][256:256+len(data)]=data
        return e["run"]("native_softmax_sum_avx2",[2,256,len(values)],None)
    sizes=tuple(range(1,34))+(40,48,63,64,65,96,127,128,129)
    cases=[("empty",[],"empty_extension")]
    patterns={
        "positive":([word(1.0),word(2.0**-26),word(2.0**-25)],"finite"),
        "cancellation":([word(2.0**25),word(1.0),word(-2.0**25),word(-1.0)],"finite"),
        "subnormal":([1,2,0x80000001,0x00800000],"finite"),
        "mixed_exponents":([word(2.0**-20),word(3.25),word(-0.125),word(0.25)],"finite"),
        "positive_zero":([0],"signed_zero"),
        "negative_zero":([0x80000000],"signed_zero"),
        "mixed_zero":([0,0x80000000],"signed_zero"),
        "positive_inf":([0x7f800000,word(1.0)],"infinity"),
        "negative_inf":([0xff800000,word(-1.0)],"infinity"),
        "opposite_inf":([0x7f800000,0xff800000],"invalid_nan"),
        "quiet_nan_payload":([0x7fc12345,word(1.0)],"nan_payload"),
        "negative_nan_payload":([0xffc12345,word(1.0)],"nan_payload"),
        "signaling_nan":([0x7f812345,word(1.0)],"nan_payload")}
    for n in sizes:
        for name,(pattern,kind) in patterns.items():
            cases.append((f"{name}-{n}",[pattern[i%len(pattern)] for i in range(n)],kind))
    rows=[]
    for name,values,kind in cases:
        actual=hia_reduce(values);expected=reference_reduce(values)
        bit_equal=actual==expected
        classification_equal=bit_equal or (nan(actual) and nan(expected))
        row=dict(name=name,length=len(values),kind=kind,input_words=values,
                 hia_word=actual,reference_word=expected,bit_equal=bit_equal,
                 classification_equal=classification_equal)
        rows.append(row)
        assert classification_equal,(name,actual,expected)
        if kind not in ("nan_payload","invalid_nan"):
            assert bit_equal,(name,actual,expected)
    regression=[]
    for n in (1,2,3,7,8,9,15,16,17,31,32,33,63,64,65):
        values=[word(0.0)]+[word(-18.0)]*(n-1)
        exponential=[e["run"]("expf",[w],None) for w in values]
        old_sum=0
        for v in exponential:old_sum=e["run"]("addf",[old_sum,v],None)
        new_sum=hia_reduce(exponential)
        old_inverse=e["run"]("divf",[0x3f800000,old_sum],None)
        new_inverse=e["run"]("divf",[0x3f800000,new_sum],None)
        old_output=[e["run"]("mulf",[v,old_inverse],None) for v in exponential]
        new_output=[e["run"]("mulf",[v,new_inverse],None) for v in exponential]
        reference=words(torch.softmax(tensor(values),dim=-1))
        row=dict(length=n,input_words=values,exponential_words=exponential,
                 old_sum=old_sum,new_sum=new_sum,old_output_words=old_output,
                 new_output_words=new_output,torch_output_words=reference,
                 old_differing_elements=[i for i,(x,y) in enumerate(zip(old_output,reference)) if x!=y],
                 new_differing_elements=[i for i,(x,y) in enumerate(zip(new_output,reference)) if x!=y])
        regression.append(row)
        assert new_output==reference,(n,row)
    after=custody._installation_observation(R,site,anchor)
    assert before==after
    differences=[dict(name=r["name"],hia_word=r["hia_word"],reference_word=r["reference_word"]) for r in rows if not r["bit_equal"]]
    report=dict(status="PASS_REDUCTION_TOPOLOGY_WITH_INHERITED_NAN_PAYLOAD_LIMITATION",
        source_sha256=sha(candidate),parent_source_sha256=sha(parent),functions=1235,
        official_header_sha256=sha((here/"official/functional_base.h").read_bytes()),
        script_sha256=sha(Path(__file__).read_bytes()),engine_source_sha256=sha(engine_raw),
        engine_function_count_adapter_exact_inverse=True,torch_version=torch.__version__,
        torch_git_version=torch.version.git_version,torch_cpu_capability=torch.backends.cpu.get_cpu_capability(),
        installed_members_checked_before_and_after=len(before),installation_unchanged=True,
        actual_HIA_reducer_model_executed=True,native_executed=False,whole_runtime_executed=False,
        full_pytorch_rewrite_complete=False,
        cases=rows,bit_exact_cases=sum(r["bit_equal"] for r in rows),
        classification_equal_cases=sum(r["classification_equal"] for r in rows),
        inherited_nan_bit_differences=differences,softmax_math_regressions=regression,
        softmax_math_regression_all_exact=True,prior_failing_regressions=sum(bool(r["old_differing_elements"]) for r in regression))
    dump(O/"report.json",report)
    dump(O/"native-cases.json",[dict(name=r["name"],input_words=r["input_words"],expected_HIA_word=r["hia_word"],official_reference_word=r["reference_word"]) for r in rows])
    print(json.dumps(dict(status=report["status"],cases=len(rows),bit_exact=report["bit_exact_cases"],
        inherited_nan_bit_differences=len(differences),regressions=len(regression),
        prior_failing_regressions=report["prior_failing_regressions"]),sort_keys=True),flush=True)
if __name__=="__main__":main()
