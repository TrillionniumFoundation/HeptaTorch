#!/usr/bin/env python3
"""Read the exact failed2461 compiler input/receipt/streams without executing HIA, native code or a compiler."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tarfile
import types
import zipfile

ARTIFACT = dict(id=16969967216, run_id=49730913966, job_id=153197656719,
    head_sha="644a87d95474931dcf9f1397d971c79f1b4a615b", bytes=1936766540,
    sha256="a874bee6dc526ce4912333de62c2751faeb121c22c0b37536ac462480f5e9274")
TAR = dict(bytes=3594362880, members=29093,
    sha256="62c6d8146f862bc586128f4f0c4527b86bf7fbf7ddc011d98ad4524a89e0df1c")
ROOT = "runner-temp/hia-nested-options-int32-public-ad-direct-layout/"
NATIVE = ROOT + "application/native/"
UNIT = "hianestedint32publicaddirectlayout_02"
FAILURE = "native tool refused: " + UNIT
SELECTED = (
    NATIVE + "build.json", NATIVE + "manifest.json", NATIVE + "runtime.hepta",
    NATIVE + UNIT + ".hepta", NATIVE + UNIT + ".stderr", NATIVE + UNIT + ".o",
    ROOT + "application/candidate.json", ROOT + "application/source/manifest.json",
    ROOT + "application/composed/aggregate.hepta", ROOT + "application/composed/source-admission.json",
    ROOT + "application/processes/native1/runner.json",
    ROOT + "application/processes/native1/runner.stdout",
    ROOT + "application/processes/native1/runner.stderr",
)
SOURCES = {
    "tools/current_runtime/linker_image16_v1/portable.py": "2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d",
    "tools/current_runtime/linker_input32_v1/portable.py": "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a",
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/derive.py": "c459e09950b51921c57c05a43415a3ca984e6d816441b45448dc165a82309035",
    "tests/nested_options_int32_public_ad_direct_layout_v1/binding.py": "6c8979d276c00e6f39537f15195f739824e6fca466bfe45259d749afd667c21b",
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/compose.py": "ce87cd2d5a4ff8c9f9687cd9a40ee346a0262fa6a2e1f367af75b05b282c29d3",
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/kernels.hepta": "b34c4a6ba5fe8ccfbe38506bac2783f24ab71fcbcc25e3652e0975c145868f95",
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/changes.hepta": "36169e793b51de035f2589c15d5a144b0333d9f15070ec42e313eae0838e6e57",
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/patch.py": "0176571bd3d81c2fc9ac74348387e849b2a343994356c9dc663112637c385853",
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/source-edits.json": "afd5a463b75798e362d9bdec69e62b2dc9bdf02c807e1a80433194a82df01c7e"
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
    for name in ("zip", "metadata", "output"):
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
        source_paths = [ROOT + "application/composed/aggregate.hepta",
                        ROOT + "application/native/runtime.hepta"]
        need(all(name in index and index[name]["kind"] == "file" for name in source_paths),
             "both complete actually submitted runtime copies retained")
        wanted = set(SELECTED) | {"workspace/" + name for name in SOURCES} | set(source_paths)
        wanted.update(name for name, row in index.items()
                      if name.startswith(NATIVE) and row["kind"] == "file"
                      and name.endswith((".hepta", ".stderr")))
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
        need(seen == set(index), "all29093 original members visited")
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
    need(set(SELECTED) <= set(selected), "all exact compile failure inputs and streams present")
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
    early_input = selected[NATIVE + UNIT + ".hepta"]
    early_stderr = selected[NATIVE + UNIT + ".stderr"]
    print(json.dumps(dict(record="complete-archive-verified-original-compiler-stderr", unit=UNIT,
        **identity(early_stderr), utf8=early_stderr.decode("utf-8", errors="backslashreplace"),
        hex=early_stderr.hex()), sort_keys=True, allow_nan=False), flush=True)
    print(json.dumps(dict(record="complete-archive-verified-original-compiler-input", unit=UNIT,
        **identity(early_input), utf8=early_input.decode("utf-8")), sort_keys=True, allow_nan=False), flush=True)
    for name, pin in SOURCES.items():
        need(identity(selected["workspace/" + name])["sha256"] == pin,
             "whole original frozen source producer: " + name)
    parser_path = "workspace/tools/current_runtime/linker_input32_v1/portable.py"
    parser_raw = selected[parser_path]
    source_parser = types.ModuleType("exact_original_complete_portable_source_parser")
    source_parser.__file__ = str(Path(parser_path).resolve())
    exec(compile(parser_raw, parser_path, "exec", dont_inherit=True, optimize=0), source_parser.__dict__)
    need(source_parser.__name__ != "__main__"
         and source_parser.COMPILER == "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
         "whole original portable module imported only for its unchanged strict source parser")
    build = json.loads(selected[NATIVE + "build.json"])
    need(build["schema"] == "heptatorch.complete-runtime-build.v1"
         and build["status"] == "FAIL" and build["error"] == FAILURE
         and build["functions"] == 2461 and build["complete_core_bodies_matched"] == 2461
         and not any(build[name] for name in (
             "objects_reused", "historical_runtime_executed", "result_executable_executed",
             "torch_executed", "runtime_qualified", "full_pytorch_rewrite_complete")),
         "exact original compiler failure and unexecuted runtime scope retained")
    candidate = json.loads(selected[ROOT + "application/candidate.json"])
    manifest_raw = selected[NATIVE + "manifest.json"]
    need(manifest_raw == selected[ROOT + "application/source/manifest.json"]
         and identity(manifest_raw)["sha256"] == build["manifest_sha256"],
         "whole original planned and actually submitted manifests equal")
    manifest = json.loads(manifest_raw)
    source = selected[source_paths[0]]
    need(all(selected[path] == source for path in source_paths)
         and identity(source)["sha256"] == build["source_sha256"] == manifest["runtime"]["sha256"]
         and manifest["runtime"]["functions"] == 2461,
         "every complete runtime copy equals the actually checked compiler source")
    functions = complete_functions(source, source_parser)
    header = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
    need(len(functions) == 2461 and source == header + b"".join(functions.values()),
         "every byte of the complete actual2461 HIA aggregate parsed without omission")
    admission = json.loads(selected[ROOT + "application/composed/source-admission.json"])
    need(admission["source"] == identity(source) and admission["functions"] == 2461,
         "actual complete receiving source admission binds every byte")
    entries = manifest["units"]
    need(type(entries) is list and len(entries) == build["units_planned"]
         and len({row["name"] for row in entries}) == len(entries),
         "actual full planner unit census without assuming any fixed current count")
    matched, unit_rows = {}, []
    for entry in entries:
        name = entry["name"]
        raw = selected[NATIVE + name + ".hepta"]
        need(identity(raw)["sha256"] == entry["sha256"], "complete actually submitted unit identity: " + name)
        definitions = complete_functions(raw, source_parser, unit=True)
        if name not in ("rng03", "owners"):
            for function, body in definitions.items():
                need(function not in matched and functions.get(function) == body,
                     "all actual partition bodies exactly match the complete runtime once")
                matched[function] = name
        unit_rows.append(dict(name=name, source=identity(raw), functions=len(definitions),
                              defined_functions=list(definitions)))
    need(set(matched) == set(functions), "all2461 runtime functions covered exactly once")
    receipts = [row for row in build["processes"] if row["name"] == UNIT]
    need(len(receipts) == 1 and build["processes"][-1] == receipts[0],
         "one exact final failed compiler child")
    receipt = receipts[0]
    unit_raw, stderr_raw, stdout_raw = (selected[NATIVE + UNIT + suffix] for suffix in (".hepta", ".stderr", ".o"))
    need(receipt["started"] and receipt["stdout_EOF"] and receipt["stderr_EOF"]
         and (receipt["exit_code"] != 0 or receipt["stderr_bytes"] > 0)
         and receipt["input_bytes"] == len(unit_raw) and receipt["input_sha256"] == identity(unit_raw)["sha256"]
         and identity(stderr_raw) == dict(bytes=receipt["stderr_bytes"], sha256=receipt["stderr_sha256"])
         and identity(stdout_raw) == dict(bytes=receipt["stdout_bytes"], sha256=receipt["stdout_sha256"]),
         "complete failed compiler payload and both streams agree with original child receipt")
    outer_receipt = json.loads(selected[ROOT + "application/processes/native1/runner.json"])
    outer_stderr = selected[ROOT + "application/processes/native1/runner.stderr"]
    need(identity(outer_stderr) == dict(bytes=90,
             sha256="301877744bcd975bccfc8ea514f2acf3ded727cbde6a1e47803614bd8b912763")
         and json.loads(outer_stderr) == {"status": "FAIL", "error": FAILURE},
         "exact original outer failure is retained separately from actual compiler stderr")
    tools = {}
    for relative, expected in (
        ("application/native/toolchain/stack-module-compiler",
         dict(bytes=729088, sha256="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")),
        ("toolchain/hepta-stack-budget/native/stack-module-compiler",
         dict(bytes=729088, sha256="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")),
        ("application/native/toolchain/stack-linker-session",
         dict(bytes=450560, sha256="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")),
    ):
        name = ROOT + relative
        need(name in index and index[name]["kind"] == "file"
             and expected == dict(bytes=index[name]["size"], sha256=index[name]["sha256"]),
             "whole exact actual compiler/linker snapshot identity")
        tools[name] = expected
    need(ROOT + "application/native/heptatorch" not in index
         and ROOT + "application/cold2/native/heptatorch" not in index,
         "the failed run has neither completed cold binary; no numerical qualification")
    failed_functions = complete_functions(unit_raw, source_parser, unit=True)
    function_rows = {}
    for name, body in failed_functions.items():
        first_line = body.splitlines()[0].decode("utf-8")
        declaration = re.fullmatch(r"fn ([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\) -> \(([^()]*)\) effects\(([^()]*)\) entry\(([^()]*)\)", first_line)
        need(declaration is not None, "complete actual failed-unit function ABI")
        arity = lambda text: len(text.split(",")) if text else 0
        blocks = re.findall(rb"^block ([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\)$", body, re.M)
        calls = re.findall(rb" = call\(([^()]*)\) \{", body)
        function_rows[name] = dict(source=identity(body),
            arguments=arity(declaration[2]), returns=arity(declaration[3]),
            blocks=len(blocks), maximum_block_arguments=max([arity(row[1].decode()) for row in blocks], default=0),
            calls=len(calls), maximum_call_arguments=max([arity(row.decode()) for row in calls], default=0),
            direct_callees=sorted(set(x.decode() for x in re.findall(rb'"function":"([A-Za-z_][A-Za-z0-9_]*)"', body))))
    parsed_stderr = None
    try:
        parsed_stderr = json.loads(stderr_raw)
    except (ValueError, UnicodeDecodeError):
        pass
    report = dict(schema="heptatorch.direct2461.original-compiler-failure-diagnostic.v1",
        status="PASS_READ_ONLY_EXACT2461_COMPILER_FAILURE_DIAGNOSTIC",
        original_artifact=ARTIFACT, complete_archive=TAR,
        original_failure_preserved=True, original_build_status=build["status"],
        original_error=build["error"], original_receiving_candidate=candidate,
        original_complete_build_report=build, original_outer_receipt=outer_receipt,
        original_failed_compiler_receipt=receipt,
        original_complete_compiler_stderr=dict(**identity(stderr_raw),
            utf8=stderr_raw.decode("utf-8", errors="backslashreplace"), hex=stderr_raw.hex(), json=parsed_stderr),
        original_complete_compiler_stdout=identity(stdout_raw),
        exact_failed_unit=dict(name=UNIT, source=identity(unit_raw), functions=function_rows),
        actual_source=identity(source), actual_runtime_functions=len(functions),
        actual_planned_units=len(entries), complete_unit_census=unit_rows,
        all_original2461_partition_bodies_equal_complete_runtime=True,
        complete_original_portable_source_parser=identity(parser_raw),
        original_whole_unit_import_export_ABI_and_limits_parser_unmodified=True,
        exact_original_tools=tools,
        complete_frozen_sources={name: identity(selected["workspace/" + name]) for name in SOURCES},
        whole_original_manifest=identity(manifest_raw),
        all_original_archive_bytes_verified=True, complete_original_member_count=len(seen),
        complete_selected_member_identities={name: identity(raw) for name, raw in selected.items()},
        compiler_invoked_by_diagnostic=False, native_invoked_by_diagnostic=False,
        HIA_source_edited=False, original_limits_or_predicates_edited=False,
        original_failure_reclassified_as_build_pass=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    dump(args.output / "diagnostic.json", report)
    print(json.dumps(report, sort_keys=True, allow_nan=False))
    print(json.dumps(dict(record="complete-original-failed-compiler-input", unit=UNIT,
        **identity(unit_raw), utf8=unit_raw.decode("utf-8")), sort_keys=True, allow_nan=False))
    for name in sorted(failed_functions):
        print(json.dumps(dict(record="complete-original-failed-unit-function", name=name,
            **function_rows[name], utf8=failed_functions[name].decode("utf-8")), sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
