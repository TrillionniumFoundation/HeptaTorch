#!/usr/bin/env python3
"""Build/read the EXHA packet adapter using the actual complete933 native objects."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10"
IMAGE = "955800948b326b5457cc9b2e2b30cbeaa5d136799a4bb669c6c0675462a02284"
BUILD = "f66caa7e62d22c01b0e5cfeaf1dbbf36401ab939310b76b44fe3f84020c22df5"
RUNTIME = "2aa648d10bf46716413c12de51bf4e98b5be8ec706b0c62b6309d500123c73b3"
CONFIG = "f64802ca803f62fb4abdbc452ce0d0114d90baf59f343f9e6fbd30b341dbf7fa"
PROJECT = "eff368c58ad620ae5b25ca141fbe5c2a2b458b279c331631bf73f407da3cdcc7"
CONTRACT = "e4875da21a430ca9db9f35b1de9b4570fbd95b3fdf550c18ab62d4d083804f41"
OLD_BUILD = "76acf4532645bf7a40e512239d07eb9a2a42f765261e0c095a453a35bdf84d44"
OLD_SUPPORT = "d73ac65bfad6e3756771b889da94a1b61fd541c19d6e7be5b5b326feb3544a80"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "0c5176e3aa968631ae592b887c5dc3cf1e8e3f48f73593f076e9d7965ffacfd7"
INSPECTOR = "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
RENAMES = {"entry": "f64_packet_exha_entry", "putw": "f64_packet_exha_putw",
           "sqrt64": "f64_packet_exha_original_sqrt64"}
IMPORTS = {"getr", "add64", "sub64", "mul64", "div64", "widen32", "narrow64",
           "pack64", "exha_amd_f64_sqrt_word"}
sha = lambda raw: hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("F64 EXHA packet build: " + message)


def module(path, pin, name, bind=None):
    raw = bind(path, pin) if bind else path.read_bytes()
    need(sha(raw) == pin, "complete helper identity: " + str(path))
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def original_helpers(bind=None):
    old = module(ROOT / "tools/current_f64_consumer/build.py", OLD_BUILD,
                 "packet_original_build", bind)
    previous = sys.modules.get("build")
    try:
        sys.modules["build"] = old
        support = module(ROOT / "tools/current_f64_consumer/support.py", OLD_SUPPORT,
                         "packet_original_support", bind)
    finally:
        if previous is None:
            sys.modules.pop("build", None)
        else:
            sys.modules["build"] = previous
    return old, support


def prepare(current, admission_runtime, canonical, inputs):
    need(__debug__, "assertions enabled")
    inputs.bind(Path(__file__).resolve())
    inputs.bind(HERE / "project.py", PROJECT)
    inputs.bind(HERE / "source-contract.json", CONTRACT)
    project = module(HERE / "project.py", PROJECT, "packet_complete_projection", inputs.bind)
    inputs.bind(canonical, "264e9c5c4e8ea1834724cc0d8d859952016daffe4af330a8daa7745e7a5e5233")
    locked = json.loads(inputs.bind(HERE / "source-contract.json", CONTRACT))
    for relative, digest in locked["inputs"].items():
        inputs.bind(ROOT / relative, digest)
    program, projection = project.project(canonical)
    old, support = original_helpers(inputs.bind)
    inputs.bind(admission_runtime.with_name("run-config.json"), CONFIG)
    runtime = module(admission_runtime, RUNTIME, "packet_complete933_admission", inputs.bind)
    built, canonical800, inverse = runtime.bind_actual_build(current, inputs)
    need(built["source_sha256"] == SOURCE and built["native_sha256"] == IMAGE
         and built["functions"] == 933 and len(built["units"]) == 17
         and sha(inputs.bind(current / "build.json")) == BUILD,
         "the actual complete933 source/image/build/17-object chain")
    actual = project.functions(inputs.bind(current / "runtime.hepta", SOURCE))
    source_functions = project.functions(program)
    baseline = project.functions(inputs.bind(ROOT / project.ORIGINAL, project.ORIGINAL_SOURCE))
    need(len(source_functions) == 46 and len(actual) == 933, "complete source inventories")
    added = set(projection["appended_functions"])
    reused = set(source_functions) - set(RENAMES) - added
    need(len(added) == 32 and not (added & set(actual)),
         "the exact thirty-two EXHA profile functions are absent from complete933")
    need(len(reused) == 11 and all(source_functions[n] == actual.get(n) for n in reused),
         "all eleven original arithmetic/support bodies equal actual933")
    local = {RENAMES[n]: old.rename(source_functions[n], RENAMES)
             for n in source_functions if n in RENAMES}
    reverse = {v: k for k, v in RENAMES.items()}
    for name, renamed in RENAMES.items():
        restored = old.rename(local[renamed], reverse)
        need(restored == source_functions[name], "whole projected adapter symbol inverse")
        if name == "entry":
            need(restored.count(project.NEW_CALL) == 1,
                 "one selected EXHA packet call")
            restored = restored.replace(project.NEW_CALL, project.OLD_CALL, 1)
        need(restored == baseline[name], "whole original adapter inverse: " + name)
    calls = {v.decode() for body in local.values()
             for v in re.findall(rb'\{"function":"(\w+)"\}', body)}
    need(calls - set(local) == IMPORTS and not (set(local) & set(actual)),
         "exact nine current-object imports and collision-free local symbols")
    imports = []
    for name in sorted(IMPORTS):
        head = source_functions[name].splitlines(keepends=True)[0]
        declaration, count = re.subn(rb"entry\([^)]*\)\n$", b"external()\n", head)
        need(count == 1, "actual current external signature")
        imports.append(declaration)
    raw = (b"hia-asm.v1 hepta.hia.program.v8 f64_packet_exha_adapter\n"
           b"exports(f64_packet_exha_entry)\n" + b"".join(imports) + b"".join(local.values()))
    need(old.functions(raw) == local and len(local) == 3,
         "only the three physically derived adapter functions")
    profile_bodies = {n: b for n, b in source_functions.items() if n in added}
    profile_calls = {v.decode() for body in profile_bodies.values()
                     for v in re.findall(rb'\{"function":"(\w+)"\}', body)}
    profile_imports = profile_calls - added
    need(profile_imports == {"add64", "sub64", "mul64", "widen32", "pack64"},
         "all five exact soft-arithmetic profile imports")
    profile_declarations = []
    for name in sorted(profile_imports):
        need(source_functions[name] == actual[name], "actual profile arithmetic dependency")
        head = actual[name].splitlines(keepends=True)[0]
        declaration, count = re.subn(rb"entry\([^)]*\)\n$", b"external()\n", head)
        need(count == 1, "actual profile import signature")
        profile_declarations.append(declaration)
    profile_raw = (b"hia-asm.v1 hepta.hia.program.v8 f64_packet_exha_profile\n"
                   b"exports(exha_amd_f64_sqrt_word)\n"
                   + b"".join(profile_declarations) + b"".join(profile_bodies.values()))
    need(old.functions(profile_raw) == profile_bodies and len(profile_bodies) == 32,
         "complete new profile module contains every unchanged donor body")
    proof = dict(schema="heptatorch.f64-packet-exha-current-object-transition.v1",
        original_packet_sha256=project.ORIGINAL_SOURCE, independent_projection=projection,
        projected_program_sha256=sha(program), actual_current_source_sha256=SOURCE,
        actual_current_build_sha256=BUILD, actual_current_native_sha256=IMAGE,
        actual_current_functions=933, current_build_inverse=inverse,
        adapter_source_sha256=sha(raw), adapter_functions=3, symbol_renames=RENAMES,
        reused_actual_functions={n: sha(actual[n]) for n in sorted(reused)},
        original_packet_entry_call_changes=1, complete_adapter_inverse=True,
        external_calls=sorted(IMPORTS), all46_projected_bodies_accounted_for=True,
        new_profile_source_sha256=sha(profile_raw), new_profile_functions=32,
        new_profile_function_sha256={n: sha(b) for n, b in profile_bodies.items()},
        new_profile_external_calls=sorted(profile_imports),
        profile_previously_present_in_current933=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    inspector = module(ROOT / "tools/stack_budget/inspect_stack.py", INSPECTOR,
                       "packet_fixed_stack_inspector", inputs.bind)
    profile = json.loads(inputs.bind(ROOT / "tools/stack_budget/profile.json"))
    need(profile["compiler"]["executable_sha256"] == COMPILER
         and profile["linkers"]["runtime"]["executable_sha256"] == LINKER,
         "fixed actual module compiler and flat linker")
    objects, views, units = [], [], []
    for unit in built["units"]:
        name = unit["name"]
        source = inputs.bind(current / (name + ".hepta"), unit["source_sha256"])
        obj = inputs.bind(current / (name + ".o"), unit["object_sha256"])
        objects.append(obj)
        views.append(inspector.inspect(source, obj))
        units.append(dict(name=name, source_sha256=sha(source), object_sha256=sha(obj), bytes=len(obj)))
    need(len(units) == 17, "every current object included")
    return old, support, raw, profile_raw, proof, inspector, profile, objects, views, units


def partition_profile(raw, old):
    """Preserve complete bodies using the existing runtime's 3600/1000/65 bounds."""
    core = old.functions(raw)
    declarations = {m[1].decode(): m[0] + b"\n" for m in re.finditer(
        rb"^fn (\w+)\([^\n]* external\(\)$", raw, re.M)}
    need(len(core) == 32 and set(declarations) == {"add64", "sub64", "mul64", "widen32", "pack64"},
         "all original profile bodies and five external signatures")
    ordered, done, active = [], set(), set()
    def visit(name):
        if name in declarations:
            return
        need(name in core and name not in active, "closed acyclic profile: " + name)
        if name in done:
            return
        active.add(name)
        for called in sorted(set(re.findall(rb'\{"function":"(\w+)"\}', core[name]))):
            visit(called.decode())
        active.remove(name); done.add(name); ordered.append(name)
    for name in core:
        visit(name)
    groups, group, instructions, blocks = [], [], 0, 0
    for name in ordered:
        body = core[name]
        ni, nb = body.count(b" = "), len(re.findall(rb"^block ", body, re.M))
        need(ni <= 3600 and nb <= 1000, "single unchanged function fits original unit bounds")
        if group and (instructions + ni > 3600 or blocks + nb > 1000 or len(group) >= 65):
            groups.append(group); group, instructions, blocks = [], 0, 0
        group.append(name); instructions += ni; blocks += nb
    if group:
        groups.append(group)
    units, reconstructed = [], {}
    for index, names in enumerate(groups):
        calls = {called.decode() for name in names
                 for called in re.findall(rb'\{"function":"(\w+)"\}', core[name])}
        imports = []
        for name in sorted(calls - set(names)):
            if name in declarations:
                imports.append(declarations[name])
            else:
                line = core[name].splitlines(keepends=True)[0]
                declared, count = re.subn(rb"entry\([^)]*\)\n$", b"external()\n", line)
                need(count == 1, "whole profile cross-unit signature")
                imports.append(declared)
        name = "f64_packet_exha_profile_" + str(index).zfill(2)
        source = (("hia-asm.v1 hepta.hia.program.v8 " + name + "\nexports("
                   + ",".join(names) + ")\n").encode()
                  + b"".join(imports) + b"".join(core[n] for n in names))
        extracted = old.functions(source)
        need(extracted == {n: core[n] for n in names} and not (set(extracted) & set(reconstructed)),
             "complete unchanged disjoint profile bodies")
        reconstructed.update(extracted)
        units.append((name, source))
    need(reconstructed == core and len(units) == 4, "complete thirty-two-body four-unit reconstruction")
    return units


def link_request(objects):
    entry = b"f64_packet_exha_entry"
    return (b"HIASTKR1" + struct.pack("<3Q", len(objects), len(entry), 0) + entry
            + b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects))


def startup(image, obj, view):
    need(image[:6] == b"\x7fELF\x02\x01" and image[477] == 0xe8, "actual flat native ELF startup")
    offset = 482 + struct.unpack_from("<i", image, 478)[0]
    row = next(v for v in view["records"] if v["name"] == "f64_packet_exha_entry")
    begin = view["text_at"] + row["offset"]
    need(image[offset:offset + 15] == obj[begin:begin + 15], "actual selected adapter entry prologue")
    return offset


def build(current, admission_runtime, canonical, flat_linker, out):
    out.mkdir(parents=True, exist_ok=False)
    old, _ = original_helpers()
    inputs = old.Inputs()
    old, support, raw, profile_raw, proof, inspector, profile, objects, views, units = prepare(
        current, admission_runtime, canonical, inputs)
    (out / "packet_adapter.hepta").write_bytes(raw)
    (out / "backend_profile.hepta").write_bytes(profile_raw)
    compiler = out / "compiler"
    compiler.write_bytes(inputs.bind(current / "toolchain/stack-module-compiler", COMPILER))
    compiler.chmod(0o500)
    linker = out / "linker"
    linker.write_bytes(inputs.bind(flat_linker, LINKER))
    linker.chmod(0o500)
    profile_compiled, profile_units = [], []
    for name, source in partition_profile(profile_raw, old):
        (out / (name + ".hepta")).write_bytes(source)
        compiled_unit = [old.execute(compiler, source, out, name + "-compile-" + str(i))
                         for i in range(2)]
        need(compiled_unit[0][0] == compiled_unit[1][0],
             "two actual deterministic compilations: " + name)
        profile_obj = compiled_unit[0][0]
        (out / (name + ".o")).write_bytes(profile_obj)
        objects.append(profile_obj); views.append(inspector.inspect(source, profile_obj))
        profile_compiled.extend(compiled_unit)
        profile_units.append(dict(name=name, source_sha256=sha(source),
            object_sha256=sha(profile_obj), bytes=len(profile_obj),
            functions=sorted(old.functions(source))))
    compiled = [old.execute(compiler, raw, out, "compile-" + str(i)) for i in range(2)]
    need(compiled[0][0] == compiled[1][0], "two actual deterministic adapter compilations")
    obj = compiled[0][0]
    (out / "packet_adapter.o").write_bytes(obj)
    view = inspector.inspect(raw, obj)
    objects.append(obj); views.append(view)
    stack = inspector.longest(views)
    need(stack["maximum_path_bytes"] <= profile["linkers"]["runtime"]["stack_budget"],
         "complete twenty-two-object native stack bound")
    payload = link_request(objects)
    linked = [old.execute(linker, payload, out, "link-" + str(i)) for i in range(2)]
    need(linked[0][0] == linked[1][0], "two actual deterministic twenty-two-object links")
    image = linked[0][0]
    offset = startup(image, obj, view)
    native = out / "f64-native"
    native.write_bytes(image); native.chmod(0o500)
    inputs.recheck()
    result = dict(schema="heptatorch.f64-packet-exha-current-build.v1", status="PASS_NATIVE_BUILD_ONLY",
        paths=dict(repository=str(ROOT), current_build=str(current), admission_runtime=str(admission_runtime),
                   historical_canonical=str(canonical), flat_linker=str(flat_linker), output=str(out)),
        source_transition=proof, current_units=units, current_source_sha256=SOURCE,
        current_build_sha256=BUILD, current_native_sha256=IMAGE, compiled_adapter_functions=3,
        linked_objects=22, compiled_profile_functions=32,
        backend_profile_source_sha256=sha(profile_raw),
        backend_profile_units=profile_units, profile_partition_bounds=dict(instructions=3600, blocks=1000, functions=65),
        adapter_source_sha256=sha(raw), adapter_object_sha256=sha(obj),
        native_sha256=sha(image), native_bytes=len(image), entry_offset=offset,
        compiler_sha256=COMPILER, linker_sha256=LINKER, stack=stack,
        processes=[p for _, p in profile_compiled + compiled + linked], inputs=inputs.records,
        actual_current_objects_reused=True, legacy_source_restored_into_repository=False,
        whole_current_image_executed=False, native_numeric_qualification=False,
        full_pytorch_rewrite_complete=False)
    old.dump(out / "build.json", result)
    return result


def read_build(directory):
    result = json.loads((directory / "build.json").read_bytes())
    need(result["schema"] == "heptatorch.f64-packet-exha-current-build.v1"
         and result["status"] == "PASS_NATIVE_BUILD_ONLY", "successful explicit profile build")
    paths = result["paths"]
    need(paths["repository"] == str(ROOT) and paths["output"] == str(directory),
         "physical producer roots")
    old, _ = original_helpers()
    inputs = old.Inputs()
    current, runtime, canonical = (Path(paths[k]) for k in
                                   ("current_build", "admission_runtime", "historical_canonical"))
    old, support, raw, profile_raw, proof, inspector, profile, objects, views, units = prepare(
        current, runtime, canonical, inputs)
    need(result["source_transition"] == proof and result["current_units"] == units
         and (directory / "packet_adapter.hepta").read_bytes() == raw
         and (directory / "backend_profile.hepta").read_bytes() == profile_raw,
         "complete actual source transition and object inventory")
    inputs.bind(current / "toolchain/stack-module-compiler", COMPILER)
    inputs.bind(Path(paths["flat_linker"]), LINKER)
    for name, digest in (("compiler", COMPILER), ("linker", LINKER)):
        need(old.identity(directory / name) == dict(bytes=len((directory / name).read_bytes()),
             sha256=digest, mode=0o500), "executed tool bytes/mode")
    need(sha(profile_raw) == result["backend_profile_source_sha256"]
         and result["compiled_profile_functions"] == 32, "complete new numerical profile")
    profile_units, profile_processes = [], []
    for name, source in partition_profile(profile_raw, old):
        profile_obj = (directory / (name + ".o")).read_bytes()
        need((directory / (name + ".hepta")).read_bytes() == source, "whole native profile unit source")
        objects.append(profile_obj); views.append(inspector.inspect(source, profile_obj))
        profile_units.append(dict(name=name, source_sha256=sha(source),
            object_sha256=sha(profile_obj), bytes=len(profile_obj),
            functions=sorted(old.functions(source))))
        profile_processes += [support.read_process(directory, name + "-compile-" + str(i),
                             directory / "compiler", source, profile_obj) for i in range(2)]
    need(profile_units == result["backend_profile_units"]
         and result["profile_partition_bounds"] == dict(instructions=3600, blocks=1000, functions=65),
         "every unchanged profile unit, actual object, and original partition bound")
    obj = (directory / "packet_adapter.o").read_bytes()
    need(sha(obj) == result["adapter_object_sha256"], "complete actual adapter object")
    view = inspector.inspect(raw, obj)
    objects.append(obj); views.append(view)
    stack = inspector.longest(views)
    need(stack == result["stack"] and stack["maximum_path_bytes"]
         <= profile["linkers"]["runtime"]["stack_budget"], "whole native stack graph")
    payload = link_request(objects)
    image = (directory / "f64-native").read_bytes()
    need(sha(image) == result["native_sha256"] and len(image) == result["native_bytes"]
         and startup(image, obj, view) == result["entry_offset"]
         and old.identity(directory / "f64-native")["mode"] == 0o500, "complete actual consumer ELF")
    physical = profile_processes
    physical += [support.read_process(directory, "compile-" + str(i), directory / "compiler", raw, obj)
                for i in range(2)]
    physical += [support.read_process(directory, "link-" + str(i), directory / "linker", payload, image)
                 for i in range(2)]
    need(physical == result["processes"] and len({v["pid"] for v in physical}) == 12,
         "twelve actual native tool processes and complete raw EOFs")
    need(result["inputs"] == inputs.records and result["linked_objects"] == len(objects) == 22
         and result["current_source_sha256"] == SOURCE and result["current_native_sha256"] == IMAGE
         and result["current_build_sha256"] == BUILD and result["compiled_adapter_functions"] == 3
         and result["compiler_sha256"] == COMPILER and result["linker_sha256"] == LINKER
         and result["adapter_source_sha256"] == sha(raw)
         and result["actual_current_objects_reused"] is True
         and result["legacy_source_restored_into_repository"] is False
         and result["whole_current_image_executed"] is False
         and result["native_numeric_qualification"] is False
         and result["full_pytorch_rewrite_complete"] is False, "complete build scope and input closure")
    inputs.recheck()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--current-build", type=Path, required=True)
    parser.add_argument("--admission-runtime", type=Path, required=True)
    parser.add_argument("--historical-canonical", type=Path, required=True)
    parser.add_argument("--flat-linker", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = build(*(p.resolve() for p in (args.current_build, args.admission_runtime,
                    args.historical_canonical, args.flat_linker, args.output)))
    need(read_build(args.output.resolve()) == result, "complete fresh physical build readback")
    print(json.dumps({k: result[k] for k in
          ("status", "linked_objects", "native_sha256", "native_bytes", "entry_offset")}, sort_keys=True))


if __name__ == "__main__":
    main()
