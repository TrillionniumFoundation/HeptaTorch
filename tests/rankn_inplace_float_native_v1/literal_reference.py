"""Complete old floating observations; copied physical Oracle admission stays blocked."""
import importlib.util
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "rankn_inplace_not_v1"
spec = importlib.util.spec_from_file_location("float_literal_complete_common", OLD / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
MODEL_SHA = "127245a44fdfabc0e2ea156680fbbb42bf9d55077be40ad880d58da505d18013"
PRODUCER_SHA = "7f09d0630b586e907c10254ea265cdf75d2e305cdaf64a6265c58741449eda8d"
ORIGINAL_PRODUCER_SHA = "1f47c0bcb5ca71db1a33e71e4d0d82ed2b39fd2a28bb687bda87b9eb3a3f66fd"
MODEL = HERE.parent / "rankn_inplace_logical_float_discovery_v1/read_model.py"
REFERENCE_SUBDIR = "HeptaTorch-inplace-float-not-reference-v1"
SOURCE_SUBDIR = "HeptaTorch-inplace-float-not-discovery-source-v2"
CONTROL_SUBDIR = "HeptaTorch-inplace-float-not-reference-control-v1"


def source_paths():
    return {Path(__file__).resolve(), MODEL, HERE / "literal-inputs.json", HERE / "binding.py"}


def read(root, runtime_root):
    root, runtime_root = Path(root).absolute(), Path(runtime_root).absolute()
    binding = c.load(HERE / "binding.py", "float_literal_whole_inverse_helper")
    lock = c.read(HERE / "literal-inputs.json")
    c.need(lock["schema"] == "heptatorch.inplace-float.complete-literal-inputs.v1"
           and lock["runtime_qualified"] is False, "explicit finite original-copy scope")
    before = c.inventory(root)
    c.need(c.identity(root / "manifest.json") == lock["original_manifest"], "entire frozen original47-member checkpoint manifest")
    manifest = c.read(root / "manifest.json")
    c.need(manifest["file_count"] == len(manifest["files"]) == 46
           and manifest["logical_bytes"] == sum(row["bytes"] for row in manifest["files"]) == 2835642,
           "every original archived file, including the preserved source-preflight failure")
    source_map = {}
    for row in manifest["files"]:
        relative = Path(row["archive_path"])
        c.need(not relative.is_absolute() and ".." not in relative.parts, "literal safe checkpoint member path")
        path = root / relative
        c.need(c.identity(path) == {key: row[key] for key in ("bytes", "sha256")}
               and stat.S_IMODE(path.stat().st_mode) == row["mode"], "every whole original byte and POSIX mode")
        c.need(row["absolute_path"] not in source_map, "one unambiguous recorded physical path")
        source_map[row["absolute_path"]] = path
    reference, source, control = root / REFERENCE_SUBDIR, root / SOURCE_SUBDIR, root / CONTROL_SUBDIR
    original_copy = reference / "original-producer.py"
    c.need(c.identity(original_copy)["sha256"] == ORIGINAL_PRODUCER_SHA, "entire original289-case observer remains unchanged")
    source_map["/workspace/scratch/d5c0a953b5f8/inplace-not-reference-discovery-v2/producer.py"] = original_copy
    copied_sources = {}

    def source_copy_valid(row):
        path = source_map[row["path"]]
        actual = c.identity(path)
        c.need(actual == {key: row[key] for key in ("bytes", "sha256")}, "complete historical source body exists in explicit copy map")
        copied_sources[row["path"]] = dict(recorded_original=row, actual_copy=dict(path=str(path), **actual))
        return True

    producer_raw = (source / "producer.py").read_bytes()
    c.need(c.sha(producer_raw) == PRODUCER_SHA, "whole fixed floating collector, no new observations")
    producer_text, producer_inverse = binding.apply(producer_raw, [
        ('ORIGINAL = Path("/workspace/scratch/d5c0a953b5f8/inplace-not-reference-discovery-v2/producer.py")',
         'ORIGINAL = _ORIGINAL_LITERAL_COPY', 1),
    ], "original recipe factory explicit complete source copy")
    producer = types.ModuleType("float_literal_complete_original_recipe_factory")
    producer.__file__ = str(source / "producer.py")
    producer.__dict__["_ORIGINAL_LITERAL_COPY"] = original_copy
    exec(compile(producer_text, str(source / "producer.py") + ":copied-original-factory", "exec", dont_inherit=True, optimize=0), producer.__dict__)
    physical = {}

    def record_unadmitted_library(path, row):
        c.need(set(row) == {"bytes", "sha256"} and type(row["bytes"]) is int and row["bytes"] > 0
               and len(row["sha256"]) == 64, "entire original loaded-library record retained")
        physical[path] = dict(original_record=row, current_original_path_exists=Path(path).is_file(),
            physical_identity_admitted=False, physical_admission="BLOCKED")

    raw = MODEL.read_bytes()
    c.need(c.sha(raw) == MODEL_SHA and raw == (source / "read_model.py").read_bytes(), "entire published original238-row model equals preserved original source")
    edits = [
        ("SOURCE = Path('/tmp/HeptaTorch-inplace-float-not-discovery-source-v2')", "SOURCE = _CURRENT_SOURCE_COPY", 1),
        ("ROOT = Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch')", "ROOT = _CURRENT_RUNTIME_ROOT", 1),
        ('    a = p.parse_args()\n', '    a = _READ_ARGUMENTS\n', 1),
        ("    need(sys.flags.isolated and sys.flags.dont_write_bytecode and not a.output.exists(), 'fresh isolated complete reader')\n    a.output.mkdir(parents=True, exist_ok=False)\n",
         "    need(sys.flags.isolated and sys.flags.dont_write_bytecode, 'isolated complete read-only literal validation')\n", 1),
        ("    producer = module(SOURCE / 'producer.py', 'complete_float_discovery_source')", "    producer = _COMPLETE_ORIGINAL_FACTORY", 1),
        ("need(ident(source['path']) == source, 'all pre-execution frozen sources unchanged')",
         "need(_SOURCE_COPY_VALID(source), 'every full historical source body matches its explicit actual copy')", 1),
        ("        need(producer.identity(path) == row, 'whole actual immutable loaded Torch member remains equal')",
         "        _RECORD_UNADMITTED_LIBRARY(path, row)", 1),
        ("    categories, checked, seen, patterns = {}, [], set(), set()\n",
         "    categories, checked, seen, patterns = {}, [], set(), set()\n    complete_literal_rows = []\n", 1),
        ("            checked.append({'id': row['id'], 'operator': operation, 'row_sha256': hashlib.sha256(line.encode()).hexdigest(),",
         "            complete_literal_rows.append(row)\n            checked.append({'id': row['id'], 'operator': operation, 'row_sha256': hashlib.sha256(line.encode()).hexdigest(),", 1),
        ("for source in freeze['sources']: need(ident(source['path']) == source, 'all original producer bytes still unchanged')",
         "for source in freeze['sources']: need(_SOURCE_COPY_VALID(source), 'all explicit original source copies remain byte-identical')", 1),
        ("'status': 'PASS_COMPLETE_ACTUAL_REFERENCE_AND_SCALAR_RAW_MODEL'",
         "'status': 'LITERAL_COPY_MODEL_COMPLETE_PHYSICAL_REFERENCE_ADMISSION_BLOCKED'", 1),
        ("    (a.output / 'report.json').write_text(json.dumps(out, sort_keys=True, indent=2) + '\\n')\n    print(json.dumps({'status': out['status'], 'cases': 226, 'rows': 238, 'totals': dict(totals), 'report': ident(a.output / 'report.json')}, sort_keys=True))\n",
         "    out.update(runtime_qualified=False, physical_reference_admission='BLOCKED', full_physical_reference_reader_executed=False)\n    return complete_literal_rows, out\n", 1),
    ]
    effective, inverse = binding.apply(raw, edits, "entire original238-row numeric/alias/graph/physical-byte model")
    model = types.ModuleType("float_literal_entire_original_model")
    model.__file__ = str(MODEL)
    model.__dict__.update(_CURRENT_SOURCE_COPY=source, _CURRENT_RUNTIME_ROOT=runtime_root,
        _READ_ARGUMENTS=types.SimpleNamespace(reference=reference, control=control),
        _COMPLETE_ORIGINAL_FACTORY=producer, _SOURCE_COPY_VALID=source_copy_valid,
        _RECORD_UNADMITTED_LIBRARY=record_unadmitted_library)
    exec(compile(effective, str(MODEL) + ":explicit-literal-copy-only", "exec", dont_inherit=True, optimize=0), model.__dict__)
    rows, model_proof = model.main()
    c.need(len(rows) == 238 and len(physical) == 3 and len(copied_sources) == 8,
           "all complete original observation rows, three reported libraries and eight source inputs retained")
    selected = [row for row in rows if row["original_recipe"]["mode"] == "noad"]
    excluded = [row for row in rows if row["original_recipe"]["mode"] != "noad"]
    c.need(len(selected) == 206 and len(excluded) == 32
           and sum(len(row["events"]) for row in selected) == 412
           and sum(event["status"] == "success" for row in selected for event in row["events"]) == 372
           and sum(event["status"] == "error" for row in selected for event in row["events"]) == 40
           and all(event["status"] == "success" for row in excluded for event in row["events"]),
           "exact full noAD population and every separate original successful AD event")
    c.need(c.inventory(root) == before and not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
           "every full literal original remains unchanged; no Torch imported or executed")
    proof = dict(schema="heptatorch.inplace-float.complete-literal-reference.v1",
        status="BLOCKED_PHYSICAL_REFERENCE_COMPLETE_LITERAL_MODEL_VALIDATED", runtime_qualified=False,
        physical_reference_admission="BLOCKED", actual_Torch_executed_here=False,
        original_reference_files=before, original_manifest=c.identity(root / "manifest.json"),
        complete_model=model_proof, complete_original_model_inverse=inverse,
        complete_original_factory_inverse=producer_inverse, historical_source_copy_map=copied_sources,
        unadmitted_original_loaded_members=physical,
        all_original_rows=238, all_original_calls=476, selected_noad_recipes=194,
        selected_noad_rows=206, selected_noad_calls=412, noad_successful_calls=372,
        noad_expanded_refusals=16, noad_bitwise_dtype_refusals=24,
        excluded_AD_rows=32, excluded_AD_calls=64,
        complete_excluded_AD_rows=[dict(id=row["id"], operator=row["operator"],
            row_sha256=c.sha(json.dumps(row, sort_keys=True, separators=(",", ":")).encode())) for row in excluded],
        no_original_numeric_or_alias_or_graph_field_predicate_removed=True,
        original_resource_and_process_predicates_unchanged=True,
        original_recorded_paths_and_process_receipts_rewritten=False,
        backward_qualification_granted=False)
    return selected, proof
