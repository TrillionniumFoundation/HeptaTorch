#!/usr/bin/env python3
"""Compile the complete new namespace and validate all original literal597 cases without execution."""
import argparse
import json
from pathlib import Path
import sys
import struct
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
import population
import compare
import source_gate
import engine
import observations

def controls(cases):
    rows=[]
    def accept(name,fn):
        value=fn();C.need(value is True,"positive SOURCE control "+name)
        rows.append({"name":name,"pass":True,"returned":value})
    def reject(name,fn):
        try:fn()
        except (ValueError,AssertionError) as error:
            rows.append({"name":name,"pass":True,"complete_error":C.error(error)});return
        raise ValueError("SOURCE refusal did not reject "+name)
    def change(field,value):
        candidate=list(cases);candidate[0]=dict(cases[0]);candidate[0][field]=value
        return candidate
    accept("all-original597-census",lambda:population.validate(cases)["cases"]==597)
    accept("exact-uint64-maximum",lambda:population.uint64((1<<64)-1))
    accept("bool-is-not-word",lambda:not population.uint64(True))
    reject("missing-case",lambda:population.validate(cases[:-1]))
    reject("duplicate-ordinal",lambda:population.validate(cases[:-1]+[cases[0]]))
    reject("wrong-dtype",lambda:population.validate(change("dtype",0)))
    reject("untracked-root",lambda:population.validate(change("requires_grad",False)))
    reject("nonleaf-retain-disabled",lambda:population.validate(change("retain_each_nonleaf",False)))
    reject("wrong-retain-sequence",lambda:population.validate(change("retain_graph",[True,False,False])))
    reject("missing-third-seed",lambda:population.validate(change("gradient_seeds",cases[0]["gradient_seeds"][:2])))
    bad=list(cases[0]["logical_words"]);bad[0]=float(1<<63)
    reject("rounded-floating-word",lambda:population.validate(change("logical_words",bad)))
    reject("unknown-unary",lambda:population.validate(change("operations",[21])))
    reject("duplicate-json-key",lambda:C.decode(b'{"same":1,"same":2}'))
    reject("nonfinite-json-token",lambda:C.decode(b'{"same":NaN}'))
    def folded():
        # Explicit NON_NATIVE data exercises the actual unchanged comparator and summarizer.
        pairs=[(0,1<<63),(0x3ff0000000000000,0x3ff0000000000001),
               (0x7ff8000000000001,0x7ff8000000000002)]
        values=[dict(result=dict(comparisons=[dict(phase=phase,
                numerical=compare.compare_bytes(struct.pack("<Q",x),struct.pack("<Q",y)))]))
                for phase,(x,y) in zip(("forward","gradient","forward"),pairs)]
        values.append(dict(status="FAIL_STRUCTURAL"))
        merged={}
        for value in values:observations.add_summary(merged,value)
        return merged==engine.summarize(values)
    accept("complete-original-summary-fold",folded)
    accept("original-signed-zero-refusal",lambda:compare.one(0,1<<63)["accepted"] is False)
    full=dict(physical=(1,2,0o100600,1,9,1797685553986579978,1797685553986579979))
    accept("complete-physical-json-roundtrip",lambda:C.canonical(C.decode(C.canonical(full)))==C.canonical(full))
    return rows

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--producer-root",type=Path,required=True)
    p.add_argument("--contract-sha256",required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    C.environment();output=a.output.absolute()
    C.need(not output.exists(),"fresh complete SOURCE output");output.mkdir(parents=True)
    forbidden=[]
    def audit(event,args):
        if event in {"subprocess.Popen","os.system","os.exec","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty"}:
            forbidden.append(event);raise RuntimeError("no process in original597 SOURCE check")
        if event.startswith(("socket.","ctypes.")):
            forbidden.append(event);raise RuntimeError("no network or FFI in original597 SOURCE check")
        if event=="import" and args and (args[0]=="torch" or args[0].startswith("torch.")):
            forbidden.append(event);raise RuntimeError("no Torch in original597 SOURCE check")
    sys.addaudithook(audit)
    result=dict(schema="heptatorch.main3908.original597.complete-source-check.v1",status="FAIL",
        native_executed=False,Torch_executed=False,historical_numerical_qualification_inherited=False)
    env=None
    try:
        env=C.load(a.producer_root,a.contract_sha256,active=False)
        compiled=[]
        for name,pin in sorted(env["config"]["local_inputs"].items()):
            if not name.endswith(".py"):continue
            path=HERE/name;raw=env["inputs"].bind(path,pin)
            compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
            compiled.append(dict(path=name,identity=pin))
        fixed,binding=population.read(env)
        C.need(compare.CONTRACT==env["config"]["comparison"],"entire original a priori2ULP/zero/nonfinite contract")
        for name,key in (("engine.py","original_engine"),("compare.py","original_comparator")):
            C.need(C.identity(env["inputs"].bind(HERE/name))==env["config"][key],
                   "entire unchanged original engine/comparator")
        result["controls"]=controls(fixed)
        C.need([r["name"] for r in result["controls"]]==env["config"]["source_control_names"],"all named actual SOURCE controls")
        env["inputs"].finish()
        C.need(not forbidden and "torch" not in sys.modules,"pure SOURCE boundaries")
        result.update(status=source_gate.STATUS,producer=str(env["producer"]),
            contract=C.identity(env["inputs"].bind(HERE/"contract.json")),compiled=compiled,population=binding,
            original_engine=env["config"]["original_engine"],original_comparator=env["config"]["original_comparator"],
            comparison=compare.CONTRACT,original_population_file_recreated=False,
            complete_original_spec_census=population.EXPECTED)
    except BaseException as error:result["error"]=C.error(error)
    result["forbidden_attempts"]=forbidden
    if env is not None:result["complete_inputs"]=env["inputs"].rows
    C.save(output/"report.json",result)
    print(json.dumps({k:result.get(k) for k in ("status","complete_original_spec_census","error")}),flush=True)
    return int(result["status"]!=source_gate.STATUS)

if __name__=="__main__":raise SystemExit(main())
