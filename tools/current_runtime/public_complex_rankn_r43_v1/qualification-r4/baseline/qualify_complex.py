"""Qualify the original complex 32/64/16/72 populations on the cumulative image.

Only product/client/path bindings, the selected complex-only controller scope,
and the explicitly requested process enumerator change. Every original fixture,
observer, expected value and numerical-comparison logic remains byte-for-byte.
"""
import argparse
import base64
import concurrent.futures
import copy
import hashlib
import io
import json
import math
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import sys
import tarfile
import threading
import time
import traceback
import types
import lzma

COMMIT = "2ea3bf601860302c715c0cc765430c8aef217bee"
BASE = "tools/current_runtime/"
JOINT = "rankn_f64_complex_joint_r40_v1"
CONSTRUCT = "complex_rankn32_r40_v1"
INDEXES = {
    JOINT: ("INPUTS.json", 181538, "2302063c57cb7c191bc815fa73ecbceff1826baf17a0d33a578c0b6119cd98f0"),
    CONSTRUCT: ("INPUTS.json", 94029, "eeee90af48e6320a5f68f0f0f00df3f9fc7667fb6a8c748fd2d159c79fdad31f"),
    "complex_rankn_alias64_r40_v1": ("EVIDENCE_INPUTS.json", 17543, "6c46f6402ffce93c6724844c18d749f5b6aebc8bbc79d386e1c2f1e60a9aa700"),
    "complex_fill_capacity72_r40_v1": ("EVIDENCE_INPUTS.json", 12858, "febafb8ace050f056e0c0538937daf773457eb7c0613fa9bc3bd3bdcad7dfca3"),
}
ORIGINAL_LOST_PRODUCTS = {
    "image": {"bytes": 15028224, "sha256": "2412951832df749d22c238c6b97a71d81e60ed6c11d8d896dae5f95f83b023ea"},
    "runtime": {"bytes": 13104209, "sha256": "d74470e6a7f7213839935413eea7a3fd8d64b213e4b029195f957b040c977eee"},
    "manifest": {"bytes": 7992, "sha256": "946934cb95309c2c44eabeb3a22aee8fabc275bc672aaefff7ca5f7e3190048d"},
}
PRODUCTS = {"image":{"bytes":15155200,"sha256":"272ce54e345e89822bc65c7c3ce32d105e2325376cffaf3f02ca54adc4beef1f"},"runtime":{"bytes":13236523,"sha256":"412ac134590654d94146f7a7f6c908cb1ed5f1704ba0a5b54a723295b51c1c5b"},"manifest":{"bytes":8174,"sha256":"eb5a82a33daeda007ce5380044f0e7ad0c2d1cea239031e8108970f2fdda0490"}}
CLIENT_INDEX = {"bytes": 1786, "sha256": "0335573c6b8198f0ad2ae5c5d336ecdb7f57c5f984c6cc611b2fc2e165a005da"}
SUPERVISOR = {"bytes": 29904, "sha256": "6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39"}
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
          "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise RuntimeError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(raw):
    return {"bytes": len(raw), "sha256": sha(raw)}


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def unique(pairs):
    out = {}
    for key, value in pairs:
        need(key not in out, "duplicate JSON key")
        out[key] = value
    return out


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)


def direct(path):
    path = Path(path)
    need(path.is_absolute() and ".." not in path.parts, "absolute canonical path required")
    need(not any(p.is_symlink() for p in (path, *path.parents)), "symlinked path refused")
    return path


def relative(name):
    path = PurePosixPath(name)
    need(type(name) is str and name and not path.is_absolute()
         and path.as_posix() == name and ".." not in path.parts
         and "\\" not in name and "\0" not in name, "canonical relative path")
    return path


def physical(st):
    return {key: str(getattr(st, key)) for key in FIELDS}


def load_module(path, raw, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec"), result.__dict__)
    return result


class Qualification:
    def __init__(self, args):
        self.a = args
        self.repo, self.client, self.native, self.out = map(
            direct, (args.repository, args.client, args.native, args.output))
        need(self.repo.is_dir() and self.client.is_dir() and self.native.is_dir(),
             "existing repository, complete client module directory and cold-build directory")
        need(not self.out.exists() and self.out.parent.is_dir(), "fresh absent output")
        need(all(self.out != p and self.out not in p.parents and p not in self.out.parents
                 for p in (self.client, self.native)), "disjoint products and output")
        self.out.mkdir(mode=0o700)
        self.watch, self.retrievals = {}, {}
        self.lock = threading.Lock()
        self.phases, self.populations = [], []
        self.report = {
            "schema": "heptatorch.rankn-f64-complex-joint.qualification.r41.v1",
            "status": "RUNNING", "original_commit": COMMIT,
            "populations": self.populations, "phases": self.phases,
            "torch_executed": False, "full_pytorch_rewrite_complete": False,
            "original_f64_32_and_8_repeated": False,
            "native_recovery_generation": 'AI395 V31 v6 epoch-lifecycle cold candidate; unchanged original complex184 observers',
            "original_v19_image_reproduced": False,
            "original_lost_v19_products": ORIGINAL_LOST_PRODUCTS,
        }
        self.read(Path(__file__).absolute())
        self.write(self.out / "invocation.json", encoded({
            "argv": sys.argv, "cwd": os.getcwd(),
            "supervisor_children": args.supervisor_children,
            "native_products_expected": PRODUCTS, "client_index_expected": CLIENT_INDEX,
            "original_indexes": INDEXES, "automatic_retry": False}))

    def read(self, path, expected=None, watch=True):
        path = direct(path)
        with path.open("rb") as stream:
            before = os.fstat(stream.fileno())
            need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
                 "single regular input: " + str(path))
            raw = stream.read()
            after = os.fstat(stream.fileno())
        state = physical(after)
        need(physical(before) == state == physical(path.lstat()), "stable complete read")
        value = {"path": str(path), **pin(raw), "physical": state}
        if expected is not None:
            need(pin(raw) == {k: expected[k] for k in ("bytes", "sha256")},
                 "complete pinned input: " + str(path))
        if watch:
            with self.lock:
                need(str(path) not in self.watch or self.watch[str(path)] == value,
                     "previously accepted input changed")
                self.watch[str(path)] = value
        return raw, value

    def write(self, path, raw):
        path = direct(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            need(stream.write(raw) == len(raw), "complete exclusive write")
            stream.flush()
            os.fsync(stream.fileno())
        actual, record = self.read(path, watch=False)
        need(actual == raw, "complete output readback")
        return record

    def unchanged(self):
        for name, before in tuple(self.watch.items()):
            _, after = self.read(Path(name), before)
            need(after == before, "input bytes or nine physical fields changed: " + name)

    def original(self, namespace, name, expected):
        source = self.repo / BASE / namespace / relative(name)
        target = self.out / "originals" / namespace / relative(name)
        if source.is_file():
            raw, origin = self.read(source, expected)
            method = {"kind": "repository-file", "input": origin}
        else:
            git = Path("/usr/bin/git")
            need(git.is_file(), "missing original file and no absolute Git reader")
            argv = [str(git), "-C", str(self.repo), "show",
                    COMMIT + ":" + BASE + namespace + "/" + name]
            result = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    timeout=120, check=False)
            need(result.returncode == 0,
                 "fixed Git blob unavailable: " + name + ": "
                 + result.stderr.decode("utf-8", "replace")[:2000])
            raw = result.stdout
            need(pin(raw) == {k: expected[k] for k in ("bytes", "sha256")},
                 "fixed Git blob content mismatch: " + name)
            method = {"kind": "fixed-git-blob", "argv": argv, "exit_code": result.returncode,
                      "stderr": pin(result.stderr)}
        self.write(target, raw)
        self.read(target, expected)
        with self.lock:
            self.retrievals[BASE + namespace + "/" + name] = {
                "original_pin": pin(raw), "materialized": str(target), "retrieval": method}
        return raw

    def package(self, namespace):
        index_name, size, digest = INDEXES[namespace]
        raw = self.original(namespace, index_name, {"bytes": size, "sha256": digest})
        idx = parse(raw)
        entries = list(idx["files"].items())
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            futures = [pool.submit(self.original, namespace, name, expected)
                       for name, expected in entries]
            for future in futures:
                future.result()
        return self.out / "originals" / namespace, idx, raw

    def setup_products(self):
        index_path = Path(__file__).absolute().parent / "frontend-after-index.json"
        self.client_raw, _ = self.read(index_path, CLIENT_INDEX)
        self.modules = parse(self.client_raw)
        need(len(self.modules) == 14
             and {p.name for p in self.client.iterdir()} == set(self.modules),
             "complete exact fourteen-module client, without auxiliary imports")
        self.client_bytes = {}
        for name, expected in self.modules.items():
            self.client_bytes[name] = self.read(self.client / relative(name), expected)[0]
        self.products = {}
        for key, name in (("image", "heptatorch"), ("runtime", "runtime.hepta"),
                          ("manifest", "manifest.json")):
            self.products[key] = self.read(self.native / name, PRODUCTS[key])[1]
        need(os.access(self.native / "heptatorch", os.X_OK), "actual executable native image")
        build_raw, self.products["build"] = self.read(self.native / "build.json")
        self.build = parse(build_raw)
        b = self.build
        need(b["status"] == "PASS_NATIVE_BUILD_ONLY" and b["functions"] == 3983
             and len(b["units"]) == 43 and len(b["processes"]) == 44
             and b["objects_reused"] is False, "complete fresh cold compilation")
        need(b["native_bytes"] == PRODUCTS["image"]["bytes"]
             and b["native_sha256"] == PRODUCTS["image"]["sha256"]
             and b["source_sha256"] == PRODUCTS["runtime"]["sha256"]
             and b["manifest_sha256"] == PRODUCTS["manifest"]["sha256"],
             "cold report binds the actual complete native products")
        for name, expected in b["inputs"].items():
            self.read(Path(name), expected)
        self.report.update(image=dict(PRODUCTS["image"]), client=self.modules,
                           client_index=dict(CLIENT_INDEX), products=self.products)

    def setup_supervisor(self, joint):
        original_path = joint / "helpers/process_supervisor.py"
        original, _ = self.read(original_path, SUPERVISOR)
        self.adapter_path = self.repo / BASE / "rankn_f64_entry_r41_v1/proc_supervisor_adapter.py"
        self.adapter_record = None
        if self.a.supervisor_children == "proc-stat":
            adapter_raw, self.adapter_record = self.read(self.adapter_path)
            adapter = load_module(self.adapter_path, adapter_raw, "complex_explicit_proc_adapter")
            self.supervisor, metadata = adapter.prepare(original_path, original)
            controls = self.out / "supervisor-controls"
            adapter.qualify(self.supervisor, controls)
            control_raw, control_pin = self.read(controls / "report.json")
            need(parse(control_raw)["status"] == "PASS_EXPLICIT_PROC_STAT_ADAPTER_CONTROLS",
                 "all ten explicit process-enumeration controls")
            self.report["supervisor"] = {
                "selection": "proc-stat", "original": SUPERVISOR,
                "adapter": self.adapter_record, "metadata": metadata, "controls": control_pin}
        else:
            self.supervisor = load_module(original_path, original, "complex_native_supervisor")
            self.report["supervisor"] = {"selection": "native", "original": SUPERVISOR}

    def phase(self, label, argv, timeout):
        directory = self.out / "phases" / label
        directory.mkdir(parents=True)
        argv = [str(x) for x in argv]
        request = {"argv": argv, "cwd": str(self.out), "environment": {"PATH": ""},
                   "stdin_bytes": 0, "timeout_seconds": timeout, "automatic_retry": False}
        request_pin = self.write(directory / "request.json", encoded(request))
        begun = time.monotonic()
        receipt, error = {}, None
        cwd = Path.cwd()
        try:
            os.chdir(self.out)
            with (directory / "stdout").open("xb") as so, (directory / "stderr").open("xb") as se:
                try:
                    receipt = self.supervisor.supervise(argv, so, se, timeout)
                except BaseException as caught:
                    error = caught
                    receipt = {"status": "EXCEPTION", "error_type": type(caught).__name__,
                               "error": str(caught), "traceback": traceback.format_exc()}
        finally:
            os.chdir(cwd)
        receipt_pin = self.write(directory / "supervision.json", encoded(receipt))
        terminal = {
            "exit_code": receipt.get("exit_code"), "timed_out": receipt.get("timed_out"),
            "elapsed_seconds": time.monotonic() - begun,
            "entry_streams_closed": so.closed and se.closed,
            "all_owned_children_reaped": receipt.get("all_owned_children_reaped"),
            "all_child_stream_descriptors_closed": receipt.get("all_child_stream_descriptors_closed"),
            "supervision": receipt_pin,
            "stdout": self.read(directory / "stdout", watch=False)[1],
            "stderr": self.read(directory / "stderr", watch=False)[1],
            "automatic_retry": False,
        }
        terminal_pin = self.write(directory / "terminal.json", encoded(terminal))
        result = {"label": label, "request": request_pin, "terminal": terminal_pin,
                  "exit_code": receipt.get("exit_code")}
        self.phases.append(result)
        if error:
            raise error
        need(receipt.get("status") == "PASS" and receipt.get("exit_code") == 0
             and receipt.get("timed_out") is False
             and all(receipt.get(key) is True for key in (
                 "cleanup_complete", "all_owned_children_reaped", "supervisor_reaped",
                 "all_child_stream_descriptors_closed", "receipt_pipe_eof")),
             "actual supervised phase failed: " + label)
        return result

    def extract_evidence(self, namespace, wanted, destination):
        package, idx, _ = self.package(namespace)
        joined = b"".join(self.read(package / relative(name), idx["files"][name])[0]
                          for name in idx["archive"]["parts"])
        need(pin(joined) == idx["archive"]["encoded"], "complete encoded original archive")
        compressed = base64.b64decode(joined, validate=True)
        need(pin(compressed) == idx["archive"]["compressed"], "complete compressed original archive")
        limit = idx["archive"]["decoded"]["bytes"]
        need(type(limit) is int and 0 < limit <= 512 * 1024 * 1024, "original bounded tar")
        destination.mkdir(parents=True)
        seen, selected = {}, {}
        manifest_raw = None

        class HashedReader:
            def __init__(self, stream):
                self.stream, self.hash, self.count = stream, hashlib.sha256(), 0

            def read(self, size=-1):
                if size < 0:
                    size = 65536
                raw = self.stream.read(size)
                self.count += len(raw)
                need(self.count <= limit, "decoded original archive exceeded its fixed bound")
                self.hash.update(raw)
                return raw

        with lzma.LZMAFile(io.BytesIO(compressed)) as decoded:
            counted = HashedReader(decoded)
            with tarfile.open(fileobj=counted, mode="r|") as archive:
                for member in archive:
                    relative(member.name)
                    need(member.isfile() and not member.pax_headers and member.name not in seen,
                         "unique ordinary original archive member")
                    raw = archive.extractfile(member).read()
                    need(len(raw) == member.size, "complete archive member")
                    seen[member.name] = pin(raw)
                    if member.name == "MANIFEST.json":
                        manifest_raw = raw
                    if member.name in wanted:
                        need(pin(raw) == {k: wanted[member.name][k] for k in ("bytes", "sha256")},
                             "exact original selected reference member")
                        selected[member.name] = self.write(destination / relative(member.name), raw)
            while counted.read(65536):
                pass
        need({"bytes": counted.count, "sha256": counted.hash.hexdigest()}
             == idx["archive"]["decoded"], "complete original tar including trailing bytes")
        need(manifest_raw is not None and pin(manifest_raw) == idx["manifest"], "fixed original manifest")
        manifest = parse(manifest_raw)
        need(manifest["schema"] == idx["schema"].replace(".evidence-inputs.", ".evidence-members."),
             "original member schema")
        expected = dict(manifest["members"])
        need(len(expected) == idx["member_count"] and "MANIFEST.json" not in expected,
             "complete original member contract")
        expected["MANIFEST.json"] = idx["manifest"]
        need(seen == expected and set(selected) == set(wanted), "every original archive member verified")
        self.write(destination / "ORIGINAL_MANIFEST.json", manifest_raw)
        for name, expected in wanted.items():
            self.read(destination / relative(name), expected)
        result = {
            "status": "PASS_COMPLETE_ARCHIVE_AND_SELECTED_REFERENCES",
            "original_namespace": namespace, "original_index": INDEXES[namespace],
            "archive": idx["archive"], "original_manifest": idx["manifest"],
            "all_original_members_checked": len(seen),
            "all_original_member_bytes_and_hashes_verified": True,
            "selected_members": selected, "restored_programs_executed": False,
            "original_restore_entry_executed": False,
        }
        return self.write(destination / "extraction-report.json", encoded(result))

    def supervisor_bytes(self, original_path, original):
        need(pin(original) == SUPERVISOR, "fixed original owned-process implementation")
        if self.a.supervisor_children == "native":
            return original, []
        adapter_pin = {k: self.adapter_record[k] for k in ("bytes", "sha256")}
        suffix = (
            "\n# Explicit process-enumeration binding; complete original body remains above.\n"
            "import hashlib as _binding_hashlib\nimport types as _binding_types\n"
            "_binding_original_path = Path(" + repr(str(original_path)) + ")\n"
            "_binding_adapter_path = Path(" + repr(str(self.adapter_path)) + ")\n"
            "_binding_original = _binding_original_path.read_bytes()\n"
            "_binding_adapter = _binding_adapter_path.read_bytes()\n"
            "if (len(_binding_original), _binding_hashlib.sha256(_binding_original).hexdigest()) != "
            + repr((SUPERVISOR["bytes"], SUPERVISOR["sha256"])) + ":\n"
            "    raise RuntimeError('fixed original supervisor binding changed')\n"
            "if (len(_binding_adapter), _binding_hashlib.sha256(_binding_adapter).hexdigest()) != "
            + repr((adapter_pin["bytes"], adapter_pin["sha256"])) + ":\n"
            "    raise RuntimeError('explicit process adapter binding changed')\n"
            "_binding_module = _binding_types.ModuleType('complex_explicit_proc_stat_binding')\n"
            "_binding_module.__file__ = str(_binding_adapter_path)\n"
            "exec(compile(_binding_adapter, str(_binding_adapter_path), 'exec'), _binding_module.__dict__)\n"
            "_binding_supervisor, _binding_metadata = _binding_module.prepare(_binding_original_path, _binding_original)\n"
            "supervise = _binding_supervisor.supervise\n"
        ).encode()
        adapted = original + suffix
        need(adapted[:-len(suffix)] == original, "complete supervisor binding inverse")
        return adapted, [{"kind": "append-explicit-process-binding",
                          "original": pin(original), "executed": pin(adapted),
                          "suffix_base64": base64.b64encode(suffix).decode(),
                          "whole_original_bytes_inverse": True}]

    @staticmethod
    def transform(raw, changes):
        result = raw
        records = []
        for old, new, reason in changes:
            need(old and new and old != new and result.count(old) == 1,
                 "unique complete source binding: " + reason)
            need(new not in result, "new source binding was not already present: " + reason)
            result = result.replace(old, new, 1)
            records.append({"reason": reason, "old_base64": base64.b64encode(old).decode(),
                            "new_base64": base64.b64encode(new).decode()})
        inverse = result
        for old, new, reason in reversed(changes):
            need(inverse.count(new) == 1, "unique complete source inverse: " + reason)
            inverse = inverse.replace(new, old, 1)
        need(inverse == raw, "complete original source bytes recovered")
        return result, {"original": pin(raw), "executed": pin(result),
                        "changes": records, "whole_original_bytes_inverse": True}

    def source_binding(self, original_index):
        directory = self.out / "source-binding"
        outputs = {}
        names = set(original_index["source_outputs"])
        names.update("client/heptatorch/" + name for name in self.modules)
        unit_prefix = "/tools/current_runtime/source/units/"
        native_units = {path.split(unit_prefix, 1)[1] for path in self.build["inputs"]
                        if unit_prefix in path}
        need(len(native_units) == 43, "all actual forty-three cold native source units")
        names.update("tools/current_runtime/source/units/" + name for name in native_units)
        for name in sorted(names):
            relative(name)
            if name == "CLIENT_INPUTS.json":
                raw = self.client_raw
            elif name.startswith("client/heptatorch/"):
                raw = self.client_bytes[Path(name).name]
            else:
                matches = [(path, expected) for path, expected in self.build["inputs"].items()
                           if path.endswith("/" + name)]
                need(len(matches) == 1, "unique real cold-source binding: " + name)
                raw = self.read(Path(matches[0][0]), matches[0][1])[0]
            self.write(directory / relative(name), raw)
            outputs[name] = pin(raw)
        need(len(outputs) == 62, "complete forty-seven source/tool and fifteen client/index bindings")
        return directory, outputs

    def focused_source(self, raw):
        start = raw.index(b'    numeric=evidence/"numeric";')
        end = raw.index(b'    query={"output":str(out/"alias64"),', start)
        old_block = raw[start:end]
        kept = [line for line in old_block.splitlines(keepends=True)
                if line.startswith((b"    client=", b"    modules=",
                                    b"    c.unchanged();out.mkdir", b"    def phase("))]
        need(len(kept) == 4, "four unchanged complex controller setup lines")
        new_block = (b'    alias_evidence=evidence/"alias";fill_evidence=evidence/"fill72"\n'
                     + b"".join(kept))
        report_lines = [line for line in raw.splitlines(keepends=True)
                        if line.startswith(b'    report={"schema":')]
        need(len(report_lines) == 1, "unique original focused summary")
        old_report = report_lines[0]
        new_report = old_report.replace(b".focused.r40.v1", b".complex-focused.r41.v1")
        new_report = new_report.replace(
            b"PASS_ALL192_FOCUSED_CASES_ON_ONE_JOINT_IMAGE",
            b"PASS_ALL152_COMPLEX_FOCUSED_CASES_ON_ONE_CUMULATIVE_IMAGE")
        new_report = new_report.replace(
            b'"cases":192,"numeric32":32,"numeric32_lifetime":32,"multiview8":8,',
            b'"cases":152,')
        new_report = new_report.replace(b'"numeric_archived_fresh_full_streams":160,', b"")
        new_report = new_report.replace(b'"all_original_runners_observers_comparators_unchanged":True',
            b'"all_original_observers_comparators_and_runner_semantics_unchanged":True')
        need(b"numeric" not in new_report and b'"cases":152' in new_report,
             "complex-only counts; original F64 population is not executed again")
        return self.transform(raw, [
            (b'build["functions"]==3950', b'build["functions"]==3983',
             "exact cumulative cold-build function count; all original cold checks retained"),
            (b'len(build["units"])==42', b'len(build["units"])==43',
             "all actual forty-three source units retained"),
            (b'len(build["processes"])==43', b'len(build["processes"])==44',
             "all actual forty-three compiles and one link retained"),
            (old_block, new_block,
             "select the complete original alias64/fill16/fill72 branch; F6432/8 already have their own gate"),
            (b'"all13 paired modules"', b'"all14 paired modules"',
             "current complete public-module count label"),
            (old_report, new_report, "report only the complete selected 152 complex cases"),
            (b'"report":report_pin,"cases":192', b'"report":report_pin,"cases":152',
             "printed selected-population count"),
        ])

    def bind_joint(self, original, idx, index_raw):
        need(encoded(idx) == index_raw, "original index has its fixed canonical bytes")
        need(self.build["limits"] == idx["limits"], "all fourteen original native limits")
        source, source_outputs = self.source_binding(idx)
        bound = self.out / "bound-joint"
        transformed, proof = {}, {}
        focused = self.read(original / "run_focused.py", idx["files"]["run_focused.py"])[0]
        transformed["run_focused.py"], proof["run_focused.py"] = self.focused_source(focused)
        supervisor_raw = self.read(original / "helpers/process_supervisor.py", SUPERVISOR)[0]
        transformed["helpers/process_supervisor.py"], proof["helpers/process_supervisor.py"] = (
            self.supervisor_bytes(original / "helpers/process_supervisor.py", supervisor_raw))
        supervisor_record = {
            "path": str(bound / "helpers/process_supervisor.py"),
            **pin(transformed["helpers/process_supervisor.py"])}
        phase_raw = PHASE_SOURCE.replace("__SUPERVISOR_RECORD__", repr(supervisor_record)).encode()
        transformed["_phase_binding.py"] = phase_raw
        common = self.read(original / "public_common.py", idx["files"]["public_common.py"])[0]
        suffix = b"\n# Explicit complete owned-process supervision for every selected phase.\nfrom _phase_binding import phase\n"
        transformed["public_common.py"] = common + suffix
        need(transformed["public_common.py"][:-len(suffix)] == common, "whole public-common inverse")
        proof["public_common.py"] = {
            "original": pin(common), "executed": pin(transformed["public_common.py"]),
            "append_base64": base64.b64encode(suffix).decode(),
            "whole_original_bytes_inverse": True,
            "changed_behavior": "phase ownership and accurate stream-handle receipt; numerical code unchanged"}
        module_bindings = {
            "compare_frozen.py": [
                (b'len(build["processes"])==43', b'len(build["processes"])==44',
                 "all actual cold compilation and linking processes"),
                (b'"fresh forty-three native processes"', b'"fresh forty-four native processes"',
                 "exact actual cold-process count label")],
            "fixture/source/runner.py": [
                (b'len(profile["modules"])==13', b'len(profile["modules"])==14',
                 "complete current fourteen-module alias collector inventory"),
                (b'"complete 13 module pins"', b'"complete 14 module pins"',
                 "exact alias collector module count label")],
            "native_alias64.py": [(b'len(q["modules"])==13', b'len(q["modules"])==14',
                                  "complete current fourteen-module native input")],
            "run_fill16.py": [
                (b'len(build["units"])==42', b'len(build["units"])==43',
                 "complete current forty-three native units"),
                (b'len(build["processes"])==43', b'len(build["processes"])==44',
                 "complete current forty-three compiles and one link"),
                (b'"complete fresh42+1 image"', b'"complete fresh43+1 image"',
                 "exact cold-process count label"),
                (b'"original_runner_and_comparison_unchanged":True',
                 b'"original_observer_comparison_and_runner_semantics_unchanged":True',
                 "explicit metadata-only runner binding label")],
            "fill16/source/runner.py": [(b'len(profile["modules"])==13',
                                        b'len(profile["modules"])==14',
                                        "complete current fourteen-module native input")],
            "fill72/source/runner.py": [(b'len(profile["modules"])==13',
                                        b'len(profile["modules"])==14',
                                        "complete current fourteen-module native input")],
        }
        for name, changes in module_bindings.items():
            raw = self.read(original / name, idx["files"][name])[0]
            transformed[name], proof[name] = self.transform(raw, changes)
        for group in ("fixture", "fill16", "fill72"):
            name = group + "/FIXTURE_INPUTS.json"
            raw = self.read(original / name, idx["files"][name])[0]
            fixture_index = parse(raw)
            need(encoded(fixture_index) == raw, "canonical original fixture index")
            changed = copy.deepcopy(fixture_index)
            changed["files"]["source/runner.py"].update(pin(transformed[group + "/source/runner.py"]))
            inverse_fixture = copy.deepcopy(changed)
            inverse_fixture["files"]["source/runner.py"] = fixture_index["files"]["source/runner.py"]
            need(encoded(inverse_fixture) == raw, "whole original fixture-index byte inverse")
            transformed[name] = encoded(changed)
            proof[name] = {"original": pin(raw), "bound": pin(transformed[name]),
                           "fields_rebound": ["files.source/runner.py.bytes", "files.source/runner.py.sha256"],
                           "whole_original_bytes_inverse": True,
                           "plan_observer_reference_comparator_and_expected_unchanged": True}
        template_raw = self.read(original / "fill16-profile-template.json",
                                 idx["files"]["fill16-profile-template.json"])[0]
        template = parse(template_raw)
        need(encoded(template) == template_raw and template["modules"] == idx["modules"],
             "complete original fill16 profile template")
        rebound = copy.deepcopy(template)
        rebound["modules"] = self.modules
        rebound["fixture"].update(pin(transformed["fill16/FIXTURE_INPUTS.json"]))
        rebound["products"] = {
            key: {field: row[field] for field in ("path", "bytes", "sha256")}
            for key, row in self.products.items()}
        inverse = copy.deepcopy(rebound)
        for field in ("modules", "products", "fixture"):
            inverse[field] = template[field]
        need(encoded(inverse) == template_raw, "whole original fill16 template byte inverse")
        transformed["fill16-profile-template.json"] = encoded(rebound)
        proof["fill16-profile-template.json"] = {
            "original": pin(template_raw), "bound": pin(encoded(rebound)),
            "fields_rebound": ["modules", "products", "fixture"],
            "whole_original_bytes_inverse": True}
        rebound_index = copy.deepcopy(idx)
        rebound_index["products"] = copy.deepcopy(PRODUCTS)
        rebound_index["modules"] = self.modules
        rebound_index["source_outputs"] = source_outputs
        rebound_index["fixture_sha256"] = pin(transformed["fixture/FIXTURE_INPUTS.json"])["sha256"]
        rebound_index["fill16"]["fixture_sha256"] = pin(transformed["fill16/FIXTURE_INPUTS.json"])["sha256"]
        rebound_index["fill72"]["fixture_index"].update(pin(transformed["fill72/FIXTURE_INPUTS.json"]))
        for name, expected in idx["files"].items():
            raw = transformed.get(name)
            if raw is None:
                raw = self.read(original / relative(name), expected)[0]
            self.write(bound / relative(name), raw)
            rebound_index["files"][name] = pin(raw)
        self.write(bound / "_phase_binding.py", phase_raw)
        rebound_index["files"]["_phase_binding.py"] = pin(phase_raw)
        inverse_index = copy.deepcopy(rebound_index)
        for field in ("products", "modules", "source_outputs", "files", "fill16", "fill72", "fixture_sha256"):
            inverse_index[field] = idx[field]
        need(encoded(inverse_index) == index_raw, "complete original index byte inverse")
        bound_index_raw = encoded(rebound_index)
        bound_index_pin = self.write(bound / "INPUTS.json", bound_index_raw)
        proof["INPUTS.json"] = {
            "original": pin(index_raw), "bound": pin(bound_index_raw),
            "fields_rebound": ["products", "modules", "source_outputs", "files", "fill16", "fill72", "fixture_sha256"],
            "whole_original_bytes_inverse": True}
        immutable = [name for name in idx["files"]
                     if name.startswith(("fixture/", "fill16/", "fill72/"))
                     or name in ("native_alias64.py", "run_fill16.py", "compare_frozen.py",
                                 "comparison_core.py", "invoke_json.py")]
        immutable = [name for name in immutable if name not in transformed]
        for name in immutable:
            need(self.read(bound / name, idx["files"][name])[0]
                 == self.read(original / name, idx["files"][name])[0],
                 "unchanged whole original runner, observer, plan, reference or comparator")
        proof.update(
            schema="heptatorch.rankn-f64-complex-joint.bindings-inverse.r41.v1",
            original_commit=COMMIT,
            original_index=INDEXES[JOINT],
            immutable_executed_files={name: idx["files"][name] for name in immutable},
            original_observer_expected_and_numerical_policy_bytes_unchanged=True,
            selected_original_complex_cases=152, original_f64_32_and_8_repeated=False,
            explicit_supervisor_children=self.a.supervisor_children)
        proof_pin = self.write(self.out / "bindings-inverse.json", encoded(proof))
        self.report["bindings_inverse"] = proof_pin
        return bound, source, bound_index_pin["sha256"]

    def run_construct32(self, original_package, index):
        restored = self.out / "construct32-restored"
        digest = INDEXES[CONSTRUCT][2]
        python = [sys.executable, "-I", "-S", "-B"]
        self.phase("restore-original-complex32", python + [
            original_package / "restore.py", "--inputs-sha256", digest,
            "--output", restored], min(self.a.timeout, 900))
        for name, expected in index["restored_files"].items():
            self.read(restored / relative(name), expected)
        original_raw = self.read(restored / "candidate32-v1/input.json",
                                 index["restored_files"]["candidate32-v1/input.json"])[0]
        original = parse(original_raw)
        need(encoded(original) == original_raw, "whole original construction32 request")
        query = copy.deepcopy(original)
        query["output"] = str(self.out / "construct32")
        query["bindings"] = str(self.client)
        query["modules"] = self.modules
        query["products"] = self.products
        query["fixture"]["path"] = str(restored / "fixture/FIXTURE_INPUTS.json")
        query["checker"]["path"] = str(restored / "helpers/check.py")
        supervisor_original, _ = self.read(restored / "helpers/process_supervisor.py", SUPERVISOR)
        supervisor_bound, supervisor_inverse = self.supervisor_bytes(
            restored / "helpers/process_supervisor.py", supervisor_original)
        supervisor_pin = self.write(self.out / "construct32-supervisor.py", supervisor_bound)
        query["supervisor"] = {k: supervisor_pin[k] for k in ("path", "bytes", "sha256")}
        for name, row in query["original78_inputs"].items():
            row["path"] = str(restored / "original78" / relative(name))
        query["reference"]["case_results"]["path"] = str(restored / "reference-v1/case-results.jsonl")
        query["reference"]["report"]["path"] = str(restored / "reference-v1/report.json")
        driver_path = restored / "fixture/controller.py"
        driver, driver_pin = self.read(driver_path, index["restored_files"]["fixture/controller.py"])
        need(query["source"].encode() == driver, "complete original complex32 controller bytes")
        original_driver_pin = dict(driver_pin)
        fixture_path = restored / "fixture"
        fixture_raw = self.read(fixture_path / "FIXTURE_INPUTS.json",
                                index["restored_files"]["fixture/FIXTURE_INPUTS.json"])[0]
        fixture_index = parse(fixture_raw)
        need(encoded(fixture_index) == fixture_raw, "canonical complete original complex32 fixture index")
        rebound_fixture = copy.deepcopy(fixture_index)
        binding_root = self.out / "construct32-module-binding"
        changes = {
            "controller.py": [(b'len(inp["modules"])==13', b'len(inp["modules"])==14',
                               "complete current fourteen-module inventory")],
            "source/runner.py": [
                (b'len(profile["modules"])==13', b'len(profile["modules"])==14',
                 "complete current fourteen-module inventory"),
                (b'"complete 13 module pins"', b'"complete 14 module pins"',
                 "exact complete module count label")],
        }
        fixture_proof = {}
        for name, expected in fixture_index["files"].items():
            raw = self.read(fixture_path / name, expected)[0]
            if name in changes:
                raw, fixture_proof[name] = self.transform(raw, changes[name])
                rebound_fixture["files"][name].update(pin(raw))
            target_pin = self.write(binding_root / name, raw)
            if name == "controller.py":
                driver_path, driver, driver_pin = binding_root / name, raw, target_pin
                query["source"] = raw.decode()
            if name == "source/runner.py":
                query["files"]["runner.py"].update(dict(pin(raw), text=raw.decode()))
        inverse_fixture = copy.deepcopy(rebound_fixture)
        for name in changes:
            inverse_fixture["files"][name] = fixture_index["files"][name]
        need(encoded(inverse_fixture) == fixture_raw, "whole original construction32 fixture-index inverse")
        fixture_pin = self.write(binding_root / "FIXTURE_INPUTS.json", encoded(rebound_fixture))
        query["fixture"].update({key: fixture_pin[key] for key in ("path", "bytes", "sha256")})
        self.write(self.out / "construct32-module-binding-inverse.json", encoded({
            "original_fixture_index": pin(fixture_raw), "bound_fixture_index": pin(encoded(rebound_fixture)),
            "controller_bindings": fixture_proof, "original_complete_controller": original_driver_pin,
            "whole_original_fixture_index_bytes_inverse": True,
            "original_plan_observer_reference_comparator_and_expected_bytes_unchanged": True}))
        allowed = ("output", "bindings", "modules", "products", "fixture", "checker",
                   "supervisor", "original78_inputs", "reference", "source", "files")
        inverse = copy.deepcopy(query)
        for name in allowed:
            inverse[name] = original[name]
        need(encoded(inverse) == original_raw, "complete original construction32 request inverse")
        request_pin = self.write(self.out / "queries/construct32.json", encoded(query))
        self.write(self.out / "construct32-request-inverse.json", encoded({
            "original": pin(original_raw), "bound": pin(encoded(query)),
            "fields_rebound": list(allowed), "whole_original_bytes_inverse": True,
            "original_complete_controller": original_driver_pin, "bound_controller": driver_pin,
            "supervisor_binding": supervisor_inverse,
            "original_plan_observer_reference_and_expected_bytes_unchanged": True}))
        invoker = self.out / "originals" / JOINT / "invoke_json.py"
        self.phase("actual-original-complex32", python + [
            invoker, "--program", driver_path, "--program-sha256", driver_pin["sha256"],
            "--input", self.out / "queries/construct32.json",
            "--input-sha256", request_pin["sha256"]], self.a.timeout)
        raw, report_pin = self.read(self.out / "construct32/report.json")
        report = parse(raw)
        need(report["status"] == "PASS_BOUNDED_NATIVE_CONTRACTS"
             and report["cases"] == report["captured"] == 32 and report["raised"] == 0
             and report["all32_contracts_pass"] is True and report["lifetime_pass"] is True
             and report["saved_wire_full_bytes_equal"] is True
             and report["all_inputs_bytes_and_nine_fields_unchanged"] is True,
             "complete original construction and packet-refusal contracts")
        oracle = report["bounded_torch_reference"]
        need(oracle["status"] == "PASS" and oracle["cases"] == oracle["passed"] == 8
             and oracle["failed"] == 0 and oracle["float_tolerance"] is None
             and oracle["signed_zero_or_NaN_normalization"] is False,
             "all original exact construction32 numerical fields")
        need(report["groups"] == {
            "owned": {"cases": 8, "captured": 8, "raised": 0},
            "packet": {"cases": 24, "captured": 24, "raised": 0}},
            "fixed eight numerical and twenty-four refusal cases")
        self.populations.append({
            "name": "complex_construction_and_refusal32", "cases": 32,
            "passed": 32, "failed": 0, "lifetime_passed": 32, "wire_replay_passed": 32,
            "numerical_cases": 8, "packet_refusals": 24,
            "compared_fields": oracle["compared_fields"],
            "native_frames": report["native_frames"], "native_commands": report["native_commands"],
            "report": report_pin})

    def collect_focused(self, focused):
        raw, summary_pin = self.read(focused / "report.json")
        summary = parse(raw)
        need(summary["status"] == "PASS_ALL152_COMPLEX_FOCUSED_CASES_ON_ONE_CUMULATIVE_IMAGE"
             and summary["cases"] == 152 and summary["entire_saved_wire_replay"] is True
             and summary["all_input_bytes_and_nine_fields_unchanged"] is True,
             "complete selected original complex populations")
        for key, expected in PRODUCTS.items():
            need({k: summary["products"][key][k] for k in ("bytes", "sha256")} == expected,
                 "one cumulative image/source/manifest for every original population")
        alias_raw, alias_pin = self.read(focused / "alias64-comparison/report.json")
        alias = parse(alias_raw)
        need(alias["status"] == "PASS_EXACT_FROZEN_ACTUAL_TORCH_ALIAS64"
             and alias["cases"] == alias["lifetime_cases_passed"] == 64
             and alias["positive_passed"] == alias["packet_refusals"] == 32
             and alias["observation_fields_compared"] == 416
             and alias["complete_payload_bytes_compared"] == 8162880
             and alias["full_saved_wire_bytes_equal"] is True,
             "all original alias fields, refusals, lifetimes and physical bytes")
        self.populations.append({
            "name": "complex_alias64", "cases": 64, "passed": 64, "failed": 0,
            "lifetime_passed": 64, "wire_replay_passed": 64,
            "numerical_cases": 32, "packet_refusals": 32, "compared_fields": 416,
            "complete_payload_bytes": 8162880,
            "native_frames": alias["native_frames"], "native_commands": alias["native_commands"],
            "report": alias_pin})
        fill_raw, fill_pin = self.read(focused / "fill16/report.json")
        fill = parse(fill_raw)
        need(fill["status"] == "PASS_NATIVE_FILL16_FULL_REPLAY_AND_FROZEN_ACTUAL"
             and fill["native_cases"] == fill["actual_cases"] == fill["lifetime_cases"] == 16
             and fill["fields"] == 3296 and fill["complete_payload_bytes"] == 7488
             and fill["native_frames"] == fill["native_commands"] == 712
             and fill["native_processes"] == 16 and fill["replay_native_processes"] == 0
             and fill["complete_saved_wire_replay"] is True
             and fill["same_original_qualified_case_result_bytes"] is True,
             "all original fill16 fields, lifetimes and complete saved wire")
        self.populations.append({
            "name": "complex_fill16", "cases": 16, "passed": 16, "failed": 0,
            "lifetime_passed": 16, "wire_replay_passed": 16,
            "numerical_cases": 16, "packet_refusals": 0, "compared_fields": 3296,
            "complete_payload_bytes": 7488, "native_frames": 712, "native_commands": 712,
            "report": fill_pin})
        candidate_raw, candidate_pin = self.read(focused / "fill72/native/report.json")
        replay_raw, replay_pin = self.read(focused / "fill72/replay/report.json")
        comparison_raw, comparison_pin = self.read(focused / "fill72/comparison/report.json")
        candidate, replay, comparison = map(parse, (candidate_raw, replay_raw, comparison_raw))
        for row in (candidate, replay):
            need(row["status"] == "PASS_NATIVE_OBSERVATIONS"
                 and row["captured"] == row["lifetime_pass_count"] == row["complete_protocol_sessions"] == 72
                 and row["raised"] == 0 and row["all_inputs_bytes_and_nine_fields_unchanged"] is True,
                 "all original capacity72 semantics, lifetimes and complete sessions")
        need(candidate["native_processes"] == 72 and replay["native_processes"] == 0
             and replay["full_saved_wire_observation_bytes_equal"] is True,
             "complete saved-wire replay for all capacity72 cases")
        need(comparison["status"] == "PASS" and comparison["cases"] == comparison["passed"] == 72
             and comparison["failed"] == 0 and comparison["compared_fields"] == 14832
             and comparison["float_tolerance"] is None
             and comparison["expected_fields_dropped"] is False,
             "all 14832 original exact capacity72 fields")
        self.populations.append({
            "name": "complex_fill_capacity72", "cases": 72, "passed": 72, "failed": 0,
            "lifetime_passed": 72, "wire_replay_passed": 72,
            "numerical_cases": 72, "packet_refusals": 0, "compared_fields": 14832,
            "native_report": candidate_pin, "replay_report": replay_pin,
            "report": comparison_pin})
        self.report["focused_report"] = summary_pin

    def execute(self):
        errors = []
        self.setup_products()
        joint, idx, index_raw = self.package(JOINT)
        self.setup_supervisor(joint)
        construct, construct_index, _ = self.package(CONSTRUCT)
        try:
            self.run_construct32(construct, construct_index)
        except BaseException as error:
            errors.append({"group": "complex_construction_and_refusal32",
                           "error_type": type(error).__name__, "error": str(error),
                           "traceback": traceback.format_exc()})
        alias_wanted = {row["member"]: row for row in idx["reference"].values()}
        alias_wanted.update({row["member"]: row for row in idx["fill16"]["reference"].values()})
        fill_wanted = {idx["fill72"][name]["member"]: idx["fill72"][name]
                       for name in ("reference", "native72_observations")}
        evidence = self.out / "evidence"
        evidence.mkdir()
        extraction = {
            "alias": self.extract_evidence("complex_rankn_alias64_r40_v1",
                                          alias_wanted, evidence / "alias"),
            "fill72": self.extract_evidence("complex_fill_capacity72_r40_v1",
                                           fill_wanted, evidence / "fill72")}
        self.report["original_reference_extraction"] = extraction
        bound, source, bound_digest = self.bind_joint(joint, idx, index_raw)
        self.report["original_observer_expected_and_numerical_policy_bytes_unchanged"] = True
        focused = self.out / "focused"
        try:
            self.phase("actual-original-complex152", [
                sys.executable, "-I", "-S", "-B", bound / "run_focused.py",
                "--source", source, "--build", self.native, "--evidence", evidence,
                "--output", focused, "--inputs-sha256", bound_digest], self.a.timeout)
            self.collect_focused(focused)
        except BaseException as error:
            errors.append({"group": "complex_alias64_fill16_capacity72",
                           "error_type": type(error).__name__, "error": str(error),
                           "traceback": traceback.format_exc()})
        self.write(self.out / "original-retrievals.json", encoded(self.retrievals))
        self.unchanged()
        self.report["all_inputs_unchanged"] = True
        self.report["all_input_bytes_and_nine_fields_unchanged"] = True
        self.report["inputs"] = self.write(self.out / "inputs-after.json", encoded(self.watch))
        expected = {
            "complex_construction_and_refusal32": 32,
            "complex_alias64": 64, "complex_fill16": 16, "complex_fill_capacity72": 72}
        observed = {row["name"]: row["cases"] for row in self.populations}
        if errors or observed != expected:
            self.report.update(errors=errors, completed_populations=observed,
                               incomplete_populations=sorted(set(expected) - set(observed)))
            raise RuntimeError("one or more original complex populations did not fully pass")
        need(len(self.populations) == 4
             and all(row["passed"] == row["cases"] == row["lifetime_passed"]
                     == row["wire_replay_passed"] and row["failed"] == 0
                     for row in self.populations),
             "all four original complete numerical/refusal/lifetime/replay gates")
        self.report.update(status="PASS", cases=184, passed=184, failed=0,
                           lifetime_passed=184, wire_replay_passed=184,
                           immutable_original_torch_reference_used=True,
                           default_runtime_promoted=False)
        return self.write(self.out / "report.json", encoded(self.report))


PHASE_SOURCE = r'''"""Exact owned-process phase binding; original numerical programs are unchanged."""
import os
from pathlib import Path
import time
import traceback
import public_common as c
SUPERVISOR_RECORD = __SUPERVISOR_RECORD__

def phase(output, label, argv, timeout):
    directory = output / "phases" / label
    directory.mkdir(parents=True)
    argv = [str(x) for x in argv]
    request = {"argv": argv, "cwd": str(output), "environment": {"PATH": ""},
               "stdin_bytes": 0, "timeout_seconds": timeout, "automatic_retry": False}
    request_pin = c.put(directory / "request.json", c.encoded(request))
    supervisor = c.module(Path(SUPERVISOR_RECORD["path"]), SUPERVISOR_RECORD,
                          "complex_selected_phase_supervisor")
    begun = time.monotonic()
    receipt, error = {}, None
    cwd = Path.cwd()
    try:
        os.chdir(output)
        with (directory / "stdout").open("xb") as so, (directory / "stderr").open("xb") as se:
            try:
                receipt = supervisor.supervise(argv, so, se, timeout)
            except BaseException as caught:
                error = caught
                receipt = {"status": "EXCEPTION", "error_type": type(caught).__name__,
                           "error": str(caught), "traceback": traceback.format_exc()}
    finally:
        os.chdir(cwd)
    supervision = c.put(directory / "supervision.json", c.encoded(receipt))
    terminal = {
        "exit_code": receipt.get("exit_code"), "timed_out": receipt.get("timed_out"),
        "elapsed_seconds": time.monotonic() - begun,
        "entry_streams_closed": so.closed and se.closed,
        "all_owned_children_reaped": receipt.get("all_owned_children_reaped"),
        "all_child_stream_descriptors_closed": receipt.get("all_child_stream_descriptors_closed"),
        "supervision": supervision, "automatic_retry": False,
        "stdout": c.read(directory / "stdout", watch=False)[1],
        "stderr": c.read(directory / "stderr", watch=False)[1]}
    terminal_pin = c.put(directory / "terminal.json", c.encoded(terminal))
    if error:
        raise error
    c.need(receipt.get("status") == "PASS" and receipt.get("exit_code") == 0
           and receipt.get("timed_out") is False
           and all(receipt.get(key) is True for key in (
               "cleanup_complete", "all_owned_children_reaped", "supervisor_reaped",
               "all_child_stream_descriptors_closed", "receipt_pipe_eof")),
           "actual owned phase failed: " + label)
    return {"label": label, "request": request_pin,
            "terminal": terminal_pin, "exit_code": receipt["exit_code"]}
'''


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "use unoptimized Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "client", "native", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--supervisor-children", choices=("native", "proc-stat"), default="native")
    parser.add_argument("--timeout", type=float, default=1800.0)
    args = parser.parse_args()
    need(math.isfinite(args.timeout) and args.timeout > 0, "positive finite phase deadline")
    qualification = Qualification(args)
    try:
        report_pin = qualification.execute()
        print(encoded({"status": "PASS", "report": report_pin,
                       "cases": 184, "populations": qualification.populations}).decode(),
              end="", flush=True)
        return 0
    except BaseException as error:
        qualification.report.update(
            status="FAIL", error_type=type(error).__name__, error=str(error),
            traceback=traceback.format_exc())
        if "all_inputs_unchanged" not in qualification.report:
            try:
                qualification.unchanged()
                qualification.report["all_inputs_unchanged"] = True
            except BaseException as unchanged_error:
                qualification.report["all_inputs_unchanged"] = False
                qualification.report["input_error"] = str(unchanged_error)
        target = qualification.out / "report.json"
        if not target.exists():
            qualification.write(target, encoded(qualification.report))
        print(encoded({"status": "FAIL", "error": str(error),
                       "report": str(target)}).decode(), end="", flush=True)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
