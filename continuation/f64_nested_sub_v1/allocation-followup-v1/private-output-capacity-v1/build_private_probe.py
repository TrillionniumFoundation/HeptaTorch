#!/usr/bin/env python3
"""Build a private-only launcher and exercise newly compiled serialization controls.

No recovered executable is accepted. The optional project relink consumes a
separate newly built project directory; it does not execute that entry probe.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import stat
import struct
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
MIB = 1048576
MAX_OWNER = 16777216
CAPACITY = 64
HEADER = 24
OUTPUT = MAX_OWNER + HEADER + CAPACITY
HIGH_AS = 536870912
MAX_PROCESSES = 48
PROCESS_SECONDS = 120
TOTAL_SECONDS = 600
HELPER = dict(blob_sha="54794b2d89a8c347c269ca129ab26ea558238239", bytes=15258,
              sha256="547022ca9a7ada935f0a92335b75e34bcc7f9ed5f424fdaece5c1823ad34e40a")
REFERENCE = dict(blob_sha="8dd0391fe7b5c37eb505a269f811f9ba130b54ab", bytes=284515,
                 sha256="e822bff94e5ea46d1e8ca5a7bd46c1f42b1b91300d53774c308a937c75a1f900")
PRIVATE = dict(blob_sha="6c94191e1cc1cb69e90273c7029d5a328cacb6df", bytes=284515,
               sha256="a19e2aa2f90127409c70ad7bdc501d7d3f67d898ea9d0f2ebcac2437791b2ba8")
COMPILER = dict(bytes=729088, sha256="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
GENERIC = dict(bytes=421888, sha256="083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def short_identity(raw):
    whole = identity(raw)
    return {key: whole[key] for key in ("bytes", "sha256")}


def write_json(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def export(raw):
    first, rest = raw.split(b"\n", 1)
    need(b"exports(" not in raw, "complete source has no existing exports")
    return first + b"\nexports(f0)\n" + rest


class Evidence:
    def __init__(self, output):
        self.output = output
        self.inputs = {}
        self.rows = []
        self.started = time.monotonic()

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path, "canonical non-symlink input")
        before = path.stat()
        need(stat.S_ISREG(before.st_mode), "regular complete input")
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, key) == getattr(after, key) for key in fields), "stable complete input")
        actual = identity(raw)
        need(expected is None or all(actual[key] == value for key, value in expected.items()),
             "fixed complete input identity: " + str(path))
        need(self.inputs.setdefault(str(path), actual) == actual, "repeated input unchanged")
        return raw

    def recheck(self):
        for path, expected in list(self.inputs.items()):
            self.bind(path, expected)
        return dict(self.inputs)

    def native(self, label, tool, raw, *, expected_exit=0, stdout_limit=33554432):
        remaining = TOTAL_SECONDS - (time.monotonic() - self.started)
        need(remaining > 0 and len(self.rows) < MAX_PROCESSES, "unchanged finite process/time budget")
        need(type(raw) is bytes and len(raw) <= 33554432, "bounded complete tool input")
        directory = self.output / "processes" / label
        directory.mkdir(parents=True, exist_ok=False)
        tool_raw = self.bind(tool)
        (directory / "input.bin").write_bytes(raw)
        row = dict(label=label, argv=[str(tool)], environment={"PATH": ""},
                   tool=identity(tool_raw), input=identity(raw), expected_exit=expected_exit,
                   limit_bytes=HIGH_AS, limit_applied_before_exec=False,
                   deadline_seconds=min(PROCESS_SECONDS, remaining), started=False,
                   stdout_EOF=False, stderr_EOF=False, exit_code=None,
                   timed_out=False, forced_cleanup=False)
        self.rows.append(row)
        write_json(directory / "request.json", row)
        child, stdout, stderr = None, b"", b""
        began = time.monotonic()

        def limits():
            resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
            resource.setrlimit(resource.RLIMIT_AS, (HIGH_AS, HIGH_AS))

        try:
            child = subprocess.Popen([str(tool)], stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=self.output,
                env={"PATH": ""}, close_fds=True, preexec_fn=limits)
            row.update(started=True, pid=child.pid, limit_applied_before_exec=True)
            stdout, stderr = child.communicate(raw, timeout=row["deadline_seconds"])
            row.update(exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True)
            need(child.returncode == expected_exit and stderr == b"",
                 "actual expected native terminal and empty stderr: " + label)
            need(len(stdout) <= stdout_limit, "bounded complete native stdout")
            need(self.bind(tool) == tool_raw and (directory / "input.bin").read_bytes() == raw,
                 "complete original tool and input unchanged")
            return stdout, row
        except subprocess.TimeoutExpired:
            row["timed_out"] = True
            raise
        except BaseException:
            row["error"] = traceback.format_exc()
            raise
        finally:
            if child is not None and child.poll() is None:
                child.kill()
                stdout, stderr = child.communicate()
                row.update(exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True, forced_cleanup=True)
            (directory / "stdout.bin").write_bytes(stdout)
            (directory / "stderr.bin").write_bytes(stderr)
            row.update(stdout=identity(stdout), stderr=identity(stderr),
                       elapsed_seconds=time.monotonic() - began)
            write_json(directory / "terminal.json", row)


def request(magic, entry, objects):
    need(magic in (b"HIASTKL1", b"HIASTKR1") and 0 < len(objects) <= 64, "original bounded link request")
    entry = entry.encode("ascii")
    raw = magic + struct.pack("<3Q", len(objects), len(entry), 0) + entry
    return raw + b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)


def executable(path, raw):
    need(raw[:6] == b"\x7fELF\x02\x01" and len(raw) <= 16777216, "whole bounded newly built ELF")
    path.write_bytes(raw)
    path.chmod(0o500)
    return path


def prefix_binding(image, prefix):
    need(len(prefix) == 674 and image[:6] == b"\x7fELF\x02\x01", "complete source-derived prefix and ELF")
    expected = bytearray(prefix)
    struct.pack_into("<Q", expected, 96, len(image))
    struct.pack_into("<Q", expected, 104, len(image))
    expected[478:482] = image[478:482]
    need(image[:674] == expected, "whole launcher matches source constructor with only ordinary link fields")
    target = 482 + struct.unpack_from("<i", image, 478)[0]
    need(4096 <= target < len(image), "entry call target inside newly linked code")
    return dict(prefix=identity(prefix), native_prefix=identity(image[:674]),
                call_hole=478, call_target_file_offset=target,
                all_other_prefix_bytes_equal=True)


def control_source(owner_bytes):
    need(0 < owner_bytes <= MAX_OWNER, "positive control remains within declared Owner maximum")
    header = struct.pack("<3Q", CAPACITY, owner_bytes, CAPACITY)
    lines = [
        "hia-asm.v1 hepta.hia.program.v8 private_serialization_capacity_control",
        "exports(probe)",
        "fn probe(s:readbuf,o:mutbuf,w:mutbuf) -> (u32) effects(alloc,read,write,trap) entry(b0)",
        "block b0(s:readbuf,o:mutbuf,w:mutbuf)",
        '  zero:usize = const() {"value":0}',
        '  owner_size:usize = const() {"value":%d}' % owner_bytes,
        '  last:usize = const() {"value":%d}' % (owner_bytes - 1),
        '  payload:usize = const() {"value":88}',
        '  reply_start:usize = const() {"value":24}',
        '  reply_size:usize = const() {"value":64}',
        '  owner_mark:u8 = const() {"value":167}',
        '  first_mark:u8 = const() {"value":92}',
        '  last_mark:u8 = const() {"value":211}',
        '  reply_mark:u8 = const() {"value":82}',
        "  owned:buffer = buffer.new(owner_size)",
        "  target:mutbuf = borrow.mut(owned)",
        "  _ = buffer.fill(target,owner_mark)",
        "  _ = buffer.store(target,zero,first_mark)",
        "  _ = buffer.store(target,last,last_mark)",
        "  _ = loan.end(target)",
        "  state:readbuf = borrow.read(owned)",
        "  _ = buffer.fill_range(o,reply_start,reply_size,reply_mark)",
    ]
    for index, value in enumerate(header):
        lines.extend([
            '  h%d:usize = const() {"value":%d}' % (index, index),
            '  b%d:u8 = const() {"value":%d}' % (index, value),
            "  _ = buffer.store(o,h%d,b%d)" % (index, index),
        ])
    lines.extend([
        "  _ = buffer.copy_range(o,state,payload,zero,owner_size)",
        "  _ = loan.end(state)",
        "  _ = owner.drop(owned)",
        '  result:u32 = const() {"value":%d}' % (HEADER + CAPACITY + owner_bytes),
        "  ret(result)",
        "end",
        "",
    ])
    return "\n".join(lines).encode("ascii")


def expected_output(owner_bytes):
    owner = bytearray(b"\xa7" * owner_bytes)
    owner[0], owner[-1] = 92, 211
    return struct.pack("<3Q", CAPACITY, owner_bytes, CAPACITY) + b"R" * CAPACITY + bytes(owner)


def relink_project(evidence, project, private_linker, original_prefix, private_prefix, output):
    original_report_raw = evidence.bind(project / "result.json")
    built = json.loads(original_report_raw)
    need(built["status"] == "PASS_NESTED_SUB_TWO_COLD_AND_ORIGINAL_OWNER_PREPARATION"
         and built["original_production_owners_unchanged"] is True
         and built["native_application_executed"] is False
         and built["private_probe"]["actual_relocations"] == 31789
         and len(built["cold"]) == 2, "complete newly built original project preparation")
    sides = []
    for index, side in enumerate(("a", "b")):
        audit = built["cold"][index]
        need(len(audit["complete_objects"]) == 64 and audit["image"] == built["image"],
             "complete original 64-object side")
        evidence.bind(project / "cold" / side / "heptatorch", built["image"])
        objects = []
        for ordinal, row in enumerate(audit["complete_objects"]):
            need(row["ordinal"] == ordinal and "/" not in row["name"], "original ordered object identity")
            objects.append(evidence.bind(project / "cold" / side / (row["name"] + ".o"), row["object"]))
        sides.append(objects)
    need(sides[0] == sides[1], "two newly built original object populations equal")
    joint = evidence.bind(project / "owners_probe.o", built["private_probe"]["object"])
    objects = sides[0][:-1] + [joint]
    old_probe = evidence.bind(project / "entry-probe", built["private_probe"]["image"])
    prefix_binding(old_probe, original_prefix)
    native, row = evidence.native("17-link-new-project-private-probe", private_linker,
                                  request(b"HIASTKR1", "probe", objects), stdout_limit=16777216)
    binding = prefix_binding(native, private_prefix)
    need(len(native) == len(old_probe) and native[674:] == old_probe[674:],
         "complete original newly built project ELF body remains byte identical")
    executable(output / "entry-probe", native)
    return dict(original_build_report=identity(original_report_raw),
                candidate_source=built["candidate_source"], original_project_image=built["image"],
                original_private_probe=identity(old_probe), private_probe=identity(native),
                original_probe_source=built["private_probe"]["source"],
                original_joint_object=identity(joint),
                complete_objects=[identity(obj) for obj in objects],
                actual_relocations=31789, original_stack=built["private_probe"]["stack"],
                full_unchanged_ELF_body=identity(native[674:]), prefix_binding=binding,
                native_link_process=row["label"], original_project_admission_still_required=True,
                project_entry_executed=False, actual_allocation3_qualified=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    for name in ("prepared", "compiler", "bootstrap-linker", "runtime-linker", "runtime-tool-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--project-build", type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "run with CPython3.12 -I -S -B and assertions enabled")
    need(os.sysconf("SC_PAGE_SIZE") == 4096, "unchanged 4096-byte page")
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh canonical new-source build")
    output.mkdir(parents=True)
    evidence = Evidence(output)
    report = dict(schema="heptatorch.f64.nested-sub.private-output.actual-build.v1",
                  status="FAIL_PRIVATE_OUTPUT_BUILD_UNCLOSED", processes=evidence.rows,
                  limits=dict(high_address_bytes=HIGH_AS, max_processes=MAX_PROCESSES,
                              process_seconds=PROCESS_SECONDS, total_seconds=TOTAL_SECONDS,
                              max_owner_bytes=MAX_OWNER, response_capacity=CAPACITY,
                              input_bytes=MIB, workspace_bytes=MIB, stack_bytes=8 * MIB,
                              serialization_output_bytes=OUTPUT),
                  generic_production_linker_changed=False, production_owner_changed=False,
                  numerical_or_whole_owner_predicates_changed=False,
                  actual_Torch=False, actual_allocation3_qualified=False,
                  recovered_executable_executed=False, error=None)
    try:
        evidence.bind(Path(__file__).resolve())
        evidence.bind(HERE / "prepare_private_probe.py", HELPER)
        reference = evidence.bind(HERE / "reference-runtime-linker.hepta", REFERENCE)
        private = evidence.bind(HERE / "private-runtime-linker.hepta", PRIVATE)
        prepared = args.prepared.resolve(strict=True)
        admission_raw = evidence.bind(prepared / "source-admission.json")
        admission = json.loads(admission_raw)
        need(admission["status"] == "PASS_SOURCE_ONLY_PRIVATE_SERIALIZATION_CAPACITY"
             and admission["program"] == HELPER and admission["reference_source"] == REFERENCE
             and admission["private_source"] == PRIVATE and admission["complete_source_inverse"] is True
             and admission["byte_identical_other_functions"] == 43
             and admission["original_constructor_reproduced"] is True
             and admission["explicit_constructor_source_verified"] is True
             and admission["source_inputs_unchanged"] is True
             and admission["native_execution_performed"] is False,
             "complete actual CPython source admission")
        private_source = evidence.bind(prepared / "runtime.hepta", admission["exported_private_source"])
        need(private_source == export(private), "complete export-only private HIA source")
        original_prefix = evidence.bind(prepared / "original-startup-prefix.bin", admission["original_prefix"])
        private_prefix = evidence.bind(prepared / "private-startup-prefix.bin", admission["private_prefix"])
        (output / "source-admission.json").write_bytes(admission_raw)
        (output / "original-startup-prefix.bin").write_bytes(original_prefix)
        (output / "private-startup-prefix.bin").write_bytes(private_prefix)
        (output / "runtime.hepta").write_bytes(private_source)
        compiler = args.compiler.resolve(strict=True)
        generic = args.runtime_linker.resolve(strict=True)
        bridge = args.bootstrap_linker.resolve(strict=True)
        evidence.bind(compiler, COMPILER)
        evidence.bind(generic, GENERIC)
        lineage_raw = evidence.bind(args.runtime_tool_report.resolve(strict=True))
        lineage = json.loads(lineage_raw)
        need(lineage["status"] == "PASS_LOCKED_NATIVE_RUNTIME_IMAGE16_BUILD"
             and lineage["native_identity_locked"] is True and lineage["native"] == GENERIC
             and lineage["original_runtime_reproduced"] is True
             and lineage["complete_inputs_unchanged"] is True
             and lineage["runtime_compilation_source"] == short_identity(export(reference))
             and len(lineage["processes"]) == 6, "unchanged locked generic runtime lineage")
        names = ["01-compile-original-runtime", "02-link-original-runtime", "03-compile-bootstrap",
                 "04-link-bootstrap", "05-compile-runtime-image16", "06-link-runtime-image16"]
        need([row["label"] for row in lineage["processes"]] == names,
             "complete original six-process runtime preparation")
        for row in lineage["processes"]:
            need(row["started"] is True and row["exit_code"] == 0
                 and row["stdout_EOF"] is True and row["stderr_EOF"] is True
                 and row["stderr"] == short_identity(b"") and not row.get("forced_cleanup", False),
                 "clean complete original runtime preparation terminal")
        bridge_raw = evidence.bind(bridge, lineage["processes"][3]["stdout"])
        need(lineage["processes"][5]["tool"] == short_identity(bridge_raw),
             "new private factory uses the same freshly built bootstrap bridge")
        python_paths = sorted(HERE.glob("*.py")) + [
            HERE.parent / "run_allocation.py", HERE.parent / "gate_allocation.py",
            HERE.parent / "run_source_controls.py"] + sorted(prepared.glob("*.py"))
        compiled_python = []
        for python_path in python_paths:
            complete_python = evidence.bind(python_path.resolve(strict=True))
            compile(complete_python, str(python_path), "exec", dont_inherit=True, optimize=0)
            compiled_python.append(dict(path=str(python_path.resolve(strict=True)),
                                        identity=identity(complete_python)))
        need(len(compiled_python) >= 7 and len(evidence.rows) == 0,
             "all package, follow-up, and generated Python compiled before any native child")
        report["complete_python_compile"] = dict(sources=compiled_python,
            native_process_count_at_compile=0, all_complete_sources_compiled=True)
        obj, unused = evidence.native("01-compile-private-runtime", compiler, private_source, stdout_limit=MIB)
        need(obj[:6] == b"\x7fELF\x02\x01", "new private runtime object ELF")
        (output / "private-runtime.o").write_bytes(obj)
        native, unused = evidence.native("02-link-private-runtime", bridge,
                                        request(b"HIASTKL1", "f0", [obj]), stdout_limit=16777216)
        private_linker = executable(output / "private-runtime-linker", native)
        report.update(source_admission=identity(admission_raw), generic_runtime_lineage=identity(lineage_raw),
                      private_source=PRIVATE, private_runtime=identity(native),
                      compiler=COMPILER, generic_runtime=GENERIC, bootstrap_bridge=identity(bridge_raw))
        controls = []
        retained_boundary = None
        cases = [("original-output-boundary", MIB - HEADER - CAPACITY),
                 ("original-output-boundary-plus-one", MIB - HEADER - CAPACITY + 1),
                 ("maximum-declared-owner", MAX_OWNER)]
        for ordinal, (name, owner_bytes) in enumerate(cases):
            directory = output / "controls" / name
            directory.mkdir(parents=True, exist_ok=False)
            source = control_source(owner_bytes)
            (directory / "control.hepta").write_bytes(source)
            obj, unused = evidence.native("%02d-compile-%s" % (3 + ordinal * 3, name),
                                           compiler, source, stdout_limit=MIB)
            need(obj[:6] == b"\x7fELF\x02\x01", "new capacity control object ELF")
            image, unused = evidence.native("%02d-link-private-%s" % (4 + ordinal * 3, name),
                private_linker, request(b"HIASTKR1", "probe", [obj]), stdout_limit=MIB)
            binding = prefix_binding(image, private_prefix)
            program = executable(directory / "private", image)
            stdout, terminal = evidence.native("%02d-run-private-%s" % (5 + ordinal * 3, name),
                                                program, b"", stdout_limit=OUTPUT)
            expected = expected_output(owner_bytes)
            need(stdout == expected, "complete newly built private serialization output: " + name)
            record = dict(name=name, owner_bytes=owner_bytes, source=identity(source), object=identity(obj),
                          private_image=identity(image), prefix_binding=binding,
                          expected_output=identity(expected), actual_output=identity(stdout),
                          complete_output_equal=True, terminal=terminal["label"],
                          synthetic_serialization_control=True, numerical_project_qualification=False)
            if ordinal < 2:
                old_image, unused = evidence.native("%02d-link-generic-%s" % (12 + ordinal * 2, name),
                    generic, request(b"HIASTKR1", "probe", [obj]), stdout_limit=MIB)
                old_binding = prefix_binding(old_image, original_prefix)
                old_program = executable(directory / "generic", old_image)
                old_stdout, old_terminal = evidence.native("%02d-run-generic-%s" % (13 + ordinal * 2, name),
                    old_program, b"", expected_exit=0 if ordinal == 0 else -4, stdout_limit=MIB)
                need(old_stdout == (expected if ordinal == 0 else b""),
                     "newly built default launcher exact capacity boundary")
                record.update(generic_image=identity(old_image), generic_binding=old_binding,
                              generic_terminal=old_terminal["label"],
                              generic_expected_exit=0 if ordinal == 0 else -4)
            controls.append(record)
            if ordinal == 0:
                retained_boundary = program
        stdout, terminal = evidence.native("16-unchanged-native-input-limit", retained_boundary,
                                             b"x" * (MIB + 1), expected_exit=3, stdout_limit=0)
        need(stdout == b"", "private constructor retains the original 1 MiB native input limit")
        report.update(controls=controls, input_limit_control=terminal["label"],
                      actual_capacity_controls=True, maximum_complete_output_bytes=OUTPUT)
        if args.project_build is not None:
            report["project_relink"] = relink_project(evidence, args.project_build.resolve(strict=True),
                private_linker, original_prefix, private_prefix, output)
        report["complete_inputs_after"] = evidence.recheck()
        need(time.monotonic() - evidence.started <= TOTAL_SECONDS and len(evidence.rows) <= MAX_PROCESSES,
             "complete finite control process/time budget")
        report["status"] = ("PASS_NEW_SOURCE_PRIVATE_CAPACITY_AND_PROJECT_RELINK"
                            if args.project_build is not None else "PASS_NEW_SOURCE_PRIVATE_CAPACITY_CONTROLS")
    except BaseException:
        report["error"] = traceback.format_exc()
        raise
    finally:
        report["complete_inputs"] = evidence.inputs
        report["processes"] = evidence.rows
        report["process_count"] = len(evidence.rows)
        report["elapsed_seconds"] = time.monotonic() - evidence.started
        write_json(output / "report.json", report)
    print(json.dumps(dict(status=report["status"], private_runtime=report["private_runtime"],
                         process_count=report["process_count"], actual_Torch=False,
                         actual_allocation3_qualified=False), sort_keys=True))


if __name__ == "__main__":
    main()
