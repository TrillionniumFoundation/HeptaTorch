"""Materialize fixed original35 execution inputs in a new isolated candidate.

The numerical observers already require these exact bytes and modes.  This
producer restores that contract before they run; it never edits their expected
values, input packets, assertions, or the shared source checkout.
"""
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import stat
import tarfile


MANIFESTS = {
    "tests/sum_f32_review/source-manifest.json":
        "a97c262047f17c50a9ad77815754644e1df19350ec2511f274997b4711dda974",
    "tests/current_runtime_resources/sources.json":
        "863e4cc4a101d6280c8cfc69090e1097bcd6e0df7f9c8508a3c74a39d2e0b96a",
    "tests/current_runtime_cat4/cases.json":
        "f8f635548b1e9fd421c9b1af44dc57d82b33f8d3e8a476c19fa906ee4b095d5e",
    "validation/current-generator-candidate/manifest.json":
        "b1b1c5d41d7cda5976fdeb0d534de738b1177de522f76f7751bffc8b6598cf1e",
}
GENERATOR_ARCHIVE = "9fcbeccffeaa4aad12e5662cb35739baf94f880ba54944ceea62b052e1ba47c2"
GENERATOR_PACKAGE = "8ac67a00bddbd3d709b4191e154a671aa302ddc4ae1a7347e4aa39443a571f82"
INTENTS = {
    "continuation/20261117/evidence/root-sum-integral-original76-reviewed-intent-v1.json":
        "2fb7e1f6a95e5cd6d0fe80468e414d65731f7b9d87852a33ec3c1812fbff07e8",
    "continuation/20261117/evidence/root-sum-integral-native24-reviewed-intent-v2.json":
        "4050bf41236f33080d590d0b65bbf1359f9834d4001eb64883a62cbef2153efc",
}


def need(value, message):
    if not value:
        raise ValueError("original35 execution inputs: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def relative_path(value):
    path = PurePosixPath(value)
    need(isinstance(value, str) and value and path.as_posix() == value
         and not path.is_absolute() and ".." not in path.parts and "\\" not in value,
         "canonical relative input path")
    return value


def collect(repository, bind):
    """Read the unchanged producer contracts, including the archived Generator31."""
    repository = Path(repository)
    manifests = {name: json.loads(bind(repository / name, digest))
                 for name, digest in MANIFESTS.items()}
    pins = {}

    def add(relative, pin):
        relative_path(relative)
        pin = {key: pin[key] for key in ("bytes", "sha256", "mode")}
        need(type(pin["bytes"]) is int and pin["bytes"] >= 0
             and pin["mode"] in (0o644, 0o755)
             and isinstance(pin["sha256"], str) and len(pin["sha256"]) == 64,
             "complete frozen regular-file contract: " + relative)
        need(relative not in pins or pins[relative] == pin,
             "consistent contracts for a shared original input: " + relative)
        pins[relative] = pin

    f32 = manifests["tests/sum_f32_review/source-manifest.json"]
    need(f32["file_count"] == len(f32["files"]) == 12, "all twelve fixed F32 reader files")
    for name, pin in f32["files"].items():
        add("tests/sum_f32_review/" + relative_path(name), pin)
    resources = manifests["tests/current_runtime_resources/sources.json"]
    need(len(resources["files"]) == 194, "all original resource reader dependencies")
    for name, pin in resources["files"].items():
        add(name, pin)
    cat = manifests["tests/current_runtime_cat4/cases.json"]
    need(len(cat["cases"]) == 4, "all four original cat and stack requests")
    for case in cat["cases"]:
        for suffix in ("input", "output"):
            pin = case[suffix]
            add("tests/fixtures/" + relative_path(case["name"]) + "." + suffix + ".hex",
                dict(bytes=pin["file_bytes"], sha256=pin["file_sha256"], mode=pin["mode"]))
    archive_path = repository / "validation/current-generator-candidate/complete.tar.xz"
    archive_raw = bind(archive_path, GENERATOR_ARCHIVE)
    with tarfile.open(fileobj=io.BytesIO(archive_raw), mode="r:xz") as archive:
        members = [row for row in archive.getmembers() if row.name == "package-manifest.json"]
        need(len(members) == 1 and members[0].isfile(), "one complete original Generator package manifest")
        package_raw = archive.extractfile(members[0]).read()
    need(sha(package_raw) == GENERATOR_PACKAGE, "unchanged archived Generator31 manifest")
    package = json.loads(package_raw)
    rows = {row["path"]: row for row in package["files"]}
    mapping = manifests["validation/current-generator-candidate/manifest.json"]["canonical_mapping"]
    need(len(rows) == len(package["files"]) == 31 and len(mapping) == 22,
         "complete original Generator31 and canonical22 mapping")
    for name, current in mapping.items():
        relative_path(name)
        if not name.startswith("source/"):
            add(current, rows[name])
    for name, digest in INTENTS.items():
        raw = bind(repository / name, digest)
        add(name, dict(bytes=len(raw), sha256=digest, mode=0o644))
    return pins


def identity(path):
    value = path.lstat()
    return (value.st_dev, value.st_ino, value.st_mode, value.st_nlink,
            value.st_size, value.st_mtime_ns, value.st_ctime_ns)


def read_regular(path):
    need(path.resolve(strict=True) == path and not path.is_symlink(), "physical fixture path")
    before = identity(path)
    need(stat.S_ISREG(before[2]) and before[3] == 1, "independent regular fixture file")
    raw = path.read_bytes()
    need(identity(path) == before, "fixture remains unchanged during complete read")
    return raw, before


def materialize(repository, output, originals, derived, inputs):
    """Restore modes only on newly prepared copies and add the two missing intents."""
    repository = Path(repository).resolve(strict=True)
    output = Path(output).absolute()
    need(output.resolve(strict=True) == output and not output.is_relative_to(repository),
         "new physical preparation outside the shared source repository")
    candidate = output / "candidate"
    need(candidate.is_dir() and not candidate.is_symlink(), "existing isolated candidate")
    inputs.bind(Path(__file__).resolve())
    pins = collect(repository, inputs.bind)
    source_identities, records = {}, {}
    for relative, pin in sorted(pins.items()):
        origin = repository / relative
        raw, before = read_regular(origin)
        need(raw == inputs.bind(origin, pin["sha256"]) and len(raw) == pin["bytes"],
             "entire unchanged original fixture: " + relative)
        source_identities[relative] = before
        target = candidate / relative
        need(target.parent.resolve() == target.parent, "no symlinked candidate parent")
        expected = derived.get(relative, raw)
        existed = target.exists()
        if existed:
            actual, target_before = read_regular(target)
            need(actual == expected and target_before[:2] != before[:2],
                 "complete independent candidate fixture before setting its mode: " + relative)
        else:
            need(relative in INTENTS, "only the two omitted historical intent files may be added")
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(expected)
        if stat.S_IMODE(target.stat().st_mode) != pin["mode"]:
            target.chmod(pin["mode"])
        actual, after = read_regular(target)
        need(actual == expected and stat.S_IMODE(after[2]) == pin["mode"],
             "all exact candidate fixture bytes and modes")
        inputs.bind(target, sha(expected))
        original_copy = output / "original" / relative
        if original_copy.exists():
            prior, prior_identity = read_regular(original_copy)
            need(relative in originals and prior == originals[relative] == raw
                 and prior_identity[:2] != before[:2], "independent original observer snapshot")
            if stat.S_IMODE(original_copy.stat().st_mode) != pin["mode"]:
                original_copy.chmod(pin["mode"])
            inputs.bind(original_copy, pin["sha256"])
        records[relative] = dict(original=pin, candidate_sha256=sha(expected),
                                candidate_bytes=len(expected), mode=pin["mode"], created=not existed,
                                source_bytes_modified=False, existing_derived_bytes_modified=False)
    for relative, before in source_identities.items():
        raw, after = read_regular(repository / relative)
        need(before == after and sha(raw) == pins[relative]["sha256"],
             "shared original source bytes, modes and physical identities stay unchanged")
    return dict(schema="heptatorch.successor.original35-execution-inputs.v1",
                status="PREPARED_FIXED_EXECUTION_INPUTS_ONLY", files=records,
                files_count=len(records), missing_intents_restored=sorted(INTENTS),
                all_shared_source_identities_unchanged=True,
                numerical_expectations_modified=False, native_executed=False, Torch_executed=False,
                historical_numerical_qualification_transferred=False,
                original_groups=35, original_cases=16365, full_pytorch_rewrite_complete=False)
