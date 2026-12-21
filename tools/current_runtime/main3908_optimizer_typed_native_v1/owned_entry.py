#!/usr/bin/env python3
"""Original owned-entry probe: capacity, Version overflow, bounds and atomic rollback."""
import argparse
import json
import struct
import subprocess
import time
import traceback
import hashlib
from pathlib import Path
import types
HERE = Path(__file__).resolve().parent
_common = (HERE / "common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != "8657e7c114301d78d996a84d1c1818d910703900ec2f27759a544279a21e3a3a":
    raise ValueError("complete state-copy common source")
C = types.ModuleType("state_copy_common")
C.__file__ = str(HERE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--contract-sha256", required=True)
    p.add_argument("--build", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    inputs = C.Inputs()
    spec = C.contract(a.contract_sha256, inputs)
    C.need(spec["native_execution_enabled"] is True, "native owned-entry qualification disabled")
    build = a.build.resolve(strict=True)
    built = C.decode(inputs.bind(build / "result.json"))
    C.need(built["status"] == "PASS_OPTIMIZER_TYPED3924_TWO_COLD_AND_OWNED_ENTRY_PREPARATION"
           and built["candidate_source"] == spec["candidate_source"]
           and built["private_probe"]["actual_relocations"] == 32646
           and built["private_probe"]["source"] == {"bytes": spec["owners_probe"]["bytes"],
                                                     "sha256": spec["owners_probe"]["sha256"]},
           "new64-object original-probe build, no old image qualification")
    binary, probe = build / "cold/a/heptatorch", build / "entry-probe"
    inputs.bind(binary, built["image"])
    inputs.bind(probe, built["private_probe"]["image"])
    R = inputs.module(HERE / "run.py", spec["local_inputs"]["run.py"], "state_copy_original_run")
    O = inputs.module(HERE / "observer.py", spec["local_inputs"]["observer.py"], "state_copy_probe_observer")
    O.initialize(inputs, spec)
    owner = spec["dependencies"]["owner_client"]
    inputs.bind(C.relative(C.ROOT, owner["path"]), owner)
    pin = spec["dependencies"]["wire"]
    wire = inputs.module(C.relative(C.ROOT, pin["path"]), pin, "state_copy_probe_wire")
    out = a.output.absolute()
    C.need(out.resolve() == out and not out.exists(), "fresh private owned-entry report")
    out.mkdir(parents=True)
    report = {"schema": "heptatorch.state-copy60200.owned-entry.v1", "status": "FAIL",
              "probe": built["private_probe"]["image"], "processes": [], "sessions": [],
              "actual_original_Owner_input": True, "foreign_pointer_imported": False,
              "qualification_only_one_word_faults": True}
    active = None

    def run(state, commands, capacity, label):
        request = wire.packet(commands)
        raw = struct.pack("<4Q", len(state), len(request), capacity, 0) + state + request
        C.need(len(raw) <= 33554432 and capacity <= 96 and len(state) <= 16777216,
               "original bounded owned-entry request and no entropy for Tensor commands")
        directory = out / "processes" / label
        directory.mkdir(parents=True, exist_ok=False)
        C.write_bytes(directory / "input.bin", raw)
        stdout = stderr = b""
        row = {"label": label, "input": C.identity(raw), "capacity": capacity,
               "tool": built["private_probe"]["image"], "argv": [str(probe)],
               "deadline_seconds": 120, "started": False, "stdout_EOF": False,
               "stderr_EOF": False, "exit_code": None}
        started = time.monotonic()
        try:
            process = subprocess.run([str(probe)], input=raw, capture_output=True,
                                     env={"PATH": ""}, cwd=out, timeout=120, check=False)
            stdout, stderr = process.stdout, process.stderr
            row.update(started=True, exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
            C.need(process.returncode == 0 and not stderr and len(stdout) >= 24,
                   "actual original owned-entry child returned cleanly")
            returned, size, got_capacity = struct.unpack_from("<3Q", stdout)
            C.need(got_capacity == capacity and returned <= capacity
                   and size <= 16777216 and len(stdout) == 24 + capacity + size,
                   "complete original response and returned owned-buffer extent")
            return returned, stdout[24:24 + capacity], stdout[24 + capacity:]
        except subprocess.TimeoutExpired as error:
            stdout, stderr = error.stdout or b"", error.stderr or b""
            row.update(started=True, timed_out=True, error=traceback.format_exc())
            raise
        except BaseException:
            row["error"] = traceback.format_exc()
            raise
        finally:
            C.write_bytes(directory / "stdout.bin", stdout)
            C.write_bytes(directory / "stderr.bin", stderr)
            row.update(stdout=C.identity(stdout), stderr=C.identity(stderr),
                       elapsed_seconds=time.monotonic() - started)
            report["processes"].append(row)
            C.write(directory / "terminal.json", row)

    try:
        for empty in (False, True):
            label = "empty" if empty else "two-words"
            active = R.Run(binary, out / "sessions" / label, wire, O, spec["native_address_limit"])
            shape = [0] if empty else [2]
            words = "" if empty else "0000803f00000080"
            destination = active.create({"dtype": 0, "shape": shape, "strides": [1], "offset": 0,
                "storage_elements": 0 if empty else 2, "physical_hex": "00" * (0 if empty else 8),
                "requires_grad": True}, "destination")
            source = active.create({"dtype": 0, "shape": shape, "strides": [1], "offset": 0,
                "storage_elements": 0 if empty else 2, "physical_hex": words,
                "requires_grad": False}, "source")
            before = active.owner("genuine-before")
            memory = O.Memory(before["bytes"])
            tensor = memory.tensor(destination)
            command = (60200, 1, 1, destination, source, 1, 0, 0)
            R.mutate(active, destination, source, bytes.fromhex(words), "ordinary-success")
            expected = active.owner("genuine-after")
            for cap in (0, 31, 32, 63):
                n, response, after = run(before["bytes"], [command], cap, label + "-capacity-" + str(cap))
                C.need(after == before["bytes"], "whole Owner preserved when output is too small")
                if cap < 32:
                    C.need(n == 0 and response == bytes(cap), "original no-header capacity refusal")
                else:
                    C.need(n == 32 and wire.parse(response[:n]) == (3, []),
                           "original complete allocation/capacity error3")
            n, response, after = run(before["bytes"], [command], 64, label + "-capacity-64")
            status, rows = wire.parse(response[:n])
            C.need(n == 64 and status == 0 and len(rows) == 1 and rows[0]["opcode"] == 60200
                   and rows[0]["value"] == destination and not rows[0]["payload"]
                   and after == expected["bytes"], "private owned-entry and persistent session agree byte-for-byte")
            n, response, after = run(before["bytes"], [command, (999,)], 96, label + "-late-error")
            C.need(n == 32 and wire.parse(response[:n]) == (4, []) and after == before["bytes"],
                   "later original error rolls back all earlier data and Version changes")
            damaged = bytearray(before["bytes"])
            at = O.base.BASE + 128 + (2 * memory.slots + (tensor["version_handle"] & 0xffffff) - 1) * 64 + 16
            C.need(struct.unpack_from("<Q", damaged, at)[0] == tensor["version"], "exact observed Version word")
            struct.pack_into("<Q", damaged, at, (1 << 64) - 1)
            damaged = bytes(damaged)
            for suffix, cmd in (("overflow", command),
                                ("self-overflow", (60200, 1, 1, destination, destination, 1, 0, 0))):
                n, response, after = run(damaged, [cmd], 64, label + "-" + suffix)
                C.need(n == 32 and wire.parse(response[:n]) == (8, []) and after == damaged,
                       "Version overflow refuses before any data or metadata write, including empty/self")
            if not empty:
                damaged = bytearray(before["bytes"])
                index = tensor["node"]
                page = memory.q(4096 + (index >> 8) * 8)
                descriptor = memory.start + (page & ((1 << 63) - 1)) + (index & 255) * 672
                C.need(tuple(struct.unpack_from("<84Q", damaged, descriptor)) == tuple(tensor["descriptor_words"]),
                       "complete actual descriptor before one qualification-only stride fault")
                struct.pack_into("<Q", damaged, descriptor + 16 * 8, (1 << 64) - 1)
                damaged = bytes(damaged)
                n, response, after = run(damaged, [command], 64, "complete-address-precheck-refusal")
                C.need(n == 32 and wire.parse(response[:n]) == (9, []) and after == damaged,
                       "checked affine address arithmetic refuses before any write")
            report["sessions"].append(active.finish())
            active = None
        C.need(len(report["processes"]) == 17 and len(report["sessions"]) == 2,
               "all17 actual capacity/overflow/rollback/bounds processes")
        report.update(status="PASS_STATE_COPY_ORIGINAL_OWNED_ENTRY17_ONLY",
                      complete_inputs_after=inputs.recheck(), native_executed=True)
    except BaseException:
        report["error"] = traceback.format_exc()
        if active is not None:
            active.failure()
        raise
    finally:
        report["complete_inputs"] = inputs.rows
        C.write(out / "report.json", report)
    print(json.dumps({"status": report["status"], "native_processes": 17}, sort_keys=True))


if __name__ == "__main__":
    main()
