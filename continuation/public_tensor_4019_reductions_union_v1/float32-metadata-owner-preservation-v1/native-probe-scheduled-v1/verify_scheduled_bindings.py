#!/usr/bin/env python3
"""Check complete corrected collector calls and same-job SOURCE prerequisites."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import traceback
import types

PREFIX = "continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/"
KEYS = ("core_mean", "core_typed", "public_mean_tensor", "public_mean_functional",
        "public_interfaces", "f32_mean100", "arg164_scalar29")
ANCHOR = b'\nlaunch="$UNION_SCOPE/collector-launch"\n'
LIMITS = dict(child_seconds=600, outer_seconds=3600, cleanup_seconds=30,
              seal_seconds=60, postvalidation_seconds=300, step_minutes=75)

def need(condition, message):
    if not condition:
        raise ValueError("public collector SOURCE: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def decode(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            need(key not in out, "duplicate JSON key " + key)
            out[key] = value
        return out
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda text: (_ for _ in ()).throw(ValueError("nonfinite JSON " + text)))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def physical(row):
    return {name: getattr(row, name) for name in
            ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")}


def whole(path, expected=None, limit=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical regular whole file " + str(path))
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one regular source/output link")
        if expected is not None:
            need(type(expected["bytes"]) is int and before.st_size == expected["bytes"],
                 "complete declared byte count " + str(path))
        if limit is not None:
            need(before.st_size <= limit, "complete report exceeds fixed local read bound " + str(path))
        raw = stream.read(before.st_size + 1)
        need(len(raw) == before.st_size and stream.read(1) == b"", "whole EOF " + str(path))
        after = os.fstat(stream.fileno())
    need(physical(before) == physical(after) == physical(path.stat()),
         "complete physical file unchanged across read " + str(path))
    current = identity(raw)
    if expected is not None:
        need(all(current[key] == expected[key] for key in current if key in expected),
             "complete file identities " + str(path))
    return raw, dict(path=str(path), identity=current, physical=physical(after))


def write(path, value):
    raw = encode(value)
    with Path(path).open("xb") as stream:
        stream.write(raw)
    saved, fact = whole(path, identity(raw))
    need(saved == raw and decode(saved) == value, "complete saved report readback")
    return fact


def error_record(error):
    return dict(module=type(error).__module__, type=type(error).__qualname__, message=str(error),
                traceback="".join(traceback.format_exception(error)),
                notes=list(getattr(error, "__notes__", ())))


class Inputs:
    def __init__(self, root):
        self.root, self.rows, self.raw = root, {}, {}

    def read(self, pin):
        rel = Path(pin["path"])
        need(not rel.is_absolute() and rel.as_posix() == pin["path"]
             and ".." not in rel.parts and "." not in rel.parts,
             "exact source-owned relative input")
        path = self.root / rel
        raw, fact = whole(path, pin)
        key = str(path)
        if key in self.rows:
            need(self.rows[key] == dict(pin=pin, fact=fact) and self.raw[key] == raw,
                 "every repeated complete input pin and physical identity agree")
        else:
            self.rows[key] = dict(pin=pin, fact=fact)
            self.raw[key] = raw
        return raw

    def recheck(self):
        for key, row in self.rows.items():
            raw, fact = whole(Path(key), row["pin"])
            need(fact == row["fact"] and raw == self.raw[key], "all complete source inputs remain unchanged")
        return copy.deepcopy(self.rows)


def source_module(inputs, pin, name):
    raw = inputs.read(pin)
    module = types.ModuleType(name)
    module.__file__ = str(inputs.root / pin["path"])
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(inputs.read(pin) == raw, "complete imported SOURCE helper unchanged")
    return module


def seven_functions(raw):
    points = list(re.finditer(rb"^run_([a-z0-9_]+)\(\) \{$", raw, re.M))
    need([p.group(1).decode("ascii") for p in points] == list(KEYS),
         "all seven complete collector functions in original order")
    return [(p.group(1).decode("ascii"), raw[p.start():points[i+1].start() if i+1 < len(points) else len(raw)])
            for i, p in enumerate(points)]


def verify_coordinator(D, original, scheduled, current, tail, bindings):
    need(D["schema"] == "heptatorch.native130.corrected-probe-bounded-seven-coordinator.v1"
         and D["expected_collector_keys"] == list(KEYS)
         and D["max_parallel_collectors"] == 2 and D["original_limits"] == LIMITS,
         "exact schedule schema, seven roles and all original limits")
    need([D[k] for k in ("native_comparisons","native_controls","empty_Owner_proofs",
                         "native_processes","reference_processes","cold_builds")] == [1320,180,74,14,7,2]
         and all(D[k] is False for k in ("actual_CPython","actual_Bash","actual_native",
                                         "actual_Torch","full_PyTorch_qualification")),
         "fixed finite scope with no author-side native qualification")
    need(original.count(ANCHOR) == scheduled.count(ANCHOR) == current.count(ANCHOR) == 1,
         "one complete launch boundary per whole coordinator")
    before = original[:original.index(ANCHOR)]
    after = current[:current.index(ANCHOR)]
    need(len(before) == D["exact_original_prefix_bytes"] == 26701
         and identity(before) == D["original_prefix"] and scheduled == before+tail
         and current[current.index(ANCHOR):] == tail,
         "exact root scheduler tail and original whole prefix")
    left, right = seven_functions(before), seven_functions(after)
    need(len(D["complete_seven_functions"]) == 7, "seven complete function derivations")
    first = before.index(b"run_core_mean() {")
    need(after[:after.index(b"run_core_mean() {")] == before[:first], "whole prelude unchanged")
    rows = []
    for (key,old),(key2,new),row in zip(left,right,D["complete_seven_functions"],strict=True):
        need(key == key2 and row["name"] == "run_"+key
             and old == row["before"].encode() and new == row["after"].encode()
             and identity(old) == row["before_identity"] and identity(new) == row["after_identity"],
             "whole fixed function endpoints " + key)
        rebuilt = old
        for item in row["replacements"]:
            need(set(item) == {"before","after","field","pin_before","pin_after","occurrences"}
                 and item["field"] in ("path","blob_sha","sha256")
                 and dict(before=item["pin_before"],after=item["pin_after"]) in bindings
                 and item["before"] == item["pin_before"][item["field"]]
                 and item["after"] == item["pin_after"][item["field"]]
                 and item["before"] != item["after"]
                 and type(item["occurrences"]) is int and item["occurrences"] > 0,
                 "only complete declared pin substitutions")
            old_token,new_token = item["before"].encode(),item["after"].encode()
            need(rebuilt.count(old_token) == item["occurrences"],"exact occurrence population")
            rebuilt = rebuilt.replace(old_token,new_token)
        need(rebuilt == new,"whole original numerical/postvalidation body with only fixed pins")
        rows.append(dict(name=row["name"],before=identity(old),after=identity(new)))
    need(before[:first]+b"".join(part for key,part in right)+tail == current,
         "whole independently rebuilt coordinator")
    return rows


def coordinator_controls(D, original, scheduled, current, tail, bindings):
    rows = [dict(name="whole-seven-function-positive",expected_acceptance=True,status="PASS",
                 complete_functions=verify_coordinator(D,original,scheduled,current,tail,bindings))]
    mutations = (
        ("wrong-function-name",lambda d:d["complete_seven_functions"][0].__setitem__("name","run_skipped")),
        ("wrong-function-body",lambda d:d["complete_seven_functions"][2].__setitem__("after",d["complete_seven_functions"][2]["after"]+"\n")),
        ("wrong-function-identity",lambda d:d["complete_seven_functions"][0]["before_identity"].__setitem__("bytes",1)),
        ("wrong-substitution-count",lambda d:d["complete_seven_functions"][0]["replacements"][0].__setitem__("occurrences",99)),
        ("unbound-substitution-field",lambda d:d["complete_seven_functions"][0]["replacements"][0].__setitem__("field","bytes")),
        ("changed-bound-value",lambda d:d["complete_seven_functions"][0]["replacements"][0].__setitem__("after","unbound")),
        ("wrong-prefix-length",lambda d:d.__setitem__("exact_original_prefix_bytes",26700)),
        ("changed-outer-deadline",lambda d:d["original_limits"].__setitem__("outer_seconds",3601)),
        ("changed-native-population",lambda d:d.__setitem__("native_processes",13)),
        ("changed-parallelism",lambda d:d.__setitem__("max_parallel_collectors",7)),
        ("missing-seventh-function",lambda d:d["complete_seven_functions"].pop()),
    )
    for name,mutate in mutations:
        altered = copy.deepcopy(D)
        mutate(altered)
        try:
            verify_coordinator(altered,original,scheduled,current,tail,bindings)
        except ValueError as error:
            rows.append(dict(name=name,expected_acceptance=False,status="PASS",complete_refusal=str(error)))
        else:
            raise ValueError("accepted changed coordinator: "+name)
    try:
        verify_coordinator(D,original,scheduled,current,tail+b"\n",bindings)
    except ValueError as error:
        rows.append(dict(name="changed-root-tail",expected_acceptance=False,status="PASS",complete_refusal=str(error)))
    else:
        raise ValueError("accepted changed root tail")
    need(len(rows) == 13 and sum(row["expected_acceptance"] for row in rows) == 1,
         "one whole positive and twelve targeted refusals")
    return rows


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--input",type=Path,required=True)
    parser.add_argument("--input-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    root,output = args.repository.absolute(),args.output.absolute()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and sys.platform == "linux","actual isolated Linux CPython3.12 SOURCE")
    need(root == root.resolve(strict=True) == Path.cwd() == Path(__file__).resolve(strict=True).parents[4],
         "one exact fixed SOURCE checkout")
    scope = Path(os.environ["UNION_SCOPE"]).absolute()
    need(scope == scope.resolve(strict=True) and not scope.is_relative_to(root)
         and output == scope/"scheduled-binding-source" and not os.path.lexists(output),
         "fresh separate same-job binding output")
    output.mkdir()
    inputs = Inputs(root)
    report = dict(schema="heptatorch.float32-owner.seven-scheduled-binding-source.v1",
                  status="ENTERED",actual_CPython=True,source_only=True,actual_native=False,
                  actual_Torch=False,actual_HIA_compiler=False,numerical_qualification_granted=False,
                  full_PyTorch_qualification=False,complete_retention_errors=[],primary_present=False)
    primary = None
    observed = []
    try:
        path = args.input.absolute()
        need(path == root/PREFIX/"scheduled-binding-input.json","one fixed binding input path")
        raw,fact = whole(path)
        need(fact["identity"]["sha256"] == args.input_sha256,"whole caller-bound input SHA256")
        I = decode(raw)
        need(I["schema"] == "heptatorch.float32-owner.seven-scheduled-binding-input.v1"
             and I["actual_native"] is I["actual_Torch"] is I["full_PyTorch_qualification"] is False,
             "fixed pending binding SOURCE input")
        inputs.read(dict(path=path.relative_to(root).as_posix(),**identity(raw)))
        need(I["program"]["path"] == PREFIX+"verify_scheduled_bindings.py","current complete binding program")
        inputs.read(I["program"])
        C = source_module(inputs,I["source_program"],"scheduled_original_complete_source_custody")
        for name in ["need","identity","wanted","decode","encode","physical","whole","write","error_record","Inputs","source_module"]:
            need(C.definitions(inputs.read(I["source_program"]))[name] ==
                 C.definitions(inputs.read(I["program"]))[name],
                 "complete original SOURCE custody definition "+name)
        source_input = decode(inputs.read(I["source_input"]))
        need(source_input["program"] == I["source_program"] and source_input["fixed"] == C.FIXED
             and (source_input["complete_input_count"],source_input["complete_python_count"]) == (782,323),
             "complete current782/323 SOURCE declarations")
        D = decode(inputs.read(I["coordinator_derivation"]))
        expected = dict(original=I["original_coordinator"],scheduled=I["root_coordinator"],
                        current=I["coordinator"],tail=I["root_tail"])
        bodies = {key:inputs.read(pin) for key,pin in expected.items()}
        need(D["original_coordinator"] == expected["original"] and D["root_scheduler"] == expected["scheduled"]
             and D["root_tail"] == expected["tail"] and D["scheduler_contract"] == I["scheduler_contract"]
             and D["scheduler_source_controls"] == I["scheduler_source"],"whole root scheduler bindings")
        report["complete_literal_routes"] = [
            C.exact_route(inputs,D["original_route"],expected["original"],expected["current"]),
            C.exact_route(inputs,D["scheduled_root_route"],expected["scheduled"],expected["current"])]
        for pair in I["fixed_pin_bindings"]:
            inputs.read(pair["before"])
            inputs.read(pair["after"])
        report["complete_coordinator_controls"] = coordinator_controls(D,**bodies,bindings=I["fixed_pin_bindings"])
        for label in ("core","public","reductions"):
            item = decode(inputs.read(I["outer_inputs"][label]))
            need(item["limits"] == dict(execution_seconds=3600,cleanup_seconds=30,seal_seconds=60)
                 and item["original_process"] == I["original_process"] and item["wrapper"] == I["outer_supervisor"],
                 "whole unchanged outer custody and limits "+label)
            labels = {"core":("core_mean","core_typed"),"public":("public_mean","public_interfaces"),
                      "reductions":("f32","arg")}[label]
            need(len(item["collectors"]) == 2,"both exact outer collector fixtures")
            for row,key in zip(item["collectors"],labels,strict=True):
                need(row["driver"] == C.FIXED[key]["driver"] and row["fixture"] == C.FIXED[key]["fixture"]
                     and row["fixture_argument"] == "--fixture-sha256" and row["fixture_path_argument"] is None,
                     "whole current outer driver and fixture "+key)
        need(I["same_job_reports"] == [["public-probe","public-probe-source-gate/source-gate-report.json","PASS_CURRENT_FLOAT32_PUBLIC_SOURCE_WITH_COMPLETE_ANCESTRAL_PROBE_CONTROLS_ONLY"],["bounded-scheduler","bounded-scheduler-source/report.json","PASS_ACTUAL_BASH_BOUNDED_SCHEDULER_SOURCE_ONLY"],["seven-source","collector-source/source-gate-summary.json","PASS_ACTUAL_FLOAT32_METADATA_OWNER_SEVEN_SOURCE_PROGRAMS_ONLY"],["readback-source","join-source/owner-bindings.json","PASS_ACTUAL_NATIVE_READBACK_SOURCE_ONLY"],["additional-float32-hook","float32-regression-source/source-report.json","PASS_EXACT_SEPARATE_FLOAT32_OWNER_HOOK_SOURCE_ONLY"]],
             "all five exact current SOURCE prerequisites and paths")
        for role,relative,status in I["same_job_reports"]:
            body,record = whole(scope/relative,limit=16*(1<<20))
            value = decode(body)
            need(value["status"] == status,"same-job strict SOURCE success "+role)
            for key in ("primary_present","actual_native","actual_Torch","actual_HIA_compiler",
                        "full_PyTorch_qualification","numerical_qualification_granted"):
                if key in value:
                    need(value[key] is False,"no native claim or primary failure "+role+"/"+key)
            if role == "public-probe":
                need(value["schema"] == "heptatorch.float32-owner.current-public-source-gate.v1"
                     and value["actual_CPython"] is True and value["primary_present"] is False
                     and value["complete_retention_errors"] == value["complete_cleanup_errors"] == []
                     and all(value[k] is False for k in ("actual_Runtime","actual_Owner",
                                                       "numerical_qualification_claimed")),
                     "whole successful current public SOURCE without cleanup or retention errors")
                inputs.read(I["public_probe_gate"])
                inputs.read(I["public_probe_input"])
                unused,input_fact = whole(root/I["public_probe_input"]["path"],I["public_probe_input"])
                need(value["input"] == input_fact,"whole current public gate input and physical identity")
                source_body,source_fact = whole(scope/"reduction-collectors-source/public-source/controls/source-controls-report.json",
                                               limit=16*(1<<20))
                need(value["current_public_SOURCE_report"] == source_fact,
                     "same original complete current public report and physical identity")
                observed.append(dict(role="original-public-SOURCE",raw=source_body,fact=source_fact))
                need(value["current_fixture"] == I["public_fixture"]
                     and value["complete_registry_count"] == 656 and value["complete_compiled_source_count"] == 260
                     and (value["source_control_count"],value["positive_control_count"],
                          value["rejection_control_count"]) == (42,5,37),"actual original30 plus current12 controls")
                public_reader = source_module(inputs,I["public_probe_gate"],"scheduled_complete_public_gate_readback")
                public_input = decode(inputs.read(I["public_probe_input"]))
                ancestral = public_reader.read_complete_ancestral_probe(
                    root,scope,inputs.read,public_input["ancestral_probe"])
                need(encode(ancestral) == encode(value["complete_original_probe_SOURCE"])
                     and value["current_report_binding_control_count"] == 12
                     and value["ancestral_probe_source_control_count"] == 30
                     and value["complete_current_public_binding_SOURCE"]["complete_parent_route_count"] == 14
                     and value["complete_current_public_binding_SOURCE"]["complete_program"] ==
                         public_input["current"]["verifier"],
                     "complete independent original30 and actual current14-route public binding")
            elif role == "bounded-scheduler":
                need(value["contract"] == wanted(I["scheduler_contract"]) and value["actual_Bash_syntax"] is True
                     and value["scenario_count"] == len(value["actual_Bash_fixture_scenarios"]) == 9
                     and value["complete_fixture_invocations"] == 63
                     and value["complete_original_collector_function_bytes"] == 26701
                     and value["actual_original_native_collectors_executed"] is False,
                     "actual exact Bash tail in all nine SOURCE scenarios")
            elif role == "seven-source":
                need((value["declared_inputs"],value["compiled_python"],value["whole_literal_routes"]) == (782,323,24)
                     and value["canonical_counts"]["files"] == 656 and value["canonical_counts"]["compiled"] == 260,
                     "whole same-job current seven-collector SOURCE summary")
                need((value["actual_SOURCE_processes"],value["current_SOURCE_processes"],
                      value["ancestral_public_SOURCE_processes"]) == (8,7,1),
                     "seven current and one independent ancestral actual SOURCE process")
            elif role == "readback-source":
                need((value["control_count"],value["positive_count"],value["rejection_count"]) == (42,6,36)
                     and value["helper_region_boundary_control_count"] == 5,"all original readback SOURCE controls")
            elif role == "additional-float32-hook":
                hook_reader = source_module(inputs,I["regression_source"],"complete_separate_float32_SOURCE_reader")
                need(I["regression_fixture"] == C.FIXED["arg"]["fixture"],
                     "same complete current arg fixture in hook SOURCE and collector")
                hook_complete = hook_reader.read_complete_source(root,scope/"float32-regression-source",
                                                                I["regression_fixture"])
                need(hook_complete["status"] == "PASS_COMPLETE_SEPARATE_HOOK_SOURCE_READBACK_ONLY"
                     and (hook_complete["source_control_count"],hook_complete["positive_count"],
                          hook_complete["rejection_count"],hook_complete["complete_output_files"],
                          hook_complete["complete_output_directory_count"]) == (25,1,24,51,26)
                     and hook_complete["original_report"]["fact"] == record
                     and encode(hook_complete["original_report"]["value"]) == body,
                     "entire stopped25-control51-file26-directory SOURCE and unchanged physical inputs")
                report["complete_separate_float32_hook_SOURCE"] = hook_complete
            observed.append(dict(role=role,raw=body,fact=record))
        report["same_job_reports"] = [dict(role=x["role"],complete_file=x["fact"]) for x in observed]
        report.update(status="PASS_ACTUAL_FLOAT32_OWNER_SEVEN_SCHEDULE_SOURCE_ONLY",
                      control_count=13,positive_count=1,rejection_count=12,
                      all_original_native_predicates_unchanged=True,root_bounded_tail_exact=True)
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_FLOAT32_OWNER_SEVEN_SCHEDULE_SOURCE"
        report["complete_primary"] = error_record(error)
    finally:
        try:
            for row in observed:
                body,fact = whole(Path(row["fact"]["path"]),row["fact"]["identity"])
                need(body == row["raw"] and fact == row["fact"],"whole same-job report unchanged")
            if "complete_separate_float32_hook_SOURCE" in report:
                repeated = hook_reader.read_complete_source(root,scope/"float32-regression-source",
                                                           I["regression_fixture"])
                need(encode(repeated) == encode(report["complete_separate_float32_hook_SOURCE"]),
                     "every full supplemental SOURCE output and original input is unchanged after all joins")
            report["complete_source_input_readback"] = inputs.recheck()
        except BaseException as error:
            report["complete_retention_errors"].append(error_record(error))
            if primary is None:
                primary = error
        report["primary_present"] = primary is not None
        if primary is not None:
            report["status"] = "FAIL_FLOAT32_OWNER_SEVEN_SCHEDULE_SOURCE"
        write(output/"source-report.json",report)
    if primary is not None:
        raise primary
    print(json.dumps(dict(status=report["status"],controls=13,actual_CPython=True,
                          actual_native=False,actual_Torch=False),sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
