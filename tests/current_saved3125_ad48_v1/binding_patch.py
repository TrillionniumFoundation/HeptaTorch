"""Whole original cold reader plus complete paired-product and source custody."""
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
COMPOSER = "tools/current_runtime/current_saved3125_v1/compose.py"
PAIR = "tools/current_runtime/current_saved3125_v1/paired-build-derived.py"
SOURCE = "16456ce6bc379aca3f721c98f5e2fd059d9549bf3faa7d0d5641967ea38f14d5"
PARENT = "2f459dee64084f28ef26bacbb47f25bab8c6a634d96bb5e9a712372ae287a05d"
FIELDS = ("binary", "build-report", "parent-source", "build-repository",
          "saved-donor", "seed-parent", "base3112", "aggregate", "paired-report")


def need(value, message):
    if not value:
        raise ValueError(message)


def function(text, name, following):
    start = text.index("def " + name + "(")
    end = text.index("\ndef " + following + "(", start)
    return text[start:end]


def changes(raw):
    text = raw.decode()
    constants = text[text.index('SOURCE = "'):text.index('ORIGINAL = "')]
    replacement = '''SOURCE = "16456ce6bc379aca3f721c98f5e2fd059d9549bf3faa7d0d5641967ea38f14d5"
PARENT = "2f459dee64084f28ef26bacbb47f25bab8c6a634d96bb5e9a712372ae287a05d"
ELF = _CANDIDATE_PROFILE["native_first"]["ELF"]
NATIVE_REPORT = _CANDIDATE_PROFILE["native_first"]["report"]
COMPOSER = "tools/current_runtime/current_saved3125_v1/compose.py"
'''
    original_factory = function(text, "original_binding", "source_paths")
    new_factory = '''def original_binding(repository):
    path = ROOT / ORIGINAL
    raw = read(path, ORIGINAL_SHA)
    edits = [
        ('SOURCE = "cb57878da14f37444766117239eae46ac10da86df6b7b69d56c32af6f43cf6ee"', 'SOURCE = "' + SOURCE + '"', 1),
        ('PARENT = "5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"', 'PARENT = "' + PARENT + '"', 1),
        ('report["functions"]==2724', 'report["functions"]==3125', 1),
        ('functions=2724', 'functions=3125', 1),
        ('source=directory.parent/"aggregate.hepta"', 'source=ACTUAL_AGGREGATE', 1),
        ('composer=load(ROOT/"tools/current_runtime/f64_clone_autograd_v1/compose.py","f64clone_smoke_whole_composition")',
         'composer=load(BUILD_REPOSITORY/"' + COMPOSER + '","ad48_complete3125_composition")', 1),
        ('generated,proof=composer.compose(parent_source)',
         'generated,proof=composer.compose(parent_source,SAVED_DONOR,SEED_PARENT,BASE3112)', 1),
    ]
    effective, proof = derive.apply(raw, edits, "complete original cold reader with explicit four whole current3125 inputs")
    module = types.ModuleType("ad48_complete_original_current3125_cold")
    module.__file__ = str(path)
    module.BUILD_REPOSITORY = Path(repository)
    module.ACTUAL_AGGREGATE = _ARGS.aggregate
    module.SAVED_DONOR = _ARGS.saved_donor
    module.SEED_PARENT = _ARGS.seed_parent
    module.BASE3112 = _ARGS.base3112
    exec(compile(effective, str(path), "exec"), module.__dict__)
    return module, proof

'''
    original_paths = function(text, "source_paths", "capture_map")
    new_paths = '''def source_paths():
    lock = json.loads(read(HERE / "source-lock.json"))
    paths = {ROOT / name for name in lock["original_sources"]} | {HERE / name for name in OWN}
    for name, pin in lock["original_sources"].items():
        need(identity(ROOT / name) == pin, "entire fixed original source " + name)
    if _ARGS is not None:
        import reference
        paths.update(reference.custody_paths())
        paths.update(_CANDIDATE_EXTRA_PATHS(_ARGS))
    return sorted(paths)

'''
    original_bind = text[text.index("def bind(args):"):]
    new_bind = '''def bind(args):
    configure(args)
    need(_CANDIDATE_PROFILE["status"] == "FROZEN_ACTUAL_COMPLETE_PAIRED_COLD_PROFILE",
         "real completed candidate reports must be frozen before native or replay")
    need(identity(args.binary) == ELF and identity(args.build_report) == NATIVE_REPORT,
         "actual whole current3125 first ELF and native report")
    module, inverse = original_binding(args.build_repository)
    value = module.bind(args.binary, args.build_report, args.parent_source)
    need(value["units"] == 59 and value["processes"] == 60,
         "actual complete59 fresh units and60 process streams")
    pair = _CANDIDATE_PAIRED_READBACK(args, module, value)
    value["complete_current3125_paired_cold_admission"] = pair
    value["whole_original_cold_reader_inverse"] = inverse
    value["all_actual_source_paths"] = {str(p): identity(p) for p in source_paths()}
    value["scope"] = "Actual3125 whole four-input composition and two complete59-unit cold builds; no inherited numerical qualification"
    return value
'''
    old_fields = '("binary", "build-report", "parent-source", "build-repository")'
    new_fields = repr(FIELDS)
    old_keys = '("binary", "build_report", "parent_source", "build_repository")'
    new_keys = repr(tuple(name.replace("-", "_") for name in FIELDS))
    return [
        (constants, replacement, 1),
        (old_fields, new_fields, 1),
        (old_keys, new_keys, 1),
        (original_factory, new_factory, 1),
        (original_paths, new_paths, 1),
        (original_bind, new_bind, 1),
    ]


def source_paths(args, binding, fixed_composition):
    root = Path(args.build_repository)
    folder = root / Path(COMPOSER).parent
    paths = {args.binary, args.build_report, args.parent_source, args.saved_donor,
             args.seed_parent, args.base3112, args.aggregate, args.paired_report}
    for relative, expected in fixed_composition.items():
        path = root / relative
        binding.need(binding.identity(path) == expected, "complete current source/build producer: " + relative)
        paths.add(path)
    paired = json.loads(binding.read(args.paired_report))
    for path, expected in paired["inputs"].items():
        actual = Path(path)
        binding.need(binding.identity(actual) == expected, "all original paired producer inputs")
        paths.add(actual)
    for child in paired["child_reports"].values():
        path = Path(child["path"])
        binding.need(binding.identity(path) == {k: child[k] for k in ("bytes", "sha256")},
                     "every whole original paired child report")
        paths.add(path)
    for side in ("native-first", "native-second"):
        directory = Path(paired["builds"][side]["path"])
        paths.update((directory / "build.json", directory / "heptatorch"))
        report = json.loads(binding.read(directory / "build.json"))
        for path, expected in report["inputs"].items():
            path = Path(path)
            binding.need(binding.identity(path) == expected, "both complete original portable input populations")
            paths.add(path)
    return paths


def paired_readback(args, original, first_admission, binding, fixed_profile, fixed_composition):
    root = Path(args.build_repository)
    folder = root / Path(COMPOSER).parent
    before_sources = {str(root / path): binding.identity(root / path) for path in fixed_composition}
    need(all(before_sources[str(root / path)] == expected for path, expected in fixed_composition.items()),
         "all complete fixed paired/source producers")
    proof = json.loads(binding.read(folder / "paired-build-inverse.json"))
    original_raw = binding.read(folder / "basis-paired2806.py")
    need(binding.derive.pin(original_raw) == {k: proof["basis"][k] for k in ("bytes", "sha256")},
         "whole original paired build source")
    current = original_raw.decode()
    for edit in proof["edits"]:
        need(current.count(edit["before"]) == edit["count"] and edit["after"] not in current,
             "complete paired-source forward transform")
        current = current.replace(edit["before"], edit["after"])
    inverse = current
    for edit in reversed(proof["edits"]):
        need(inverse.count(edit["after"]) == edit["count"], "whole original paired inverse")
        inverse = inverse.replace(edit["after"], edit["before"])
    need(inverse.encode() == original_raw and current.encode() == binding.read(folder / "paired-build-derived.py"),
         "entire original paired build recovered and actual derived file equal")
    need(binding.derive.pin(current.encode()) == {k: proof["derived"][k] for k in ("bytes", "sha256")},
         "complete derived paired source pin")
    inventory_module = types.ModuleType("ad48_complete_original_paired_inventory")
    inventory_module.__file__ = str(folder / "paired-build-derived.py")
    inventory_module.RETAIN_BUILD_PROJECT = root
    exec(compile(current, inventory_module.__file__, "exec"), inventory_module.__dict__)
    # The complete module is imported under a non-main name; none of its
    # compose/build subprocesses execute. Its original inventory is used intact.
    report_raw = binding.read(args.paired_report)
    need(binding.derive.pin(report_raw) == fixed_profile["paired_report"], "entire actual paired report")
    report = json.loads(report_raw)
    need(report["schema"] == "heptatorch.current-saved3125.paired-build.v1"
         and report["status"] == "PASS_CURRENT_SAVED3125_PAIRED_COLD_BUILD_ONLY"
         and report["functions"] == 3125 and report["source"] == fixed_profile["source"]
         and report["native_sha256"] == fixed_profile["native_first"]["ELF"]["sha256"]
         and report["complete_products_identical"] is True and report["all_inputs_unchanged"] is True
         and report["complete_parent_inverse"] is True and report["native_application_built"] is True
         and report["native_application_executed"] is False and report["torch_executed"] is False
         and report["runtime_qualified"] is False, "all actual original paired build scope predicates")
    need(set(report["builds"]) == {"native-first", "native-second"}, "both complete original builds")
    first_dir = Path(report["builds"]["native-first"]["path"])
    second_dir = Path(report["builds"]["native-second"]["path"])
    need(first_dir == args.build_report.parent and first_dir / "heptatorch" == args.binary
         and first_dir.parent == second_dir.parent == args.paired_report.parent,
         "all actual original paired paths remain physical")
    need(binding.identity(second_dir / "build.json") == fixed_profile["native_second"]["report"]
         and binding.identity(second_dir / "heptatorch") == fixed_profile["native_second"]["ELF"],
         "entire actual second cold report and ELF")
    second_admission = original.bind(second_dir / "heptatorch", second_dir / "build.json", args.parent_source)
    need(second_admission["units"] == first_admission["units"] == 59
         and second_admission["processes"] == first_admission["processes"] == 60,
         "two independent complete59-unit/60-stream original admissions")
    need(first_admission["complete_source_proof"] == second_admission["complete_source_proof"],
         "whole current composition proof identical in both original cold readers")
    expected_stages = ["compose", "partition", "native-first", "native-second"]
    need([p["stage"] for p in report["processes"]] == expected_stages
         and set(report["child_reports"]) == set(expected_stages), "all four complete paired stages")
    original_streams = {}
    for row in report["processes"]:
        directory = args.paired_report.parent / "processes" / row["stage"]
        need(row["exit_code"] == 0 and row["timed_out"] is False
             and row["stdout_EOF"] is True and row["stderr_EOF"] is True
             and row["stderr"]["bytes"] == 0, "all original paired process predicates")
        process = json.loads(binding.read(directory / "process.json"))
        need(process == row, "complete paired process record")
        for label in ("stdout", "stderr"):
            path = directory / (label + ".bin")
            need(binding.identity(path) == row[label], "whole original paired stream")
            original_streams[str(path)] = row[label]
    child_reports = {}
    for label, expected in report["child_reports"].items():
        path = Path(expected["path"])
        need(binding.identity(path) == {k: expected[k] for k in ("bytes", "sha256")},
             "full original child report bytes")
        child_reports[label] = json.loads(binding.read(path))
    need(child_reports["compose"] == first_admission["complete_source_proof"],
         "complete originally recorded composition proof matches the full current recomposition")
    need(child_reports["partition"]["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN",
         "complete original partition stage")
    products = {}
    for side, directory in (("native-first", first_dir), ("native-second", second_dir)):
        native = child_reports[side]
        need(native["limits"]["image_bytes"] == 16777216
             and native["linker_image16_derivation"]["complete_original_source_inverse"],
             "original full image16 derivation and exact image budget")
        actual = inventory_module.inventory(directory)
        required = {"heptatorch", "runtime.hepta", "manifest.json", "link.request.bin", "link.stderr",
                    "toolchain/stack-module-compiler", "toolchain/stack-linker-session"}
        for unit in native["units"]:
            required.update(unit["name"] + suffix for suffix in (".hepta", ".o", ".stderr"))
        need(set(actual) == required and actual == report["builds"][side]["artifacts"],
             "exact full original cold inventory with every artifact byte")
        products[side] = actual
    need(products["native-first"] == products["native-second"]
         and len(products["native-first"]) == report["paired_artifacts"] == 184,
         "all184 whole artifacts in both builds reproduce")
    for path, expected in report["inputs"].items():
        need(binding.identity(path) == expected, "every original paired input unchanged")
    need(binding.read(args.paired_report) == report_raw
         and {path: binding.identity(path) for path in before_sources} == before_sources,
         "entire paired report and complete producers unchanged after full readback")
    return dict(schema="heptatorch.current3125.ad48.complete-paired-cold-readback.v1",
        complete_original_paired_report=report, complete_original_paired_source_inverse=proof,
        complete_second_original_cold_admission=second_admission, complete_original_process_streams=original_streams,
        complete_products=products, all_original_paired_predicates_preserved=True,
        native_or_Torch_executed_here=False, numerical_qualification_transferred=False)
