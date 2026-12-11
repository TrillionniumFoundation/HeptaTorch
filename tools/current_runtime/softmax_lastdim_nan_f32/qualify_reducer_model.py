#!/usr/bin/env python3
"""Execute exact parent/candidate HIA reducers against pinned AVX2 instruction results."""
import argparse, ast, copy, hashlib, importlib.util, json, struct, sys, traceback
from pathlib import Path
if not __debug__:
    raise RuntimeError("qualification requires Python assertions; -O and -OO are refused")
def sha(raw): return hashlib.sha256(raw).hexdigest()
def dump(path,value): path.write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")
def load(path,name):
    raw=path.read_bytes()
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module,raw
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--workspace",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    assert "torch" not in sys.modules
    B=a.workspace.resolve();O=a.output.resolve();O.mkdir(parents=True,exist_ok=False)
    here=Path(__file__).resolve().parent
    report=dict(status="PREPARING",actual_HIA_reducer_model_executed=False,native_executed=False,
                whole_runtime_executed=False,full_pytorch_rewrite_complete=False)
    rows=[]
    try:
        project,project_raw=load(here/"project.py","nan_reducer_project")
        parent=project.read(B/"native-source-review-softmax-reduction-source-v1/aggregate.hepta",project.PARENT)
        candidate=project.construct(parent)
        assert project.recover_parent(candidate)==parent
        assert sha(parent)=="4a4b3690548c4d838e5a06f5c18bc4754c21516858ce217931dcd6200fcaf0bf"
        assert sha(candidate)=="f4334d2e6b31432bfbfbc0dc0c72f7afd6a88798da5e5e8ecf3f633ed8c95e59"
        reference_path=here/"qualification_inputs/machine-order-reference.json"
        reference_raw=reference_path.read_bytes()
        assert sha(reference_raw)=="7a1f62121e5c40ef22864b035d8837dad6f7d08857b0366851e45335ed5a2161"
        reference=json.loads(reference_raw)
        originals=reference["original_cases_detail"];extended=reference["extended_cases_detail"]
        assert len(originals)==547 and len(extended)==210
        cases=[("original",r) for r in originals]+[("extended",r) for r in extended]
        assert len({(kind,r["name"]) for kind,r in cases})==757
        engine_path=B/"continuation-inputs/model-rrelu-saved-order-entry-v4.py"
        m,engine_raw=load(engine_path,"nan_reducer_hia_model")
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
        (O/"candidate").mkdir();(O/"parent").mkdir()
        engines={
            "candidate":m.make_engine(candidate,owner,template,O/"candidate",1241),
            "parent":m.make_engine(parent,owner,template,O/"parent",1235)}
        def hia_reduce(engine,values):
            data=b"".join(struct.pack("<I",w) for w in values)
            engine["buffers"][2][256:256+len(data)]=data
            return engine["run"]("native_softmax_sum_avx2",[2,256,len(values)],None)
        for kind,row in cases:
            values=row["input_words"];expected=row["instruction_reducer_word"]
            assert len(values)==row["length"] and all(type(w) is int and 0<=w<2**32 for w in values)
            actual=hia_reduce(engines["candidate"],values)
            old=hia_reduce(engines["parent"],values)
            result=dict(name=kind+":"+row["name"],length=len(values),input_words=values,
                        reference_word=expected,hia_word=actual,parent_hia_word=old,
                        bit_equal=actual==expected,parent_bit_equal=old==expected,
                        classification_equal=actual==expected,reference_family=kind)
            rows.append(result)
            assert actual==expected,(result["name"],hex(actual),hex(expected))
        assert reference_path.read_bytes()==reference_raw and project.construct(parent)==candidate
        assert project.recover_parent(candidate)==parent and "torch" not in sys.modules
        report.update(status="PASS_EXACT_HIA_REDUCER_INSTRUCTION_REFERENCE",source_sha256=sha(candidate),
            parent_source_sha256=sha(parent),functions=1241,parent_functions=1235,
            script_sha256=sha(Path(__file__).read_bytes()),project_sha256=sha(project_raw),
            engine_source_sha256=sha(engine_raw),engine_function_count_adapter_exact_inverse=True,
            reference_sha256=sha(reference_raw),reference_kind=reference["reference_kind"],
            reference_origin="independently captured AVX2 instructions from the pinned official Softmax kernel; not torch.add",
            actual_HIA_reducer_model_executed=True,parent_HIA_reducer_model_executed=True,
            cases=rows,bit_exact_cases=len(rows),classification_equal_cases=len(rows),
            parent_bit_exact_cases=sum(r["parent_bit_equal"] for r in rows),
            repaired_parent_cases=sum(not r["parent_bit_equal"] for r in rows),
            all_bound_inputs_unchanged=True,source_only_full_aggregate_inverse=True)
        dump(O/"report.json",report)
        dump(O/"native-cases.json",[dict(name=r["name"],input_words=r["input_words"],expected_HIA_word=r["hia_word"],official_reference_word=r["reference_word"]) for r in rows])
        print(json.dumps({k:report[k] for k in ("status","bit_exact_cases","parent_bit_exact_cases","repaired_parent_cases","source_sha256")},sort_keys=True),flush=True)
    except BaseException as error:
        report.update(status="FAILED",failure_type=type(error).__name__,failure=str(error),cases=rows,traceback=traceback.format_exc())
        dump(O/"failure.json",report)
        raise
if __name__=="__main__":main()
