"""Separate original Owner+probe compilation and both same64 ELF/stack closures; no probe application execution."""
import collections
import hashlib
import os
from pathlib import Path
import struct
import subprocess
import sys
import time
import traceback
import types
HERE = Path(__file__).resolve().parent
_raw = (HERE / "common.py").read_bytes()
EXPECTED_COMMON = "54f3849ccdd8899cc50a1c168f9e6a45c3819dfa94d135cf751e3ab075022445"
if hashlib.sha256(_raw).hexdigest() != EXPECTED_COMMON:
    raise ValueError("whole candidate common")
N = types.ModuleType("cumsum_ad_probe_common")
N.__file__ = str(HERE / "common.py")
exec(compile(_raw, N.__file__, "exec", dont_inherit=True, optimize=0), N.__dict__)
N.need((HERE / "common.py").read_bytes() == _raw, "common full import readback")


class OriginalNativeAdapter:
    need = staticmethod(N.need)
    identity = staticmethod(N.identity)
    regular = staticmethod(N.read)
    write = staticmethod(N.save)

    @staticmethod
    def write_bytes(path, raw, mode=0o600):
        N.write_new(path, raw)
        Path(path).chmod(mode)
        value, fact = N.read(path, N.identity(raw))
        N.need(value == raw and fact["mode"] == mode, "whole new immutable probe output and mode")


C = OriginalNativeAdapter
def native(label, tool, raw, root, rows, maximum, input_limit, output_mode=0o600):
    C.need(type(raw) is bytes and len(raw) <= input_limit, "complete bounded native preparation request")
    directory = root / "processes" / label
    directory.mkdir(parents=True, exist_ok=False)
    executable, executable_fact = C.regular(tool)
    C.write_bytes(directory / "input.bin", raw)
    row = {
        "label": label, "argv": [str(tool)], "cwd": str(root), "environment": {"PATH": ""},
        "shell": False, "tool": C.identity(executable), "input": C.identity(raw),
        "deadline_seconds": 120, "started": False, "stdout_EOF": False, "stderr_EOF": False,
        "timed_out": False, "exit_code": None, "error": None,
    }
    rows.append(row)
    C.write(directory / "request.json", row)
    process, stdout, stderr = None, b"", b""
    started = time.monotonic()
    try:
        process = subprocess.Popen([str(tool)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, cwd=str(root), env={"PATH": ""},
                                   shell=False)
        row.update(started=True, pid=process.pid)
        birth = (Path("/proc") / str(process.pid) / "stat").read_bytes()
        fields = birth[birth.rfind(b")") + 2:].split()
        C.need(int(birth.split(b" ", 1)[0]) == process.pid and int(fields[1]) == os.getpid(),
               "actual child process birth and parent")
        C.write_bytes(directory / "birth.proc-stat.bin", birth)
        row.update(birth=C.identity(birth), start_ticks=int(fields[19]), parent_pid=os.getpid())
        proc_exe = (Path("/proc") / str(process.pid) / "exe").read_bytes()
        C.need(proc_exe == executable, "whole actual kernel-selected executable")
        C.write_bytes(directory / "actual-exe.bin", proc_exe)
        row["actual_proc_exe"] = C.identity(proc_exe)
        stdout, stderr = process.communicate(raw, timeout=120)
        row.update(exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
        C.need(process.returncode == 0 and stderr == b"" and stdout[:6] == b"\x7fELF\x02\x01"
               and len(stdout) <= maximum, "successful complete bounded native preparation")
        C.need(C.regular(tool) == (executable, executable_fact)
               and C.regular(directory / "input.bin")[0] == raw,
               "whole actual tool and request unchanged")
        return stdout
    except BaseException:
        row["error"] = traceback.format_exc()
        if isinstance(sys.exc_info()[1], subprocess.TimeoutExpired):
            row["timed_out"] = True
        if process is not None and not row["stdout_EOF"]:
            try:
                if process.poll() is None:
                    process.kill()
                stdout, stderr = process.communicate(timeout=30)
                row.update(exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True,
                           forced_cleanup=True)
            except BaseException:
                row["cleanup_error"] = traceback.format_exc()
        raise
    finally:
        C.write_bytes(directory / "stdout.bin", stdout, output_mode)
        C.write_bytes(directory / "stderr.bin", stderr)
        row.update(stdout=C.identity(stdout), stderr=C.identity(stderr),
                   elapsed_seconds=time.monotonic() - started)
        C.write(directory / "terminal.json", row)



def original_variant(inputs, base, contract, model, source):
    builder, _, _, _ = source.original_builder(inputs, base, contract)
    composer = inputs.module(HERE / "basis/probe-compose.py", "cumsum_ad_original_probe_composer",
                             contract["local_inputs"]["basis/probe-compose.py"])
    _, _, units, _ = source.reconstruct(inputs, contract)
    probe = inputs.read(HERE / "basis/probe.hepta", contract["local_inputs"]["basis/probe.hepta"])
    joint, parsed, ledger = composer.compose_sources(builder, units["owners"], probe, N)
    composer.check_inverse(joint, ledger, N)
    N.need(joint == inputs.read(HERE / "basis/joint.hepta", contract["local_inputs"]["basis/joint.hepta"]),
           "whole original Owner10 and probe1 bytes exactly unchanged")
    records = []
    for row in model["unit_roster"]:
        raw = joint if row["name"] == "owners" else units[row["name"]]
        records.append(dict(name=row["name"], path=row["path"], raw=raw,
                            parsed=builder.parse_source(raw, unit=True)))
    facts = composer.check_global(builder, records, N, contract["source_packing_limits"], 32768)
    N.need(facts["total_native_defined_functions"] == 3941
           and facts["global_exports"] == 3924
           and facts["source_call_prediction"] ==
               dict(all_calls=43635, external_calls=32767, strict_limit=32768, actual_ELF_rows_received=False)
           and model["total_call_sites"] == 43627 and model["predicted_external_call_sites"] == 32760,
           "complete two populations; full +8 calls/+7 externals retained below strict original cap")
    return builder, records, joint, ledger, facts


def object_closure(inputs, base, contract, model, source, elf, native_root, joint_path, original_build):
    builder, records, joint, ledger, facts = original_variant(inputs, base, contract, model, source)
    stack = inputs.module(base / "tools/stack_budget/inspect_stack.py", "cumsum_ad_original_probe_stack",
                          contract["base_inputs"]["tools/stack_budget/inspect_stack.py"])
    views, objects, rows, external = [], [], [], 0
    N.need([row["name"] for row in original_build["units"]] == [row["name"] for row in records],
           "all64 original candidate object order")
    for ordinal, (record, built) in enumerate(zip(records, original_build["units"])):
        name, unit, raw = record["name"], record["parsed"], record["raw"]
        if ordinal == 63:
            N.need(name == "owners", "one final joint Owner object")
            object_path = joint_path
            obj = inputs.read(object_path)
        else:
            object_path = native_root / (name + ".o")
            obj = inputs.read(object_path, dict(bytes=built["object_bytes"], sha256=built["object_sha256"]))
            N.need(inputs.read(native_root / (name + ".hepta")) == raw, "whole reused original cold-unit SOURCE")
        counts = collections.Counter()
        for body in unit["definitions"].values():
            for target in builder.CALL.findall(body):
                callee = target.decode("ascii")
                if callee in unit["imports"]:
                    counts[callee] += 1
                else:
                    N.need(callee in unit["definitions"], "every complete local probe call")
        detail = elf.audit_object(obj, unit, counts)
        view = stack.inspect(raw, obj)
        N.need(view["source_sha256"] == N.identity(raw)["sha256"]
               and view["object_sha256"] == N.identity(obj)["sha256"],
               "actual full SOURCE/object machine-frame binding")
        rows.append(dict(ordinal=ordinal, name=name, path=str(object_path),
            source=N.identity(raw), object=N.identity(obj), original_cold_object=ordinal < 63,
            complete_ELF_relocations=detail, complete_machine_frame_inspection=view))
        views.append(view); objects.append(obj); external += detail["actual_relocation_count"]
    budget = stack.longest(views)
    N.need(len(objects) == 64 and external == 32767 < 32768
           and budget["maximum_path_bytes"] <= contract["limits"]["stack_path_bytes"]
           and budget["required_stack_bytes"] <= contract["limits"]["stack_bytes"]
           and budget["reserved_helper_and_startup_bytes"] == contract["limits"]["stack_reserve_bytes"],
           "same64 probe complete actual ELF rows and unchanged entire machine-stack budget")
    request = b"HIASTKR1" + struct.pack("<3Q", 64, 5, 0) + b"probe"
    request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    N.need(len(request) <= contract["limits"]["link_bytes"], "original full probe request limit")
    return dict(complete_composition=ledger, complete_variant_source_facts=facts,
                complete_variant_objects=rows, complete_stack=budget,
                actual_external_relocations=external, actual_all_calls=43635,
                request=N.identity(request)), request, joint


def process_readback(inputs, root, label, compiler, joint, obj):
    directory = root / "processes" / label
    request = N.decode(inputs.read(directory / "request.json"))
    row = N.decode(inputs.read(directory / "terminal.json"))
    executable, physical = N.read(compiler)
    N.need(request["label"] == row["label"] == label
           and request["argv"] == row["argv"] == [str(compiler)]
           and request["cwd"] == row["cwd"] == str(root)
           and request["environment"] == row["environment"] == {"PATH": ""}
           and request["shell"] is row["shell"] is False
           and request["tool"] == row["tool"] == N.identity(executable)
           and request["input"] == row["input"] == N.identity(joint)
           and request["deadline_seconds"] == row["deadline_seconds"] == 120
           and request["started"] is False and request["exit_code"] is None
           and row["started"] is True and row["exit_code"] == 0
           and row["stdout_EOF"] is True and row["stderr_EOF"] is True
           and row["timed_out"] is False and row["error"] is None
           and not row.get("forced_cleanup") and not row.get("cleanup_error"),
           "complete original native compile intent/return/deadline/EOF")
    N.need(inputs.read(directory / "input.bin", row["input"]) == joint
           and inputs.read(directory / "stdout.bin", row["stdout"]) == obj
           and inputs.read(directory / "stderr.bin", row["stderr"]) == b""
           and inputs.read(directory / "actual-exe.bin", row["actual_proc_exe"]) == executable,
           "whole actual process request, stdout, stderr and kernel-selected executable")
    birth = inputs.read(directory / "birth.proc-stat.bin", row["birth"])
    fields = birth[birth.rfind(b")") + 2:].split()
    N.need(int(birth.split(b" ", 1)[0]) == row["pid"]
           and int(fields[1]) == row["parent_pid"] and int(fields[19]) == row["start_ticks"],
           "complete original child birth and process identity")
    N.need(N.read(compiler) == (executable, physical), "whole compiler unchanged")
    return row


def prepare(inputs, base, root, contract, model, source, elf, builds, native_roots):
    root.mkdir(parents=True, exist_ok=False)
    result = dict(schema="heptatorch.main3908.cumsum-autograd-f32.probe64-build-closure.v1",
        status="FAIL_PROBE64_ELF_STACK", source=N.SOURCE, sides={},
        additional_joint_compiler_children=0, original_main_compiler_linker_children=130,
        original_11_compile_ledger_changed=False, original_71_process_ledger_changed=False,
        probe_application_executed=False, Generator131_qualified=False, numeric_qualified=False)
    try:
        _, _, joint, _, _ = original_variant(inputs, base, contract, model, source)
        for side in ("a", "b"):
            directory = root / side
            directory.mkdir()
            N.write_new(directory / "owners_probe.hepta", joint)
            compiler = native_roots[side] / "toolchain/stack-module-compiler"
            inputs.read(compiler, contract["compiler"])
            rows = []
            obj = native("compile-owners-probe", compiler, joint, directory, rows,
                         contract["limits"]["object_bytes"], contract["limits"]["source_bytes"])
            N.write_new(directory / "owners_probe.o", obj)
            proof, request, _ = object_closure(inputs, base, contract, model, source, elf,
                native_roots[side], directory / "owners_probe.o", builds[side])
            N.write_new(directory / "probe64.request.bin", request)
            terminal = process_readback(inputs, directory, "compile-owners-probe", compiler, joint, obj)
            N.need(rows == [terminal], "entire same actual original compile result")
            result["sides"][side] = dict(complete_proof=proof, complete_compile=terminal,
                                         joint_object=N.identity(obj), request=N.identity(request))
            result["additional_joint_compiler_children"] += 1
            N.save(root / "result.json", result)
        N.need(inputs.read(root / "a/owners_probe.o") == inputs.read(root / "b/owners_probe.o"),
               "independently compiled complete same joint object")
        result.update(status="PASS_COMPLETE_TWO_PROBE64_ELF_STACK_CLOSURES_ONLY",
                      complete_input_custody=inputs.finish())
    except BaseException as error:
        result["failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        N.save(root / "failure.json", result["failure"])
        raise
    finally:
        N.save(root / "result.json", result)
    return result


def readback(inputs, base, root, contract, model, source, elf, builds, native_roots):
    raw = inputs.read(root / "result.json")
    report = N.decode(raw)
    N.need(report["schema"] == "heptatorch.main3908.cumsum-autograd-f32.probe64-build-closure.v1"
           and report["status"] == "PASS_COMPLETE_TWO_PROBE64_ELF_STACK_CLOSURES_ONLY"
           and report["source"] == N.SOURCE and set(report["sides"]) == {"a", "b"}
           and report["additional_joint_compiler_children"] == 2
           and report["original_main_compiler_linker_children"] == 130
           and all(report[key] is False for key in ("original_11_compile_ledger_changed",
               "original_71_process_ledger_changed", "probe_application_executed", "Generator131_qualified", "numeric_qualified")),
           "separate current two-probe-object closure, never inherited Generator numeric qualification")
    for side in ("a", "b"):
        directory = root / side
        proof, request, joint = object_closure(inputs, base, contract, model, source, elf,
            native_roots[side], directory / "owners_probe.o", builds[side])
        obj = inputs.read(directory / "owners_probe.o", report["sides"][side]["joint_object"])
        terminal = process_readback(inputs, directory, "compile-owners-probe",
            native_roots[side] / "toolchain/stack-module-compiler", joint, obj)
        N.need(N.canonical(proof) == N.canonical(report["sides"][side]["complete_proof"])
               and terminal == report["sides"][side]["complete_compile"]
               and inputs.read(directory / "probe64.request.bin", report["sides"][side]["request"]) == request
               and inputs.read(directory / "owners_probe.hepta") == joint, "whole probe side source/ELF/stack/process equality")
    for path, expected in report["complete_input_custody"].items():
        _, fact = N.read(path, {key:expected[key] for key in ("bytes","sha256")})
        N.need(fact == expected, "whole original probe-input physical custody")
    N.need(inputs.read(root / "a/owners_probe.o") == inputs.read(root / "b/owners_probe.o")
           and inputs.read(root / "result.json") == raw, "all complete probe products unchanged")
    return report
