#!/usr/bin/env python3
"""Run and wholly read the fixed4393 SOURCE and two64-unit cold builds.

This entry does not execute the linked HIA image or any public client.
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

PREFIX = "continuation/main_f32_current86_source_union_v1/cold-workflow-v1/"
PROFILE = "main-f32-current86-source-union-v1"
SCHEMA = "heptatorch.main4393-two-cold.input.v1"
STATUS = "PASS_COMPLETE_MAIN4393_SOURCE_AND_TWO_COLD_ONLY"
READ_STATUS = "PASS_COMPLETE_STOPPED_MAIN4393_TWO_COLD_READBACK"
STAGES = ("cold-a", "cold-b")
BASE3 = {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
UTILITY = {"blob_sha":"65b261e0e5d5ca121a974bd6c77d16839705ff46","bytes":82855,"path":"continuation/integrated_root_seed_profile_v1/build.py","sha256":"487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"}
SOURCE_PROGRAM = {"path":"continuation/main_f32_current86_source_union_v1/apply_source.py","blob_sha":"07feb5757ad443c497bc509b30634f490b1c97ec","bytes":18853,"sha256":"605f098e242b4bee88802e9db4c84d3741ee85d3d9e26059ab8067921edecefa"}
SOURCE_INPUT = {"path":"continuation/main_f32_current86_source_union_v1/input.json","blob_sha":"3570f6e4a4577d31395a2f18e6134b565acba7cf","bytes":68745,"sha256":"d78213d6d51b5302c7da56ce0d2c43fe19ce5b29c0e6670b5d77feabce3a3c81"}
RETAINED_PARENT_INPUT = {"blob_sha":"e76afc035407fe730a994985db8dc502dd8d6b36","bytes":141269,"path":"continuation/integrated_root_seed_profile_v1/input.json","sha256":"eaeeb8654392c8baa92a4351ac8118f205db9e08620e3a0d78747069c3990946"}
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
    require(__debug__ and sys.implementation.name == "cpython"
            and sys.version_info[:2] == (3, 12) and sys.flags.isolated == 1
            and sys.flags.no_site == 1 and sys.dont_write_bytecode
            and sys.flags.optimize == 0, "actual CPython3.12 -I-S-B cold/read entry")
    require(dict(os.environ) == BASE3 and sys.platform == "linux"
            and platform.machine() == "x86_64", "real BASE3 Linux x86_64 execution")
    repository = Path(repository).resolve(strict=True)
    require(Path.cwd() == repository, "actual repository working directory")
    P = module(initial_read(repository / UTILITY["path"], UTILITY),
               repository / UTILITY["path"], "main4393_original_profile_utilities")
    custody = P.Custody()
    input_path = Path(input_path).resolve(strict=True)
    require(input_path == repository / PREFIX / "input.json", "fixed cold input path")
    raw = custody.read(input_path, limit=2 << 20)
    require(P.identity(raw)["sha256"] == input_sha256, "whole cold input SHA")
    I = P.decode(raw)
    require(I["schema"] == SCHEMA and I["profile"] == PROFILE
            and P.same(I["source_program"], SOURCE_PROGRAM)
            and P.same(I["source_input"], SOURCE_INPUT)
            and P.same(I["utilities"], UTILITY)
            and P.same(I["retained_parent_input"], RETAINED_PARENT_INPUT),
            "complete fixed ordinary SOURCE and retained helper bindings")
    require(I["limits"] == {"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,"blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,"link_bytes":33554432,"image_bytes":16777216,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096}
            and len(I["limits"]) == 14, "all original14 limits")
    names = [pin["path"] for pin in I["files"]]
    require(names == sorted(set(names)) and len(names) == I["file_count"]
            and sum(pin["bytes"] for pin in I["files"]) == I["full_file_bytes"],
            "complete unique runtime declaration")
    bodies, compiled = {}, 0
    for pin in I["files"]:
        path = P.relative(repository, pin["path"])
        body = custody.read(path, pin, 64 << 20)
        bodies[pin["path"]] = body
        if pin["path"].endswith(".py"):
            compile(body, str(path), "exec", dont_inherit=True, optimize=0)
            compiled += 1
    require(compiled == I["python_count"], "every complete runtime Python compiled")
    own = I["program"]
    require(P.relative(repository, own["path"]) == Path(__file__).resolve(strict=True)
            and bodies[own["path"]] == custody.read(Path(__file__).resolve(), own),
            "whole executing cold program")
    PI = P.decode(bodies[RETAINED_PARENT_INPUT["path"]])
    require(P.same(I["retained_files"], PI["retained_files"])
            and I["retained_commit"] == PI["retained_commit"]
            and I["retained_tree"] == PI["retained_tree"]
            and P.same(I["compiler"], PI["compiler"])
            and P.same(I["linker"], PI["linker"])
            and P.same(I["limits"], PI["limits"]), "unchanged retained68/toolchain/limits")
    retained_root = Path(retained_root).resolve(strict=True)
    require(retained_root != repository and retained_root not in repository.parents
            and repository not in retained_root.parents, "separate fixed retained checkout")
    require(custody.read(retained_root / ".git/HEAD")
            == (I["retained_commit"] + "\n").encode(), "exact detached retained HEAD")
    for pin in I["retained_files"]:
        custody.read(P.relative(retained_root, pin["path"]), pin, 64 << 20)
    S = module(bodies[I["supervisor"]["path"]],
               repository / I["supervisor"]["path"], "main4393_original_supervisor")
    U = module(bodies[SOURCE_PROGRAM["path"]], repository / SOURCE_PROGRAM["path"],
               "main4393_exact_composition")
    root, R, SI, source_fact = U.bind(repository, repository / SOURCE_INPUT["path"],
                                     SOURCE_INPUT["sha256"])
    require(root == repository and P.same(SI, P.decode(bodies[SOURCE_INPUT["path"]])),
            "complete original composition binding result")
    C = P.decode(bodies[I["original_contract"]["path"]])
    require(P.same(C["compiler"], I["compiler"]) and P.same(C["linker"], I["linker"])
            and P.same(C["limits"], I["limits"]), "whole original toolchain contract")
    interpreter = Path(sys.executable).resolve(strict=True)
    custody.read(interpreter, limit=32 << 20)
    custody.stable()
    return repository, retained_root, P, S, U, R, I, SI, source_fact, PI, C, custody, bodies, str(interpreter)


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
    original = P.decode(P.Custody().read(repository / RI["path"], RI))
    tools = output / "recovery/recovered" / original["toolchain_output_directory"]
    compiler = tools / original["toolchain"]["compiler"]["file"]
    linker = tools / original["toolchain"]["linker"]["file"]
    return [("retained", retained, 2040),
            ("main-recovery", recovered, 600),
            ("source", source + ["--mode", "run"], 600),
            ("source-read", source + ["--mode", "read"], 600)] + [
            (label, P.builder_argv(interpreter, output / "source/source82",
                                  compiler, linker, output / label), 330)
            for label in STAGES]


def source_state(repository, retained_root, P, S, U, R, I, SI, source_fact,
                 PI, C, custody, bodies, output, interpreter):
    before, report, selected = P.recovery_selection(
        repository, PI, custody, output / "recovery", bodies)
    terminals = P.recovery_terminals(repository, PI, custody, output,
        interpreter, retained_root, bodies, S)
    root, RI, recovery_fact = R.bind(repository,
        repository / I["main_recovery_input"]["path"], I["main_recovery_input"]["sha256"])
    require(root == repository, "main recovery original root")
    recovery = R.read_recovery(root, RI, recovery_fact, output / "main-recovery")
    current = U.read_source(repository, R, SI, source_fact,
                            output / "main-recovery", output / "source")
    require(current["status"] == "PASS_COMPLETE_STOPPED_SOURCE_COMPOSITION_READBACK"
            and recovery["status"] == "PASS_COMPLETE_STOPPED_SOURCE_RECOVERY_READBACK",
            "both complete independent original SOURCE readers")
    value = current["report"]["value"]
    require(value["source82_count"] == 82 and value["external_calls"] == 24362
            and value["source82_changed"] == 11 and value["source82_unchanged"] == 71
            and value["public_client_merge_complete"] is False
            and value["cold_build_executed"] is False
            and value["native_executed"] is False and value["Torch_executed"] is False
            and value["numerical_qualification"] is False,
            "exact SOURCE-only producer boundary remains unchanged")
    D = P.decode(bodies[SI["derivation"]["path"]])
    source = output / "source/source82"
    for name, pin in D["source82_after"].items():
        custody.read(P.relative(source, name), pin, 64 << 20)
    manifest = P.decode(custody.read(source / MANIFEST, D["source82_after"][MANIFEST]))
    require(len(manifest["units"]) == 64, "all64 physical manifest units")
    original = {}
    for unit in manifest["units"]:
        name = SOURCE_ROOT + unit["path"]
        before_pin, after_pin = PI["original_source70"].get(name), D["source82_after"][name]
        if before_pin is not None and all(before_pin[k] == after_pin[k]
                                         for k in ("bytes", "sha256")):
            original[unit["name"]] = dict(source_path=name, source=after_pin,
                                         object=C["products"][unit["name"] + ".o"])
    require(len(original) == 25 and P.same(original, I["unchanged_original_objects"]),
            "all25 exact whole-unit original object domains independently derived")
    summary = value["source_summary"]
    require(summary["functions"] == summary["complete_core_bodies_matched"] == 4393
            and summary["blocks"] == 44939 and summary["instructions"] == 209423
            and summary["units_planned"] == 64, "complete4393 SOURCE summary")
    candidate = dict(summary=summary, after_source82=D["source82_after"],
                     external_call_sites=value["external_calls"])
    return dict(original_recovery_report=report, original_recovery_selected=selected,
                original_recovery_terminals=terminals, complete_main_recovery=recovery,
                complete_current_SOURCE=current, candidate=candidate,
                original_object_names=sorted(original), source82=D["source82_after"],
                separate_main_client14=value["main_client14"],
                separate_current86_client14=value["current86_client14"])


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
           and B["functions"] == B["complete_core_bodies_matched"] == 4393
           and B["units_planned"] == 64, "original4211/52 and current4393/64 scopes remain distinct")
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
                current_counts=dict(functions=4393, source_files=82, units=64,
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
           and left["current_counts"]["external_calls"] == right["current_counts"]["external_calls"] == 24362
           and A.same(left["limits"], C["limits"]) and A.same(right["limits"], C["limits"]),
           "same complete stack analyses, exact physical24362 relocations and all original limits")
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
     PI, C, custody, bodies, interpreter) = bound
    require(output.is_dir() and not output.is_symlink(), "complete physical build output")
    source = source_state(repository, retained_root, P, S, U, R, I, SI, source_fact,
                         PI, C, custody, bodies, output, interpreter)
    terminal_rows = []
    for label, argv, seconds in commands(repository, retained_root, P, I, PI, output, interpreter):
        terminal_rows.append(dict(label=label, complete=P.observed_terminal(
            custody, S, output / "processes" / label, argv, seconds)))
    changed = set(unit["name"] for unit in P.decode(custody.read(
        output / "source/source82" / MANIFEST))["units"]) - set(source["original_object_names"])
    require(len(changed) == 39, "39 newly built non-original whole-unit domains")
    builds = []
    for label in STAGES:
        build = verify_cold(P.api(), custody, C, output / "source/source82",
                            output / label / "native", source["candidate"], changed_units=changed)
        builds.append(dict(label=label, complete_build=build))
    images = compare_builds(P.api(), custody, C, builds)
    tree = output_tree(P, custody, output)
    custody.stable()
    return dict(schema="heptatorch.main4393-two-cold.report.v1", status=STATUS,
        profile=PROFILE, source=source, terminals=terminal_rows, builds=builds,
        images=images, complete_output_tree=tree,
        complete_input_custody={key:custody.files[key] for key in sorted(custody.files)
                                if key not in (str(output / "REPORT.json"), str(output / "FAILURE.json"))},
        complete_source82=True, complete_separate_main14=True, complete_separate_current86_14=True,
        functions=4393, blocks=44939, instructions=209423, units=64,
        tools_per_build=65, products_per_build=68, original_unchanged_objects=25,
        actual_external_relocations_per_build=24362, all68_products_equal=True,
        all14_limits=I["limits"], retained68_complete=True,
        cold_build_executed=True, linked_HIA_image_executed=False,
        public_client_merge_complete=False, numerical_qualification=False,
        Torch_executed=False, historical_qualification_transferred=False)


def read_complete(bound, output):
    P = bound[2]
    result = calculate(bound, output)
    raw = bound[11].read(output / "REPORT.json", limit=64 << 20)
    require(raw == P.encode(result) and P.same(P.decode(raw), result),
            "entire independently recomputed main4393 report bytes/value")
    return dict(status=READ_STATUS, report=dict(path=str(output / "REPORT.json"), **P.identity(raw)),
                value=result, numerical_qualification=False,
                linked_HIA_image_executed=False, public_client_merge_complete=False)


def run(bound, output):
    (repository, retained_root, P, S, U, R, I, SI, source_fact,
     PI, C, custody, bodies, interpreter) = bound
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
        failure = dict(schema="heptatorch.main4393-two-cold.failure.v1", status="FAIL",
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
        functions=4393, units=64, products_per_build=68, numerical_qualification=False,
        linked_HIA_image_executed=False)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
