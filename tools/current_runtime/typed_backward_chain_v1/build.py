#!/usr/bin/env python3
"""Cold-build the bounded multilevel typed op44 engine on complete common2043 ancestry."""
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
SOURCE_SHA = "3ccf2f4fe3d65179213d76ce161c9f3be2df52baffc017bbac2ec763f18f5296"
COMPOSER_SHA = "32ff9c7b50db1669056c02f490c1b3f41cc34a30d573cb852508dccb9ea87823"
PREFIX = "hiatback221"
PINNED = {
    "tests/typed_backward_combined_v1/build_binding.py": "e1a415409fe79cf39254e6e8ec4d66ff7933136d7487ebc94603be98f75cfe18",
    "tests/native_extensions_v3/cold_pair.py": "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58",
    "tools/current_runtime/rankn_adview_common_v1/compose.py": "058fc3ad248776f3e1ff44a72898d6e37022949ac6c8fd2ea57568af7542390f",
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
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(fields(before) == fields(path.lstat()) and len(raw) == before.st_size, "stable complete input")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def load(path, pin, name):
    need(identity(path)["sha256"] == pin, "whole fixed build reader: " + str(path))
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def current_inventory(repository):
    repository = Path(repository).resolve(strict=True)
    paths = {p for p in HERE.rglob("*") if p.is_file() and p.suffix in (".py", ".hepta", ".json")}
    paths |= {repository / name for name in PINNED}
    paths.add(repository / "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py")
    result = {str(p): identity(p) for p in sorted(paths)}
    for name, pin in PINNED.items():
        need(result[str(repository / name)]["sha256"] == pin, "fixed complete build dependency")
    need(result[str(HERE / "compose.py")]["sha256"] == COMPOSER_SHA, "entire fixed2069 composer")
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "compiler", "linker", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=ROOT)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete cold build")
    repository = args.repository.resolve(strict=True)
    parent = args.parent.resolve(strict=True)
    need(parent.name == "runtime.hepta" and parent.parent.name == "native",
         "complete actual common2043 native parent")
    inventory = current_inventory(repository)
    reader_name = "tests/typed_backward_combined_v1/build_binding.py"
    reader = load(repository / reader_name, PINNED[reader_name], "complete_common2043_parent")
    parent_binding = reader.bind_current(parent.parent / "build.json", parent.parent / "heptatorch")
    need(parent_binding["source_sha256"] == "d2dcab4179fcd712bcffe687687920227e40cc482f738e9a5e70043dc639518b"
         and parent_binding["native_sha256"] == "0fb77e7ed6e2f275782da4ccffc0aa83522c798171a8069f72bc188527e0b6fd"
         and parent_binding["functions"] == 2043 and parent_binding["units"] == 37
         and parent_binding["complete_build_custody_rechecked"] is True
         and parent_binding["complete_both_input_images_and_ancestry_rechecked"] is True,
         "whole exact common2043 source ancestry")
    native_tools = {name: getattr(args, name).resolve(strict=True) for name in TOOLS}
    for name, path in native_tools.items():
        need(identity(path)["sha256"] == TOOLS[name], "entire fixed native tool: " + name)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    partition = repository / "tools/current_runtime/integrated_is_set_to1317_v1"
    def run(path, values):
        subprocess.run([sys.executable, "-I", "-S", "-B", str(path), *map(str, values)],
                       cwd=repository, check=True)
    run(HERE / "compose.py", ["--parent", parent, "--output", output / "composed"])
    admission = json.loads((output / "composed/source-admission.json").read_bytes())
    need(admission["functions"] == 2069 and admission["source_sha256"] == SOURCE_SHA
         and admission["complete_parent_inverse"] and admission["unchanged_parent_functions"] == 2039
         and admission["complete_previous_source_inverse"]
         and admission["previous_source_inverse"]["sha256"] == "3b58cab4fad1793e15bbd62815c35ec44884972f6656598db9e404fa7b910604",
         "complete exact2069 source and whole2043 inverse")
    run(partition / "partition_portable.py", ["--runtime", output / "composed/aggregate.hepta",
        "--rng", partition / "rng03.hepta", "--owners", partition / "owners.hepta",
        "--name", "typed-backward-chain2069-v1", "--prefix", PREFIX, "--output", output / "source"])
    run(repository / "tools/current_runtime/linker_input32_v1/portable.py", [
        "--manifest", output / "source/manifest.json", "--source-root", output / "source",
        "--compiler", native_tools["compiler"], "--linker", native_tools["linker"],
        "--output", output / "native"])
    report = json.loads((output / "native/build.json").read_bytes())
    need(report["status"] == "PASS_NATIVE_BUILD_ONLY" and report["functions"] == 2069
         and report["units_planned"] == 38 and report["source_sha256"] == SOURCE_SHA
         and report["objects_reused"] is False and report["all_inputs_unchanged"] is True,
         "fresh complete 2069-function, 38-unit native build")
    need(current_inventory(repository) == inventory, "all complete authoring and build sources unchanged")
    need(reader.bind_current(parent.parent / "build.json", parent.parent / "heptatorch") == parent_binding,
         "complete actual common2043 ancestry unchanged")
    artifact_name = "tests/native_extensions_v3/cold_pair.py"
    artifacts_reader = load(HERE / "artifact_binding.py", "5625e696bb5ca77f86535eb17da264f4ae8afe412cac6b8ab1b0234a99826bcf", "complete_38_unit_artifact_reader")
    artifact_derivation = artifacts_reader.basis_check(repository)
    artifacts = artifacts_reader.bind(output / "native", 2069, PREFIX)
    need(len(artifacts["artifacts"]) == 120, "every actual source, object, stream and native tool")
    result = dict(schema="heptatorch.typed-backward-chain.cold-build.v1", status="PASS_NATIVE_BUILD_ONLY",
        source_sha256=SOURCE_SHA, native_sha256=report["native_sha256"], functions=2069, units=38,
        repository=str(repository), source_files=inventory, source_admission=admission,
        parent_build_directory=str(parent.parent), parent_binding=parent_binding,
        complete_native_artifacts=artifacts, artifact_reader_derivation=artifact_derivation,
        parent_native_acceptance_inherited=False,
        original1555_native_qualification_inherited=False, runtime_qualified=False,
        automatic_backward=False, full_pytorch_rewrite_complete=False)
    (output / "candidate.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("schema", "status", "source_sha256", "native_sha256",
        "functions", "units", "runtime_qualified", "automatic_backward",
        "full_pytorch_rewrite_complete")}, sort_keys=True))


if __name__ == "__main__":
    main()
