"""Read the original actual 622-call Torch observations; never synthesize an oracle."""
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MANIFEST_SHA256 = "e79c986fbbe19c94d25a1711cbb07373d6a3ef16ac7e3eb67a9470472cb849e6"


def need(value, message):
    if not value:
        raise AssertionError(message)


def identity(path):
    path = Path(path)
    need(not path.is_symlink() and path.is_file(), "ordinary complete input")
    before = path.stat()
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    after = path.stat()
    need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) ==
         (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns), "stable complete read")
    return dict(bytes=after.st_size, sha256=digest)


def read(directory):
    manifest_path = HERE / "discovery-members.json"
    need(identity(manifest_path)["sha256"] == MANIFEST_SHA256, "original complete Library archive manifest")
    manifest = json.loads(manifest_path.read_bytes())["members"]
    expected = {name[len("reference/"):]: row for name, row in manifest.items() if name.startswith("reference/")}
    actual = {str(p.relative_to(directory)): p for p in directory.rglob("*") if p.is_file()}
    need(set(actual) == set(expected), "entire original actual reference file census")
    for name, path in actual.items():
        need(identity(path) == {k: expected[name][k] for k in ("bytes", "sha256")}, "complete original reference byte identity: " + name)
    spec = importlib.util.spec_from_file_location("bool_not_reference_frozen_cases", HERE / "cases.py")
    cases = importlib.util.module_from_spec(spec); spec.loader.exec_module(cases)
    original, samples = cases.original_cases(), cases.cases()
    report = json.loads((directory / "report.json").read_bytes())
    need(report["schema"] == "heptatorch.bool-bitwise-not.actual-discovery.v1"
         and report["status"] == "PASS_311_ACTUAL_BOOL_BITWISE_NOT_LOGICAL_NOT_EQUIVALENCE"
         and report["recipes"] == 311 and report["actual_Torch_calls"] == 622
         and report["compared_elements"] == 3766 and report["complete_outputs_equal"] is True
         and report["differing_cases"] == [], "actual full successful discovery process")
    need(report["torch_version"] == "2.15.0+cpu"
         and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and report["cpu_capability"] == "AVX2", "fixed actual Torch version and CPU path")
    need(len(report["loaded_members_before"]) == 3
         and report["loaded_members_before"] == report["loaded_members_after"]
         and report["whole_installed_wheel_custody_checked"] is False,
         "original three loaded members, without asserting complete installed-wheel custody")
    need(json.loads((directory / "cases.json").read_bytes()) == original,
         "every full original recipe and original action retained")
    need((directory / "producer.py").read_bytes() == (HERE / "probe_reference.py").read_bytes(),
         "whole executed original reference producer")
    for relative, pin in report["original_inputs"].items():
        need(identity(ROOT / relative) == identity(directory / "original-producers" / relative) == pin,
             "current and captured whole original fixture or snapshot source")
    with gzip.open(directory / "observations.jsonl.gz", "rt", encoding="utf-8") as stream:
        records = [json.loads(line) for line in stream]
    need(len(records) == 311 and [row["id"] for row in records] == [row["id"] for row in original],
         "every original observation in order including gzip CRC and EOF")
    references = {}
    for sample, row in zip(original, records):
        need(row["group"] == sample["group"] and row["original_recipe"] == sample["tensors"][0]
             and row["input"] == cases.snapshot(sample["tensors"][0]), "entire actual physical input")
        need(row["whole_result_equal"] is row["input_unchanged"] is row["outputs_survive_input"] is True
             and row["bitwise_not"] == row["logical_not"], "both complete actual outputs and lifetime observations")
        identities = [row[name] for name in ("input_identity", "bitwise_identity", "logical_identity")]
        need(len({item["storage_impl"] for item in identities}) == 3, "three distinct actual Storage identities")
        need(all(item["device"] == "cpu" and item["requires_grad"] is False and item["grad_fn"] is None
                 and item["version"] == 0 for item in identities), "actual noAD CPU values and Versions")
        references[row["id"]] = dict(id=row["id"], sources=[row["input"], row["input"]],
            common_dtype=row["input"]["dtype"], actual_original_record=row,
            results=[dict(action=4, operation="bitwise_not", status="success", snapshot=row["bitwise_not"])])
    need(sum(row["bitwise_not"]["numel"] for row in records) == 3766, "full actual numerical population")
    return samples, references, report
