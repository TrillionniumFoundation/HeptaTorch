#!/usr/bin/env python3
"""Cold-build unified216 from exact1988 and three complete actual child builds."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import subprocess
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE_SHA = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
FUNCTIONS = 2019
COMPOSER_SHA = "b6c57bccd64540e227ee6c0d4cdc8ced3a1eec65a7bfdc31d17ab05401396d21"
CHILDREN_SHA = "d09c0e45aa48ee666378c196ec77db047fbfe0232fec12e50a4c51637d61575a"
PREFIX = "hiatvjp216"
ARTIFACT_READER_SHA = "60c932253ddcb7e983f1fcdfd2afd8a6b251a1a43ab893723502526160981e38"
PARENT_READER = ROOT / "tests/typed_view_vjp_common_v1/build_binding.py"
PARENT_READER_SHA = "34cc4ec4e7174a19bad1eadeb16ccb7903347c057f43a091d6cba49ce3c66a3e"
CHILD_READERS = {
    "213": ("tests/typed_view_vjp_geometry_common_v1/build_binding.py",
            "4874c82cc3bea6a7b41f1941a0dd64e0b1b06b5dd4b57f8b96042a90902830f3"),
    "214": ("tests/typed_view_vjp_empty_alias_v1/build_binding.py",
            "863d807ebe0267f91483de9eaaddf4bc42924183b81117731427002608831058"),
    "215": ("tests/typed_view_vjp_zero_stride_v1/build_binding.py",
            "a2da3d82ca89e2fb05e7d7364570e12c97d1744204f1e510279b3d5aea2ac337"),
}
PINNED = {
    "tests/native_extensions_v3/cold_pair.py": "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58",
    "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de",
    "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
    "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e",
    "tools/current_runtime/linker_input32_v1/portable.py": "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a",
    "tools/stack_budget/inspect_stack.py": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92",
}
TOOLS = {"compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
         "linker": "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"}

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete input: " + str(path))
    raw = path.read_bytes()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
    need(fields(before) == fields(path.lstat()) and len(raw) == before.st_size, "stable complete input")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def load(path, pin, name):
    path = Path(path)
    need(identity(path)["sha256"] == pin, "whole fixed build reader: " + str(path))
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == pin, "unchanged code bytes before compile")
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def current_inventory(repository, child_readers):
    repository = Path(repository).resolve(strict=True)
    need(set(child_readers) == set(CHILD_READERS), "all three exact child reader paths")
    readers = {k: Path(v).resolve(strict=True) for k, v in child_readers.items()}
    paths = {p for p in HERE.rglob("*") if p.is_file() and p.suffix in (".py", ".hepta", ".json")}
    paths |= {repository / name for name in PINNED}
    paths |= set(readers.values())
    paths.add(PARENT_READER)
    paths.add(repository / "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py")
    result = {str(p): identity(p) for p in sorted(paths)}
    need(result[str(PARENT_READER)]["sha256"] == PARENT_READER_SHA, "whole unchanged1988 reader")
    for name, pin in PINNED.items():
        need(result[str(repository / name)]["sha256"] == pin, "fixed complete build dependency")
    for opcode, path in readers.items():
        need(result[str(path)]["sha256"] == CHILD_READERS[opcode][1], "entire fixed child reader" + opcode)
    need(result[str(HERE / "compose.py")]["sha256"] == COMPOSER_SHA
         and result[str(HERE / "children.json")]["sha256"] == CHILDREN_SHA,
         "entire fixed combined composer and final child source manifest")
    need(result[str(HERE / "artifacts37.py")]["sha256"] == ARTIFACT_READER_SHA,
         "entire fixed37-unit artifact reader adapter")
    return result

def bind_children(sources, readers, manifest):
    need(set(sources) == set(readers) == set(CHILD_READERS), "every actual child source/reader")
    result = {}
    for opcode in ("213", "214", "215"):
        source = Path(sources[opcode]).resolve(strict=True)
        reader_path = Path(readers[opcode]).resolve(strict=True)
        need(source.name == "runtime.hepta" and source.parent.name == "native",
             "complete actual child native source")
        reader = load(reader_path, CHILD_READERS[opcode][1], "whole_child_" + opcode + "_reader")
        binding = reader.bind_current(source.parent / "build.json", source.parent / "heptatorch")
        declaration = manifest["children"][opcode]
        need(binding["functions"] == declaration["functions"]
             and binding["source_sha256"] == declaration["source_sha256"]
             and binding["complete_build_custody_rechecked"]
             and binding["all_external_build_inputs_rechecked"]
             and binding["complete_parent_and_original_source_inverses_rechecked"],
             "complete actual child image and its original1988 ancestry")
        result[opcode] = dict(source=str(source), reader=str(reader_path),
                              reader_sha256=CHILD_READERS[opcode][1], binding=binding)
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "compiler", "linker", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for opcode, (default, _) in CHILD_READERS.items():
        parser.add_argument("--child" + opcode, type=Path, required=True)
        parser.add_argument("--reader" + opcode, type=Path, default=ROOT / default)
    parser.add_argument("--repository", type=Path, default=ROOT)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete cold build")
    need(len(SOURCE_SHA) == 64 and FUNCTIONS > 1988 and len(CHILDREN_SHA) == 64,
         "final combined source identity is required before any cold build")
    repository = args.repository.resolve(strict=True)
    parent = args.parent.resolve(strict=True)
    sources = {k: getattr(args, "child" + k).resolve(strict=True) for k in CHILD_READERS}
    readers = {k: getattr(args, "reader" + k).resolve(strict=True) for k in CHILD_READERS}
    need(parent.name == "runtime.hepta" and parent.parent.name == "native",
         "complete actual common1988 native parent")
    inventory = current_inventory(repository, readers)
    composer = load(HERE / "compose.py", COMPOSER_SHA, "fixed_complete_combined216_composer")
    manifest, _ = composer.specification()
    reader = load(PARENT_READER, PARENT_READER_SHA, "complete_common1988_parent")
    parent_binding = reader.bind_current(parent.parent / "build.json", parent.parent / "heptatorch")
    need(parent_binding["source_sha256"] == composer.PARENT_SHA and parent_binding["functions"] == 1988,
         "whole exact common1988 source ancestry")
    child_bindings = bind_children(sources, readers, manifest)
    native_tools = {name: getattr(args, name).resolve(strict=True) for name in TOOLS}
    for name, path in native_tools.items():
        need(identity(path)["sha256"] == TOOLS[name], "entire fixed native tool: " + name)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    partition = repository / "tools/current_runtime/integrated_is_set_to1317_v1"
    def run(path, values):
        subprocess.run([sys.executable, "-I", "-S", "-B", str(path), *map(str, values)],
                       cwd=repository, check=True)
    compose_args = ["--parent", parent, "--output", output / "composed"]
    for opcode in ("213", "214", "215"):
        compose_args.extend(["--child" + opcode, sources[opcode]])
    run(HERE / "compose.py", compose_args)
    admission = json.loads((output / "composed/source-admission.json").read_bytes())
    need(admission["functions"] == FUNCTIONS and admission["source_sha256"] == SOURCE_SHA
         and admission["complete_parent_inverse"] and admission["complete_child_source_inverses"]
         and admission["complete_admission_prefix_and_seed_inverse"]
         and admission["every_child_non_dispatch_body_preserved"],
         "complete exact combined image and all full inverses")
    run(partition / "partition_portable.py", ["--runtime", output / "composed/aggregate.hepta",
        "--rng", partition / "rng03.hepta", "--owners", partition / "owners.hepta",
        "--name", "common-typed-view-combined216-v1", "--prefix", PREFIX, "--output", output / "source"])
    run(repository / "tools/current_runtime/linker_input32_v1/portable.py", [
        "--manifest", output / "source/manifest.json", "--source-root", output / "source",
        "--compiler", native_tools["compiler"], "--linker", native_tools["linker"],
        "--output", output / "native"])
    report = json.loads((output / "native/build.json").read_bytes())
    need(report["status"] == "PASS_NATIVE_BUILD_ONLY" and report["functions"] == FUNCTIONS
         and report["units_planned"] == 37 and report["source_sha256"] == SOURCE_SHA
         and report["objects_reused"] is False and report["all_inputs_unchanged"] is True,
         "fresh complete37-unit combined native build")
    need(current_inventory(repository, readers) == inventory, "all complete build source inputs unchanged")
    need(reader.bind_current(parent.parent / "build.json", parent.parent / "heptatorch") == parent_binding,
         "whole actual common1988 ancestry unchanged")
    need(bind_children(sources, readers, manifest) == child_bindings,
         "all three whole child builds and all their ancestors unchanged")
    artifacts_reader = load(HERE / "artifacts37.py", ARTIFACT_READER_SHA, "whole37_unit_artifact_reader")
    artifacts = artifacts_reader.bind(output / "native", FUNCTIONS, PREFIX, repository)
    need(len(artifacts["artifacts"]) == 117, "every complete source, object, tool and compile/link stream")
    result = dict(schema="heptatorch.common-typed-view-combined.cold-build.v1", status="PASS_NATIVE_BUILD_ONLY",
        source_sha256=SOURCE_SHA, native_sha256=report["native_sha256"], functions=FUNCTIONS, units=37,
        repository=str(repository), source_files=inventory, source_admission=admission,
        parent_build_directory=str(parent.parent), parent_binding=parent_binding,
        child_builds=child_bindings, complete_native_artifacts=artifacts,
        native_artifact_reader_full_inverse=artifacts_reader.proof(repository),
        parent_or_child_native_acceptance_inherited=False, runtime_qualified=False,
        automatic_backward=False, full_pytorch_rewrite_complete=False)
    (output / "candidate.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("schema","status","source_sha256","native_sha256",
        "functions","units","runtime_qualified","automatic_backward","full_pytorch_rewrite_complete")}, sort_keys=True))

if __name__ == "__main__":
    main()
