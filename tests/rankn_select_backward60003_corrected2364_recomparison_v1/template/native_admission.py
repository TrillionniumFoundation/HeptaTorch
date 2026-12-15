"""Admit exact retained production data without launching or replaying an old process."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat

HERE = Path(__file__).resolve().parent
V2 = "native_select_backward60003_v2"
V2A = "native_select_backward60003_v2a"
COUNTS = dict(recipes=72, lifecycles=144, frames=3288, owners=5424, snapshots=1152, fields=19584)


def admit(root, inp, support, fixtures):
    root = Path(root).resolve(strict=True)
    lock = json.loads(inp.read(HERE / "native-evidence-lock.json"))
    support.need(lock["schema"] == "heptatorch.select60003.retained-production-evidence.v1"
                 and lock["source_roots"] == [V2, V2A], "only the two frozen production roots")
    support.need(lock["production_source"]["sha256"] ==
                 "2c79be5f8addb18d347d1ae7a31d7692302db653f0904ce98d8869e76e471d9a"
                 and lock["production_native"]["sha256"] ==
                 "1ddde164ac2c28ee65739310c8998741b03655017c8e98c5df2f744cbfcc397f",
                 "fixed standalone 2314-function production, never the later 2352 composition")
    facts = {}
    for row in lock["files"]:
        rel = PurePosixPath(row["path"])
        support.need(not rel.is_absolute() and str(rel) == row["path"]
                     and ".." not in rel.parts and rel.parts[0] in (V2, V2A)
                     and all("fault_fixture" not in part for part in rel.parts)
                     and row["path"] not in facts, "unique contained original production file")
        raw = inp.read(root / str(rel), row)
        git = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        support.need(git == row["git_blob_sha1"]
                     and stat.S_IMODE((root / str(rel)).stat().st_mode) == int(row["mode"], 8),
                     "whole original bytes, Git identity, and file mode")
        facts[str(rel)] = row
    support.need(len(facts) == lock["file_count"] == 2598
                 and sum(r["bytes"] for r in facts.values()) == lock["total_bytes"],
                 "complete retained original production population")

    def document(relative):
        support.need(relative in facts, "original JSON covered by the evidence lock")
        return json.loads(inp.read(root / relative, facts[relative]))

    def pin(relative):
        return {k: facts[relative][k] for k in ("bytes", "sha256", "git_blob_sha1")}

    native_name = V2A + "/actual/native-finite-v2a"
    native = root / native_name
    nr = document(native_name + "/report.json")
    pure_name = V2A + "/evidence/native-finite-v2a-pure.json"
    pure = document(pure_name)
    native_record = document(native_name + "/records.json")
    support.need(native_record["schema"] == "heptatorch.complete-native-output-inventory.v1",
                 "original complete finite-result inventory")
    actual = support.census(native)
    actual.pop("records.json")
    support.need(native_record["files"] == actual and len(actual) + 1 == pure["output_files"] == 2012,
                 "every retained native record and byte, with no extra or missing record")
    support.need(nr["status"] == "PASS_FINITE_NATIVE_MODEL"
                 and pure["status"] == "PASS_COMPLETE_RETAINED_NATIVE_REPLAY"
                 and all(nr[k] == pure[k] == value for k, value in COUNTS.items())
                 and pure["original_report"] == {k: facts[native_name + "/report.json"][k]
                                                  for k in ("bytes", "sha256")}
                 and pure["all_owner_blocks_consumed"] is True
                 and pure["official_comparison_performed"] is False
                 and nr["official_comparison_performed"] is False,
                 "original successful finite/model and independent pure records only")
    support.need(nr["plan_sha256"] == lock["population_sha256"] == fixtures.digest(fixtures.cases()),
                 "identical fixed72 plan")
    for version in ("v2", "v2a"):
        base = (V2 if version == "v2" else V2A) + "/actual/own-cold-" + version
        cold = document(base + "/report.json")
        support.need(cold["status"] == "PASS_OWN_COLD_BUILD_ONLY"
                     and cold["functions"] == 2314 and cold["objects"] == 42
                     and cold["compile_link_processes"] == 43
                     and cold["candidate_executed"] is False
                     and pin(base + "/composed/aggregate.hepta") == lock["production_source"]
                     and pin(base + "/native/heptatorch") == lock["production_native"],
                     "both original own42+link builds retain the same whole HIA and ELF bytes")
    support.need(nr["build"]["source_sha256"] == lock["production_source"]["sha256"]
                 and nr["build"]["native_sha256"] == lock["production_native"]["sha256"]
                 and nr["build"]["objects"] == 42 and nr["build"]["functions"] == 2314
                 and nr["build"]["report_sha256"] ==
                 facts[V2A + "/actual/own-cold-v2a/native/build.json"]["sha256"],
                 "finite native results remain bound to their original own42 build")
    boundary_name = V2A + "/actual/noad-boundary-v2a"
    boundary = document(boundary_name + "/report.json")
    original_boundary_files = document(boundary_name + "/records.json")["files"]
    actual_boundary_files = support.census(root / boundary_name)
    actual_boundary_files.pop("records.json")
    support.need(original_boundary_files == actual_boundary_files
                 and boundary["status"] == "PASS_REAL_AD_LEAF_REJECTED"
                 and boundary["cases"] == 2 and boundary["frames"] == 16 and boundary["owners"] == 18
                 and boundary["build"] == nr["build"] and boundary["automatic_AD_qualified"] is False,
                 "complete separate ordinary public Half/BF16 noAD rejection record")
    for row in boundary["rows"]:
        support.need(row["dtype"] in (5, 6) and row["rejection"] == 7
                     and row["unknown_handle"] == row["released_handle"] == 1
                     and row["reclaimed"] is True, "original public noAD boundary observations")
    rows = [json.loads(line) for line in inp.read(native / "cases.jsonl").decode().splitlines()]
    support.need(len(rows) == len(nr["sessions"]) == 144, "every original native lifecycle")
    public_frames = []
    frames = snapshots = fields = 0
    samples = fixtures.cases()
    for index, row in enumerate(rows):
        sample = samples[index // 2]
        order = fixtures.RELEASE_ORDERS[index % 2]
        session = f"case-{index // 2:03d}-{order}"
        support.need(row["input"] == sample and row["input_sha256"] == fixtures.digest(sample)
                     and row["release_order"] == order and row["session"] == session
                     and row["status"] == "PASS_LITERAL_NATIVE_MODEL_ONLY",
                     "complete original finite row order and recipe")
        observed_frames = [json.loads(line) for line in inp.read(native / session / "frames.jsonl").decode().splitlines()]
        support.need(len(observed_frames) == fixtures.counts(sample)["frames"], "complete original frame denominator")
        public_frames.append({r["label"]: r for r in observed_frames if r["label"].startswith("refuse-")})
        frames += len(observed_frames)
        for event in row["observations"]:
            for value in event["snapshots"].values():
                support.need(set(value) == set(fixtures.FIELDS), "every native17 field retained")
                snapshots += 1
                fields += len(value)
    support.need((frames, snapshots, fields) == (3288, 1152, 19584), "all original native denominators recomputed")
    return rows, public_frames, dict(
        schema="heptatorch.select60003.retained-native-admission.v1",
        status="PASS_EXACT_ORIGINAL_PRODUCTION_BYTES_ONLY", files=len(facts),
        production_source=lock["production_source"], production_native=lock["production_native"],
        native_report=pin(native_name + "/report.json"), original_pure_report=pin(pure_name),
        original_public_noad_report=pin(boundary_name + "/report.json"), counts=COUNTS,
        native_process_launched=False, original_process_rerun=False, original_pure_process_rerun=False,
        Torch_executed=False, official_reference_compared=False,
        automatic_AD_qualified=False, combined2352_qualified=False)
