#!/usr/bin/env python3
"""Read exact failed2366 evidence, then trace unchanged20MiB resource calls on its exact ELF."""
import argparse
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import stat
import struct
import sys
import tarfile
import traceback
import types
import urllib.parse
import urllib.request
import zipfile

REPOSITORY = "TrillionniumFoundation/HeptaTorch"
RUN = 49625264754
ARTIFACT = 16921158251
HEAD = "446e5c50ea504449b188f4c7beeafffe1f4b09b7"
ZIP_BYTES = 2407061617
ZIP_SHA = "fd07c43f91a2edef3f44b85ec2e38b6dccf969114a6eb29bd2001e312a3caa71"
TAR_BYTES = 4789370880
TAR_SHA = "e94840c269d012795c990b8ddca3b1cc0ff7148cd62720043677f256aeec5d36"
MEMBERS = 122312
ELF_BYTES = 8953856
ELF_SHA = "d6ddf3ec1a1a696e02ca043a187f9b8ce3d7237fa2a0db825301e511e51dbc14"
SOURCE_SHA = "23a929fe13bc1f0de3e8e432bc3002e256d818a3cb8ef8321eaf99d28c20fef7"
LIMIT = 20 << 20
PREFIX = "runner-temp/hia-nested-triangle-forward/"
QUALIFICATION = PREFIX + "evidence/triangle-qualification/"
RESOURCE = QUALIFICATION + "resource-native/"
MAX_SELECTED_BYTES = 64 << 20
SOURCE_PINS = {
    "tests/rankn_triangle_resources_v1/verify.py": "214ee39ba539772789a6ea4326b408d9bb6f8a4fcdcc7a1041ef1a369a7652b6",
    "tests/rankn_triangle_v1/native.py": "3db1d92d00fc5717ee439b19b284fec2d345b6cd63dd1ae984ec3fbc7015e227",
    "tests/rankn_triangle_v1/replay.py": "a1c017aae95c2a0459f1ef702047e58168e63e85ba80c5d917cbae05dc987d83",
    "tests/rankn_triangle_v1/cases.py": "90ff2154d1ba195afad894e42bcf2d5885c5b4cfca15712cedbd5b0e00acf9b1",
    "tests/rankn_triangle_v1/reference.py": "0cbc7dec262a302efe3dff8d338c7ad6b5dcaf781ee135b60c6f001531dc124e",
    "tests/rankn_triangle_v1/reference_rows.py": "059e19c8d3f7125b4a9b85179f99662e555318df716b3de6e3a2ba65d4fa435c",
    "tests/rankn_expand_v1/run.py": "46fc0e34d248edc292291507efd775c2204178b46f866dffa332d6eeca105bab",
    "tests/rankn_expand_v1/fixed_cases.py": "fe5ef6e001fa683905daa89af648309a2c7261383c323093bbb07d0aee027a2f",
    "tests/rankn_views/observer.py": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881",
    "tests/rankn_views/owner_cas.py": "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b",
    "tests/rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
}
SELECTED = {
    PREFIX + "application/candidate.json": "application-candidate.json",
    PREFIX + "application/native/build.json": "application-build.json",
    PREFIX + "application/native/heptatorch": "exact-image/heptatorch",
    PREFIX + "application/composed/aggregate.hepta": "exact-image/aggregate.hepta",
    PREFIX + "application/composed/source-admission.json": "source-admission.json",
    QUALIFICATION + "report.json": "coordinator-report.json",
    QUALIFICATION + "native/report.json": "original-numerical-report.json",
    QUALIFICATION + "replay/report.json": "original-numerical-replay.json",
    QUALIFICATION + "processes/resource-native/runner.json": "resource-process.json",
    QUALIFICATION + "processes/resource-native/runner.stderr": "resource-process.stderr",
    QUALIFICATION + "processes/resource-native/runner.stdout": "resource-process.stdout",
}
SELECTED.update({"workspace/" + path: "original-source/" + path for path in SOURCE_PINS})


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def emit(value):
    print(json.dumps(value, sort_keys=True, allow_nan=False), flush=True)


class StripRedirectAuthorization(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, target):
        need(urllib.parse.urlsplit(target).scheme == "https", "HTTPS artifact redirect")
        redirected = super().redirect_request(request, response, code, message, headers, target)
        if redirected is not None:
            redirected.remove_header("Authorization")
        return redirected


class DigestReader:
    def __init__(self, stream):
        self.stream = stream
        self.hash = hashlib.sha256()
        self.size = 0

    def read(self, count=-1):
        data = self.stream.read(count)
        self.hash.update(data)
        self.size += len(data)
        return data


def elf_layout(raw):
    need(len(raw) == ELF_BYTES and digest(raw) == ELF_SHA
         and raw[:6] == b"\x7fELF\x02\x01", "entire original little-endian ELF64 image")
    values = struct.unpack_from("<16sHHIQQQIHHHHHH", raw)
    offset, stride, count = values[5], values[9], values[10]
    need(values[2] == 62 and stride == 56 and 0 < count <= 32
         and offset + stride * count <= len(raw), "bounded x86-64 program header table")
    result = []
    for index in range(count):
        fields = struct.unpack_from("<IIQQQQQQ", raw, offset + index * stride)
        names = ("type", "flags", "offset", "vaddr", "paddr", "filesz", "memsz", "align")
        row = dict(zip(names, fields))
        need(row["offset"] + row["filesz"] <= len(raw), "complete program file extent")
        result.append(row)
    return dict(entry=values[4], headers=result,
        load_file_bytes=sum(row["filesz"] for row in result if row["type"] == 1),
        load_memory_bytes=sum(row["memsz"] for row in result if row["type"] == 1))


def source_identity(root):
    identities = {}
    for path, expected in SOURCE_PINS.items():
        target = root / path
        raw = target.read_bytes()
        need(digest(raw) == expected and target.is_file() and not target.is_symlink(),
             "entire pinned original dependency: " + path)
        identities[path] = dict(bytes=len(raw), sha256=expected, mode=stat.S_IMODE(target.stat().st_mode))
    return identities


def original_module(root):
    identities = source_identity(root)
    path = root / "tests/rankn_triangle_resources_v1/verify.py"
    raw = path.read_bytes()
    code = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    spec = importlib.util.spec_from_file_location("exact_triangle2366_resource_diagnostic", path)
    module = importlib.util.module_from_spec(spec)
    exec(code, module.__dict__)
    functions = {value.co_name: value for value in code.co_consts if isinstance(value, types.CodeType)}
    need(module.execute.__code__ == functions["execute"]
         and module.recipes.__code__ == functions["recipes"]
         and module.LIMIT == LIMIT and len(module.recipes()) == 12,
         "actual whole original execute/recipes code and original12 fixed20MiB population")
    need(source_identity(root) == identities, "original dependency bytes/modes unchanged after import")
    return module, identities


def original_failure(selected):
    root = selected / "original-resource"
    failure = json.loads((root / "failure.json").read_bytes())
    need("same-process-recovery" in failure["traceback"]
         and "'actual transaction status', 3, 0" in failure["traceback"],
         "preserved original actual allocation-recovery failure")
    directories = sorted(path for path in root.iterdir()
                         if path.is_dir() and path.name.startswith("d") and "-a" in path.name)
    rows = []
    for path in directories:
        frames = [json.loads(line) for line in (path / "frames.jsonl").read_bytes().splitlines() if line]
        witnesses = [json.loads(line) for line in (path / "owner-witnesses.jsonl").read_bytes().splitlines() if line]
        status = (path / "child-status-start.txt").read_text()
        limits = (path / "child-limits.txt").read_text()
        row = dict(directory=path.name, original_frames=frames, original_owner_witnesses=witnesses,
                   original_child_status=status, original_limits=limits)
        rows.append(row)
        emit(dict(diagnostic="entire-original-failed-session-records", **row))
    need(len(rows) >= 1 and rows[-1]["original_frames"][-1]["label"] == "same-process-recovery"
         and rows[-1]["original_frames"][-1]["actual_status"] == 3
         and rows[-1]["original_frames"][-1]["expected_status"] == 0,
         "exact original failing frame retained without changing its expected status")
    emit(dict(diagnostic="original-failure", **failure))
    return rows


def trace_original_cases(selected):
    """Instrumentation observes only proc files/Owner bytes; every original call is unchanged."""
    original_root = selected / "original-source"
    resource, sources = original_module(original_root)
    for path, expected in SOURCE_PINS.items():
        need((selected / "original-resource/producer" / path).read_bytes()
             == (original_root / path).read_bytes(), "actual retained producer equals pinned original " + path)
    binary = (selected / "exact-image/heptatorch").resolve(strict=True)
    raw_elf = binary.read_bytes()
    need(digest(raw_elf) == ELF_SHA and len(raw_elf) == ELF_BYTES, "exact retained native image")
    layout = elf_layout(raw_elf)
    dump(selected / "original-elf-layout.json", layout)
    emit(dict(diagnostic="complete-original-elf-program-headers", **layout))
    new_root = selected / "new-resource-observations"
    new_root.mkdir()
    original_execute = resource.execute
    original_call = resource.s.Runner.call
    original_init = resource.LimitedRunner.__init__
    outcomes = []
    process_images = {}

    class TracedRunner(resource.LimitedRunner):
        def __init__(self, runtime, output):
            self.trace_path = output / "proc"
            self.trace_path.mkdir()
            self.trace_sequence = 0
            original_init(self, runtime, output)

        def snapshot(self, label, phase):
            state = self.session.owner()
            pid = self.session.pid
            process = Path("/proc") / str(pid)
            if pid not in process_images:
                actual = (process / "exe").read_bytes()
                need(len(actual) == ELF_BYTES and digest(actual) == ELF_SHA,
                     "actual executing proc executable equals entire original retained ELF")
                process_images[pid] = dict(bytes=len(actual), sha256=digest(actual))
            self.trace_sequence += 1
            name = f"{self.trace_sequence:04d}-{phase}"
            folder = self.trace_path / name
            folder.mkdir()
            captured = {}
            proc_bytes = {}
            for filename in ("maps", "smaps", "status", "limits", "syscall"):
                raw = (process / filename).read_bytes()
                (folder / filename).write_bytes(raw)
                proc_bytes[filename] = raw
                captured[filename] = dict(bytes=len(raw), sha256=digest(raw))
            resource.verify_limit(proc_bytes["limits"])
            owner_raw = state["bytes"]
            owner_sha = digest(owner_raw)
            compressed = gzip.compress(owner_raw, compresslevel=6, mtime=0)
            (folder / "whole-owner.bin.gz").write_bytes(compressed)
            owner = dict(pointer=state["pointer"], length=state["length"], live=state["live"],
                         sha256=owner_sha, compressed_bytes=len(compressed),
                         compressed_sha256=digest(compressed),
                         header_words=list(struct.unpack_from("<" + "Q" * min(32, len(owner_raw) // 8), owner_raw)))
            need(len(owner_raw) == owner["length"], "complete physical diagnostic Owner")
            mappings = []
            for line in proc_bytes["maps"].decode().splitlines():
                columns = line.split(maxsplit=5)
                low, high = (int(part, 16) for part in columns[0].split("-"))
                mappings.append(dict(start=low, end=high, bytes=high-low, permissions=columns[1],
                    file_offset=int(columns[2], 16), device=columns[3], inode=int(columns[4]),
                    name=columns[5] if len(columns) == 6 else ""))
            status = dict(line.split(":", 1) for line in proc_bytes["status"].decode().splitlines()
                          if ":" in line)
            summary = dict(label=label, phase=phase, frame=self.calls, pid=pid,
                original_address_limit_bytes=LIMIT, actual_proc_executable=process_images[pid],
                owner=owner, mappings=mappings, mapped_bytes=sum(row["bytes"] for row in mappings),
                virtual_memory={key: value.strip() for key, value in status.items()
                                if key.startswith("Vm") or key in ("Threads", "State")},
                complete_proc_files=captured)
            dump(folder / "snapshot.json", summary)
            emit(dict(diagnostic="new-same-limit-original-call-boundary",
                      case=self.output.name, **summary))
            return summary

        def call(self, commands, label, status=0):
            self.snapshot(label, "before")
            try:
                return original_call(self, commands, label, status)
            finally:
                self.snapshot(label, "after")

    def one(row, *, fresh_control=False):
        name = ("fresh-recovery-" if fresh_control else "original-") + row["id"]
        output = new_root / name
        output.mkdir()
        runner = None
        result = dict(id=row["id"], directory=name, diagnostic_only=True,
                      original_address_limit_bytes=LIMIT,
                      unchanged_original_execute_called=not fresh_control,
                      intentional_fresh_recovery_control=fresh_control)
        try:
            runner = TracedRunner.__new__(TracedRunner)
            TracedRunner.__init__(runner, binary, output)
            if fresh_control:
                # Explicit separate diagnostic: no previous large allocation is requested.
                # The original12 gate is still run unchanged in the other twelve sessions.
                dtype, action = row["dtype"], row["action"]
                width, word = resource.DTYPES[dtype]
                shapes = [[1] * 62 + [row["large_side"]] * 2,
                          [1] * 62 + [row["recovery_side"]] * 2]
                values = [dict(dtype=dtype, shape=shape, strides=[0] * 64, offset=0,
                    storage_elements=1, physical_hex=word.to_bytes(width, "little").hex())
                    for shape in shapes]
                handles = [reply["value"] for reply in runner.call(
                    [resource.s.create(value) for value in values], "fresh-identical-two-sources")]
                handle, shape = handles[1], shapes[1]
                before = runner.memory("fresh-sources-before")
                witnesses = {h: resource.s.observer.source_witness(before, h) for h in handles}
                resource.s.need(set(before.owned_tokens()) == set(handles),
                                "same exact two-source Tensor population as original case")
                replies = runner.call([resource.native.command(handle, action, row["diagonal"]),
                    (147, 1, 2, resource.s.wire.reference(1)),
                    (147, 1, 3, resource.s.wire.reference(1))], "fresh-small-recovery")
                memory = runner.memory("fresh-recovery-output")
                strides, count = [], 1
                for length in reversed(shape):
                    strides.append(count)
                    count *= length
                expected_word = (1 if dtype == 1 else word).to_bytes(width, "little")
                expected = dict(dtype=dtype, shape=shape, strides=list(reversed(strides)),
                    offset=0, numel=count, width=width, storage_bytes=count * width, version=0,
                    physical_hex=(expected_word * count).hex(), logical_hex=(expected_word * count).hex())
                checked = resource.native.check_output(memory, replies[0]["value"], expected,
                    replies[1], replies[2])
                resource.s.need(set(memory.owned_tokens()) == {*handles, replies[0]["value"]},
                                "fresh control publishes exactly one recovered Tensor")
                for h, witness in witnesses.items():
                    resource.s.need(resource.s.observer.source_witness(memory, h) == witness,
                                    "complete fresh-control source unchanged")
                for field, index in (("storage", 27), ("version_handle", 28), ("geometry_hold", 13)):
                    resource.s.need(checked[field] not in {w["node"][index] for w in witnesses.values()},
                                    "fresh recovery has independent " + field)
                runner.call([(147, 1, 5, h) for h in (*handles, replies[0]["value"])], "fresh-release-all")
                runner.memory("fresh-all-reclaimed").population([], [])
                result["observation"] = dict(status="SUCCESS", elements=count,
                                            dtype=checked["dtype"])
            else:
                need(resource.execute is original_execute
                     and resource.s.Runner.call is original_call
                     and resource.LimitedRunner.__init__ is original_init,
                     "actual original numerical/Owner/limit callable identities unchanged")
                result["observation"] = original_execute(runner, row)
            result["observed_outcome"] = "ORIGINAL_ASSERTIONS_RETURNED"
        except BaseException as error:
            result.update(observed_outcome="ORIGINAL_ASSERTION_OR_EXECUTION_FAILURE",
                          error_type=type(error).__name__, error=repr(error),
                          traceback=traceback.format_exc())
        finally:
            if runner is not None and hasattr(runner, "session"):
                result["frames"] = runner.calls
                result["pid"] = runner.session.pid
                try:
                    runner.snapshot("final-before-eof", "final")
                    runner.finish()
                    result["native_exit_code"] = runner.session.exit_code
                    result["complete_original_transport_retained"] = True
                except BaseException:
                    runner.session.close_input()
                    result["cleanup_traceback"] = traceback.format_exc()
            dump(output / "diagnostic-case.json", result)
            emit(dict(diagnostic="new-original-resource-observation", **result))
        need("cleanup_traceback" not in result, "diagnostic child must finish and retain complete transport")
        return result

    rows = resource.recipes()
    for row in rows:
        outcomes.append(one(row))
    failures = [row for row, outcome in zip(rows, outcomes)
                if outcome["observed_outcome"] != "ORIGINAL_ASSERTIONS_RETURNED"]
    controls = [one(failures[0], fresh_control=True)] if failures else []
    need(source_identity(original_root) == sources and binary.read_bytes() == raw_elf,
         "all complete original observer sources/modes and exact native image remain unchanged")
    result = dict(schema="heptatorch.triangle2366.resource-diagnostic.v1",
        status="COMPLETE_DIAGNOSTIC_OBSERVATIONS_NO_RUNTIME_QUALIFICATION",
        original_run=RUN, original_artifact=ARTIFACT, native_sha256=ELF_SHA,
        source_sha256=SOURCE_SHA, original_address_limit_bytes=LIMIT,
        actual_original_resource_cases_attempted=len(outcomes),
        original_cases_with_all_assertions_returned=len(outcomes)-len(failures),
        original_cases_failed=len(failures), outcomes=outcomes,
        separate_fresh_recovery_controls=controls, actual_proc_executables=process_images,
        complete_original_observer_sources=sources, all_inputs_unchanged=True,
        whole_original_execute_and_numerical_owner_predicates_unchanged=True,
        original_resource_limit_changed=False, original_failed_run_requalified=False,
        complete_resource_gate_qualified=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    dump(selected / "new-resource-diagnostic.json", result)
    emit(dict(diagnostic="new-resource-diagnostic-complete", **result))
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "asserted isolated Python without site or bytecode")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "new canonical diagnostic output")
    output.mkdir(parents=True)
    selected_output = output / "selected"
    selected_output.mkdir()
    token = os.environ["GH_TOKEN"]
    need(bool(token), "read-only GitHub Actions token is present")
    opener = urllib.request.build_opener(StripRedirectAuthorization())

    def request(suffix):
        return urllib.request.Request(
            "https://api.github.com/repos/" + REPOSITORY + suffix,
            headers={"Authorization": "Bearer " + token,
                     "Accept": "application/vnd.github+json",
                     "X-GitHub-Api-Version": "2022-11-28",
                     "User-Agent": "HeptaTorch-exact-failure-evidence-reader"})

    with opener.open(request("/actions/artifacts/" + str(ARTIFACT)), timeout=90) as response:
        raw_metadata = response.read((1 << 20) + 1)
    need(len(raw_metadata) <= 1 << 20, "bounded artifact identity response")
    metadata = json.loads(raw_metadata)
    need(metadata["id"] == ARTIFACT and metadata["name"] == "hia-nested-triangle-forward-49625264754-1"
         and metadata["size_in_bytes"] == ZIP_BYTES and not metadata["expired"]
         and metadata["digest"] == "sha256:" + ZIP_SHA
         and metadata["workflow_run"]["id"] == RUN
         and metadata["workflow_run"]["head_sha"] == HEAD
         and metadata["workflow_run"]["head_branch"] == "hia/continuation-20261215",
         "exact original failed run, commit and finalized artifact digest")
    print(json.dumps(dict(stage="download-original-artifact", run=RUN, artifact=ARTIFACT,
                          bytes=ZIP_BYTES, sha256=ZIP_SHA)), flush=True)
    zip_path = output / "original-artifact.zip"
    total, zip_hash = 0, hashlib.sha256()
    with opener.open(request("/actions/artifacts/" + str(ARTIFACT) + "/zip"), timeout=90) as response:
        with zip_path.open("xb") as destination:
            while block := response.read(1 << 20):
                total += len(block)
                need(total <= ZIP_BYTES, "artifact download stays within exact recorded length")
                zip_hash.update(block)
                destination.write(block)
    need(total == ZIP_BYTES and zip_hash.hexdigest() == ZIP_SHA,
         "complete original artifact ZIP bytes match GitHub's retained digest")
    print(json.dumps(dict(stage="zip-digest-verified", bytes=total, sha256=ZIP_SHA)), flush=True)

    saved, seen = {}, set()
    with zipfile.ZipFile(zip_path) as outer:
        infos = outer.infolist()
        need(len(infos) == 4 and {row.filename for row in infos} ==
             {"native-evidence.tar", "manifest.json", "SHA256SUMS", "native-member-readback.json"},
             "exact four-file original transport envelope including complete native readback")
        need(all(not row.is_dir() and not row.flag_bits & 1 for row in infos),
             "ordinary unencrypted outer artifact members")
        need(outer.getinfo("manifest.json").file_size <= 64 << 20
             and outer.getinfo("SHA256SUMS").file_size <= 4096
             and outer.getinfo("native-member-readback.json").file_size <= 1 << 20,
             "bounded manifest, checksums and native readback")
        manifest_raw = outer.read("manifest.json")
        checksums_raw = outer.read("SHA256SUMS")
        expected_sums = (TAR_SHA + "  native-evidence.tar\n" + digest(manifest_raw) + "  manifest.json\n").encode()
        need(checksums_raw == expected_sums, "complete original archive and manifest checksum records")
        manifest = json.loads(manifest_raw)
        need(manifest["schema"] == "heptatorch-evidence-archive-v1"
             and manifest["qualification"] == "transport-only"
             and manifest["missing_inputs"] == [] and len(manifest["members"]) == MEMBERS,
             "complete original transport manifest without missing inputs")
        archive = manifest["archive"]
        need(archive["path"] == "native-evidence.tar" and archive["sha256"] == TAR_SHA
             and archive["size"] == outer.getinfo("native-evidence.tar").file_size == TAR_BYTES,
             "exact nested archive size and originally logged digest")
        members = {row["path"]: row for row in manifest["members"]}
        need(len(members) == len(manifest["members"]), "unique complete original member names")
        for name in members:
            pure = PurePosixPath(name)
            need(not pure.is_absolute() and str(pure) == name and ".." not in pure.parts,
                 "normalized original archive member path")
        selected_names = dict(SELECTED)
        for name, value in members.items():
            if name.startswith(RESOURCE) and value["kind"] == "file":
                selected_names[name] = "original-resource/" + name[len(RESOURCE):]
        present = set(selected_names) & set(members)
        need(set(SELECTED) <= present and RESOURCE + "failure.json" in present
             and RESOURCE + "population.json" in present,
             "all fixed identities and original failed resource evidence retained")
        need(len(present) <= 2048 and sum(members[name]["size"] for name in present) <= 256 << 20,
             "bounded complete selected resource evidence and observer sources")
        for output_name in selected_names.values():
            pure = PurePosixPath(output_name)
            need(not pure.is_absolute() and str(pure) == output_name
                 and ".." not in pure.parts, "normalized selected output path")
        need(len(set(selected_names.values())) == len(selected_names),
             "distinct selected output names")
        readback_raw = outer.read("native-member-readback.json")
        readback = json.loads(readback_raw)
        need(readback["archive"] == dict(bytes=TAR_BYTES, sha256=TAR_SHA)
             and readback["complete_members"] == MEMBERS,
             "original complete native-member readback agrees with retained archive")
        (selected_output / "original-native-member-readback.json").write_bytes(readback_raw)
        for name in present:
            need(members[name]["kind"] == "file" and "hardlink_to" not in members[name]
                 and 0 <= members[name]["size"] <= MAX_SELECTED_BYTES,
                 "selected evidence is a bounded original regular file")
        with outer.open("native-evidence.tar") as nested:
            reader = DigestReader(nested)
            with tarfile.open(fileobj=reader, mode="r|") as tar:
                for member in tar:
                    need(member.name in members and member.name not in seen,
                         "every original tar member has one exact manifest entry")
                    seen.add(member.name)
                    if member.name not in present:
                        continue
                    expected = members[member.name]
                    need(member.isfile() and not member.islnk() and member.size == expected["size"],
                         "selected member is the original ordinary file")
                    stream = tar.extractfile(member)
                    need(stream is not None, "selected original member has a byte stream")
                    with stream:
                        raw = stream.read(MAX_SELECTED_BYTES + 1)
                    need(len(raw) == expected["size"] and digest(raw) == expected["sha256"],
                         "entire selected member bytes equal original transport manifest")
                    name = selected_names[member.name]
                    target = selected_output / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(raw)
                    mode = int(expected["mode"], 8)
                    need(member.mode == mode and not mode & 0o7000, "exact ordinary original file mode")
                    target.chmod(mode)
                    saved[member.name] = dict(output=name, bytes=len(raw), sha256=digest(raw), mode=mode)
            while reader.read(1 << 20):
                pass
            need(reader.size == archive["size"] and reader.hash.hexdigest() == TAR_SHA,
                 "complete nested archive read and digest, including unrelated payload bytes")
        need(seen == set(members) and set(saved) == present,
             "complete archive traversal with only the requested files materialized")
        (selected_output / "original-manifest.json").write_bytes(manifest_raw)
        (selected_output / "original-SHA256SUMS").write_bytes(checksums_raw)
    (selected_output / "artifact-metadata.json").write_bytes(raw_metadata)
    receipt = dict(schema="heptatorch.exact-failed-run-diagnostic.v1",
        status="PASS_EXACT_ARTIFACT_DIAGNOSTIC_READ_ONLY", repository=REPOSITORY,
        original_run=RUN, original_head=HEAD, original_artifact=ARTIFACT,
        original_zip=dict(bytes=total, sha256=ZIP_SHA), original_archive=archive,
        original_manifest=dict(bytes=len(manifest_raw), sha256=digest(manifest_raw)),
        selected=saved, missing_optional=[],
        unrelated_payloads_extracted=False, original_evidence_modified=False,
        numerical_tests_rerun_by_artifact_reader=False, original_failed_run_requalified=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    dump(selected_output / "diagnostic-receipt.json", receipt)
    print(json.dumps(dict(stage="complete-original-evidence-verified", **receipt), sort_keys=True), flush=True)
    binary = selected_output / "exact-image/heptatorch"
    source = selected_output / "exact-image/aggregate.hepta"
    need(digest(binary.read_bytes()) == ELF_SHA and binary.stat().st_size == ELF_BYTES
         and digest(source.read_bytes()) == SOURCE_SHA, "complete exact original native image and HIA source")
    original_rows = original_failure(selected_output)
    receipt["original_failed_resource_directories"] = [row["directory"] for row in original_rows]
    dump(selected_output / "diagnostic-original-failure.json", receipt)
    trace_original_cases(selected_output)
    emit(dict(status="COMPLETE_EXACT2366_RESOURCE_DIAGNOSTIC",
        original_run_requalified=False, original_fixed_address_limit_bytes=LIMIT,
        note="The original artifact and failed status are preserved. New proc observations run the original twelve cases unchanged; the separate fresh recovery control is diagnostic only."))


if __name__ == "__main__":
    main()
