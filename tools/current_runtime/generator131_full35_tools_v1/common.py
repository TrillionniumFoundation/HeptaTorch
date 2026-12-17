"""Read every byte of a fresh three-tool Generator build without running it."""
import hashlib
import json
from pathlib import Path
import stat
import struct
import sys
import types

SOURCE_FILES = {
    "tools/ci/linker_lookup_hoist_v1/audit.py": [
        6906,
        "fd3900fc5cb720813a6a9cb440664720c7629c0d"
    ],
    "tools/ci/linker_lookup_hoist_v1/bootstrap.py": [
        3585,
        "62f64dfe5965df40f4c2d21fc7744bc3721a8bcc"
    ],
    "tools/current_runtime/runtime_linker_image16_v1/source.py": [
        4326,
        "a73a9dc4d77f01580a1f5f2ed7bc2cd061334eae"
    ],
    "tools/current_runtime/legacy_session_linker_image16_v1/source.py": [
        4121,
        "df12c929c4e7f59aab43a6e4698a71783ec27fd1"
    ],
    "tools/current_runtime/runtime_linker_image16_v1/source/linker.hepta": [
        284515,
        "8dd0391fe7b5c37eb505a269f811f9ba130b54ab"
    ],
    "tools/current_runtime/legacy_session_linker_image16_v1/source/linker.hepta": [
        302972,
        "c12dd8f251ebbd4da18f497a7f79bdf4fe58ba8f"
    ],
    "tools/current_runtime/linker_image16_v1/source.py": [
        4069,
        "e2dd816ac224acbaa8cbf087d02c6c7fdf3bfa3a"
    ],
    "tools/current_runtime/linker_lookup_hoist_v1/source.py": [
        6732,
        "e03a5c4851ec95a74d7334254813417398ac564a"
    ],
    "tools/current_runtime/linker_lookup_hoist_v1/hoisted-f8.hepta": [
        3103,
        "3dc36f7e8320c9034e1533d37924e4b91e89c5fd"
    ],
    "tools/current_runtime/linker_lookup_hoist_v1/basis-f8.hepta": [
        2424,
        "4c35dcff293c899e2bc0978243a0d1d1af9c305a"
    ],
    "tools/current_runtime/entropy_linker/source/linker.hepta": [
        307121,
        "6dd4d1c790aacdf1f4aff8244c1a1d82913f4bd0"
    ]
}
SOURCE_PINS = {
    "entropy": (307808, "10af6af6cfa4bba55c4223273a94f48855a14f60ef88b2a88a6a2a8f681ebf5c"),
    "runtime": (284515, "e822bff94e5ea46d1e8ca5a7bd46c1f42b1b91300d53774c308a937c75a1f900"),
    "legacy": (302972, "e1094d16a229b896e6579a59a3def35dd57fa513da5e253da24c1aecffc9f9a5"),
}
NATIVE_PINS = {
    "entropy": (450560, "02efd32107e97dd327af1e46a16f672adbe717ea81406cbfe6574adca62eae33"),
    "runtime": (421888, "083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89"),
    "legacy": (446464, "c7f152c0d10368b6ad891c5af34334ab41f2e83726b635fe931236e2d25f66bb"),
}
COMPILER = (729088, "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
BRIDGE = (421888, "caf46f20eff1ae036a9a459151954bc1948da1f71e392d6649e00d8d751e7286")
SCHEMA = "heptatorch.generator131.full35-separate-tools-build.v1"
STATUS = "PASS_SIX_NATIVE_TOOL_BUILD_PROCESSES_ONLY"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
PRODUCTS = {
    "entropy": "generator-session-linker",
    "runtime": "stack-build/native/stack-linker-runtime",
    "legacy": "stack-build/native/stack-linker-session",
}


def need(ok, why):
    if not ok:
        raise ValueError("Generator full35 tools: " + why)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def pinned(raw, pin, why):
    need((len(raw), identity(raw)["sha256"]) == tuple(pin), "complete fixed " + why)
    return raw


def regular(path):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "canonical path: " + str(path))
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single-link regular file")
    raw = path.read_bytes()
    after = path.lstat()
    need(all(getattr(before, k) == getattr(after, k) for k in FIELDS), "stable complete read")
    return raw, dict(**identity(raw), mode=stat.S_IMODE(after.st_mode),
                     physical={k: getattr(after, k) for k in FIELDS})


def loaded(path, raw, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def capacity_original(helper, candidate):
    """Recover the complete fixed predecessor from the published candidate."""
    after = helper.functions(candidate)
    before = dict(after)
    for name, variable, old, new, purpose in reversed(helper.EDITS):
        old_instruction = helper.instruction(variable, old)
        new_instruction = helper.instruction(variable, new)
        need(before[name].count(new_instruction) == 1
             and old_instruction not in before[name], "exact inverse capacity instruction")
        before[name] = before[name].replace(new_instruction, old_instruction, 1)
    recovered = candidate
    for name in after:
        if before[name] != after[name]:
            need(recovered.count(after[name]) == 1, "one whole inverse source function")
            recovered = recovered.replace(after[name], before[name], 1)
    need(identity(recovered)["sha256"] == helper.ORIGINAL_SHA,
         "complete frozen predecessor content identity")
    rebuilt, proof = helper.transform(recovered)
    need(rebuilt == candidate, "complete candidate round trip through original transform")
    return recovered, proof


def sources(repository, bind):
    """Recompute complete old-to-new HIA inverses from independently fixed inputs."""
    root = Path(repository).resolve(strict=True)
    originals = {}
    for name, pin in SOURCE_FILES.items():
        value = bind(root / name)
        need(len(value) == pin[0] and git_blob(value) == pin[1],
             "fixed Git source bytes: " + name)
        originals[name] = value

    def helper(name, role):
        return loaded(root / name, originals[name], "generator_full35_tools_" + role)

    entropy = helper("tools/current_runtime/linker_image16_v1/source.py", "entropy_capacity")
    hoist = helper("tools/current_runtime/linker_lookup_hoist_v1/source.py", "entropy_lookup")
    runtime = helper("tools/current_runtime/runtime_linker_image16_v1/source.py", "runtime_capacity")
    legacy = helper("tools/current_runtime/legacy_session_linker_image16_v1/source.py", "legacy_capacity")
    parent, entropy_proof = entropy.transform(
        originals["tools/current_runtime/entropy_linker/source/linker.hepta"])
    candidate, lookup_proof = hoist.transform(parent)
    runtime_source = originals["tools/current_runtime/runtime_linker_image16_v1/source/linker.hepta"]
    legacy_source = originals["tools/current_runtime/legacy_session_linker_image16_v1/source/linker.hepta"]
    runtime_original, runtime_proof = capacity_original(runtime, runtime_source)
    legacy_original, legacy_proof = capacity_original(legacy, legacy_source)
    result = dict(entropy=candidate, runtime=runtime_source, legacy=legacy_source)
    proofs = dict(entropy_capacity=entropy_proof, entropy_lookup=lookup_proof,
                  runtime_capacity=runtime_proof, legacy_capacity=legacy_proof,
                  original_capacity_sources_reconstructed=dict(
                      runtime=identity(runtime_original), legacy=identity(legacy_original),
                      whole_round_trip_exact=True, original_physical_source_file_claimed=False))
    for name, value in result.items():
        pinned(value, SOURCE_PINS[name], name + " HIA source")
    for name, value in originals.items():
        need(bind(root / name) == value, "whole source unchanged after inverse: " + name)
    return result, proofs


def compilation_source(kind, raw):
    pinned(raw, SOURCE_PINS[kind], kind + " complete source")
    if kind == "entropy":
        need(raw.splitlines()[1] == b"exports(f0)" and raw.count(b"exports(") == 1,
             "original entropy export")
        return raw
    need(b"exports(" not in raw, "runtime/legacy original export population")
    header, tail = raw.split(b"\n", 1)
    return header + b"\nexports(f0)\n" + tail


def request(obj):
    return b"HIASTKL1" + struct.pack("<3Q", 1, 2, 0) + b"f0" + struct.pack("<Q", len(obj)) + obj


def readback(root, expected_build_sha256, bind=None):
    """Bind six real recorded native children, their sources and complete streams."""
    need(__debug__ and not sys.flags.optimize, "all original assertions enabled")
    root = Path(root).resolve(strict=True)
    reads = {}
    def read(path, digest=None):
        path = Path(path).absolute()
        raw, fact = regular(path)
        need(digest is None or fact["sha256"] == digest, "expected content identity")
        need(reads.setdefault(str(path), fact) == fact, "repeated physical identity")
        if bind is not None:
            need(bind(path, digest) == raw, "outer complete input binding")
        return raw
    raw = read(root / "build.json", expected_build_sha256)
    report = json.loads(raw)
    need(report["schema"] == SCHEMA and report["status"] == STATUS,
         "explicit successful independent tool build")
    need(report["actual_native_processes"] == 6 and report["actual_compiler_processes"] == 3
         and report["actual_linker_processes"] == 3 and report["compiler_rebuilt"] is False
         and report["bridge_rebuilt"] is False and report["application_executed"] is False
         and report["torch_executed"] is False and report["old_cold_build_modified"] is False
         and report["runtime_qualification_transferred"] is False
         and report["full_pytorch_rewrite_complete"] is False
         and report["original_entry_deadline_seconds"] == 30
         and report["native_tool_build_deadline_seconds"] == 120
         and report["all_inputs_unchanged"] is True and report.get("error") is None,
         "fixed build and application qualification boundaries")
    proof_root = root / "sources"
    expected_sources, proof = sources(proof_root, read)
    need(proof == report["source_inverses"]
         and json.loads(read(root / "source-inverses.json")) == proof,
         "every complete HIA source inverse replayed")
    bootstrap_path = proof_root / "tools/ci/linker_lookup_hoist_v1/bootstrap.py"
    bootstrap = loaded(bootstrap_path, read(bootstrap_path), "generator_full35_bootstrap_reader")
    capsule = read(root / "inputs/original-bootstrap-capsule.tar.xz")
    retained, manifest = bootstrap.admit(capsule)
    for name, value in retained.items():
        need(read(root / "inputs/bootstrap-originals" / name) == value,
             "complete retained bootstrap member: " + name)
    compiler = pinned(read(root / "inputs/stack-module-compiler"), COMPILER, "compiler")
    bridge = pinned(read(root / "inputs/bootstrap-bridge"), BRIDGE, "bridge")
    need(read(root / "stack-build/native/stack-module-compiler") == compiler,
         "same fixed compiler exposed to original cases")
    rows = report["processes"]
    labels = [action + "-" + kind for kind in ("entropy", "runtime", "legacy")
              for action in ("compile", "link")]
    need(type(rows) is list and [r["label"] for r in rows] == labels,
         "exact six ordered native processes")
    births = set()
    for index, row in enumerate(rows):
        label = labels[index]
        directory = root / "processes" / label
        need(json.loads(read(directory / "terminal.json")) == row, "complete original terminal")
        initial = json.loads(read(directory / "request.json"))
        unchanged = ("label", "argv", "environment", "shell", "cwd", "tool", "input", "deadline_seconds")
        need(all(initial[k] == row[k] for k in unchanged)
             and initial["started"] is False and initial["exit_code"] is None
             and initial["stdout_EOF"] is False and initial["stderr_EOF"] is False
             and initial["timed_out"] is False and initial["actual_executable_observed"] is False,
             "original prelaunch record retained")
        need(row["started"] is True and row["actual_executable_observed"] is True
             and type(row["exit_code"]) is int and row["exit_code"] == 0
             and row["stdout_EOF"] is True and row["stderr_EOF"] is True
             and row["timed_out"] is False and not row.get("error")
             and not row.get("forced_cleanup")
             and row["environment"] == {"PATH": ""} and row["shell"] is False
             and row["deadline_seconds"] == 120
             and type(row["elapsed_seconds"]) in (int, float)
             and 0 <= row["elapsed_seconds"] <= 120,
             "successful real process with unchanged 120-second build deadline")
        birth_raw = read(directory / "birth.proc-stat.bin")
        need(identity(birth_raw) == row["birth"], "complete original process birth")
        fields = birth_raw[birth_raw.rfind(b")") + 2:].split()
        pid = int(birth_raw.split(b" ", 1)[0])
        need(type(row["pid"]) is int and type(row["start_ticks"]) is int
             and pid == row["pid"] and int(fields[1]) == row["parent_pid"]
             and int(fields[19]) == row["start_ticks"]
             and (pid, row["start_ticks"]) not in births, "unique kernel process identity")
        births.add((pid, row["start_ticks"]))
        kind = ("entropy", "runtime", "legacy")[index // 2]
        tool = compiler if index % 2 == 0 else bridge
        expected_path = root / ("inputs/stack-module-compiler" if index % 2 == 0
                                else "inputs/bootstrap-bridge")
        need(row["argv"] == [str(expected_path)] and row["cwd"] == str(root)
             and row["tool"] == row["actual_proc_exe"] == identity(tool)
             and read(directory / "actual-exe.bin") == tool,
             "whole kernel-selected executable and exact original argv")
        values = {name: read(directory / (name + ".bin")) for name in ("input", "stdout", "stderr")}
        need(all(identity(values[name]) == row[name] for name in values)
             and values["stderr"] == b"", "all complete original streams")
        source = expected_sources[kind]
        need(read(root / "derived" / (kind + ".hepta")) == source,
             "whole derived source retained")
        compiled = compilation_source(kind, source)
        need(read(root / "derived" / (kind + "-compile.hepta")) == compiled,
             "explicit exact f0 export source")
        if index % 2 == 0:
            need(values["input"] == compiled and values["stdout"].startswith(b"\x7fELF")
                 and len(values["stdout"]) >= 64, "actual native HIA compilation")
        else:
            obj = read(root / "processes" / ("compile-" + kind) / "stdout.bin")
            need(values["input"] == request(obj), "whole actual object-to-link request")
            product = pinned(values["stdout"], NATIVE_PINS[kind], kind + " new native tool")
            need(read(root / PRODUCTS[kind]) == product, "actual complete linked product")
    need(set(report["products"]) == set(PRODUCTS), "complete product roles")
    for kind, relative in PRODUCTS.items():
        value, fact = regular(root / relative)
        need(report["products"][kind] == dict(path=relative, **identity(value), mode=fact["mode"])
             and fact["mode"] == 0o700, "actual product bytes and executable mode")
    need(read(root / "stack-build/native/stack-linker-entropy") ==
         read(root / "generator-session-linker"), "original case entropy-tool exposure")
    for name, expected in report["inputs"].items():
        value = read(Path(name), expected["sha256"])
        need(regular(name)[1] == expected and identity(value) ==
             {k: expected[k] for k in ("bytes", "sha256")}, "every original input stable")
    custody = json.loads(read(root / "custody.json"))
    paths = list(root.rglob("*"))
    need(all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in paths),
         "regular original result tree without links or special files")
    actual = {p.relative_to(root).as_posix() for p in paths if p.is_file()}
    need(custody["schema"] == "heptatorch.linker-lookup-hoist.complete-original-custody.v1"
         and custody["self_exclusions"] == ["custody.json"]
         and set(custody["files"]) | {"custody.json"} == actual
         and custody["file_count"] == len(custody["files"])
         and custody["complete_bytes"] == sum(x["bytes"] for x in custody["files"].values())
         and custody["every_original_read_twice"] is True,
         "complete immutable original result population")
    for name, row in custody["files"].items():
        need(read(root / name) is not None and regular(root / name)[1] == row,
             "complete original result bytes, mode and physical identity")
    for name, fact in reads.items():
        need(regular(name)[1] == fact, "all reader inputs unchanged")
    return dict(schema="heptatorch.generator131.full35-separate-tools-readback.v1",
        status="PASS_ALL_SIX_ORIGINAL_NATIVE_TOOL_PROCESSES_AND_SOURCES",
        build_sha256=identity(raw)["sha256"], actual_native_processes=6,
        original_result_files=custody["file_count"], original_result_bytes=custody["complete_bytes"],
        complete_reads=len(reads), input_manifest=reads, source_inverses=proof,
        original_entry_deadline_seconds=30, native_tool_build_deadline_seconds=120,
        original_cold_build_modified=False, application_executed_by_reader=False,
        torch_executed_by_reader=False, old_runtime_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
