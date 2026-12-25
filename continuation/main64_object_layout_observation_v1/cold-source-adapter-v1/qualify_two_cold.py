#!/usr/bin/env python3
"""Run and wholly read the fixed4396 SOURCE chain and two64-unit cold builds.

This entry does not execute the linked HIA image or public Tensor computations.
The complete SOURCE chain executes private imports of all14 public client modules.
The historical68-file compiler recovery and all original per-stage limits
remain separate from the new main source recovery and composition.
"""
import argparse
import hashlib
import os
from pathlib import Path
import platform
import stat
import struct
import sys
import traceback
import types

PREFIX = "continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/"
PROFILE = "main-f32-current86-adamw-fourteen-conv-pair-public-source-v1"
SCHEMA = "heptatorch.main4396-observing-two-cold.input.v1"
STATUS = "PASS_COMPLETE_MAIN4396_OBSERVING_SOURCE_AND_TWO_COLD_ONLY"
READ_STATUS = "PASS_COMPLETE_STOPPED_MAIN4396_OBSERVING_TWO_COLD_READBACK"
STAGES = ("cold-a", "cold-b")
DRIVER_VARIANT = "main64-object-layout-observation-v1"
MATERIALIZER = {"path":"continuation/main64_object_layout_observation_v1/source-binding-v1/materialize_source.py","blob_sha":"8fd82d370e39fbde8b0c017e5bbfa3466d01c230","bytes":23114,"sha256":"b77e4efae2b04af857da8eb279845039a17cd056e69afeab2d9485e388be525f"}
MATERIALIZER_INPUT = {"path":"continuation/main64_object_layout_observation_v1/source-binding-v1/input.json","blob_sha":"7e84b59759557285ca8e86f8fef50892e4ca644c","bytes":187302,"sha256":"e859da528d8a88e119b3c2be2e733e5bbbfe7d9b3ce4ba825b5a5d67fa55f2e1"}
BASE3 = {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
UTILITY = {"blob_sha":"65b261e0e5d5ca121a974bd6c77d16839705ff46","bytes":82855,"path":"continuation/integrated_root_seed_profile_v1/build.py","sha256":"487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"}
SOURCE_PROGRAM = {"path":"continuation/main_f32_current86_source_union_v1/apply_source.py","blob_sha":"07feb5757ad443c497bc509b30634f490b1c97ec","bytes":18853,"sha256":"605f098e242b4bee88802e9db4c84d3741ee85d3d9e26059ab8067921edecefa"}
SOURCE_INPUT = {"path":"continuation/main_f32_current86_source_union_v1/input.json","blob_sha":"3570f6e4a4577d31395a2f18e6134b565acba7cf","bytes":68745,"sha256":"d78213d6d51b5302c7da56ce0d2c43fe19ce5b29c0e6670b5d77feabce3a3c81"}
RETAINED_PARENT_INPUT = {"blob_sha":"e76afc035407fe730a994985db8dc502dd8d6b36","bytes":141269,"path":"continuation/integrated_root_seed_profile_v1/input.json","sha256":"eaeeb8654392c8baa92a4351ac8118f205db9e08620e3a0d78747069c3990946"}
FORWARD_PROGRAM = {"path":"continuation/main_f32_current86_fourteen_forward_v1/apply_source.py","blob_sha":"29bc75d0b02361b19c1da62e22ecd16caa1441f4","bytes":25726,"sha256":"892d9866529c30c0b5b17e0ab3ca28d0bc595410f6993ed8bf071cbec88ab7f3"}
FORWARD_INPUT = {"path":"continuation/main_f32_current86_fourteen_forward_v1/input.json","blob_sha":"948708d4aa556cb277717aa5f7e1b1067186a310","bytes":127531,"sha256":"e593eb65b50bbb31e323b536d7d8c60943070d78536f73803bfe80470755e73c"}
ADAMW_PROGRAM = {"path":"continuation/main_f32_current86_adamw_v1/apply_source.py","blob_sha":"3cc772816e5d6bdc13f97868ebba5372498ad0d0","bytes":27015,"sha256":"83ab301ae8ab7ddcc78ad9392a81b915dd99f09f7f8fca9d9d6431a113e3d8c9"}
ADAMW_INPUT = {"path":"continuation/main_f32_current86_adamw_v1/input.json","blob_sha":"dd845b5c9781571f0ccb07d673c034a4bab5f561","bytes":90232,"sha256":"557beea55a8953c33fa3f22d172ec5eadcc85c257c0d7cf057230742b34491af"}
CLIENT_PROGRAM = {"path":"continuation/main_f32_current86_client_union_v1/apply_client.py","blob_sha":"fa708a57ff52e7897d77f76e3021e5c0c3068055","bytes":19404,"sha256":"7f0b3156ed3a7a4fbfe2fde67fadebb90ab761c0e7f5859ddb7372154883a0dd"}
CLIENT_INPUT = {"path":"continuation/main_f32_current86_client_union_v1/input.json","blob_sha":"2f50cf40daf1f3c8bb488aee540c26561b4e5212","bytes":73022,"sha256":"af1aea9d3068f8bc3637e550a1768b574c8c5266ecdd1a36cd609e048997c1cf"}
PREVIOUS_COLD = {"blob_sha":"59b30409f4554ee83d2a820c35d3fc1426b90fd7","bytes":36188,"path":"continuation/main_f32_current86_fourteen_forward_v1/cold-workflow-v1/qualify_two_cold.py","sha256":"acb3c797be6c3af01a9ac63c9bca367b1c1c4b0a74c75f022488e587af3422cd"}
PREVIOUS_INPUT = {"blob_sha":"acc4add9cc6654899e2da696db622a8ecc0f829d","bytes":143825,"path":"continuation/main_f32_current86_fourteen_forward_v1/cold-workflow-v1/input.json","sha256":"e8448b06a53ace1ae2126ece06740229442bfe6671b9b4c5469d78d1a4107828"}
CONV_PROGRAM = {"path":"continuation/main_f32_current86_conv_pair_v1/apply_source.py","blob_sha":"9dea68c5feca74221d97c73ff7fb2b1a7965de8f","bytes":33106,"sha256":"5dce70cbdb64ce0af56028d17129611a8c2abda543e902a6201a3ef387a5dd39"}
CONV_INPUT = {"path":"continuation/main_f32_current86_conv_pair_v1/input.json","blob_sha":"94dcf6ee8bb0e09692a4560fb4c069ad2f94d410","bytes":140447,"sha256":"0739604b411e0e2d2c0e9b93403347794df7c35775feab19843046e785ef527b"}
SOURCE_ROOT = "tools/current_runtime/source/"
RUNTIME = SOURCE_ROOT + "runtime.hepta"
MANIFEST = SOURCE_ROOT + "manifest.json"
BUILDER = "tools/current_runtime/build.py"

def require(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def initial_read(path, pin):
    require(not path.is_symlink() and path.is_file(), "regular initial file")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        raw = stream.read()
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size",
              "st_mtime_ns", "st_ctime_ns")
    require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
            and all(getattr(before, k) == getattr(after, k)
                    == getattr(path.lstat(), k) for k in fields),
            "initial complete file remained fixed")
    require(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")},
            "complete fixed initial program identity")
    return raw


def module(raw, path, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def bootstrap(repository, input_path, input_sha256, retained_root):
    repository = Path(repository).resolve(strict=True)
    M = module(initial_read(repository / MATERIALIZER["path"], MATERIALIZER),
               repository / MATERIALIZER["path"], "fixed_observing_source_materializer")
    binding = M.bind(repository, repository / MATERIALIZER_INPUT["path"],
                     MATERIALIZER_INPUT["sha256"], retained_root)
    require(len(binding) == 5 and binding[0] == repository
            and len(binding[2]) == 15, "complete five-slot materializer and original cold bootstrap")
    old = binding[2]
    (repository, retained_root, P, S, U, R, original_input, SI, source_fact,
     PI, C, custody, original_bodies, interpreter, original_chain) = old
    require(len(original_chain) == 6, "complete original six-slot SOURCE chain")
    input_path = Path(input_path).resolve(strict=True)
    require(input_path == repository / PREFIX / "input.json", "fixed observing cold input path")
    raw = custody.read(input_path, limit=4 << 20)
    require(P.identity(raw)["sha256"] == input_sha256, "whole observing cold input SHA")
    I = P.decode(raw)
    changed = {"schema", "program", "files", "file_count", "python_count", "full_file_bytes"}
    added = {"materializer", "materializer_input", "build_driver_variant"}
    require(set(I) == set(original_input) | added
            and I["schema"] == SCHEMA and I["profile"] == PROFILE
            and I["build_driver_variant"] == DRIVER_VARIANT
            and P.same(I["materializer"], MATERIALIZER)
            and P.same(I["materializer_input"], MATERIALIZER_INPUT),
            "exact original input fields and explicit observing provider")
    for key in set(original_input) - changed:
        require(P.same(I[key], original_input[key]),
                "complete frozen original cold input field: " + key)
    expected = {pin["path"]: pin for pin in binding[3]["files"]}
    for pin in (MATERIALIZER_INPUT, I["program"]):
        previous = expected.get(pin["path"])
        require(previous is None or P.same(previous, pin), "single fixed runtime identity")
        expected[pin["path"]] = pin
    require([pin["path"] for pin in I["files"]] == sorted(expected)
            and all(P.same(pin, expected[pin["path"]]) for pin in I["files"])
            and len(I["files"]) == I["file_count"]
            and sum(pin["bytes"] for pin in I["files"]) == I["full_file_bytes"],
            "complete original and materializer runtime union")
    bodies, compiled = {}, 0
    for pin in I["files"]:
        path = P.relative(repository, pin["path"])
        raw = custody.read(path, pin, 64 << 20)
        bodies[pin["path"]] = raw
        if pin["path"].endswith(".py"):
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
            compiled += 1
    require(compiled == I["python_count"], "every complete successor Python compiled")
    require(P.relative(repository, I["program"]["path"]) == Path(__file__).resolve(strict=True)
            and bodies[I["program"]["path"]] == custody.read(
                Path(__file__).resolve(strict=True), I["program"]), "whole executing observing Q")
    require(P.same(binding[3]["original14_limits"], I["limits"])
            and len(I["limits"]) == 14
            and P.same(binding[3]["compiler"], I["compiler"])
            and P.same(binding[3]["linker"], I["linker"])
            and P.same(binding[3]["retained_files"], I["retained_files"]),
            "complete original14 limits and toolchain and retained68")
    chain = (*original_chain, M, binding)
    custody.stable()
    return repository, retained_root, P, S, U, R, I, SI, source_fact, PI, C, custody, bodies, interpreter, chain


def commands(repository, retained_root, P, I, PI, output, interpreter):
    RI = PI["fixed"]["recovery_input"]
    main_RI = I["main_recovery_input"]
    main_R = I["main_recovery_program"]
    source = [interpreter, "-I", "-S", "-B", str(repository / SOURCE_PROGRAM["path"]),
              "--repository", str(repository), "--input", str(repository / SOURCE_INPUT["path"]),
              "--input-sha256", SOURCE_INPUT["sha256"],
              "--recovery-output", str(output / "main-recovery"),
              "--output", str(output / "source")]
    retained = [interpreter, "-I", "-S", "-B",
                str(repository / PI["fixed"]["recovery_driver"]["path"]),
                "--repository", str(repository), "--input", str(repository / RI["path"]),
                "--input-sha256", RI["sha256"], "--retained-root", str(retained_root),
                "--scope", str(output / "recovery")]
    recovered = [interpreter, "-I", "-S", "-B", str(repository / main_R["path"]),
                 "--mode", "run", "--repository", str(repository),
                 "--input", str(repository / main_RI["path"]),
                 "--input-sha256", main_RI["sha256"],
                 "--output", str(output / "main-recovery")]
    def next_source(program, pin, previous, target):
        argv = [interpreter, "-I", "-S", "-B", str(repository / program["path"]),
                "--repository", str(repository), "--input", str(repository / pin["path"]),
                "--input-sha256", pin["sha256"],
                "--recovery-output", str(output / "main-recovery"),
                "--source-output", str(output / "source")]
        for name in previous:
            argv.extend(["--" + name + "-output", str(output / name)])
        return argv + ["--output", str(output / target)]
    client = next_source(CLIENT_PROGRAM, CLIENT_INPUT, (), "client")
    adamw = next_source(ADAMW_PROGRAM, ADAMW_INPUT, ("client",), "adamw")
    forward = next_source(FORWARD_PROGRAM, FORWARD_INPUT, ("client", "adamw"), "fourteen")
    conv = next_source(CONV_PROGRAM, CONV_INPUT, ("client", "adamw", "fourteen"), "conv")
    original = P.decode(P.Custody().read(repository / RI["path"], RI))
    tools = output / "recovery/recovered" / original["toolchain_output_directory"]
    compiler = tools / original["toolchain"]["compiler"]["file"]
    linker = tools / original["toolchain"]["linker"]["file"]
    return [("retained", retained, 2040),
            ("main-recovery", recovered, 600),
            ("source", source + ["--mode", "run"], 600),
            ("source-read", source + ["--mode", "read"], 600),
            ("client", client + ["--mode", "run"], 600),
            ("client-read", client + ["--mode", "read"], 600),
            ("adamw", adamw + ["--mode", "run"], 600),
            ("adamw-read", adamw + ["--mode", "read"], 600),
            ("fourteen", forward + ["--mode", "run"], 600),
            ("fourteen-read", forward + ["--mode", "read"], 600),
            ("conv", conv + ["--mode", "run"], 600),
            ("conv-read", conv + ["--mode", "read"], 600)] + [
            (label, P.builder_argv(interpreter, output / "observing-source/source82",
                                  compiler, linker, output / label), 330)
            for label in STAGES]


def source_state(repository, retained_root, P, S, U, R, I, SI, source_fact,
                 PI, C, custody, bodies, output, interpreter, chain):
    require(len(chain) == 8, "six frozen SOURCE slots plus explicit observing provider")
    M, binding = chain[-2:]
    admission = M.read_source(*binding, output, output / "observing-source")
    require(admission["status"] == "PASS_COMPLETE_STOPPED_OBSERVING_BUILDER_SOURCE_READBACK"
            and admission["profile"] == PROFILE
            and admission["build_driver_variant"] == DRIVER_VARIANT
            and admission["source_only"] is True
            and admission["compiler_executed"] is False
            and admission["linker_executed"] is False
            and admission["native_executed"] is False
            and admission["Torch_executed"] is False
            and admission["numerical_qualification"] is False
            and admission["compatibility_qualification"] is False
            and admission["qualification_transferred"] is False
            and admission["original_Q_modified"] is False,
            "entire independently reread observing SOURCE admission")
    original = admission["original_source_state"]
    source82 = admission["source82"]
    require(admission["source_root"] == str(output / "observing-source/source82")
            and admission["client_root"] == str(output / "conv/client14")
            and P.same(source82, binding[3]["source82_after"])
            and P.same(original["source82"], binding[3]["source82_before"])
            and P.same(admission["whole_client14"], original["complete_merged_client14"])
            and P.same(admission["original_object_names"], original["original_object_names"])
            and len(source82) == 82 and len(admission["whole_client14"]) == 14
            and len(original["original_object_names"]) == 25,
            "new admitted physical root and all original source/client/object domains")
    candidate = dict(summary=original["candidate"]["summary"],
                     after_source82=source82,
                     external_call_sites=original["candidate"]["external_call_sites"])
    require(candidate["external_call_sites"] == 24247
            and candidate["summary"]["functions"] == 4396
            and candidate["summary"]["blocks"] == 44831
            and candidate["summary"]["instructions"] == 208993
            and candidate["summary"]["units_planned"] == 64,
            "unchanged complete4396 SOURCE metrics")
    return dict(original_SOURCE_state=original, observing_SOURCE_admission=admission,
                build_driver_variant=DRIVER_VARIANT,
                source_root=admission["source_root"], source82=source82,
                candidate=candidate, original_object_names=original["original_object_names"],
                complete_merged_client14=original["complete_merged_client14"],
                separate_main_client14=original["separate_main_client14"],
                separate_current86_client14=original["separate_current86_client14"])


def elf_header(A, raw, expected_kind):
    A.need(len(raw) >= 64 and raw[:6] == b"\x7fELF\x02\x01"
           and struct.unpack_from("<H", raw, 18)[0] == 62
           and struct.unpack_from("<H", raw, 16)[0] == expected_kind, "complete x86-64 ELF header")

def verify_cold(A, custody, C, candidate, directory, source_report, *, changed_units):
    B = A.decode(custody.read(directory / "build.json", limit=4 << 20))
    A.need(B["schema"] == "heptatorch.complete-runtime-build.v1"
           and B["status"] == "PASS_NATIVE_BUILD_ONLY" and B["objects_reused"] is False
           and B["all_inputs_unchanged"] is True and B["link_exit"] == 0,
           "actual fresh complete native build")
    for key in ("source_sha256", "functions", "blocks", "instructions", "units_planned",
                "complete_core_bodies_matched", "global_exports", "module_dependencies"):
        A.need(A.same(B[key], source_report["summary"][key]),
               "entire current SOURCE summary matches the actual builder report")
    A.need(C["build_counts"] == dict(complete_core_bodies_matched=4211, functions=4211, units_planned=52)
           and B["functions"] == B["complete_core_bodies_matched"] == 4396
           and B["units_planned"] == 64, "original4211/52 and current4396/64 scopes remain distinct")
    A.need(A.same(B["limits"], C["limits"]) and len(B["limits"]) == 14, "all14 unchanged limits")
    A.need(B["compiler_sha256"] == C["compiler"]["sha256"]
           and B["linker_sha256"] == C["linker"]["sha256"], "unchanged original toolchain")
    A.need(B["source_sha256"] == source_report["after_source82"][A.RUNTIME]["sha256"]
           and B["manifest_sha256"] == source_report["after_source82"][A.MANIFEST]["sha256"],
           "exact transformed aggregate and manifest")
    manifest_raw = custody.read(candidate / A.MANIFEST, source_report["after_source82"][A.MANIFEST])
    manifest = A.decode(manifest_raw)
    units = {u["name"]: u for u in B["units"]}
    A.need(len(units) == len(B["units"]) == 64
           and [u["name"] for u in B["units"]] == [u["name"] for u in manifest["units"]],
           "all64 units in the exact final manifest order")
    A.need(len(B["processes"]) == 65
           and [p["name"] for p in B["processes"]] == [u["name"] for u in manifest["units"]] + ["link"],
           "all65 complete original compiler and linker process records")
    for path, pin in B["inputs"].items():
        custody.read(Path(path), pin)
    products, objects, relocations = {}, {}, 0
    for p in B["processes"]:
        name = p["name"]
        A.need(p["started"] is True and p["exit_code"] == 0
               and p["stdout_EOF"] is True and p["stderr_EOF"] is True
               and not p.get("timed_out"), "all65 complete successful tool processes")
        ip = directory / ("link.request.bin" if name == "link" else name + ".hepta")
        op = directory / ("heptatorch" if name == "link" else name + ".o")
        data = custody.read(ip, dict(bytes=p["input_bytes"], sha256=p["input_sha256"]))
        image = custody.read(op, dict(bytes=p["stdout_bytes"], sha256=p["stdout_sha256"]))
        err = custody.read(directory / (name + ".stderr"),
                           dict(bytes=p["stderr_bytes"], sha256=p["stderr_sha256"]))
        A.need(not err, "all original tool stderr remains empty")
        elf_header(A, image, 2 if name == "link" else 1)
        products[op.name] = dict(path=str(op), **A.identity(image))
        if name == "link":
            A.need(len(image) <= C["limits"]["image_bytes"]
                   and B["native_bytes"] == len(image) and B["native_sha256"] == A.identity(image)["sha256"],
                   "whole observed native image and unchanged image cap")
            continue
        u = units[name]
        A.need(u["compiler_exit"] == 0 and u["compiler_stderr_bytes"] == 0
               and u["source_sha256"] == p["input_sha256"]
               and u["object_bytes"] == len(image) and u["object_sha256"] == A.identity(image)["sha256"],
               "complete unit process/object/source correspondence")
        expected_source = candidate / A.SOURCE_ROOT / "units" / (name + ".hepta")
        A.need(data == custody.read(expected_source), "exact whole compiler source input")
        A.need(len(image) <= C["limits"]["object_bytes"], "original object cap")
        if name not in changed_units:
            original = C["products"][name + ".o"]
            A.need(A.identity(image)["bytes"] == original["bytes"]
                   and A.identity(image)["sha256"] == original["sha256"], "all unchanged original object bytes")
        objects[name] = image
        offset = struct.unpack_from("<Q", image, 40)[0]
        entry_size, count = struct.unpack_from("<HH", image, 58)
        A.need(entry_size == 64 and 0 < count and offset + entry_size * count <= len(image),
               "complete ELF section table")
        for index in range(count):
            h = struct.unpack_from("<IIQQQQIIQQ", image, offset + index * entry_size)
            if h[1] == 4:
                A.need(h[9] == 24 and h[5] % 24 == 0 and h[4] + h[5] <= len(image),
                       "complete exact relocation table")
                relocations += h[5] // 24
    A.need(C["counts"]["external_calls"] == 22154
           and type(source_report["external_call_sites"]) is int
           and 0 < relocations == source_report["external_call_sites"] < 32768,
           "all current source external relocations equal actual physical ELF tables; original22154 retained separately")
    packet = b"HIACGS01" + struct.pack("<3Q", 64, 4, 0) + b"step"
    packet += b"".join(struct.pack("<Q", len(objects[u["name"]])) + objects[u["name"]]
                       for u in manifest["units"])
    A.need(len(packet) <= C["limits"]["link_bytes"]
           and custody.read(directory / "link.request.bin") == packet, "entire exact ordered link packet")
    A.need(custody.read(directory / "runtime.hepta") == custody.read(candidate / A.RUNTIME)
           and custody.read(directory / "manifest.json") == manifest_raw, "whole compiler aggregate and manifest")
    for name in ("link.request.bin", "runtime.hepta", "manifest.json"):
        raw = custody.read(directory / name)
        products[name] = dict(path=str(directory / name), **A.identity(raw))
    A.need(len(products) == 68, "all68 whole build products")
    for role, name in (("compiler", "stack-module-compiler"), ("linker", "stack-linker-session")):
        custody.read(directory / "toolchain" / name, C[role])
    A.need(B["stack"]["maximum_path_bytes"] <= C["limits"]["stack_path_bytes"],
           "original complete native stack bound")
    custody.stable()
    return dict(report=dict(path=str(directory / "build.json"), **A.identity(custody.read(directory / "build.json"))),
                products=products, original_counts=C["counts"],
                current_counts=dict(functions=4396, source_files=82, units=64,
                                    cold_processes=65, external_calls=source_report["external_call_sites"]),
                limits=C["limits"], stack=B["stack"],
                all65_started_exit_zero_full_streams=True, all_unchanged_objects_exact=True,
                unchanged_object_count=64 - len(changed_units),
                all_current_source_external_relocations_exact=True, all68_whole_products_read=True,
                native_qualification=False)


def compare_builds(A, custody, C, builds):
    A.need(len(builds) == 2 and [row["label"] for row in builds] == list(STAGES),
           "both fresh independent current union cold groups")
    left, right = [row["complete_build"] for row in builds]
    A.need(left["unchanged_object_count"] == right["unchanged_object_count"] == 25
           and set(left["products"]) == set(right["products"])
           and len(left["products"]) == 68
           and len([name for name in left["products"] if name.endswith(".o")]) == 64,
           "all25 unchanged original objects and both complete68-product rosters")
    for name in left["products"]:
        a, b = left["products"][name], right["products"][name]
        A.need(custody.read(Path(a["path"]), a) == custody.read(Path(b["path"]), b),
               "all68 entire products identical across independent backward inputs cold builds")
    A.need(A.same(left["stack"], right["stack"])
           and left["current_counts"]["external_calls"] == right["current_counts"]["external_calls"] == 24247
           and A.same(left["limits"], C["limits"]) and A.same(right["limits"], C["limits"]),
           "same complete stack analyses, exact physical24247 relocations and all original limits")
    return {row["label"]: row["complete_build"]["products"]["heptatorch"] for row in builds}



def output_tree(P, custody, output):
    names = [name for name in P.inventory(output) if name not in ("REPORT.json", "FAILURE.json")]
    rows, total = {}, 0
    for name in names:
        path = P.relative(output, name)
        raw = custody.read(path, limit=64 << 20)
        rows[name] = dict(path=str(path), **P.identity(raw))
        total += len(raw)
        require(total <= 1 << 30, "original whole output tree1GiB limit")
    require(names == [name for name in P.inventory(output)
                     if name not in ("REPORT.json", "FAILURE.json")],
            "complete stable output membership")
    return dict(files=rows, count=len(rows), bytes=total,
                file_limit_bytes=64 << 20, total_limit_bytes=1 << 30)


def calculate(bound, output):
    (repository, retained_root, P, S, U, R, I, SI, source_fact,
     PI, C, custody, bodies, interpreter, chain) = bound
    require(output.is_dir() and not output.is_symlink(), "complete physical build output")
    source = source_state(repository, retained_root, P, S, U, R, I, SI, source_fact,
                         PI, C, custody, bodies, output, interpreter, chain)
    terminal_rows = []
    for label, argv, seconds in commands(repository, retained_root, P, I, PI, output, interpreter):
        terminal_rows.append(dict(label=label, complete=P.observed_terminal(
            custody, S, output / "processes" / label, argv, seconds)))
    changed = set(unit["name"] for unit in P.decode(custody.read(
        output / "fourteen/source82" / MANIFEST))["units"]) - set(source["original_object_names"])
    require(len(changed) == 39, "39 newly built non-original whole-unit domains")
    builds = []
    for label in STAGES:
        build = verify_cold(P.api(), custody, C, output / "observing-source/source82",
                            output / label / "native", source["candidate"], changed_units=changed)
        builds.append(dict(label=label, complete_build=build))
    images = compare_builds(P.api(), custody, C, builds)
    tree = output_tree(P, custody, output)
    custody.stable()
    return dict(schema="heptatorch.main4396-observing-two-cold.report.v1", status=STATUS,
        build_driver_variant=DRIVER_VARIANT,
        profile=PROFILE, source=source, terminals=terminal_rows, builds=builds,
        images=images, complete_output_tree=tree,
        complete_input_custody={key:custody.files[key] for key in sorted(custody.files)
                                if key not in (str(output / "REPORT.json"), str(output / "FAILURE.json"))},
        complete_source82=True, complete_separate_main14=True, complete_separate_current86_14=True,
        complete_merged_client14=True, complete_SOURCE_chain=True,
        functions=4396, blocks=44831, instructions=208993, units=64,
        tools_per_build=65, products_per_build=68, original_unchanged_objects=25,
        actual_external_relocations_per_build=24247, all68_products_equal=True,
        all14_limits=I["limits"], retained68_complete=True,
        cold_build_executed=True, linked_HIA_image_executed=False,
        public_client_merge_complete=True, numerical_qualification=False,
        Torch_executed=False, historical_qualification_transferred=False)


def read_complete(bound, output):
    P = bound[2]
    result = calculate(bound, output)
    raw = bound[11].read(output / "REPORT.json", limit=64 << 20)
    require(raw == P.encode(result) and P.same(P.decode(raw), result),
            "entire independently recomputed main4396 report bytes/value")
    return dict(status=READ_STATUS, report=dict(path=str(output / "REPORT.json"), **P.identity(raw)),
                value=result, numerical_qualification=False,
                linked_HIA_image_executed=False, public_client_merge_complete=True)


def run(bound, output):
    (repository, retained_root, P, S, U, R, I, SI, source_fact,
     PI, C, custody, bodies, interpreter, chain) = bound
    require(not output.exists() and not output.is_symlink()
            and output not in (repository, retained_root)
            and all(output not in root.parents and root not in output.parents
                    for root in (repository, retained_root)), "fresh independent build output")
    output.mkdir(parents=True, mode=0o700)
    (output / "processes").mkdir()
    (output / "recovery").mkdir()
    phase = "initial"
    try:
        for label, argv, seconds in commands(repository, retained_root, P, I, PI, output, interpreter):
            phase = label
            if label == STAGES[0]:
                phase = "observing-source-admission"
                M, binding = chain[-2:]
                admitted = M.run_source(*binding, output, output / "observing-source")
                independently_read = M.read_source(*binding, output, output / "observing-source")
                require(P.same(admitted, independently_read),
                        "complete SOURCE admission saved and independently read before first cold")
                phase = label
            if label in STAGES:
                (output / label).mkdir()
            receipt = P.run_process(P.api(), custody, S, argv,
                output / "processes" / label, seconds, repository, {0, 1}, False)
            require(receipt["value"]["exit_code"] == 0
                    and receipt["value"]["stderr_bytes"] == 0,
                    "original successful phase exit and empty stderr: " + label)
        value = calculate(bound, output)
        P.put_report(output / "REPORT.json", value)
        return read_complete(bound, output)
    except BaseException as error:
        failure = dict(schema="heptatorch.main4396-observing-two-cold.failure.v1", status="FAIL",
                       phase=phase, type=type(error).__name__, message=str(error),
                       traceback=traceback.format_exc(), numerical_qualification=False,
                       linked_HIA_image_executed=False)
        try:
            P.put_report(output / "FAILURE.json", failure)
        except BaseException as secondary:
            if hasattr(error, "add_note"):
                error.add_note("Failure preservation also failed: " + repr(secondary))
        raise


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    for name in ("repository", "input", "input-sha256", "retained-root", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    bound = bootstrap(args.repository, args.input, args.input_sha256, args.retained_root)
    output = Path(args.output).resolve()
    result = (run if args.mode == "run" else read_complete)(bound, output)
    # Full body remains in REPORT.json; stdout is only its strict complete identity.
    P = bound[2]
    sys.stdout.buffer.write(P.encode(dict(status=result["status"], report=result["report"],
        functions=4396, units=64, products_per_build=68, numerical_qualification=False,
        linked_HIA_image_executed=False)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
