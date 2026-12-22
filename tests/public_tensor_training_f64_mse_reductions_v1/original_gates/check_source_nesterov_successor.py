#!/usr/bin/env python3
"""SOURCE only: original-population callers, exact inverses and finite NON_NATIVE custody controls."""
import argparse
import ast
import hashlib
import sys
import types
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(raw).hexdigest()!="2d6ddf813e4bfb9df54d7327094464bbfa7f340ea7da0032443096fb815e7e5e":
    raise ValueError("complete original-gates common")
C=types.ModuleType("original_gates_source_common")
C.__file__=str(HERE/"common.py")
exec(compile(raw,C.__file__,"exec",dont_inherit=True,optimize=0),C.__dict__)


def read_pin(inputs,pin):
    raw=inputs.read(C.relative(ROOT,pin["path"]),pin)
    C.need(hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest()==pin["blob_sha"],
           "entire SOURCE input Git identity: "+pin["path"])
    return raw


OPTIMIZER_POPULATION_SUCCESSOR = {
  "schema": "heptatorch.original135.optimizer-population-successor.v1",
  "parent_role": {
    "path": "tests/public_tensor_training_f64_mse_main3908_v1/optimizer_cases.py",
    "blob_sha": "61ee6e2808ed10962e87d35b83ab9ba5f517a2f6",
    "bytes": 31132,
    "sha256": "399874f543495ac8e6494f016aa71da2e2e6c899799efafd7cd376f47f4f0795"
  },
  "actual_role": {
    "blob_sha": "60ccee2d46aea9cc2c18ec2bbc63cdd81b967f22",
    "bytes": 31218,
    "sha256": "09c5d91ac526149c5fbf02502a01e574c84e11b8386df4a0a4218f612b03964f",
    "path": "tests/public_tensor_training_f64_mse_reductions_v1/original_gates/optimizer_cases_nesterov_successor.py"
  },
  "complete_forward_inverse": {
    "path": "continuation/optimizer_nesterov_assertions_v1/source-fix-v1/complete-file-and-function-forward-inverse.json",
    "blob_sha": "d70aedca41a7342347d0ec8f9d3f0062e3a7e4eb",
    "bytes": 145139,
    "sha256": "ed445fe76e10ed6c71478e0c1403dfc6d27013f00006cb5eb4519f048d682cdc"
  }
}
OPTIMIZER_REVIEWED_EDIT = {
  "offset_bytes": 5169,
  "before": "    elif name == \"sgd-nesterov-maximize\":\n        opt = optimizer(\"SGD\", [m.p], momentum=0.5, nesterov=True,\n                        maximize=True, weight_decay=0.125)\n        for unused in range(2):\n            opt.zero_grad()\n            backward(m.p, False)\n            opt.step()\n        snap(\"parameter_after\", m.p); saved(\"optimizer_state\", opt)\n",
  "after": "    elif name == \"sgd-nesterov-maximize\":\n        opt = optimizer(\"SGD\", [m.p], momentum=0.5, nesterov=True,\n                        maximize=True, weight_decay=0.125)\n        for unused in range(2):\n            opt.zero_grad()\n            backward(m.p, False)\n            need(opt.step() is None,\n                 \"Nesterov maximize step without closure returns None\")\n        snap(\"parameter_after\", m.p); saved(\"optimizer_state\", opt)\n"
}


def restore_optimizer_population(inputs, spec, parent):
    """Prove the only new observation assertion and restore the complete original role."""
    declaration = OPTIMIZER_POPULATION_SUCCESSOR
    C.need(spec.get("optimizer_population_successor") == declaration,
           "exact reviewed optimizer successor declaration")
    old_pin = declaration["parent_role"]
    new_pin = declaration["actual_role"]
    proof_pin = declaration["complete_forward_inverse"]
    C.need(parent["population_modules"]["optimizer_cases"] == old_pin
           and spec["population_modules"]["optimizer_cases"] == new_pin,
           "one explicit original optimizer role and one separately named execution role")
    for pin in (old_pin, new_pin, proof_pin):
        C.need(spec["basis_files"].get(pin["path"]) ==
               {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
               "complete optimizer predecessor, successor and proof are immutable SOURCE inputs")
    for alias in ("tests/public_tensor_training_main3908_v1/optimizer_cases.py",
                  "tests/public_tensor_training_f64_cumsum_main3908_v1/optimizer_cases.py"):
        C.need(spec["historical_complete_sources"][alias] == old_pin,
               "each actual historical optimizer input keeps its complete original bytes")
    proof = C.decode(read_pin(inputs, proof_pin))
    before = read_pin(inputs, old_pin)
    after = read_pin(inputs, new_pin)
    C.need(proof["schema"] == "heptatorch.optimizer.nesterov-nonempty-assertions-component.v1"
           and proof["production_path"] == old_pin["path"] and proof["before_pin"] == old_pin
           and proof["after_identity"] == {key: new_pin[key] for key in ("blob_sha", "bytes", "sha256")}
           and proof["edits"] == [OPTIMIZER_REVIEWED_EDIT]
           and proof["actual_math_and_native_executed_by_generator"] is False,
           "fixed complete one-edit optimizer component")
    C.need(proof["complete_before_UTF8"].encode("utf-8") == before
           and proof["complete_after_UTF8"].encode("utf-8") == after
           and proof["complete_restored_UTF8"].encode("utf-8") == before,
           "the actual whole predecessor, successor and restored component bytes")
    change = OPTIMIZER_REVIEWED_EDIT
    old = change["before"].encode("utf-8")
    new = change["after"].encode("utf-8")
    offset = change["offset_bytes"]
    C.need(before.count(old) == 1 and after.count(new) == 1
           and before.index(old) == after.index(new) == offset,
           "one exact reviewed Nesterov branch at its complete byte offset")
    forward = before[:offset] + new + before[offset + len(old):]
    inverse = after[:offset] + old + after[offset + len(new):]
    C.need(forward == after and inverse == before,
           "complete optimizer forward and inverse preserve all other bytes")
    restored = dict(spec)
    restored["population_modules"] = dict(spec["population_modules"])
    restored["population_modules"]["optimizer_cases"] = old_pin
    C.need(restored["population_modules"] == parent["population_modules"],
           "the complete original eight population roles after the exact reviewed inverse")
    return restored, dict(schema=declaration["schema"], declaration=declaration,
        complete_component=proof, predecessor=C.identity(before), successor=C.identity(after),
        whole_forward=True, whole_inverse=True, complete_parent_population_restored=True,
        actual_native=False, actual_Torch=False)


def replay_complete_derivations(inputs,spec):
    rows=[]
    expected=set(spec["complete_derived_source_paths"])
    for declaration in spec["complete_source_derivations"]:
        proof=C.decode(read_pin(inputs,declaration))
        for row in proof[declaration["rows_field"]]:
            before=row["before"];after=row["after"]
            original=before["complete_utf8"].encode("utf-8")
            wanted=after["complete_utf8"].encode("utf-8")
            for pin,body in ((before,original),(after,wanted)):
                C.need(C.identity(body)=={key:pin[key] for key in ("bytes","sha256")}
                    and hashlib.sha1(b"blob "+str(len(body)).encode("ascii")+b"\0"+body).hexdigest()==pin["blob_sha"],
                    "full derivation body identity")
            forward=before["complete_utf8"]
            for edit in row["literal_edits"]:
                C.need(forward.count(edit["before"])==edit["occurrences"],"complete forward edit cardinality")
                forward=forward.replace(edit["before"],edit["after"])
            C.need(forward==after["complete_utf8"],"complete exact derived source")
            reverse=forward
            for edit in reversed(row["literal_edits"]):
                C.need(reverse.count(edit["after"])==edit["occurrences"],"complete inverse edit cardinality")
                reverse=reverse.replace(edit["after"],edit["before"])
            C.need(reverse==before["complete_utf8"] and read_pin(inputs,after)==wanted,
                   "actual whole afterimage and complete original-source inverse")
            C.need(after["path"] in expected,"declared derived source path")
            rows.append(dict(path=after["path"],before=C.identity(original),after=C.identity(wanted),
                             edits=len(row["literal_edits"]),whole_forward=True,whole_inverse=True))
    C.need(len(rows)==len(expected) and {row["path"] for row in rows}==expected,
           "every changed caller and typed-image source has one complete inverse")
    return rows


def run(args):
    out=args.output.absolute()
    C.need(out.resolve()==out and not out.exists(),"new complete SOURCE output only")
    out.mkdir(parents=True)
    report=dict(schema="heptatorch.public3997.original-gates.SOURCE-report.v1",status="FAIL",
                actual_native=False,actual_Torch=False,actual_subprocesses=0,
                original_populations_executed=False,complete_inputs={},
                complete_proof_parts_reader_control_results=[])
    inputs=None
    forbidden=[]
    def audit(event,arguments):
        if (event in ("subprocess.Popen","os.system","os.posix_spawn","os.fork","ctypes.dlopen","ctypes.dlsym")
            or event.startswith("socket.")
            or event=="import" and arguments and
                (arguments[0]=="torch" or arguments[0].startswith("torch."))):
            forbidden.append(dict(event=event,arguments=repr(arguments)))
            raise RuntimeError("SOURCE refuses process, FFI, oracle or network execution: "+event)
    sys.addaudithook(audit)
    try:
        spec,inputs=C.sources(args.contract_sha256)
        report["execution_contract"]=C.identity(inputs.read(
            ROOT/"tools/public_tensor_training_f64_mse_reductions_v1/original_gates/execution-contract.json"))
        public_raw=read_pin(inputs,spec["public_installation_contract"]);public=C.decode(public_raw)
        parent_raw=read_pin(inputs,spec["original_public_contract"]);parent=C.decode(parent_raw)
        C.need(parent["schema"]=="heptatorch.training-unified.source-contract.v1"
            and parent["native_execution_enabled"] is False
            and parent["actual_native_qualification"] is None and parent["actual_Torch_qualification"] is None,
            "whole original declaration is SOURCE history")
        parent_view, report["complete_optimizer_population_successor"] = restore_optimizer_population(inputs, spec, parent)
        for key in ("population_order","populations","actual_gate","MSE_actual_gate",
                    "typed_policy","clone_contract","new_training_default_policy",
                    "population_modules","reference_dependencies","pinned_Torch_source_tag",
                    "pinned_Torch_source_files","pinned_Torch_complete_source_bundle"):
            C.need(parent_view[key]==parent[key],"whole original population/custody obligation: "+key)
        C.need(spec["historical_original_cumsum126_gate"]==parent["cumsum126_gate"],
               "original126 history retained separately")
        for role,pin in parent["mse_modules"].items():
            if role not in ("worker","supervisor","original_reader"):
                C.need(spec["mse_modules"][role]==pin,"complete original MSE/reference module "+role)
        C.need({key:spec["mse_modules"]["original_reader"][key] for key in ("blob_sha","bytes","sha256")}
            =={key:parent["mse_modules"]["original_reader"][key] for key in ("blob_sha","bytes","sha256")},
            "the original reader has only a new explicit path")
        source=C.decode(read_pin(inputs,spec["source_contract"]))
        C.need(spec["native_template"]["path"]!=spec["native_contract"]["path"]
            and {key:spec["native_template"][key] for key in ("blob_sha","bytes","sha256")}
                =={key:spec["native_contract"][key] for key in ("blob_sha","bytes","sha256")},
            "immutable template and canonical active contract have distinct roles and exact original bytes")
        native=C.decode(read_pin(inputs,spec["native_template"]))
        C.need(source["source"]==native["candidate_source"]==spec["candidate_source"]
            and native["source_contract"]==spec["source_contract"]
            and native["native_execution_enabled"] is False and native["actual_source_qualification"] is None
            and native["strict_external_call_limit"]==32768,
            "complete immutable source/native declaration remains unexecuted")
        original_typed=C.decode(read_pin(inputs,spec["historical_original_cumsum126_gate"]["contract"]))
        typed=C.decode(read_pin(inputs,spec["cumsum126_gate"]["contract"]))
        binding=C.decode(read_pin(inputs,spec["cumsum126_gate"]["image_binding"]))
        C.need(typed["schema"]=="heptatorch.cumsum-typed3997.gate-source-contract.v1"
            and typed["population"]==dict(legacy30=30,typed92=92,F64_new=80,F32_new=12,expected_refusals=4)
            and typed["population"]==original_typed["population"]
            and typed["combined_population"]==original_typed["combined_population"]
            and typed["combined_population"]["cases"]==126
            and typed["combined_population"]["total_comparisons"]==252
            and typed["combined_population"]["fresh_supervised_processes"]==10
            and typed["families"]==original_typed["families"]
            and typed["original_limits"]==original_typed["original_limits"]
            and typed["timeouts"]==original_typed["timeouts"]
            and typed["comparison"]==original_typed["comparison"]
            and typed["required_current_image"]["source_contract"]==spec["source_contract"]
            and typed["required_current_image"]["native_contract"]==spec["native_contract"]
            and typed["required_current_image"]["source"]==spec["candidate_source"]
            and binding["schema"]=="heptatorch.cumsum-typed3997.exact-image-binding.v1"
            and binding["public_contract"]==spec["public_installation_contract"]
            and binding["source_contract"]==spec["source_contract"]
            and binding["native_contract"]==spec["native_contract"]
            and binding["required_HIA_bodies"]==typed["required_HIA_bodies"],
            "all original126 source and same-new-image declarations")
        compiled=[]
        all_pins=dict(spec["basis_files"],**spec["production_files"])
        for path in spec["python_compile_population"]:
            pin=all_pins[path]
            body=inputs.read(C.relative(ROOT,path),pin)
            tree=ast.parse(body,filename=path)
            compile(tree,path,"exec",dont_inherit=True,optimize=0)
            compiled.append(dict(path=path,identity=C.identity(body)))
        mse_pin=spec["mse_modules"]["supervisor"]
        tree=ast.parse(read_pin(inputs,mse_pin),filename=mse_pin["path"])
        matches=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=="prior_populations"]
        C.need(len(matches)==1 and [arg.arg for arg in matches[0].args.args]
            ==["C","inputs","spec","original135","typed126","proof"]
            and not matches[0].args.defaults and matches[0].args.vararg is None
            and matches[0].args.kwarg is None,"unchanged exact prior_populations public call signature")
        report["complete_source_inverse"]=replay_complete_derivations(inputs,spec)
        controls_pin=spec["execution_modules"]["source_controls"]
        controls=inputs.module(C.relative(ROOT,controls_pin["path"]),controls_pin,"original_gates_exact_controls")
        result=controls.run(C,spec,public_raw)
        report["complete_NON_NATIVE_controls"]=result
        C.need(result["status"]=="PASS_FINITE_EXACT_SOURCE_CONTROLS"
            and result["assertions"]==9 and len(result["cases"])==9
            and result["actual_native"] is False and result["actual_Torch"] is False
            and result["actual_subprocesses"]==0 and not forbidden,"finite exact-source controls only")
        controls.proof_parts_reader_controls(C,inputs,spec,out,report)
        C.need(report["complete_proof_parts_reader_controls"]==7,
               "separate complete typed126 proof-reader controls")
        report.update(status="PASS_ORIGINAL_POPULATIONS_3997_EXECUTION_SOURCE_ONLY",
                      complete_compile_population=compiled,
                      original_counts=dict(public135=135,public135_comparisons=270,
                        typed126=126,typed126_comparisons=252,fixed_reference21=21,
                        native_MSE15=15,shared1=1,MSE_shared_comparisons=32),
                      complete_inputs_after=inputs.recheck())
    except BaseException as error:
        report["failure"]=C.error(error)
    finally:
        if inputs is not None:
            report["complete_inputs"]=inputs.rows
        report["forbidden_attempts"]=forbidden
        C.write(out/"report.json",report)
    print(report["status"],flush=True)
    return report


def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--contract-sha256",required=True)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    report=run(args)
    return 0 if report["status"]=="PASS_ORIGINAL_POPULATIONS_3997_EXECUTION_SOURCE_ONLY" else 1


if __name__=="__main__":
    raise SystemExit(main())
