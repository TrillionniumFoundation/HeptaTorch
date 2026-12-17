"""Bind one fixed native2849 complete cold build before and after original Saved4."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PROFILE = {'functions': 2849, 'linker': '63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68', 'native': 'a023fb12f4efea9bcaa8902c8bc2eb3c6f81b3b6741a8293d946c77c92df35aa', 'prefix': 'hiatypedleaf2849', 'source': '80205f134cbe38355687f0d3ab7ddcc86010e1f8b776247785faf6246409fb07', 'units': 54}
BUILDER = "01acec973687d5696fa8a882ded3b5d1b22b7990c59263251373315bac7514d6"
COMPOSER = "f1e26d7e5b7636c72a95990cca594c23ce69feb3df45f35cdfa3fb9dba7a98ff"
PARENT = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
READER = "f91c93b10c2456c5d48a1d82a5aaa09617f0da1e92c9a3a4a0bbfd80d4c6b6a2"
COLD_PAIR = "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"
PROTOCOL = "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
CLIENT = "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
_ACTIVE = {}

def need(value, message):
    if not value:
        raise ValueError(message)

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "whole ordinary input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before,k)==getattr(after,k) for k in fields) and len(raw)==before.st_size,
         "input stable throughout complete read")
    return raw

def identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def load(path, name):
    before = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(read(path)==before, "entire imported producer unchanged")
    return module

def save(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")

def census(root):
    result = {}
    for path in sorted(root.rglob("*")):
        need(not path.is_symlink(), "cold complete ordinary artifact tree")
        if path.is_file():
            result[str(path.relative_to(root))] = dict(**identity(path), mode=path.stat().st_mode & 0o7777)
    return result

def record(record, path):
    need(Path(record["path"]).resolve(strict=True)==Path(path).resolve(strict=True),
         "actual canonical recorded path")
    value = identity(path)
    need(value=={k:record[k] for k in ("bytes","sha256")}, "entire recorded input bytes")
    return value

def verify_build(build):
    """Bind the actual current image and every explicit complete ancestor."""
    build = Path(build).resolve(strict=True)
    config_path = HERE / "complete-cold-chain.json"
    config = json.loads(read(config_path))
    need(config["schema"] == "heptatorch.saved-successor.complete-cold-chain.v1"
         and config["target_profile"] == PROFILE
         and config["numerical_qualification_transferred"] is False,
         "explicit exact current target and complete ancestor scope")
    stages = config["stages"]
    need(len(stages) >= 3 and stages[0]["kind"] == "strict2831"
         and stages[0]["functions"] == 2831
         and Path(stages[-1]["build"]).resolve(strict=True) == build,
         "complete ordered2831-to-current actual cold chain")
    reader_path = HERE / "reader-repository/tools/current_runtime/linker_image16_v1/application_reader.py"
    original_reader = HERE / "reader-repository/tests/native_extensions_v3/cold_pair.py"
    need(identity(reader_path)["sha256"] == READER and identity(original_reader)["sha256"] == COLD_PAIR,
         "whole unchanged original artifact readers")
    proofs = []
    sources = []
    for index, stage in enumerate(stages):
        directory = Path(stage["build"]).resolve(strict=True)
        binding_path = HERE / stage["binding"]
        need(identity(binding_path)["sha256"] == stage["binding_sha256"],
             "whole fixed complete cold reader for every actual ancestor")
        implementation = load(binding_path, "saved_complete_chain_" + str(index))
        if stage["kind"] == "strict2831":
            proof = implementation.verify_build(directory)
            need(proof["profile"]["source"] == stage["source_sha256"]
                 and proof["profile"]["native"] == stage["native_sha256"]
                 and proof["all_cold_inputs_unchanged"] is True,
                 "complete original2831 cold proof with its complete source inverses")
            normalized = proof
        else:
            need(stage["kind"] == "complete-native", "explicit complete current reader")
            proof = implementation.bind(directory / "build.json", directory / "native/heptatorch",
                                        artifact_reader=reader_path)
            need(proof["functions"] == stage["functions"]
                 and proof["source_sha256"] == stage["source_sha256"]
                 and proof["native_sha256"] == stage["native_sha256"]
                 and proof["exact_full_artifact_reader"] is True
                 and proof["exact_source_reconstructed"] is True
                 and proof["independent_complete_parent_byte_inverse"] is True,
                 "every actual source, image, object, request, stream and producer")
            normalized = dict(proof, cold_root=str(directory),
                              actual_external_inputs=proof["original_inputs"])
        aggregate = read(directory / "aggregate.hepta")
        need(hashlib.sha256(aggregate).hexdigest() == stage["source_sha256"],
             "whole actual source in the ordered chain")
        bodies = {m[1].decode():m[0] for m in re.finditer(
            rb"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n", aggregate, re.M | re.S)}
        need(len(bodies) == stage["functions"]
             and len(re.findall(rb"^fn ", aggregate, re.M)) == stage["functions"],
             "all complete unique HIA functions")
        if index:
            top = json.loads(read(directory / "build.json"))
            parent = Path(top["parent"]["path"]).resolve(strict=True)
            need(read(parent) == sources[-1][0]
                 and record(top["parent"], parent)["sha256"] == stages[index-1]["source_sha256"],
                 "actual standalone parent bytes equal the preceding actual cold aggregate")
        sources.append((aggregate, bodies))
        proofs.append(normalized)
    expected = config["saved_function_pins"]
    need(set(expected) == {"to_view_root_retain", "to_view_base_node", "to_view_base_release",
         "to_view_audit", "publish_tensor", "retained_publish_original", "binary_saved_command",
         "saved_create", "saved_public_release", "tensor_row_release"},
         "all ten original Saved and ViewInfo production bodies")
    for name, row in expected.items():
        original = sources[0][1][name]
        need(dict(bytes=len(original),sha256=hashlib.sha256(original).hexdigest()) == row
             and all(bodies[name] == original for _, bodies in sources),
             "entire Saved and ViewInfo body unchanged throughout the actual chain")
    current = proofs[-1]
    before = census(build)
    top = json.loads(read(build / "build.json"))
    native = json.loads(read(build / "native/build.json"))
    need(top["schema"] == config["target_build_schema"]
         and top["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY"
         and top["functions"] == PROFILE["functions"]
         and top["units"] == PROFILE["units"]
         and top["native_processes"] == PROFILE["units"] + 1,
         "exact current actual cold population")
    need(top["all_inputs_unchanged"] is True and top["objects_reused"] is False
         and all(top[k] is False for k in ("native_executed", "Torch_executed", "runtime_qualified",
                  "component_numerical_qualification_transferred", "full_pytorch_rewrite_complete")),
         "original complete build-only scope")
    for role, path in (("source", build/"aggregate.hepta"), ("native", build/"native/heptatorch"),
                       ("native_build", build/"native/build.json"),
                       ("source_admission", build/"source-admission.json")):
        record(top[role], path)
    need(native["source_sha256"] == PROFILE["source"] and native["native_sha256"] == PROFILE["native"]
         and len(native["processes"]) == PROFILE["units"] + 1,
         "the exact actual current native image")
    parent = Path(top["parent"]["path"]).resolve(strict=True)
    composer = Path(top["composer"]["path"]).resolve(strict=True)
    builder = Path(top["builder"]["path"]).resolve(strict=True)
    support = Path(top["support_root"]).resolve(strict=True)
    partitioner = support / "tools/current_runtime/integrated_is_set_to1317_v1"
    portable = support / "tools/current_runtime/linker_image16_v1/portable.py"
    compiler = Path(top["tools"]["compiler"]["path"]).resolve(strict=True)
    linker = Path(top["tools"]["linker_image16"]["path"]).resolve(strict=True)
    rows = top["processes"]
    need(len(rows) == 3, "all complete current outer processes")
    flags = [rows[0]["argv"][0], "-I", "-S", "-B"]
    planned = [
        ("compose", 1200, [*flags, str(composer), "--parent", str(parent), "--output", str(build/"composed")]),
        ("partition", 1200, [*flags, str(partitioner/"partition_portable.py"), "--runtime", str(build/"aggregate.hepta"),
            "--rng", str(partitioner/"rng03.hepta"), "--owners", str(partitioner/"owners.hepta"),
            "--name", config["target_partition_name"], "--prefix", PROFILE["prefix"],
            "--output", str(build/"partition")]),
        ("cold-native", 1800, [*flags, str(portable), "--manifest", str(build/"partition/manifest.json"),
            "--source-root", str(build/"partition"), "--compiler", str(compiler), "--linker", str(linker),
            "--output", str(build/"native")])]
    outer = {}
    for (name, timeout, argv), terminal in zip(planned, rows, strict=True):
        directory = build/"processes"/name
        need(json.loads(read(directory/"terminal.json")) == terminal
             and terminal["argv"] == argv and terminal["exit_code"] == 0 and terminal["pid"] > 0
             and terminal["timed_out"] is False and terminal["stdout_EOF"] is True
             and terminal["stderr_EOF"] is True, "exact successful original outer request")
        need(json.loads(read(directory/"request.json")) ==
             dict(argv=argv, cwd=str(builder.parent.parents[2]), timeout_seconds=timeout),
             "complete exact original isolated process request")
        for stream in ("stdout", "stderr"):
            need(identity(directory/stream) == terminal[stream], "whole original process stream")
        need(terminal["stderr"]["bytes"] == 0, "clean original outer stderr")
        outer[name] = {f:identity(directory/f) for f in ("request.json", "terminal.json", "stdout", "stderr")}
    need(census(build) == before
         and all(census(Path(p["cold_root"])) == p["cold_census"]
                 and {path:identity(path) for path in p["actual_external_inputs"]} == p["actual_external_inputs"]
                 for p in proofs), "every current and ancestor cold artifact and full external input unchanged")
    return dict(profile=PROFILE, cold_root=str(build), cold_census=before,
        original_artifact_reader=current["native_artifact_binding"],
        source_admission=current["source_admission"], outer_processes=outer,
        complete_actual_Saved_and_ViewInfo_HIA_functions=expected,
        actual_external_inputs=current["actual_external_inputs"],
        all_cold_inputs_unchanged=True, source_recomposed_exactly=True,
        complete_original_artifact_reader=True, parent2831_complete_build=proofs[0],
        complete_ancestor_builds=proofs[:-1], independent_current_complete_build=current,
        complete_actual_cold_chain_config=identity(config_path),
        numerical_qualification_transferred=False)

def load_complete(custody,build,protocol,reference,expected_source,expected_image):
    build=Path(build).resolve(strict=True);protocol=Path(protocol).resolve(strict=True)
    need(reference is None and expected_source==PROFILE["source"] and expected_image==PROFILE["native"],
         "explicit finite native2849 Saved4 target, no historical reference transfer")
    before=verify_build(build)
    save(custody.output/"complete-build-before.json",before)
    paths=list(sorted(p for p in HERE.rglob("*") if p.is_file()))
    inverse=json.loads(read(HERE/"source-inverse.json"))
    paths += [Path(row["path"]) for row in inverse["originals"].values()]
    paths += [build/p for p in before["cold_census"]]
    paths += [Path(p) for p in before["actual_external_inputs"]]
    for parent in before["complete_ancestor_builds"]:
        paths += [Path(parent["cold_root"])/p for p in parent["cold_census"]]
        paths += [Path(p) for p in parent["actual_external_inputs"]]
    paths += [Path(p) for p in json.loads(read(build/"native/build.json"))["inputs"]]
    paths += [protocol,protocol.with_name("owner_client.py")]
    for path in dict.fromkeys(paths):
        custody.bind(path)
    custody.bind(protocol,PROTOCOL,"wire/protocol.py")
    custody.bind(protocol.with_name("owner_client.py"),CLIENT,"wire/owner_client.py")
    _ACTIVE[id(custody)]=dict(build=build,before=before)
    wire=load(protocol,"saved4_unchanged_original_wire")
    return wire,build/"native/heptatorch",json.loads(read(build/"build.json")),None

def finish_complete(custody):
    state=_ACTIVE.pop(id(custody))
    after=verify_build(state["build"])
    need(after==state["before"],"every complete actual cold artifact/source/process before and after Saved4")
    save(custody.output/"complete-build-after.json",after)
