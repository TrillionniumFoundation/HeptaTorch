"""Preserve and independently recheck the original R3 OOM marker Owner join.

The original complete decoder and verifier run on every supplied Owner byte.
No tensor operation is executed here. The original OOM driver, its allocation
bounds, all seven recipes and both parent readers remain separate obligations.
"""
import ast
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
IMAGE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
OWNER = "4bf58b2fbccdf1e9f670c0cef854e110c72d1a1c03453e55121e10f2048a6d1f"
FIXTURE = "edb879dff167e41fb72b37f6d14d2ad7cfd7f48eef87fade1c96146cee7308bc"
BUDGET = "367850ae1abec083e2430592bb1c1615cf98575eaf2da5079b4f071a836fed34"
PRODUCERS = {
    "resource_mark_domain.py": (26773, "4669ddb77a176a3c7ff163ae3e8ddfcacdb3ae4eaca439114bfc2e06fd90f45e"),
    "resource_audit_domain.py": (41011, "75c8cf23b45148dfe134f88392b636893acd1f667487c168bc8ddf08a347f643"),
    "bounded_guard.py": (12301, "573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6"),
    "fe_partition.py": (5380, "d0ae20c11f2e3971c8bb02878b6926337b9d452eed28b0764858c80fdf02f54b"),
    "resource-audit-pins.json.gz": (181538, "bf8389ac33cf84e4e1ba6ff8212c7d21bf0d6b50d9891be4179813620dfb97d6"),
}
INPUTS = {
    "sources/actual.hepta.gz": (9255978, SOURCE),
    "sources/canonical.hepta.gz": (2664217, CANONICAL),
    "sources/original-r3-fixture.py": (22727, FIXTURE),
    "sources/original-r3-budget.json": (1766, BUDGET),
    "owner/original-owner.py": (45917, OWNER),
}
OUTPUTS = {
    "owner/snapshot.json.gz": "decoded_snapshot",
    "owner/original-verification.json.gz": "complete_original_verification",
    "static-marker-proof.json.gz": "complete_static_marker_proof",
    "observed-marker-proof.json.gz": "complete_observed_marker_proof",
}
OWNER_RELATIVE = "tests/differentiable_view_preserve_resource_review/owner_view05.py"
SCHEMA = "heptatorch.actual2831.original-r3-oom-complete-marker-owner-capture.v1"


def need(value, message):
    if not value:
        raise ValueError("original R3 complete marker Owner binding: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def normalized(value):
    # JSON object keys have one representation. All original fields and values
    # remain present; WordModel's integer header keys become their JSON strings.
    return json.loads(json.dumps(value, allow_nan=False))


def encoded(value):
    return (json.dumps(normalized(value), sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def read(path, bind, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "one complete ordinary evidence or source file: " + str(path))
    raw = bind(path)
    after = path.stat()
    need(type(raw) is bytes and len(raw) == before.st_size and all(
        getattr(before, key) == getattr(after, key) for key in
        ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")),
        "whole file remains physically unchanged during its read")
    row = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode))
    if expected is not None:
        need((row["bytes"], row["sha256"]) == expected, "complete fixed bytes and SHA: " + str(path))
    return raw, row


def save(path, raw, mode=0o644):
    need(type(raw) is bytes, "complete explicit byte payload")
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    path.chmod(mode)


def load_module(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def source_paths():
    return [Path(__file__).resolve()] + [HERE / name for name in sorted(PRODUCERS)]


def source_census(bind):
    rows = {}
    for path in source_paths():
        _, row = read(path, bind, PRODUCERS.get(path.name))
        rows[path.name] = row
    return rows


def definitions(raw):
    source = raw.decode("utf-8")
    tree = ast.parse(source)
    items = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
    result = {node.name: ast.get_source_segment(source, node).encode() for node in items}
    need(len(result) == len(items), "every complete original Python definition has one name")
    return result


def owner_inverse(original, derived, proof):
    need((len(original), sha(original)) == INPUTS["owner/original-owner.py"], "entire fixed original R3 Owner reader")
    expected = original
    edits = []
    for label, old, new in (
        ("source identity", "3c2c0a125bcac6d47075bf58fc3f78c0e7b9a0b1370757981b99dcd3793b21c6", SOURCE),
        ("native identity", "7841b19051960b6fa13cb98841dbb8e4d6ead97f03e2ad65af415e1a35b03221", IMAGE),
        ("profile name", "differentiable-view-r3-627", "current800-resource7-r3"),
        ("state tag", "HTVAD003", "HTSINT02"),
        ("backing tag", "HTOVAD03", "HTOSIN02"),
    ):
        old, new = old.encode(), new.encode()
        count = original.count(old)
        need(count > 0 and expected.count(old) == count, "every fixed original identity edit has its complete original count")
        expected = expected.replace(old, new, count)
        edits.append(dict(label=label, before_hex=old.hex(), after_hex=new.hex(), count=count))
    need(derived == expected and proof["edits"] == edits, "only the five existing full original identity/tag edits")
    need(proof["original_sha256"] == OWNER and proof["derived_sha256"] == sha(derived)
         and proof["derived_path"] == "owner_view05.py" and proof["whole_byte_inverse_exact"] is True,
         "the original Adapter whole-file derivation proof")
    restored = derived
    for edit in reversed(edits):
        old, new = bytes.fromhex(edit["before_hex"]), bytes.fromhex(edit["after_hex"])
        need(restored.count(new) == edit["count"], "whole inverse retains every exact original edit count")
        restored = restored.replace(new, old, edit["count"])
    need(restored == original, "every byte of the original full Owner reader is recovered")
    old_defs, new_defs = definitions(original), definitions(derived)
    need(old_defs.keys() == new_defs.keys(), "no original Owner definition is added or removed")
    changed = [name for name in old_defs if old_defs[name] != new_defs[name]]
    need(set(changed) == {"pin_profile", "decode_owner"} and proof["changed_definitions"] == changed,
         "the complete original Owner verifier and every helper stay byte-identical")
    unchanged = {name: sha(raw) for name, raw in old_defs.items() if name not in changed}
    need(proof["unchanged_definitions"] == unchanged, "every original unchanged definition remains explicitly bound")
    return dict(original_bytes=len(original), original_sha256=OWNER, derived_bytes=len(derived),
        derived_sha256=sha(derived), complete_inverse_exact=True, edits=edits,
        changed_definitions=changed, unchanged_definitions=unchanged,
        entire_original_verify_snapshot_sha256=sha(old_defs["verify_snapshot"]))


def unpack(raw, limit):
    need(type(limit) is int and 0 <= limit <= 128 << 20, "bounded complete original observation")
    with gzip.GzipFile(fileobj=io.BytesIO(raw), mode="rb") as stream:
        value = stream.read(limit + 1)
        need(len(value) <= limit and stream.read(1) == b"", "complete gzip CRC, EOF and explicit original byte bound")
    return value


def evaluate(directory, bind, header):
    producer = directory / "producers"
    current = source_census(bind)
    need(header["source_before"] == header["source_after"] == current, "all live complete readers are the frozen capture readers")
    for name, row in current.items():
        _, actual = read(producer / name, bind, (row["bytes"], row["sha256"]))
        need(actual == row, "preserved entire reader bytes and modes equal the original source")
    raw, _ = read(producer / "resource_mark_domain.py", bind, PRODUCERS["resource_mark_domain.py"])
    mark = load_module(producer / "resource_mark_domain.py", raw, "actual_original_r3_saved_marker_reader")
    source_raw = {}
    for name, expected in INPUTS.items():
        stored, _ = read(directory / name, bind)
        value = unpack(stored, expected[0]) if name.endswith(".gz") else stored
        need((len(value), sha(value)) == expected, "complete fixed saved original input: " + name)
        source_raw[name] = value
    original = source_raw["owner/original-owner.py"]
    _, original_pin = read(directory / "owner/original-owner.py", bind)
    derived, derived_pin = read(directory / "owner/derived-owner.py", bind)
    proof_raw, _ = read(directory / "owner/derivation.json", bind)
    proof = json.loads(proof_raw)
    need(proof == header["original_owner_derivation"], "the entire unmodified original derivation provenance")
    need(Path(proof["original_path"]) == Path(header["original_repository"]) / OWNER_RELATIVE
         and original_pin == header["original_owner_source"]
         and derived_pin == header["original_derived_owner_source"],
         "every recorded original source identity and its unchanged original provenance")
    inverse = owner_inverse(original, derived, proof)
    owner = load_module(directory / "owner/derived-owner.py", derived, "actual_original_r3_saved_complete_owner_reader")
    need(owner.SOURCE == SOURCE and owner.IMAGE == IMAGE and owner.PROFILE == "current800-resource7-r3",
         "the independently derived complete original R3 Owner reader")
    packed, _ = read(directory / "owner/raw.owner.gz", bind)
    raw_owner = unpack(packed, header["raw_owner"]["bytes"])
    need(dict(bytes=len(raw_owner), sha256=sha(raw_owner)) == header["raw_owner"], "all original supplied Owner bytes")
    snapshot = owner.decode_owner(raw_owner, 0)
    before = encoded(snapshot)
    verified = owner.verify_snapshot(snapshot)
    need(encoded(snapshot) == before and snapshot["full_sha256"] == sha(raw_owner)
         and snapshot["length"] == len(raw_owner) and snapshot["pointer"] == 0,
         "complete original decode and verification retain every raw-bound field")
    nodes = header["reachable_nodes"]
    need(type(nodes) is list and nodes == sorted(set(nodes)) and nodes
         and all(type(node) is int and node > 0 and str(node) in snapshot["edges"] for node in nodes),
         "complete distinct original reachable-node population")
    parents = {parent for node in nodes for parent, enabled in snapshot["edges"][str(node)] if parent and enabled}
    roots = set(nodes) - parents
    need(len(roots) == 1, "exactly one original root is implied by the complete supplied reachable graph")
    root = next(iter(roots))
    static = mark.prove(source_raw["sources/actual.hepta.gz"], source_raw["sources/canonical.hepta.gz"],
        source_raw["sources/original-r3-budget.json"], source_raw["sources/original-r3-fixture.py"])
    observed = mark.prove_observed_graph(source_raw["sources/actual.hepta.gz"], source_raw["sources/canonical.hepta.gz"],
        snapshot, nodes, root, raw_owner)
    need(encoded(snapshot) == before, "all original decoded Owner fields remain intact through source interpretation")
    need(source_census(bind) == current, "all live complete readers unchanged after full observed graph replay")
    for name, row in current.items():
        _, after = read(producer / name, bind, (row["bytes"], row["sha256"]))
        need(after == row, "all preserved complete readers unchanged through full replay")
    return normalized(dict(decoded_snapshot=snapshot, complete_original_verification=verified,
        complete_original_owner_inverse=inverse, root_node=root, reachable_nodes=nodes,
        complete_static_marker_proof=static, complete_observed_marker_proof=observed,
        host_pointer_observed_by_this_reader=False, decoded_pointer_is_raw_only_placeholder=True,
        entire_original_decode_and_verify_executed=True, native_or_Torch_executed=False,
        original_numeric_and_allocation_assertions_separately_required=True,
        complete_original7_qualification=False, full_pytorch_rewrite_complete=False))


def census(directory, bind, skip=()):
    rows = {}
    for path in sorted(directory.rglob("*")):
        need(not path.is_symlink(), "no symbolic link in the complete preserved observation tree")
        if path.is_dir():
            continue
        name = path.relative_to(directory).as_posix()
        need(name not in rows, "one unique complete evidence file")
        if name not in skip:
            _, rows[name] = read(path, bind)
    return rows


def capture(repository, target, actual_source_bytes, canonical_source_bytes, budget_bytes,
            fixture_bytes, raw_owner, nodes, bind, *, original_owner_derivation, owner_directory):
    need(__debug__ and not sys.flags.optimize, "all original and additional assertions enabled")
    repository = Path(repository).resolve(strict=True)
    need(HERE == repository / "tools/current_runtime/successor_image16_v1", "the complete source-bound isolated reader repository")
    need(all(type(raw) is bytes for raw in (actual_source_bytes, canonical_source_bytes, budget_bytes, fixture_bytes, raw_owner)),
         "complete actual/canonical source, original fixture/budget and raw Owner bytes")
    need(type(nodes) in (list, tuple, set) and all(type(node) is int for node in nodes)
         and len(set(nodes)) == len(nodes), "complete distinct supplied original graph nodes")
    before = source_census(bind)
    proof = normalized(original_owner_derivation)
    original_path = Path(proof["original_path"]).resolve(strict=True)
    need(original_path == repository / OWNER_RELATIVE, "the whole original R3 decoder from the bound original repository")
    original, original_pin = read(original_path, bind, INPUTS["owner/original-owner.py"])
    owner_directory = Path(owner_directory).resolve(strict=True)
    derived_path = owner_directory / "owner_view05.py"
    derived, derived_pin = read(derived_path, bind)
    owner_inverse(original, derived, proof)
    target = Path(target)
    need(not target.exists(), "new unique complete observed-mark-domain destination")
    target.mkdir(parents=True, exist_ok=False)
    target = target.resolve(strict=True)
    for name in ("producers", "sources", "owner"):
        (target / name).mkdir()
    for name, row in before.items():
        raw, pin = read(HERE / name, bind, (row["bytes"], row["sha256"]))
        need(pin == row, "entire reader identity unchanged before preservation")
        save(target / "producers" / name, raw, row["mode"])
    for name, raw in (
        ("sources/actual.hepta.gz", actual_source_bytes),
        ("sources/canonical.hepta.gz", canonical_source_bytes),
        ("sources/original-r3-budget.json", budget_bytes),
        ("sources/original-r3-fixture.py", fixture_bytes),
        ("owner/original-owner.py", original),
    ):
        need((len(raw), sha(raw)) == INPUTS[name], "complete captured fixed input: " + name)
        save(target / name, gzip.compress(raw, compresslevel=1, mtime=0) if name.endswith(".gz") else raw,
             original_pin["mode"] if name == "owner/original-owner.py" else 0o644)
    save(target / "owner/derived-owner.py", derived, derived_pin["mode"])
    save(target / "owner/derivation.json", encoded(proof))
    save(target / "owner/raw.owner.gz", gzip.compress(raw_owner, compresslevel=1, mtime=0))
    after = source_census(bind)
    need(before == after and read(original_path, bind)[1] == original_pin
         and read(derived_path, bind)[1] == derived_pin, "every complete original input unchanged through capture")
    header = dict(schema=SCHEMA, source_sha256=SOURCE, canonical_source_sha256=CANONICAL, native_sha256=IMAGE,
        scope="original_preserve_capacity_oom_recovery_hook_only", original_owner_derivation=proof,
        original_repository=str(repository), original_owner_directory=str(owner_directory),
        original_owner_source=original_pin, original_derived_owner_source=derived_pin,
        raw_owner=dict(bytes=len(raw_owner), sha256=sha(raw_owner)), reachable_nodes=sorted(nodes),
        source_before=before, source_after=after, original_decoder_and_verifier_unchanged=True,
        native_or_Torch_executed=False, numerical_qualification_transferred=False)
    save(target / "source.json", encoded(header))
    computed = evaluate(target, bind, header)
    for name, key in OUTPUTS.items():
        save(target / name, gzip.compress(encoded(computed[key]), compresslevel=1, mtime=0))
    save(target / "complete-computation.json.gz", gzip.compress(encoded(computed), compresslevel=1, mtime=0))
    manifest = dict(schema=SCHEMA, files=census(target, bind), all_original_inputs_and_full_results_preserved=True)
    save(target / "manifest.json", encoded(manifest))
    result = readback(target, bind)
    need(result["complete_recomputed_result"] == computed, "capture and independent complete readback agree on every field")
    return result


def readback(directory, bind):
    need(__debug__ and not sys.flags.optimize, "complete original assertions remain enabled during independent readback")
    directory = Path(directory).resolve(strict=True)
    raw_manifest, manifest_pin = read(directory / "manifest.json", bind)
    manifest = json.loads(raw_manifest)
    need(manifest["schema"] == SCHEMA and manifest["all_original_inputs_and_full_results_preserved"] is True,
         "complete actual original marker observation manifest")
    expected = {"source.json", "owner/derived-owner.py", "owner/derivation.json", "owner/raw.owner.gz",
                "complete-computation.json.gz"} | set(INPUTS) | set(OUTPUTS)
    expected |= {"producers/" + name for name in PRODUCERS} | {"producers/resource_mark_owner_binding.py"}
    before = census(directory, bind, skip=("manifest.json",))
    need(set(before) == expected and before == manifest["files"], "every preserved input and output, with no missing or extra evidence")
    header_raw, _ = read(directory / "source.json", bind)
    header = json.loads(header_raw)
    need(header["schema"] == SCHEMA and header["source_sha256"] == SOURCE
         and header["canonical_source_sha256"] == CANONICAL and header["native_sha256"] == IMAGE
         and header["scope"] == "original_preserve_capacity_oom_recovery_hook_only"
         and header["original_decoder_and_verifier_unchanged"] is True
         and header["native_or_Torch_executed"] is False and header["numerical_qualification_transferred"] is False,
         "the original OOM source and observed-graph boundary remains explicit")
    computed = evaluate(directory, bind, header)
    for name, key in OUTPUTS.items():
        raw, _ = read(directory / name, bind)
        need(json.loads(unpack(raw, 128 << 20)) == computed[key], "every original recorded field independently recomputes: " + name)
    complete_raw, _ = read(directory / "complete-computation.json.gz", bind)
    need(json.loads(unpack(complete_raw, 128 << 20)) == computed, "all recorded complete computation fields independently reproduce")
    need(census(directory, bind, skip=("manifest.json",)) == before
         and read(directory / "manifest.json", bind)[0] == raw_manifest,
         "all preserved originals, complete results and manifest remain unchanged after replay")
    return dict(schema="heptatorch.actual2831.original-r3-oom-complete-marker-owner-readback.v1",
        status="PASS_COMPLETE_ORIGINAL_OWNER_AND_MARKER_GRAPH_READBACK", manifest=manifest_pin,
        source_sha256=SOURCE, native_sha256=IMAGE, complete_preserved_file_census=before,
        complete_recomputed_result=computed, all_original_fields_compared=True,
        full_raw_Owner_sha256=header["raw_owner"]["sha256"], full_raw_Owner_bytes=header["raw_owner"]["bytes"],
        native_or_Torch_executed=False, complete_original7_qualification=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
