#!/usr/bin/env python3
"""Execute original and corrected cold images against the same actual leaf-return contract."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import sys
import time
import traceback
import importlib.util

HERE = Path(__file__).resolve().parent
_path = HERE / "common.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "88a50503bdc7c8e224d932347b695557f57d982c33a0c9d02e83205903ba7777":
    raise AssertionError("whole common producer")
_spec = importlib.util.spec_from_file_location("leaf_native_common", _path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
cases = common.load(HERE / "cases.py", "leaf_native_cases", "94328eeea291cfc8288dc902eb32f946af41a32b06ee10cc4f8cbbb75af46e1a")
admission = common.load(HERE / "admission.py", "leaf_native_admission", "3279294f6c4dc2f0850ffc8b6ac4053f2afe30df73fa234638eb9faaef735af7")
need = common.need
wire, cas = cases.wire, cases.cas


class Native:
    def __init__(self, binary, output):
        self.output = output
        output.mkdir(parents=True, exist_ok=False)
        self.session = wire.Session(binary, directory=output / "transport")
        self.writer = cas.Writer(output / "owner-cas")
        self.witnesses = (output / "owner-witnesses.jsonl").open("x")
        self.frames = (output / "frames.jsonl").open("x")
        self.calls = self.owners = self.rollbacks = 0
        try:
            self.call([], "initialize")
        except BaseException:
            self.abort()
            raise

    def owner(self, label):
        state = self.session.owner()
        digest = self.writer.put(state["bytes"])
        row = dict(label=label, frame=self.calls, sha256=digest, length=state["length"],
                   pointer=state["pointer"], live=state["live"], pid=self.session.pid)
        self.witnesses.write(common.canonical(row) + "\n")
        self.witnesses.flush()
        self.owners += 1
        return state

    def call(self, commands, label, expected=0, observe=False):
        before = self.owner(label + ":before") if self.calls else None
        request = wire.packet(commands)
        response = self.session.exchange(request)
        actual, replies = wire.parse(response)
        self.calls += 1
        after = self.owner(label + ":after")
        record = dict(label=label, frame=self.calls, expected_status=expected,
            observe_contract=observe, actual_status=actual,
            request_sha256=common.identity(request)["sha256"],
            response_sha256=common.identity(response)["sha256"])
        if actual:
            need(before is not None and before == after and replies == [],
                 (label, "actual failed transaction preserves full Owner/pointer and exports no partial result"))
            self.rollbacks += 1
            record["owner_unchanged"] = True
        else:
            need(len(replies) == len(commands)
                 and [r["opcode"] for r in replies] == [c[0] for c in commands],
                 "all ordered raw response records retain original opcodes")
        self.frames.write(common.canonical(record) + "\n")
        self.frames.flush()
        need(observe or actual == expected, (label, "actual transaction status", actual, expected))
        return dict(**record, replies=replies, before=before, after=after)

    def finish(self):
        self.session.finish()
        self.frames.close()
        self.witnesses.close()
        return dict(frames=self.calls, owner_observations=self.owners,
            rollback_frames=self.rollbacks, owner_storage=self.writer.report(),
            pid=self.session.pid, native_sha256=self.session.binary_sha256,
            exit_code=self.session.exit_code, stdout_EOF=True, stderr_EOF=True)

    def abort(self):
        self.session.close_input()
        try:
            self.session.finish()
        except BaseException:
            if self.session.poll() is None:
                os.kill(self.session.pid, signal.SIGKILL)
                os.waitpid(self.session.pid, 0)
        self.frames.close()
        self.witnesses.close()


def actual_process(run, binary, label):
    session = run.session
    need(session.poll() is None and session.input is not None, "actual native child alive before stdin EOF")
    executable = Path("/proc") / str(session.pid) / "exe"
    selected = os.readlink(executable)
    need(selected == str(binary), "actual executed child image is the selected complete2440 native file")
    state, count = hashlib.sha256(), 0
    with executable.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode), "actual process executable is an ordinary file")
        for block in iter(lambda: stream.read(1 << 20), b""):
            state.update(block)
            count += len(block)
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(all(getattr(before, key) == getattr(after, key) for key in fields) and count == before.st_size,
         "entire actual process ELF identity stable throughout read")
    actual = dict(bytes=count, sha256=state.hexdigest())
    need(actual == common.identity(common.Inputs().read(binary)) and actual["sha256"] == session.binary_sha256,
         "every byte of the actual mapped executable equals the fully admitted cold image")
    maps = (Path("/proc") / str(session.pid) / "maps").read_bytes()
    limits = (Path("/proc") / str(session.pid) / "limits").read_bytes()
    need(str(binary).encode() in maps, "selected exact native file is mapped in this actual process")
    for name, raw in (("maps", maps), ("limits", limits)):
        (run.output / (label + "." + name)).write_bytes(raw)
    return dict(pid=session.pid, frame=run.calls, stdin_open=True, process_alive=True,
        selected_executable=selected, actual_proc_exe=actual,
        original_transport_executable_sha256=session.binary_sha256,
        actual_proc_file_stat={key:getattr(before,key) for key in fields},
        maps=common.identity(maps), limits=common.identity(limits))



def pair_contract(sides):
    need(set(sides) == {"parent","candidate"}, "both actual native sides")
    for side in ("parent","candidate"):
        result = sides[side]["result"]
        need(result["primary_cases"] == 160 and result["fixed_admission_controls"] == 16
             and result["recipes"] == cases.recipes(), "every actual case and guard retained")
    baseline = sides["parent"]["result"]
    current = sides["candidate"]["result"]
    need(current["contract_passes"] == 160 and current["contract_counterexamples"] == [],
         "all current actual canonical leaf success contracts")
    affected = {"same_frame_ref1","repeated_ref1","chain_ref2","nonfirst_ordinal","existing_chain"}
    expected = [row["id"] for row in baseline["cases"] if row["scenario"] in affected]
    need(len(expected) == 100 and baseline["contract_counterexamples"] == expected
         and baseline["contract_passes"] == 60,
         "exact original-source actual counterexamples; identical contract was not relaxed")
    need([r["id"] for r in baseline["cases"]] == [r["id"] for r in current["cases"]],
         "same complete fixed input/scenario ordering")
    return dict(actual_native_children=2, primary_cases=320, fixed_admission_controls=32,
        parent_contract_passes=60, parent_contract_counterexamples=100,
        candidate_contract_passes=160, candidate_contract_counterexamples=0,
        parent_counterexamples_reclassified_as_pass=False, same_expected_contract=True,
        all_failed_frames_preserve_whole_owner_and_pointer=True,
        all_direct_repeated_recovery_and_original_admission_controls_pass=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-build","candidate-build","preflight","output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated complete host invocation")
    root = args.output.absolute()
    need(root == root.resolve() and not root.exists(), "fresh complete native output")
    preflight = common.preflight(args.preflight.resolve(strict=True))
    builds = {"parent":args.parent_build.resolve(strict=True), "candidate":args.candidate_build.resolve(strict=True)}
    proof = admission.admit(builds["parent"], builds["candidate"])
    root.mkdir(parents=True, exist_ok=False)
    sources = common.snapshot_sources(root)
    sides = {}
    report = dict(schema="heptatorch.public-leaf-canonical-handle.paired-native.v1",
        status="FAIL", source_preflight=preflight, admission=proof, sources=sources,
        sides=sides, native_executed=True, actual_Torch_executed=False,
        saved_failure_cause_confirmed=False, old_run49804650246_reclassified=False,
        full_typed3104_executed=False, runtime_qualified=False, public_qualification="HOLD")
    active = None
    try:
        for side in ("parent","candidate"):
            binary = builds[side] / "cold-a/heptatorch"
            active = Native(binary, root / side)
            before = actual_process(active, binary, "before")
            result = cases.run_all(active)
            after = actual_process(active, binary, "after")
            execution = active.finish()
            active = None
            need(before["pid"] == after["pid"] == execution["pid"]
                 and before["actual_proc_exe"] == after["actual_proc_exe"] == proof["sides"][side]["native"],
                 "same entire admitted executable in actual child before and after every case")
            sides[side] = dict(result=result, execution=execution,
                actual_process_before=before, actual_process_after=after,
                actual_executed_cold_image="cold-a", identical_cold_b_image_admitted=True)
            common.write_json(root / side / "result.json", sides[side])
            common.write_json(root / "report.json", report)
        report["paired_contract"] = pair_contract(sides)
        report["post_execution_admission"] = admission.admit(builds["parent"], builds["candidate"])
        need(report["post_execution_admission"] == proof and common.source_inventory() == sources,
             "complete source, four cold images, all objects and actual inputs unchanged after execution")
        need(common.preflight(args.preflight.resolve(strict=True)) == preflight, "complete preflight unchanged")
        report["status"] = "PASS_ACTUAL_PAIRED_CANONICAL_LEAF_CONTRACT_ONLY"
        report["side_inventories"] = {side:common.inventory(root / side) for side in sides}
    except BaseException:
        report["traceback"] = traceback.format_exc()
        raise
    finally:
        if active is not None:
            active.abort()
        common.write_json(root / "report.json", report)
    print(common.canonical(dict(status=report["status"], **report["paired_contract"],
        runtime_qualified=False, public_qualification="HOLD")))


if __name__ == "__main__":
    main()
