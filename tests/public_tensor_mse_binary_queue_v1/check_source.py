#!/usr/bin/env python3
"""Actual CPython source/loader checks; no backend, process, Torch or HIA execution."""
import argparse
import copy
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C

def module_controls(env,report):
    """Exercise the real loader functions with a declared non-executing module sink."""
    rows=report["complete_module_controls"]
    def passed(label,detail=None):
        rows.append(dict(name=label,passed=True,
            classification="NON_NATIVE_REAL_SOURCE_FUNCTION",
            detail={} if detail is None else detail))
    def refused(label,function):
        try:
            function()
        except ValueError as error:
            rows.append(dict(name=label,passed=True,
                classification="NON_NATIVE_REAL_SOURCE_REFUSAL",complete_exception=C.error(error)))
        else:
            raise ValueError("required module SOURCE refusal did not occur: "+label)
    def maps():
        return {origin:{group:copy.deepcopy(env[origin][group])
                       for group in ("basis_files","production_files")}
                for origin in ("config","diagnostic")}
    original=C.encode(maps())
    merged=C.module_source_pins(env)
    declarations=[]
    for origin in ("config","diagnostic"):
        for group in ("basis_files","production_files"):
            declarations.extend((path,pin) for path,pin in env[origin][group].items())
    C.need(set(merged)=={path for path,pin in declarations},
           "complete union keeps every original and diagnostic module path")
    for path,pin in declarations:
        C.need(merged[path]["path"]==path
               and all(type(merged[path][key]) is type(value) and merged[path][key]==value
                       for key,value in pin.items()),
               "every original strong identity and all metadata fields survive")
    passed("actual-complete-source-union",dict(unique_paths=len(merged),
        declarations=len(declarations),complete_merged_pins=merged))
    typed={path:pin for group in ("basis_files","production_files")
                    for path,pin in env["config"][group].items()}
    overlap=sorted(path for group in ("basis_files","production_files")
                   for path in env["diagnostic"][group] if path in typed)
    C.need(overlap,"actual declarations have shared source identities")
    selected=overlap[0]
    selected_group=next(group for group in ("basis_files","production_files")
                        if selected in env["diagnostic"][group])
    equivalent=maps()
    equivalent["diagnostic"][selected_group][selected].pop("path",None)
    equivalent["diagnostic"][selected_group][selected].pop("blob_sha",None)
    C.need(C.module_source_pins(equivalent)==merged
           and "blob_sha" in merged[selected],
           "missing optional duplicate metadata cannot erase the complete Git identity")
    passed("equivalent-pin-shapes-retain-complete-identity",
           dict(overlap_paths=overlap,selected=selected,retained=merged[selected]))
    reordered=maps()
    for origin in reordered:
        for group in reordered[origin]:
            reordered[origin][group]=dict(reversed(list(reordered[origin][group].items())))
    C.need(C.module_source_pins(reordered)==merged,"declaration order does not select a weaker pin")
    passed("source-map-order-independent")
    for field in ("bytes","sha256","blob_sha","path"):
        bad=maps();pin=bad["diagnostic"][selected_group][selected]
        if field=="bytes":
            pin[field]+=1
        elif field=="path":
            pin[field]=selected+".wrong"
        else:
            value=pin[field];pin[field]=("0" if value[0]!="0" else "1")+value[1:]
        refused("reject-conflicting-"+field,lambda b=bad:C.module_source_pins(b))
    bad=maps();bad["diagnostic"][selected_group][selected].pop("bytes")
    refused("reject-missing-byte-identity",lambda:C.module_source_pins(bad))
    bad=maps();bad["diagnostic"][selected_group][selected]["sha256"]="not-a-sha256"
    refused("reject-malformed-sha256",lambda:C.module_source_pins(bad))
    bad=maps();bad["diagnostic"][selected_group][selected]["blob_sha"]="not-a-git-blob"
    refused("reject-malformed-git-identity",lambda:C.module_source_pins(bad))
    bad=maps();bad["diagnostic"][selected_group][selected]["bytes"]=True
    refused("reject-boolean-size",lambda:C.module_source_pins(bad))
    bad=maps();key=next(iter(bad["config"]["basis_files"]))
    bad["config"]["production_files"][key]=dict(bad["config"]["basis_files"][key])
    bad["config"]["production_files"][key]["bytes"]+=1
    refused("reject-conflict-inside-original-contract",lambda:C.module_source_pins(bad))
    bad=maps()
    named=next((path,pin) for path,pin in bad["diagnostic"]["basis_files"].items() if "name" in pin)
    bad["config"]["basis_files"][named[0]]=dict(named[1],name=named[1]["name"]+".wrong")
    refused("reject-conflicting-unit-name",lambda:C.module_source_pins(bad))
    bad=maps();bad["diagnostic"][selected_group]["../outside.py"]=dict(
        bad["diagnostic"][selected_group].pop(selected),path="../outside.py")
    refused("reject-noncanonical-source-path",lambda:C.module_source_pins(bad))
    worker=env["diagnostic"]["module_roles"]["worker"]
    requested=(C.ROOT/worker["path"]).absolute()
    marker=object();failure=ValueError("declared module sink failure")
    prior=sys.modules.get("common")
    class Sink:
        def __init__(self,fail=False):
            self.calls=[];self.fail=fail
        def module(self,path,pin,name):
            self.calls.append(dict(path=str(path),pin=copy.deepcopy(pin),name=name))
            C.need(isinstance(path,Path) and path==requested
                   and pin==merged[worker["path"]] and name=="mse_binary20_source_path_control"
                   and sys.modules.get("common") is C,
                   "actual module forwards the requested Path, complete pin, name and common adapter")
            if self.fail:
                raise failure
            return marker
    sink=Sink();probe=maps();probe["inputs"]=sink
    C.need(C.module(probe,requested,"mse_binary20_source_path_control") is marker
           and len(sink.calls)==1 and sys.modules.get("common") is prior,
           "requested worker path is preserved and the original adapter is restored")
    passed("requested-path-forwarded-with-complete-pin",dict(complete_calls=sink.calls))
    sink=Sink(True);probe=maps();probe["inputs"]=sink
    try:
        C.module(probe,requested,"mse_binary20_source_path_control")
    except ValueError as error:
        C.need(error is failure and len(sink.calls)==1 and sys.modules.get("common") is prior,
               "original loader exception and common adapter are preserved")
    else:
        raise ValueError("declared module sink failure was not propagated")
    passed("original-exception-and-adapter-restored",dict(complete_calls=sink.calls))
    sink=Sink();probe=maps();probe["inputs"]=sink
    refused("reject-unbound-module",lambda:C.module(
        probe,C.ROOT/"tests/public_tensor_mse_binary_queue_v1/not_bound.py","mse_binary20_source_path_control"))
    C.need(not sink.calls,"unbound source cannot reach the module sink")
    C.need(C.encode(maps())==original,"source declarations remain completely unmodified")
    passed("original-declarations-unmodified")
    C.need(len(rows)==18 and all(row["passed"] for row in rows),
           "all eighteen targeted source identity and requested-path controls")
    report["module_controls"]=len(rows)

def check(diagnostic_sha,output):
    C.environment(torch=False)
    out=Path(output).absolute()
    C.need(out.resolve()==out and not out.exists(),"fresh complete SOURCE report directory")
    out.mkdir(parents=True)
    report=dict(schema="heptatorch.mse-binary-queue.actual-source-check.v1",status="FAIL",
        actual_native_executed=False,actual_Torch_executed=False,
        complete_loader_contexts=[],complete_controls=[],complete_module_controls=[],
        complete_population_controls=[],complete_compilation=[],
        source_only_not_reference_environment_admission=True)
    env=None;primary=None
    try:
        env=C.sources(diagnostic_sha);d=env["diagnostic"];inputs=env["inputs"]
        report["diagnostic"]=env["diagnostic_identity"]
        for path,pin in d["production_files"].items():
            raw=inputs.read(C.relative(C.ROOT,path),pin)
            if path.endswith(".py"):
                compile(raw,str(C.relative(C.ROOT,path)),"exec",dont_inherit=True,optimize=0)
                report["complete_compilation"].append(dict(path=path,identity=C.identity(raw)))
        C.need(len(report["complete_compilation"])==7,"all seven actual diagnostic Python sources compile")
        module_controls(env,report)
        pin=d["module_roles"]["worker"]
        worker=C.module(env,C.ROOT/pin["path"],"mse_binary20_actual_worker_source")
        contexts=[]
        for backend in ("native","reference"):
            loaded,M,plan=worker.source_inputs(diagnostic_sha,backend)
            C.need(loaded["diagnostic_identity"]==env["diagnostic_identity"]
                and loaded["diagnostic"]==d and len(M["observer"].specifications(plan))==20,
                "actual worker's complete pure source branch "+backend)
            report["complete_loader_contexts"].append(dict(backend=backend,
                diagnostic=loaded["diagnostic_identity"],population=20,
                complete_inputs=loaded["inputs"].recheck(),
                actual_reference_environment_or_backend_executed=False))
            contexts.append((loaded,M,plan))
        def refused(label,function):
            try:
                function()
            except (ValueError,AssertionError) as error:
                report["complete_controls"].append(dict(name=label,passed=True,
                    classification="NON_NATIVE_REAL_PREDICATE",complete_exception=C.error(error)))
            else:
                raise ValueError("required real SOURCE refusal did not occur: "+label)
        for key,value in (("pending_image",True),("comparisons",23),("processes",3)):
            bad=copy.deepcopy(d);bad[key]=value
            refused("reject-"+key,lambda b=bad:C.declaration(b))
        bad=copy.deepcopy(d);bad["timeouts"]["native"]=601
        refused("reject-increased-native-timeout",lambda:C.declaration(bad))
        bad=copy.deepcopy(d);bad["native_template"]["path"]=bad["native_contract"]["path"]
        refused("reject-active-native-as-immutable-template",lambda:C.declaration(bad))
        badplan=copy.deepcopy(contexts[0][2]);badplan["cases"][9]["shared_binary_parent"]=False
        refused("reject-shared-parent-replaced-by-independent-constructor",
                lambda:contexts[0][1]["observer"].specifications(badplan))
        C.need(len(report["complete_controls"])==6,"all six exact negative controls")

        observer=contexts[0][1]["observer"]
        C.need(observer.word_bytes(["000000000000f83f","0000000000000080"])==
               bytes.fromhex("000000000000f83f0000000000000080"),
               "source inputs are already physical little-endian bytes, never reversed host words")
        report["complete_population_controls"].append(dict(name="physical-little-endian-word-copy",
            passed=True,classification="NON_NATIVE_REAL_PLAN_FUNCTION"))
        original=contexts[0][2]
        C.need(len(observer.specifications(original))==20
            and sum(len(row["steps"]) for row in original["cases"])==21
            and sum(step["seed"] is not None for row in original["cases"] for step in row["steps"])==10,
            "complete twenty-case and actual backward/seed census")
        report["complete_population_controls"].append(dict(name="complete-fixed-operation-census",
            passed=True,classification="NON_NATIVE_REAL_PLAN_FUNCTION"))
        population_controls=[
            ("reject-nonboolean-tracking",lambda p:p["cases"][0]["left"].update(requires_grad=1)),
            ("reject-duplicate-case",lambda p:p["cases"][1].update(id=p["cases"][0]["id"])),
            ("reject-undeclared-broadcast-geometry",lambda p:p["cases"][4]["right"].update(shape=[4])),
            ("reject-over-bound-binary-shape",lambda p:p["cases"][0].update(shape=[257])),
            ("reject-malformed-input-word",lambda p:p["cases"][0]["left"].update(complete_f64_little_endian_words=["not-a-word"])),
            ("reject-implicit-unreduced-seed",lambda p:p["cases"][2]["steps"][0].update(seed=None)),
            ("reject-repeat-without-retained-first-graph",lambda p:p["cases"][15]["steps"][0].update(retain_graph=False)),
            ("reject-wrong-view-strides",lambda p:p["cases"][13]["left"]["transform"].update(required_actual_strides=[2,1])),
            ("reject-mutation-before-forward",lambda p:p["cases"][18]["mutation"].update(phase="before_forward")),
            ("reject-weakened-Saved-expectation",lambda p:p["cases"][18].update(expected_observation="success")),
            ("reject-unobserved-Version-change",lambda p:p["cases"][19]["mutation"].update(require_observed_Version_increment=False)),
            ("reject-undeclared-mutation",lambda p:p["cases"][0].update(mutation={}))
        ]
        for label,mutate in population_controls:
            changed=copy.deepcopy(original);mutate(changed)
            try:
                observer.specifications(changed)
            except ValueError as error:
                report["complete_population_controls"].append(dict(name=label,passed=True,
                    classification="NON_NATIVE_REAL_PLAN_REFUSAL",complete_exception=C.error(error)))
            else:
                raise ValueError("required MSE/binary population refusal did not occur: "+label)
        C.need(len(report["complete_population_controls"])==14
            and all(row["passed"] for row in report["complete_population_controls"]),
            "all fourteen finite real plan-function controls")
        report.update(status="PASS_MSE_BINARY20_CPYTHON_SOURCE_ONLY",population=20,controls=6,
                      population_controls=14,complete_inputs_after=inputs.recheck())
    except BaseException as error:
        primary=error;report["failure"]=C.error(error)
        raise
    finally:
        report["complete_inputs"]={} if env is None else env["inputs"].rows
        try:
            C.write(out/"report.json",report)
        except BaseException as error:
            if primary is not None:
                primary.add_note("whole SOURCE failure report persistence also failed: "+repr(error))
            else:
                raise
    return report

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--diagnostic-sha256",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    print(check(a.diagnostic_sha256,a.output)["status"],flush=True)

if __name__=="__main__":
    main()
