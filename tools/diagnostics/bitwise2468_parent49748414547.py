#!/usr/bin/env python3
"""Read every byte of the failed2468 artifact and diagnose the exact current2440 fallback without executing native code."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tarfile
import types
import zipfile

ARTIFACT = dict(id=16979151263, run_id=49748414547, job_id=153253572044,
    head_sha="8b5aae748e1f4cc9b71af0add603f269e101f517", bytes=1973449458,
    sha256="98ca8bfc5621c2e8508d6f558676b814158efcd6d135d9eceec6059573a3df09")
TAR = dict(bytes=3820503040, members=29157,
    sha256="6b97941085de83a66154e7193a3ab72c1db9ca80b815488dd9418ee58095516d")
ROOT = "runner-temp/hia-nested-options-int32-public-ad-direct-layout-compare-bitwise/"
PARENT = ROOT + "application/acquire2440/aggregate.hepta"
FALLBACK = "rankn_i64_bitwise_previous_command"
FAILURE = "complete Int32 bitwise: whole current parent implementation: " + FALLBACK
SELECTED = (
    PARENT, ROOT + "application/acquire2440/source-admission.json",
    ROOT + "application/candidate.json",
    ROOT + "application/processes/bitwise2443/runner.json",
    ROOT + "application/processes/bitwise2443/runner.stdout",
    ROOT + "application/processes/bitwise2443/runner.stderr",
)
PATCH = "tools/current_runtime/rankn_int32_bitwise_v1/patch.py"
SOURCES = {
    PATCH: dict(bytes=25169, sha256="d1546572b14aa13d3ac3e3a197f3cf9b89fb9723ee98ed505725e4b13e440784"),
    "tools/current_runtime/rankn_int32_bitwise_v1/source-edits.json":
        dict(bytes=13435, sha256="a5522b763db00cb30c949e84cef750854661722b74454b1b134fe0366d906b6a"),
    "tools/current_runtime/rankn_i64_bitwise_v1/added/rankn_i64_bitwise_previous_command.hepta":
        dict(bytes=788, sha256="22c99e811743969a7b25fb126a08203c406325cfadcfc65992bf5577972aae9f"),
    "tools/current_runtime/rankn_i64_unary_v1/after/command.hepta":
        dict(bytes=755, sha256="163a300fbacd841e45648dcd02204054adcfd0ddaf215cfcba8324f62b3fb3ae"),
    "tools/current_runtime/rankn_kernels_v1/compose.py":
        dict(bytes=8096, sha256="b9c5f07d669a08a235337ec1b7b2db3910fcff35658058a11c5f12ea844d7221"),
    "tools/current_runtime/rankn_kernels_v1/components.json":
        dict(bytes=1306, sha256="93dafe3707f7f9315c0fc1cbf9822c5e4b21c7a841e7fb0ade8db4e0c4607d83"),
}

def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def dump(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def safe(name):
    path = PurePosixPath(name)
    need(name and not path.is_absolute() and str(path) == name
         and not any(part in (".", "..") for part in path.parts) and "\0" not in name,
         "normalized contained original member")
    return path


class DigestReader:
    def __init__(self, stream):
        self.stream, self.digest, self.size = stream, hashlib.sha256(), 0

    def read(self, size=-1):
        raw = self.stream.read(size)
        self.digest.update(raw)
        self.size += len(raw)
        return raw


def complete_functions(raw, source_parser, unit=False):
    parsed = source_parser.parse_source(raw, unit=unit)
    return parsed["definitions"]

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("zip", "metadata", "output", "repository"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh independent diagnostic directory")
    before = args.zip.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_size == ARTIFACT["bytes"], "exact original ZIP extent")
    with args.zip.open("rb") as stream:
        digest = DigestReader(stream)
        while digest.read(1 << 20):
            pass
    need(digest.digest.hexdigest() == ARTIFACT["sha256"], "entire exact original ZIP SHA-256")
    metadata = json.loads(args.metadata.read_bytes())
    need(metadata["id"] == ARTIFACT["id"] and metadata["size_in_bytes"] == ARTIFACT["bytes"]
         and metadata["digest"] == "sha256:" + ARTIFACT["sha256"] and not metadata["expired"]
         and metadata["workflow_run"]["id"] == ARTIFACT["run_id"]
         and metadata["workflow_run"]["head_sha"] == ARTIFACT["head_sha"],
         "exact official producer/run/head artifact identity")
    repository = args.repository.resolve(strict=True)
    patch_path = repository / PATCH
    patch_raw = patch_path.read_bytes()
    need(identity(patch_raw) == SOURCES[PATCH], "entire frozen failed patch before source-only import")
    spec = importlib.util.spec_from_file_location("original_failed_bitwise2443_patch", patch_path)
    patch = importlib.util.module_from_spec(spec)
    exec(compile(patch_raw, str(patch_path), "exec", dont_inherit=True, optimize=0), patch.__dict__)
    ledger, data, source_inputs = patch.static_sources()
    local_sources = {}
    for path, fact in source_inputs.items():
        path = Path(path).resolve(strict=True)
        need(path.is_relative_to(repository), "every original static dependency belongs to the fixed failed checkout")
        relative = path.relative_to(repository).as_posix()
        raw = path.read_bytes()
        need(identity(raw) == fact, "whole source-only original dependency")
        local_sources[relative] = raw
    for relative, fact in SOURCES.items():
        raw = (repository / relative).read_bytes()
        need(identity(raw) == fact, "every entire fixed dispatcher derivation producer")
        need(relative not in local_sources or local_sources[relative] == raw,
             "one exact identity for repeated complete static dependencies")
        local_sources[relative] = raw
    need(patch.PARENT_SHA == "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"
         and patch.PARENT_FUNCTIONS == 2440 and patch.FUNCTIONS == 2443
         and patch.read(patch_path) == patch_raw, "the complete unchanged strict receiving-parent contract")
    selected, seen, regular_hashes, captured_bytes = {}, set(), {}, 0
    with zipfile.ZipFile(args.zip) as zipped:
        infos = zipped.infolist()
        bundle = {"native-evidence.tar", "manifest.json", "SHA256SUMS", "native-member-readback.json"}
        need(len(infos) == len(bundle) and {i.filename for i in infos} == bundle
             and all(not i.is_dir() for i in infos), "whole original four-member ZIP bundle")
        need(zipped.getinfo("manifest.json").file_size <= 256 << 20, "bounded complete manifest")
        manifest_raw = zipped.read("manifest.json")
        manifest = json.loads(manifest_raw)
        need(zipped.read("SHA256SUMS").decode("ascii").splitlines() ==
             [TAR["sha256"] + "  native-evidence.tar",
              identity(manifest_raw)["sha256"] + "  manifest.json"], "full manifest and TAR checksum receipt")
        need(manifest["schema"] == "heptatorch-evidence-archive-v1"
             and manifest["qualification"] == "transport-only" and not manifest["missing_inputs"]
             and manifest["archive"]["sha256"] == TAR["sha256"]
             and manifest["archive"]["size"] == TAR["bytes"], "whole original archive receipt")
        index = {row["path"]: row for row in manifest["members"]}
        need(len(index) == len(manifest["members"]) == TAR["members"], "complete exact original member census")
        source_paths = [PARENT]
        need(all(name in index and index[name]["kind"] == "file" for name in source_paths),
             "complete actual acquire2440 source supplied to the failed child retained")
        wanted = set(SELECTED) | {"workspace/" + name for name in local_sources} | set(source_paths)
        pending = list(wanted)
        while pending:
            name = pending.pop()
            need(name in index and index[name]["kind"] == "file", "selected original file exists: " + name)
            link = index[name].get("hardlink_to")
            if link and link not in wanted:
                wanted.add(link)
                pending.append(link)
        with zipped.open("native-evidence.tar") as packed:
            stream = DigestReader(packed)
            with tarfile.open(fileobj=stream, mode="r|") as tar:
                for info in tar:
                    safe(info.name)
                    need(info.name in index and info.name not in seen, "each manifested original member exactly once")
                    seen.add(info.name)
                    row = index[info.name]
                    need(info.mode == int(row["mode"], 8) and info.uid == row["uid"] and info.gid == row["gid"],
                         "every original member mode/uid/gid")
                    if info.isdir():
                        need(row["kind"] == "directory", "exact directory kind")
                    elif info.issym():
                        need(row["kind"] == "symlink" and info.linkname == row["target"], "complete symlink identity")
                    elif info.islnk():
                        safe(info.linkname)
                        need(row["kind"] == "file" and info.linkname == row["hardlink_to"], "complete hardlink identity")
                    else:
                        need(info.isfile() and row["kind"] == "file" and info.size == row["size"],
                             "every actual complete regular file extent")
                        payload = tar.extractfile(info)
                        need(payload is not None, "whole original file stream")
                        read = DigestReader(payload)
                        chunks = []
                        while True:
                            chunk = read.read(1 << 20)
                            if not chunk:
                                break
                            if info.name in wanted:
                                chunks.append(chunk)
                                captured_bytes += len(chunk)
                                need(info.size <= 96 << 20 and captured_bytes <= 512 << 20,
                                     "bounded selected original evidence")
                        fact = dict(bytes=read.size, sha256=read.digest.hexdigest())
                        need(fact == dict(bytes=row["size"], sha256=row["sha256"]),
                             "every original regular file SHA-256 and extent: " + info.name)
                        regular_hashes[info.name] = fact
                        if info.name in wanted:
                            selected[info.name] = b"".join(chunks)
            while stream.read(1 << 20):
                pass
            need(stream.size == TAR["bytes"] and stream.digest.hexdigest() == TAR["sha256"],
                 "whole sequential TAR SHA-256 including padding and EOF")
        need(seen == set(index), "all29157 original members visited")
        for name, row in index.items():
            if row["kind"] != "file" or "hardlink_to" not in row:
                continue
            chain, at = set(), name
            while at not in regular_hashes:
                need(at not in chain and at in index and "hardlink_to" in index[at],
                     "original hardlink resolves only within exact archive")
                chain.add(at)
                at = index[at]["hardlink_to"]
            need(regular_hashes[at] == dict(bytes=row["size"], sha256=row["sha256"]),
                 "every hardlink has exact full resolved content identity")
            if name in wanted:
                need(at in selected, "selected hardlink payload retained")
                selected[name] = selected[at]
        native_readback = zipped.read("native-member-readback.json")
    key = lambda value: (value.st_dev, value.st_ino, value.st_mode, value.st_size,
                         value.st_mtime_ns, value.st_ctime_ns)
    need(key(before) == key(args.zip.stat()), "entire original downloaded archive unchanged")
    need(set(SELECTED) <= set(selected), "all exact bitwise source-admission failure inputs and streams present")
    args.output.mkdir()
    selected_dir = args.output / "selected"
    selected_dir.mkdir()
    for name, raw in selected.items():
        path = selected_dir / safe(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)
    with (args.output / "native-member-readback.json").open("xb") as stream:
        stream.write(native_readback)
    for relative, raw in local_sources.items():
        need(selected["workspace/" + relative] == raw
             and (repository / relative).read_bytes() == raw,
             "every complete actually archived dependency equals the frozen source-only import")
    source = selected[PARENT]
    need(identity(source)["sha256"] == patch.PARENT_SHA,
         "the entire actual supplied acquire2440 source has its strict fixed identity")
    functions = data["primitives"].functions(source)
    need(len(functions) == 2440 and patch.HEADER + b"".join(functions.values()) == source,
         "all2440 actual parent functions cover every source byte")
    admission = json.loads(selected[ROOT + "application/acquire2440/source-admission.json"])
    need(admission["source"] == identity(source) and admission["functions"] == 2440,
         "the full recorded acquire2440 source proof binds the actual failed-child input")
    candidate = json.loads(selected[ROOT + "application/candidate.json"])
    need(candidate["status"] == "FAIL_COMPLETE2468_BITWISE_CFG_BUILD"
         and candidate["functions"] == 2468
         and not candidate["native_application_built"] and not candidate["native_application_executed"]
         and not candidate["tests_executed"] and not candidate["runtime_qualified"],
         "retain the actual2468 source-stage failure without build or numerical qualification")
    declared = candidate["sources"]["acquire2440"]
    need({key:declared[key] for key in ("bytes", "sha256")} == identity(source)
         and declared["functions"] == 2440,
         "the exact source selected by the actual complete coordinator")
    receipt = json.loads(selected[ROOT + "application/processes/bitwise2443/runner.json"])
    stdout = selected[ROOT + "application/processes/bitwise2443/runner.stdout"]
    stderr = selected[ROOT + "application/processes/bitwise2443/runner.stderr"]
    original_workspace = Path(manifest["source_roots"]["workspace"])
    original_parent = Path(manifest["source_roots"]["runner-temp"]) / Path(PARENT).relative_to("runner-temp")
    expected_argv = ["/usr/bin/python3.12", "-I", "-S", "-B", str(original_workspace / PATCH),
                     "--parent", str(original_parent), "--output", str(original_parent.parents[1] / "bitwise2443")]
    need(receipt == candidate["processes"]["bitwise2443"] and receipt["argv"] == expected_argv
         and receipt["started"] and receipt["exit_code"] == 1
         and receipt["stdout_EOF"] and receipt["stderr_EOF"]
         and not receipt.get("timed_out") and not receipt["forced_cleanup"]
         and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"]
         and receipt["timeout_seconds"] == 1800
         and identity(stdout) == dict(bytes=receipt["stdout_bytes"], sha256=receipt["stdout_sha256"])
         and identity(stderr) == dict(bytes=receipt["stderr_bytes"], sha256=receipt["stderr_sha256"])
         and stdout == b"" and identity(stderr) == dict(bytes=902,
             sha256="4014d8f27dbf972c26206633782190f9dc7afb98586c14cc3580d478ebaa55dd")
         and stderr.decode().splitlines()[-1] == "ValueError: " + FAILURE,
         "the complete actual original failed process, exact argv and both original streams")
    need(ROOT + "application/native/heptatorch" not in index
         and ROOT + "application/cold2/native/heptatorch" not in index,
         "neither final2468 cold binary exists in the complete original archive")
    current_rows, mismatches = {}, {}
    for name, expected in data["current"].items():
        actual = functions.get(name)
        same = actual == expected
        row = dict(expected=identity(expected), actual=identity(actual) if actual is not None else None,
                   every_byte_equal=same)
        current_rows[name] = row
        if not same:
            mismatches[name] = dict(**row, expected_utf8=expected.decode(),
                                   actual_utf8=actual.decode() if actual is not None else None)
    fixed_rows = {}
    for name, fact in ledger["original_fixed_helper_identities"].items():
        actual = functions.get(name)
        fixed_rows[name] = dict(expected=fact, actual=identity(actual) if actual is not None else None,
                               every_byte_identity_equal=actual is not None and identity(actual) == fact)
    original_rows = {}
    for row in ledger["whole_original_derivations"]:
        expected = data["originals"][row["new_name"]]
        actual = functions.get(row["original_name"])
        original_rows[row["new_name"]] = dict(original_name=row["original_name"],
            expected=identity(expected), actual=identity(actual) if actual is not None else None,
            every_byte_equal=actual == expected)
    old = local_sources["tools/current_runtime/rankn_i64_bitwise_v1/added/" + FALLBACK + ".hepta"]
    unary = local_sources["tools/current_runtime/rankn_i64_unary_v1/after/command.hepta"]
    rows = [
        dict(before='{"value":154}', after='{"value":157}', count=1),
        dict(before='"rankn_index_select_command"', after='"rankn_i64_unary_command"', count=1),
        dict(before='"rankn_index_select_previous_command"', after='"rankn_i64_unary_previous_command"', count=1),
    ]
    mapped = patch.edit(old, rows)
    need(unary.count(b"fn command(") == 1
         and mapped == unary.replace(b"fn command(", ("fn " + FALLBACK + "(").encode(), 1)
         and identity(mapped) == dict(bytes=782,
             sha256="5179a72e7378a388a11353b47675df40bdc1f82a94ef0eee864a9e6d95516818")
         and data["primitives"].abi(old) == data["primitives"].abi(mapped),
         "two independent whole-source derivations of the historical combined fallback and original ABI")
    current = functions[FALLBACK]
    mapping = dict(original_standalone=identity(old), preceding_unary_command=identity(unary),
        combined=identity(mapped), actual=identity(current), every_actual_byte_equal=current == mapped,
        original_to_combined_edits=rows, complete_original_standalone_inverse=True,
        complete_preceding_unary_inverse=True,
        complete_composition_source=SOURCES["tools/current_runtime/rankn_kernels_v1/compose.py"],
        complete_components_source=SOURCES["tools/current_runtime/rankn_kernels_v1/components.json"],
        original_standalone_utf8=old.decode(), complete_preceding_unary_utf8=unary.decode(),
        actual_current_utf8=current.decode())
    original_error = None
    try:
        patch.apply(source, identity(source))
    except ValueError as error:
        original_error = str(error)
    need(original_error == FAILURE, "the unchanged original whole-parent patch reproduces its exact source refusal")
    for relative, raw in local_sources.items():
        need((repository / relative).read_bytes() == raw,
             "every frozen original producer unchanged after the exact source refusal")
    report = dict(schema="heptatorch.bitwise2468.original-parent-failure-diagnostic.v1",
        status="PASS_READ_ONLY_EXACT2468_BITWISE_PARENT_FAILURE_DIAGNOSTIC",
        original_artifact=ARTIFACT, complete_archive=TAR,
        original_failure_preserved=True, original_build_status=candidate["status"],
        original_complete_candidate=candidate, original_failed_process=receipt,
        original_stderr=dict(**identity(stderr), utf8=stderr.decode(), hex=stderr.hex()),
        actual_source=identity(source), actual_parent_functions=len(functions),
        actual_parent_source_admission=admission, original_patch_source=SOURCES[PATCH],
        all_declared_current_parent_functions=current_rows,
        all_current_parent_mismatches=mismatches,
        current_parent_contract_functions=len(current_rows),
        current_parent_mismatch_count=len(mismatches),
        all_declared_original_fixed_helpers=fixed_rows,
        original_fixed_helper_mismatch_count=sum(not row["every_byte_identity_equal"] for row in fixed_rows.values()),
        all_four_original_derivation_parent_bodies=original_rows,
        original_derivation_parent_mismatch_count=sum(not row["every_byte_equal"] for row in original_rows.values()),
        combined_fallback_source_mapping=mapping,
        exactly_one_combined_fallback_mismatch=(set(mismatches) == {FALLBACK} and current == mapped),
        complete_frozen_sources={name:identity(raw) for name,raw in local_sources.items()},
        all_original_archive_bytes_verified=True, complete_original_member_count=len(seen),
        complete_selected_member_identities={name:identity(raw) for name,raw in selected.items()},
        source_refusal_reproduced_without_native_execution=True,
        compiler_invoked_by_diagnostic=False, native_invoked_by_diagnostic=False,
        HIA_source_edited=False, original_limits_or_predicates_edited=False,
        original_failure_reclassified_as_build_pass=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    dump(args.output / "diagnostic.json", report)
    print(json.dumps(report, sort_keys=True, allow_nan=False), flush=True)
    for name, row in mismatches.items():
        print(json.dumps(dict(record="complete-original-current-parent-mismatch",
                              name=name, **row), sort_keys=True, allow_nan=False), flush=True)
    print(json.dumps(dict(record="complete-combined-fallback-source-mapping",
                          **mapping), sort_keys=True, allow_nan=False), flush=True)


if __name__ == "__main__":
    main()
