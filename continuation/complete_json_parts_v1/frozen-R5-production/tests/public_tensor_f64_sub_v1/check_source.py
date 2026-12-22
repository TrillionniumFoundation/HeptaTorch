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
                   and pin==merged[worker["path"]] and name=="sub12_source_path_control"
                   and sys.modules.get("common") is C,
                   "actual module forwards the requested Path, complete pin, name and common adapter")
            if self.fail:
                raise failure
            return marker
    sink=Sink();probe=maps();probe["inputs"]=sink
    C.need(C.module(probe,requested,"sub12_source_path_control") is marker
           and len(sink.calls)==1 and sys.modules.get("common") is prior,
           "requested worker path is preserved and the original adapter is restored")
    passed("requested-path-forwarded-with-complete-pin",dict(complete_calls=sink.calls))
    sink=Sink(True);probe=maps();probe["inputs"]=sink
    try:
        C.module(probe,requested,"sub12_source_path_control")
    except ValueError as error:
        C.need(error is failure and len(sink.calls)==1 and sys.modules.get("common") is prior,
               "original loader exception and common adapter are preserved")
    else:
        raise ValueError("declared module sink failure was not propagated")
    passed("original-exception-and-adapter-restored",dict(complete_calls=sink.calls))
    sink=Sink();probe=maps();probe["inputs"]=sink
    refused("reject-unbound-module",lambda:C.module(
        probe,C.ROOT/"tests/public_tensor_f64_sub_v1/not_bound.py","sub12_source_path_control"))
    C.need(not sink.calls,"unbound source cannot reach the module sink")
    C.need(C.encode(maps())==original,"source declarations remain completely unmodified")
    passed("original-declarations-unmodified")
    C.need(len(rows)==18 and all(row["passed"] for row in rows),
           "all eighteen targeted source identity and requested-path controls")
    report["module_controls"]=len(rows)

def function_successor_controls(env,report):
    """Exercise the complete current/original inverse; no tensor or backend executes."""
    rows=report["complete_function_successor_controls"]
    d=env["diagnostic"];inputs=env["inputs"]
    component=C.decode(inputs.read(C.relative(C.ROOT,d["component"]["path"]),d["component"]))
    successor=C.decode(inputs.read(C.relative(C.ROOT,d["function_successor"]["path"]),d["function_successor"]))
    before=C.encode(dict(component=component,successor=successor,diagnostic=d))
    actual=C.sub12_function_bridge(component,successor)
    C.function_successor_declaration(d)
    C.need(len(actual)==4 and [row["name"] for row in actual]==list(C.SUB_FUNCTION_NAMES)
           and sum(len(row["literal_edits"]) for row in successor["complete_replacements"])==7,
           "four complete actual functions retain seven exact inverse edits")
    rows.append(dict(name="complete-current-to-original-seven-edit-inverse",passed=True,
        classification="NON_NATIVE_REAL_SOURCE_FUNCTION",
        complete_identities=[dict(name=row["name"],current=row["current_identity"],
            original=row["original_identity"]) for row in actual]))
    def refused(label,callback):
        try:
            callback()
        except (ValueError,AssertionError) as error:
            rows.append(dict(name=label,passed=True,classification="NON_NATIVE_REAL_SOURCE_REFUSAL",
                             complete_exception=C.error(error)))
        else:
            raise ValueError("required complete function successor refusal did not occur: "+label)
    bad=copy.deepcopy(successor);bad["complete_replacements"].pop()
    refused("reject-missing-successor-function",lambda:C.sub12_function_bridge(component,bad))
    bad=copy.deepcopy(successor);bad["added_functions"]=[dict(name="not_permitted")]
    refused("reject-added-successor-function",lambda:C.sub12_function_bridge(component,bad))
    bad=copy.deepcopy(successor);bad["complete_replacements"][0]["complete_before"]+="\n"
    refused("reject-nonoriginal-beforeimage",lambda:C.sub12_function_bridge(component,bad))
    bad=copy.deepcopy(successor);bad["complete_replacements"][0]["complete_after"]+="\n"
    refused("reject-changed-current-body",lambda:C.sub12_function_bridge(component,bad))
    bad=copy.deepcopy(successor);bad["complete_replacements"][0]["complete_inverse"]+="\n"
    refused("reject-incomplete-original-inverse",lambda:C.sub12_function_bridge(component,bad))
    bad=copy.deepcopy(successor);bad["complete_replacements"][0]["literal_edits"].pop()
    refused("reject-missing-original-edit",lambda:C.sub12_function_bridge(component,bad))
    bad=copy.deepcopy(successor);bad["complete_replacements"][0]["literal_edits"][0]["before"]="\n"
    refused("reject-nonunique-forward-edit",lambda:C.sub12_function_bridge(component,bad))
    bad=copy.deepcopy(successor);row=bad["complete_replacements"][0]
    row["literal_edits"][0]["after"]="\n"
    changed=row["complete_before"]
    for edit in row["literal_edits"]:
        changed=changed.replace(edit["before"],edit["after"],1)
    row["complete_after"]=changed;row["after_identity"]=C.function_source_identity(changed)
    refused("reject-nonunique-inverse-edit",lambda:C.sub12_function_bridge(component,bad))
    bad=copy.deepcopy(successor);bad["complete_replacements"][0]["literal_edits"][0]["after"]+="\n"
    refused("reject-different-complete-edit",lambda:C.sub12_function_bridge(component,bad))
    bad=copy.deepcopy(successor);bad["unchanged_saved_check"]["complete_body"]+="\n"
    refused("reject-modified-original-saved-check",lambda:C.sub12_function_bridge(component,bad))
    bad=copy.deepcopy(d);bad["component"]["sha256"]="0"*64
    refused("reject-different-original-component",lambda:C.function_successor_declaration(bad))
    bad=copy.deepcopy(d);bad["function_successor"]["sha256"]="0"*64
    refused("reject-different-successor-component",lambda:C.function_successor_declaration(bad))
    bad=copy.deepcopy(d);bad["function_bridge"]["literal_edits"]=6
    refused("reject-incomplete-successor-proof",lambda:C.function_successor_declaration(bad))
    C.need(C.encode(dict(component=component,successor=successor,diagnostic=d))==before,
           "all original component and diagnostic values remain unmodified")
    C.need(len(rows)==14 and all(row["passed"] for row in rows),
           "fourteen separately counted complete-function successor controls")
    report["function_successor_controls"]=len(rows)


def complete_json_parts_controls(env,report,out):
    """Real file IO and actual writer/verifier, with one declared write-fault injection; no native backend."""
    rows=report["complete_json_parts_control_results"]
    root=Path(out)/"complete-json-parts-controls";root.mkdir()
    def passed(label,detail):
        rows.append(dict(name=label,passed=True,classification="NON_NATIVE_REAL_FILE_IO",
                         complete_detail=detail))
    def refused(label,callback,detail):
        try:
            callback()
        except (ValueError,OSError) as error:
            rows.append(dict(name=label,passed=True,classification="NON_NATIVE_REAL_FILE_IO_REFUSAL",
                             complete_detail=detail,complete_exception=C.error(error)))
        else:
            raise ValueError("required complete JSON parts refusal did not occur: "+label)
    large=dict(payload="x"*((1<<24)+37),unicode="完整证据 \U0001f642",tuple_value=(0,-0.0,1))
    large_raw=C.encode(large)
    C.need(len(large_raw)>1<<24,"actual complete record exceeds the unchanged original member cap")
    legacy=root/"legacy-too-large.json"
    refused("original-single-member-cap-remains",lambda:C.write(legacy,large),
            dict(logical_identity=C.identity(large_raw),member_cap_bytes=1<<24))
    C.need(not legacy.exists(),"the original large single-member write remains refused before creation")
    large_path=root/"complete-large.json";large_progress={}
    large_receipt=C.write_complete_json_parts(large_path,large,large_progress)
    C.need(C.verify_complete_json_parts(large_path,large_receipt,large_raw)==large_receipt
           and large_progress["status"]=="COMPLETE_EXACT_JSON_PARTS_READ_BACK"
           and len(large_progress["complete_parts"])==17
           and all(0<row["file"]["identity"]["bytes"]<=1<<20
                   for row in large_progress["complete_parts"]),
           "all original large JSON bytes survive seventeen bounded physical parts")
    passed("complete-over-cap-record-roundtrip",
           dict(receipt=large_receipt,complete_storage_progress=large_progress))
    def fixture(label,value=None):
        if value is None:
            value=dict(label=label,complete_text="原文 \U0001f642",values=(0,-0.0,3))
        path=root/(label+".json");progress={}
        receipt=C.write_complete_json_parts(path,value,progress)
        raw=C.encode(value)
        C.need(C.verify_complete_json_parts(path,receipt,raw)==receipt,"fresh complete fixture roundtrip")
        return path,receipt,raw,progress
    path,receipt,raw,progress=fixture("small")
    passed("small-unicode-and-tuple-canonical-bytes",dict(
        receipt=receipt,complete_original_json_utf8=raw.decode("utf-8","strict")))
    path,receipt,raw,progress=fixture("empty",{})
    passed("complete-empty-JSON-object",dict(
        receipt=receipt,complete_original_json_utf8=raw.decode("utf-8","strict")))
    def manifest_refusal(label,mutate):
        path,receipt,raw,progress=fixture(label)
        original_manifest=C.whole(path,receipt["manifest"]["identity"])[0]
        value=C.decode(original_manifest);mutate(value)
        C.need(C.whole(path,receipt["manifest"]["identity"])[1]==receipt["manifest"],
               "only the test-owned manifest is changed by a negative control")
        path.unlink()
        changed=C.B.write_bytes(path,C.encode(value))
        broken=dict(receipt,manifest=changed)
        refused(label,lambda:C.verify_complete_json_parts(path,broken,raw),
            dict(complete_original_json_utf8=raw.decode("utf-8","strict"),
                 complete_original_manifest_utf8=original_manifest.decode("utf-8","strict"),
                 complete_changed_manifest=value,changed_physical_manifest=changed))
    manifest_refusal("reject-missing-manifest-part",lambda value:value["parts"].clear())
    manifest_refusal("reject-noncontiguous-part-offset",
                     lambda value:value["parts"][0].__setitem__("offset",1))
    manifest_refusal("reject-wrong-part-ordinal",
                     lambda value:value["parts"][0].__setitem__("ordinal",1))
    manifest_refusal("reject-altered-whole-logical-identity",
                     lambda value:value["logical_identity"].__setitem__("sha256","0"*64))
    manifest_refusal("reject-altered-part-byte-identity",
                     lambda value:value["parts"][0]["file"]["identity"].__setitem__("sha256","0"*64))
    manifest_refusal("reject-escaped-part-path",
                     lambda value:value["parts"][0]["file"].__setitem__("path",str(root/"outside.bin")))
    manifest_refusal("reject-changed-member-cap",lambda value:value.__setitem__("member_cap_bytes",1<<25))
    manifest_refusal("reject-unrecognized-manifest-field",lambda value:value.__setitem__("ignored",True))
    path,receipt,raw,progress=fixture("missing-file")
    part=Path(progress["complete_parts"][0]["file"]["path"])
    kept=root/"kept-missing-file.bin";part.rename(kept)
    refused("reject-missing-physical-member",lambda:C.verify_complete_json_parts(path,receipt,raw),
            dict(receipt=receipt,complete_original_json_utf8=raw.decode("utf-8","strict"),
                 retained_original_member=C.whole(kept)[1]))
    path,receipt,raw,progress=fixture("changed-file")
    part=Path(progress["complete_parts"][0]["file"]["path"])
    original=C.whole(part)[0];part.write_bytes(bytes((original[0]^1,))+original[1:])
    refused("reject-changed-physical-member",lambda:C.verify_complete_json_parts(path,receipt,raw),
            dict(receipt=receipt,complete_original_json_utf8=raw.decode("utf-8","strict"),
                 changed_member=C.whole(part)[1]))
    path,receipt,raw,progress=fixture("extra-file")
    extra=path.with_name(path.name+".parts")/"undeclared.bin";extra.write_bytes(b"extra\n")
    refused("reject-undeclared-physical-member",lambda:C.verify_complete_json_parts(path,receipt,raw),
            dict(receipt=receipt,undeclared_member=C.whole(extra)[1]))
    path,receipt,raw,progress=fixture("linked-file")
    part=Path(progress["complete_parts"][0]["file"]["path"])
    kept=root/"kept-linked-file.bin";part.rename(kept);part.symlink_to(kept)
    try:
        refused("reject-symbolic-physical-member",lambda:C.verify_complete_json_parts(path,receipt,raw),
                dict(receipt=receipt,retained_original_member=C.whole(kept)[1]))
    finally:
        # Test-owned symlink must not leak into the original regular-file-only artifact population.
        if part.is_symlink():
            part.unlink()
        if kept.exists() and not part.exists():
            kept.rename(part)
    before_manifest=C.whole(large_path,large_receipt["manifest"]["identity"])
    refused("reject-overwrite-or-resume",
            lambda:C.write_complete_json_parts(large_path,large,{}),
            dict(complete_original_receipt=large_receipt))
    C.need(C.whole(large_path,large_receipt["manifest"]["identity"])==before_manifest
           and C.verify_complete_json_parts(large_path,large_receipt,large_raw)==large_receipt,
           "a refused repeated writer cannot alter any original part or manifest")
    failure=OSError("declared second physical-part write failure")
    original_write=C.B.write_bytes;calls=[];failed_progress={};failed_path=root/"write-failure.json"
    def fail_second(path,raw):
        calls.append(str(path))
        if len(calls)==2:
            raise failure
        return original_write(path,raw)
    C.B.write_bytes=fail_second
    try:
        try:
            C.write_complete_json_parts(failed_path,large,failed_progress)
        except OSError as error:
            C.need(error is failure and len(calls)==2
                   and len(failed_progress["complete_parts"])==1
                   and failed_progress["pending_part"]["ordinal"]==1
                   and not failed_path.exists(),
                   "original write failure and complete caller-retained partial progress survive")
        else:
            raise ValueError("declared second physical-part failure did not propagate")
    finally:
        C.B.write_bytes=original_write
    first=failed_progress["complete_parts"][0]["file"]
    C.need(C.whole(first["path"],first["identity"])[1]==first,
           "the complete first part remains available after the original write failure")
    passed("original-write-failure-and-partial-evidence-retained",dict(
        complete_calls=calls,complete_storage_progress=failed_progress,
        complete_original_exception=dict(type=type(failure).__name__,message=str(failure))))
    C.need(len(rows)==18 and all(row["passed"] for row in rows),
           "eighteen separately counted bounded complete-evidence file controls")
    report["complete_json_parts_controls"]=len(rows)

def check(diagnostic_sha,output):
    C.environment(torch=False)
    out=Path(output).absolute()
    C.need(out.resolve()==out and not out.exists(),"fresh complete SOURCE report directory")
    out.mkdir(parents=True)
    report=dict(schema="heptatorch.f64-sub.actual-source-check.v1",status="FAIL",
        actual_native_executed=False,actual_Torch_executed=False,
        complete_loader_contexts=[],complete_controls=[],complete_module_controls=[],complete_compilation=[],
        complete_function_successor_controls=[],
        complete_json_parts_control_results=[],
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
        C.need(len(report["complete_compilation"])==6,"all six actual diagnostic Python sources compile")
        module_controls(env,report)
        function_successor_controls(env,report)
        complete_json_parts_controls(env,report,out)
        pin=d["module_roles"]["worker"]
        worker=C.module(env,C.ROOT/pin["path"],"sub12_actual_worker_source")
        contexts=[]
        for backend in ("native","reference"):
            loaded,M,plan=worker.source_inputs(diagnostic_sha,backend)
            C.need(loaded["diagnostic_identity"]==env["diagnostic_identity"]
                and loaded["diagnostic"]==d and len(M["sub"].specifications(plan))==12,
                "actual worker's complete pure source branch "+backend)
            report["complete_loader_contexts"].append(dict(backend=backend,
                diagnostic=loaded["diagnostic_identity"],population=12,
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
        badplan=copy.deepcopy(contexts[0][2]);badplan["cases"][9]["right_words"]=["0000000000000000"]*3
        refused("reject-alias-with-second-constructor",
                lambda:contexts[0][1]["sub"].specifications(badplan))
        C.need(len(report["complete_controls"])==6,"all six exact negative controls")
        report.update(status="PASS_F64_SUB12_CPYTHON_SOURCE_ONLY",population=12,controls=6,
                      complete_inputs_after=inputs.recheck())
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
