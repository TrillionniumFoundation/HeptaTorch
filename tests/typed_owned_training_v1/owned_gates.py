"""Check complete independent momentum/maximize populations and retained raw data."""
from collections import OrderedDict
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
POPULATIONS = (
    dict(name="momentum168", package="typed_owned_sgd_v1", reference="reference168",
         native="native-combined2269-168", replay="owner-replay-combined2269-168.json",
         count=168, digest="da11f4022cc7f5354a9f55ba1724962686ba94c519d6c31b0810641de4632dab",
         suffix="TYPED_OWNED_SGD", frames=17400, distinguishing_stages=188),
    dict(name="maximize96", package="typed_owned_sgd_maximize_v1", reference="maximize-reference96",
         native="native-combined2269-maximize96", replay="owner-replay-combined2269-maximize96.json",
         count=96, digest="5ec668c331493c12c2ec1d479914b50b98717e4c904b8fa818b841f080f6d2ab",
         suffix="TYPED_OWNED_SGD_MAXIMIZE", frames=9912, distinguishing_stages=102),
)
OFFICIAL_SHA = "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"


def fixtures(path):
    spec = importlib.util.spec_from_file_location("owned_integration_cases_" + path.parent.name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def verify_population(config, directory, native, load, matches, identity, need, private, private_prefix):
    label, count = config["name"], config["count"]
    package = ROOT / "tests" / config["package"]
    case_path = package / "cases.py"
    matches(case_path, identity(case_path))
    case_module = fixtures(case_path)
    samples = case_module.cases()
    ids = [sample["id"] for sample in samples]
    need(len(ids) == len(set(ids)) == count and case_module.digest(samples) == config["digest"],
         "complete unchanged ordered owned population: " + label)
    raw_dir, reference_dir = directory / config["native"], directory / config["reference"]
    result = load(label + "-native", raw_dir / "report.json")
    need(result["status"] == "PASS_ACTUAL_TORCH_AND_NATIVE_" + config["suffix"]
         and result["complete" + str(count)] and result["cases_executed"] == count
         and result["selected_case_ids"] == ids and not result["unexecuted_case_ids"]
         and [row["id"] for row in result["cases"]] == ids
         and result["binary"]["sha256"] == native["sha256"]
         and result["binary"]["bytes"] == native["bytes"]
         and result["all_inputs_unchanged"] and result["all_selected_cases_executed"]
         and result["all_selected_cases_reclaimed"] and result["actual_reference_compared"]
         and result["reference_mismatches"] == 0, "complete same-image native owned gate: " + label)
    need((result["parameter_updates"], result["none_gradient_steps"], result["exact_owner_refusals"],
          result["frames"]) == (5 * count, 3 * count, 19 * count, config["frames"])
         and result["state_view_operation"] ==
         "159 identity permutation; exact frozen identity-as_strided geometry only",
         "whole update, skip, refusal and genuine-view denominators: " + label)
    for path, pin in result["producer_files"].items():
        matches(path, pin)
    for pin in result["dependencies"].values():
        matches(pin["path"], pin)
    reference = load(label + "-reference", reference_dir / "report.json")
    matches(reference_dir / "report.json", result["actual_reference"]["report"])
    matches(reference_dir / "observations.jsonl.gz", result["actual_reference"]["observations"])
    matches(reference_dir / "observations.jsonl.gz", reference["observations"])
    need(reference["status"] == "PASS_ACTUAL_TORCH_" + config["suffix"] + "_REFERENCE"
         and reference["coverage"] == case_module.coverage(samples)
         and reference["actual_torch_executed"] and not reference["arithmetic_model_executed"]
         and reference["population_sha256"] == result["actual_reference"]["population_sha256"] == config["digest"]
         and reference["gradient_installation"] == "identity_as_strided_backward"
         and reference["torch_version"] == "2.15.0+cpu"
         and reference["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and reference["cpu_capability"] == "AVX2"
         and not reference["foreach"] and not reference["fused"] and not reference["differentiable"]
         and reference["actual_separate_mul_add_witnesses"]
         and reference["original_f32_momentum_distinguishing_multiply_stages"] == config["distinguishing_stages"],
         "complete independent actual Torch owned reference: " + label)
    for name in ("cases.py", "reference.py"):
        need(reference["source_files"][name] == identity(package / name)["sha256"],
             "unchanged complete actual owned producer: " + label + "/" + name)
    if private:
        need(reference["process"]["prefix"] == private_prefix,
             "owned reference ran in the qualified private environment: " + label)
    if config["name"] == "maximize96":
        need(reference["maximize"] and reference["actual_negative_gradient_stages"]
             and not reference["negative_lr_substitution"], "actual typed gradient negation before momentum")
    before = load(label + "-installed-before", reference_dir / "installed-before.json")
    after = load(label + "-installed-after", reference_dir / "installed-after.json")
    anchor_path = ROOT / "compatibility/pytorch-official-wheel-members.json"
    need(identity(anchor_path)["sha256"] == OFFICIAL_SHA, "fixed complete official member anchor")
    anchor = load(label + "-official-members", anchor_path)
    expected_members = {name: {key: pin[key] for key in ("bytes", "sha256")}
                        for name, pin in anchor["members"].items()
                        if pin["kind"] == "file" and not name.endswith(".dist-info/RECORD")}
    need(before == after and before["count"] == len(before["members"]) == 12567
         and before["members"] == expected_members
         and reference["wheel"] == {key: anchor["wheel"][key] for key in ("bytes", "sha256")}
         and reference["exact_official_wheel_and_installed_members_verified"]
         and reference["immutable_members_before_after_equal"], "all official installed members before and after")
    with gzip.open(reference_dir / "observations.jsonl.gz", "rt", encoding="utf-8") as stream:
        observations = [json.loads(line) for line in stream]
    need(len(observations) == count, "whole owned actual observation stream")
    for sample, observed, row in zip(samples, observations, result["cases"]):
        need(observed["input"] == sample and observed["input_sha256"] == case_module.digest(sample)
             and observed["id"] == sample["id"] and observed["actual_torch_executed"]
             and observed["status"] == "OBSERVED_ACTUAL_TORCH_" + config["suffix"]
             and observed["optimizer"] == "torch.optim.SGD"
             and [event["label"] for event in observed["events"]] == sample["events"]
             and len(observed["momentum_stages"]) == 5, "each complete actual owned trajectory")
        expected_frames = 101 if sample["momentum_f32_bits"] == 0 else 104
        need(row["status"] == "PASS_NATIVE_" + config["suffix"] + "_CASE"
             and row["complete_reclamation"] and row["reference_mismatches"] == 0
             and (row["parameter_updates"], row["none_gradient_steps"], row["zero_false_steps"],
                  row["exact_owner_refusals"], row["actual_torch_events_compared"],
                  row["owner_observations"], row["frames"]) == (5, 3, 1, 19, 19, 146, expected_frames),
             "each complete native owned trajectory and exact lifetime denominator")
    replay = load(label + "-owner-replay", directory / config["replay"])
    storage = result["owner_storage"]
    need(replay["status"] == "PASS_COMPLETE_RECORDED_OWNER_READBACK" and replay["cases"] == count
         and replay["native_report"] == identity(raw_dir / "report.json")
         and replay["owner_observations"] == storage["actual_observations"] == 146 * count
         and replay["all_selected_case_snapshots_read"] and replay["exact_manifest_and_block_census"]
         and storage["full_raw_owner_bytes_retained"], "all owned snapshots have a complete retained replay")
    matches(package / "owner_replay.py", replay["producer"])
    matches(ROOT / "tests/rankn_views/owner_cas.py", replay["cas_reader"])
    for key in ("cumulative_raw_bytes", "unique_owners", "unique_blocks"):
        need(replay[key] == storage[key], "complete owned replay denominator: " + key)
    raw_check = bind_raw(raw_dir, result, matches, identity, need)
    return dict(cases=count, parameter_updates=5 * count, none_gradient_steps=3 * count,
                exact_owner_rollbacks=19 * count, frames=config["frames"],
                owner_observations=146 * count, population_sha256=config["digest"],
                original_f32_momentum_distinguishing_stages=config["distinguishing_stages"],
                all_raw_records_bound=True, complete_physical_cas_rechecked=raw_check,
                actual_reference_run_retained=True, native_gate_reran_torch=False)


def bind_raw(directory, result, matches, identity, need, count_per_case=146,
             length_key="length", with_reference=True):
    """Rehash each physical object with a bounded block cache, then bind every raw file."""
    cas = directory / "owner-cas"
    owners, blocks, observations, logical_bytes = set(), set(), 0, 0
    lengths = {}
    for case in result["cases"]:
        folder = directory / case["id"]
        rows = json.loads((folder / "owners.json").read_bytes())
        need(len(rows) == case["owner_observations"] == count_per_case, "whole per-case raw Owner list")
        if with_reference:
            need(json.loads((folder / "reference-mismatches.json").read_bytes()) == [],
                 "raw numerical mismatch list is empty")
        previous = 0
        for row in rows:
            digest, length = row["sha256"], row[length_key]
            need(re.fullmatch("[0-9a-f]{64}", digest) is not None and length > 0
                 and previous <= row["frame"] <= case["frames"], "ordered full raw Owner reference")
            need(digest not in lengths or lengths[digest] == length, "consistent Owner length")
            owners.add(digest); lengths[digest] = length
            observations += 1; logical_bytes += length; previous = row["frame"]
    cache = OrderedDict()

    def block(digest):
        need(re.fullmatch("[0-9a-f]{64}", digest) is not None, "literal block identity")
        if digest not in cache:
            with gzip.open(cas / "blocks" / (digest + ".gz"), "rb") as stream:
                raw = stream.read(65537)
            need(0 < len(raw) <= 65536 and hashlib.sha256(raw).hexdigest() == digest,
                 "complete bounded physical block content")
            cache[digest] = raw
            if len(cache) > 64:
                cache.popitem(last=False)
        cache.move_to_end(digest)
        blocks.add(digest)
        return cache[digest]

    for digest in owners:
        manifest = json.loads((cas / "owners" / (digest + ".json")).read_bytes())
        need(manifest["schema"] == "heptatorch.whole-owner-cas.v1"
             and manifest["sha256"] == digest and manifest["bytes"] == lengths[digest]
             and manifest["block_bytes"] == 65536, "whole physical Owner manifest")
        sha, size = hashlib.sha256(), 0
        for at, item in enumerate(manifest["blocks"]):
            raw = block(item)
            need(len(raw) == min(65536, lengths[digest] - at * 65536), "exact block boundary")
            sha.update(raw); size += len(raw)
        need(size == lengths[digest] and sha.hexdigest() == digest, "entire retained Owner content")
    owner_files, block_files = list((cas / "owners").iterdir()), list((cas / "blocks").iterdir())
    need({path.name for path in owner_files} == {value + ".json" for value in owners}
         and {path.name for path in block_files} == {value + ".gz" for value in blocks},
         "exact complete physical manifest and compressed block census")
    storage = result["owner_storage"]
    need(observations == storage["actual_observations"]
         and logical_bytes == storage["cumulative_raw_bytes"]
         and len(owners) == storage["unique_owners"] and len(blocks) == storage["unique_blocks"]
         and sum(path.stat().st_size for path in block_files) == storage["stored_compressed_block_bytes"],
         "all physical record denominators equal the executed gate")
    files = 0
    for path in sorted(directory.rglob("*")):
        need(not path.is_symlink(), "ordinary retained raw path")
        if path.is_file():
            matches(path, identity(path)); files += 1
    return dict(files=files, owner_observations=observations, unique_owners=len(owners),
                unique_blocks=len(blocks), cumulative_raw_bytes=logical_bytes,
                all_unique_owners_rehashed=True, maximum_cached_blocks=64)


def verify(directory, evidence, native, load, matches, identity, need, private, private_prefix):
    need(native == dict(bytes=8671232,
         sha256="57fe4026215d8a24b922610c697a07c1e6396948adea6fdd783570284d29c126"),
         "exact combined2269 native executable")
    qualified = {config["name"]: verify_population(config, directory, native, load, matches,
                 identity, need, private, private_prefix) for config in POPULATIONS}
    folder = evidence / "view-lifetimes12"
    view = load("owned-view-lifetimes12", folder / "report.json")
    need(view["status"] == "PASS_NATIVE_TYPED_OWNED_MOMENTUM_VIEW_LIFETIME"
         and view["binary"]["sha256"] == native["sha256"]
         and view["cases_executed"] == len(view["cases"]) == 12
         and (view["frames"], view["exact_owner_refusals"], view["all_raw_owner_observations_read_back"])
         == (540, 72, 1212) and view["all_inputs_unchanged"] and not view["actual_torch_executed"],
         "complete same-image genuine-view lifetime gate")
    expected = [(dtype, rank, count) for dtype in (5, 6) for rank in (5, 64) for count in (0, 1, 33)]
    need([(row["dtype"], row["rank"], row["count"]) for row in view["cases"]] == expected,
         "original twelve lifetime geometries")
    for row in view["cases"]:
        need(row["status"] == "PASS_NATIVE_TYPED_OWNED_MOMENTUM_VIEW_LIFETIME"
             and (row["frames"], row["exact_owner_refusals"], row["whole_owner_readonly_frames"]) == (45, 6, 12)
             and all(row[key] for key in ("two_optimizers", "flattened_views", "private_root_outlives_optimizer",
                         "last_view_reclaims_private_root", "all_eight_tables_reclaimed")),
             "every original genuine-view lifetime and complete reclamation predicate")
    for path, pin in view["inputs"].items():
        matches(path, pin)
    for pin in view["dependencies"].values():
        matches(pin["path"], pin)
    normalized = dict(cases=[dict(id=f"d{d}-r{r}-n{n}", frames=45, owner_observations=101)
                            for d, r, n in expected], owner_storage=view["owner_storage"])
    qualified["view_lifetimes12"] = bind_raw(folder, normalized, matches, identity, need,
                                            count_per_case=101, length_key="bytes", with_reference=False)
    return dict(populations=qualified, owned_cases=264, parameter_updates=1320,
                none_gradient_steps=792, exact_owner_rollbacks=5016,
                owned_owner_observations=38544, genuine_view_lifetimes=12,
                dtype_ids=[5, 6], parameter_ranks=[5, 64], dense_offset_zero=True,
                first_momentum_buffer_clones_typed_gradient=True,
                maximize_negates_typed_gradient_before_momentum=True,
                dampening=0, weight_decay=0, nesterov=False, foreach=False, fused=False,
                repository_default_promoted=False, full_original35_qualified=False)
