#!/usr/bin/env python3
"""Two additional actual mixed backward OOM fixtures with unchanged frozen mixed predicates."""
import argparse
import fcntl
import hashlib
import importlib.util
import json
from pathlib import Path
import resource
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

def need(condition, message):
    if not condition:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def dump(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")

def load(path, name, expected):
    raw = Path(path).read_bytes()
    need(sha(raw) == expected, "exact predeclared resource input: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

class LiveLimits:
    def __init__(self, module, native, directory):
        self.module = module
        self.native = native
        self.directory = directory
        directory.mkdir(parents=True, exist_ok=False)
        self.files = {}
        self.original = None
        self.initial_owner = None
        self.restricted = False
        self.restored = False
        self.record = None
    def capture(self, name, role):
        raw = Path("/proc/%d/%s" % (self.native.pid, role)).read_bytes()
        self.files[name] = raw
        with (self.directory / name).open("xb") as stream:
            stream.write(raw)
        return raw
    def enter(self):
        need(self.original is None and not self.restricted, "one actual resource restriction")
        before = self.capture("limits-before.txt", "limits")
        status = self.capture("status-before.txt", "status").decode("ascii")
        import re
        vms = re.findall(r"^VmSize:\s+(\d+)\s+kB\s*$", status, re.M)
        pids = re.findall(r"^Pid:\s+(\d+)\s*$", status, re.M)
        need(len(vms) == len(pids) == 1 and int(pids[0]) == self.native.pid,
             "native child PID and actual VM observation before restriction")
        self.original = resource.prlimit(self.native.pid, resource.RLIMIT_AS)
        need(self.original == self.module.parse_limits(before), "live original limits equal full OS record")
        self.initial_owner = self.native.owner()
        budget = self.module.owner_budget(self.initial_owner)
        limit = int(vms[0]) * 1024 + budget["extra_window_bytes"]
        resource.prlimit(self.native.pid, resource.RLIMIT_AS, (limit, self.original[1]))
        self.restricted = True
        self.capture("limits-restricted.txt", "limits")
    def restore(self):
        need(self.original is not None and not self.restored, "one matching actual limit restoration")
        resource.prlimit(self.native.pid, resource.RLIMIT_AS, self.original)
        self.restored = True
        self.capture("limits-after.txt", "limits")
        self.record = self.module.os_record(self.files, self.native.pid, self.initial_owner)
    def result(self):
        need(self.restricted and self.restored and self.record is not None, "complete actual OS pressure sequence")
        return self.record

def admit(args):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
         and Path.cwd().resolve() == ROOT and "torch" not in sys.modules,
         "fresh isolated unoptimized actual CPython3.12 resource process")
    raw = (HERE / "source-contract.json").read_bytes()
    need(sha(raw) == args.expected_resource_contract_sha256, "predeclared independent resource contract pin")
    own = json.loads(raw)
    need(own["schema"] == "heptatorch.integrated-mixed-resource.source.v1"
         and own["cases"] == 2 and own["additional_to_original1092"] is True
         and own["native_qualification_transferred"] is False, "bounded premeasurement resource contract")
    for name, digest in own["inputs"].items():
        need(sha((HERE / name).read_bytes()) == digest, "every complete sealed resource input")
    module = load(HERE / "resource_gate.py", "actual_mixed_resource_predicates", own["inputs"]["resource_gate.py"])
    need(own["pressure_window"] == module.budget_specification(),
         "whole predeclared complete-Owner pressure budget specification")
    mixed = ROOT / own["mixed_directory"]
    need(mixed.resolve(strict=True) == mixed and mixed.parent == HERE.parent,
         "canonical independent derivative mixed gate")
    need(sha((mixed / "source-contract.json").read_bytes()) == own["mixed_contract_sha256"]
         == args.expected_source_contract_sha256, "same explicit frozen mixed derivative contract")
    producer = load(mixed / "qualify.py", "actual_unchanged_mixed_admission", own["mixed_qualifier_sha256"])
    need(args.expected_qualifier_sha256 == own["mixed_qualifier_sha256"],
         "unmodified complete mixed-admission producer")
    state = producer.admit(args)
    need(state["profile"]["source_sha256"] == own["source_sha256"]
         and state["profile"]["native_sha256"] == own["native_sha256"]
         and state["profile"]["functions"] == own["functions"],
         "resource evidence belongs to the exact actual candidate pair")
    need(state["own"]["inputs"]["gate.py"] == module.FROZEN_GATE
         and state["own"]["inputs"]["cases.py"] == module.FROZEN_CASES,
         "original full gate and graph definitions remain byte-identical")
    def bind(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = state["strict"].read(path, expected)
        digest = sha(raw)
        row = dict(bytes=len(raw), sha256=digest, mode=path.stat().st_mode & 0o777,
                   snapshot="source-inputs/" + digest + ".bin")
        need(str(path) not in state["sources"] or state["sources"][str(path)] == row,
             "resource input cannot replace an existing actual source identity")
        target = args.output / row["snapshot"]
        if target.exists():
            need(target.read_bytes() == raw, "duplicate complete resource snapshot")
        else:
            with target.open("xb") as stream:
                stream.write(raw)
            target.chmod(0o400)
        state["sources"][str(path)] = row
        return raw
    bind(HERE / "source-contract.json", args.expected_resource_contract_sha256)
    for name, digest in own["inputs"].items():
        bind(HERE / name, digest)
    rows = module.cases(state["cases_module"])
    case_bytes = module.data(rows)
    need(sha(case_bytes) == own["generated_resource_cases_sha256"] and len(rows) == 2,
         "all fixed additional resource fixture bytes")
    (args.output / "resource-cases-input.json").write_bytes(case_bytes)
    dump(args.output / "source-input-manifest.json", state["sources"])
    state.update(resource_gate=module, resource_own=own, resource_cases=rows,
                 mixed_producer=producer, resource_contract_sha256=args.expected_resource_contract_sha256)
    state["strict"].progress(args.output, "complete-source-two-cold-and-added-resource-admission", cases=2)
    return state

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "second-build", "output", "oracle-lock"):
        parser.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    for name in ("expected-first-build-sha256", "expected-second-build-sha256",
                 "expected-qualifier-sha256", "expected-source-contract-sha256",
                 "expected-resource-contract-sha256"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    state = native = None
    processes = []
    completed = []
    oracle_finished = False
    index = None
    try:
        state = admit(args)
        strict, q, ctx = state["strict"], state["q"], state["ctx"]
        module = state["resource_gate"]
        counters = state["mixed_producer"].new_counters()
        with args.oracle_lock.open("a+b") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            torch = strict.start_oracle(state, args.output)
            owners = q.Owners(args.output)
            Capture = q.capture_session_class(ctx["wire"])
            with (args.output / "resource-reference.jsonl").open("x") as reference_stream, \
                 (args.output / "resource-actual.jsonl").open("x") as actual_stream:
                for index, spec in enumerate(state["resource_cases"]):
                    expected = state["gate"].observe(torch, state, spec)
                    reference_stream.write(json.dumps(dict(spec=spec, expected=expected),
                                                      sort_keys=True, allow_nan=False) + "\n")
                    reference_stream.flush()
                    native = Capture(args.build / "heptatorch", args.output / ("native-resource-%02d" % index), owners)
                    ctx["count"].initialize(ctx["prod"], ctx["wire"], native, ctx["Memory"], ctx["life"])
                    limits = LiveLimits(module, native, args.output / ("resource-os-%02d" % index))
                    proxy = module.ResourceProxy(state, native, limits)
                    result = state["gate"].execute(state, proxy, spec, expected, counters)
                    need(proxy.backward_runs == 2 and len(result["rounds"]) == 2
                         and not result["backward_refused"]
                         and proxy.resource["exact_standalone_backward_recovery"] is True,
                         "both original mixed backward rounds and all resource recovery predicates")
                    actual = dict(index=index, gate=result, resource=proxy.resource)
                    actual_stream.write(json.dumps(actual, sort_keys=True, allow_nan=False) + "\n")
                    actual_stream.flush()
                    completed.append(actual)
                    strict.finish_session(native, ctx, args.output, processes, "mixed-real-backward-OOM", index, 1)
                    native = None
                    strict.progress(args.output, "actual-mixed-resource-complete", completed=index + 1, total=2)
            custody = strict.finish_oracle(state, args.output)
            oracle_finished = True
            need(len(completed) == len(processes) == 2 and len({p["pid"] for p in processes}) == 2,
                 "both complete independent actual resource native children")
            own = state["resource_own"]
            report = dict(schema="heptatorch.integrated-mixed-resource.strict.v1",
                status="PASS_ACTUAL_MIXED_BACKWARD_OOM_ROLLBACK_AND_RECOVERY",
                source_sha256=own["source_sha256"], native_sha256=own["native_sha256"], functions=own["functions"],
                cases=2, original_graph_cases=list(module.SOURCE_CASES), graph_names=list(module.GRAPH_NAMES),
                backward_successes=4, real_allocation_refusals=6, native_processes=2,
                resource_contract_sha256=state["resource_contract_sha256"],
                mixed_contract_sha256=own["mixed_contract_sha256"],
                numerical_checks=counters, reference_custody=custody, owner_files=owners.records,
                source_input_manifest_sha256=sha((args.output / "source-input-manifest.json").read_bytes()),
                resource_cases_sha256=sha((args.output / "resource-cases-input.json").read_bytes()),
                reference_rows_sha256=sha((args.output / "resource-reference.jsonl").read_bytes()),
                actual_rows_sha256=sha((args.output / "resource-actual.jsonl").read_bytes()),
                native_processes_sha256=sha((args.output / "native-processes.json").read_bytes()),
                native_executed=True, Torch_executed=True, two_complete_cold_builds_checked=True,
                original_full_mixed_gate_unchanged=True, additional_to_original1092=True,
                all_first_gradient_alias_relationships_matched_reference=True,
                all_resource_refusals_leave_complete_owner_unchanged=True,
                original_process_limits_restored=True, exact_same_backward_recovery=True,
                complete_source_inputs_captured_before_Torch=True, independent_readback_completed=False,
                original1092_qualification_transferred=False, full_pytorch_rewrite_complete=False)
            dump(args.output / "report.json", report)
            print(json.dumps({key: report[key] for key in ("status", "source_sha256", "native_sha256",
                "cases", "backward_successes", "real_allocation_refusals", "native_processes")}, sort_keys=True), flush=True)
    except BaseException:
        original = traceback.format_exc()
        cleanup = []
        if native is not None and state is not None:
            try:
                state["strict"].finish_session(native, state["ctx"], args.output, processes,
                    "failed-mixed-real-backward-OOM", index or 0, 0)
            except BaseException:
                cleanup.append(traceback.format_exc())
        if state is not None and "wheel" in state and not oracle_finished:
            try:
                state["strict"].finish_oracle(state, args.output)
            except BaseException:
                cleanup.append(traceback.format_exc())
        if args.output.is_dir():
            dump(args.output / "failure.json", dict(status="FAIL", index=index,
                completed_cases=len(completed), traceback=original, cleanup_errors=cleanup,
                native_processes=processes, qualification_transferred=False, full_pytorch_rewrite_complete=False))
        raise

if __name__ == "__main__":
    main()
