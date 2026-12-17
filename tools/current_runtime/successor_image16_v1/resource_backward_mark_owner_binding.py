"""Capture every original backward geometry Owner and replay the full join.

The fixed original R4 decoder and verify_snapshot run in full. The fixed
backward geometry function is re-executed against every raw observation, then
the complete old/actual HIA marker word states are compared. No native or Torch
process is started by capture or readback. Actual source-file modes survive.
"""
import gzip
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREFIX = "tools/current_runtime/successor_image16_v1/"
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
IMAGE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
OWNER_RELATIVE = "tests/wrapped_scalar_resource_review/portable07b/owner_view05.py"
FIXTURE_RELATIVE = "tests/backward_private_cache_resource_review/driver.py"
OBLIGATIONS_RELATIVE = "tests/backward_private_cache_resource_review/obligations.json"
STATE_RELATIVE = "tests/wrapped_scalar_resource_review/portable07b/owner_state.py"
OWNER = "e54509ceba0ef3bf171f5fc1018665dc97e56eeccec0cba1e8c14f9a7ed81501"
BASIS = (20240, "5018ca7dfe66ff910f49123a28e4797fcf507b6c763a9ff940e9fa823025b3b1")
PRODUCERS = {
    "resource_backward_binding_basis.py": BASIS,
    "resource_backward_mark_domain.py": (27888, "c396dec04671dd9f88834d03e269358fecf8da555808f6038c64178abfa41e79"),
    "resource_mark_domain.py": (26773, "4669ddb77a176a3c7ff163ae3e8ddfcacdb3ae4eaca439114bfc2e06fd90f45e"),
    "resource_audit_domain.py": (41011, "75c8cf23b45148dfe134f88392b636893acd1f667487c168bc8ddf08a347f643"),
    "bounded_guard.py": (12301, "573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6"),
    "fe_partition.py": (5380, "d0ae20c11f2e3971c8bb02878b6926337b9d452eed28b0764858c80fdf02f54b"),
    "resource-audit-pins.json.gz": (181538, "bf8389ac33cf84e4e1ba6ff8212c7d21bf0d6b50d9891be4179813620dfb97d6"),
}
ORIGINALS = {
    OWNER_RELATIVE: (47102, OWNER),
    FIXTURE_RELATIVE: (16076, "def39c8661ec66d4fda92c41d6cc8c7da720d976250cfd954c85e28b9f302371"),
    OBLIGATIONS_RELATIVE: (4802, "6549ff1e0a853340be3706c256eec646005d1f70649df3885a903ea1c73c3af7"),
    STATE_RELATIVE: (4466, "7d98289bb7f827d12359839c40b0c2269af6c28e6aee147671b19534972ce77d"),
}
INPUTS = {"sources/actual.hepta.gz": (9255978, SOURCE),
          "sources/canonical.hepta.gz": (2664217, CANONICAL)}
OUTPUTS = {
    "owner/snapshot.json.gz": "decoded_snapshot",
    "owner/original-verification.json.gz": "complete_original_verification",
    "static-marker-proof.json.gz": "complete_static_marker_proof",
    "observed-marker-proof.json.gz": "complete_observed_marker_proof",
}
SCHEMA = "heptatorch.actual2831.original-backward-complete-marker-owner-capture.v1"


def need(value, message):
    if not value:
        raise ValueError("original backward complete marker Owner binding: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def normalized(value):
    return json.loads(encoded(value))


def load_module(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def helpers():
    path = HERE / "resource_backward_binding_basis.py"
    raw = path.read_bytes()
    need((len(raw), sha(raw)) == BASIS, "complete frozen old custody utility before import")
    basis = load_module(path, raw, "backward_complete_custody_utilities")
    need(path.read_bytes() == raw, "whole fixed utility unchanged after import")
    # Only these unchanged byte/AST/gzip utilities are used. The old R3 capture,
    # evaluate, readback and graph-domain functions are never called.
    return basis


def source_paths():
    return [Path(__file__).resolve()] + [HERE / name for name in sorted(PRODUCERS)] + [ROOT / name for name in sorted(ORIGINALS)]


def source_census(bind, basis):
    rows = {}
    expected = {PREFIX + name: pin for name, pin in PRODUCERS.items()}
    expected.update(ORIGINALS)
    for path in source_paths():
        relative = path.relative_to(ROOT).as_posix()
        _, rows[relative] = basis.read(path, bind, expected.get(relative))
    return rows


def owner_inverse(original, derived, proof, basis):
    need((len(original), sha(original)) == ORIGINALS[OWNER_RELATIVE], "entire original R4 Owner reader")
    expected, edits = original, []
    for label, old, new in (
        ("source identity", "c436e21c45355891f8423f174a47e7c40fc8e1d6aef9a112043fac8787255d7a", SOURCE),
        ("native identity", "0799496559ffdfb051e34bc7a543db238b81d09c970a5cb4a8235151e0335b74", IMAGE),
        ("profile name", "wrapped-scalar07b-658", "current800-resource7-backward"),
        ("state tag", "HTVSHP02", "HTSINT02"),
        ("backing tag", "HTOVSHP2", "HTOSIN02"),
    ):
        old, new = old.encode(), new.encode()
        count = original.count(old)
        need(count > 0 and expected.count(old) == count, "complete exact original identity substitution count")
        expected = expected.replace(old, new, count)
        edits.append(dict(label=label, before_hex=old.hex(), after_hex=new.hex(), count=count))
    need(derived == expected and encoded(proof["edits"]) == encoded(edits),
         "only the original five complete identity/tag changes")
    need(proof["original_sha256"] == OWNER and proof["derived_sha256"] == sha(derived)
         and proof["derived_path"] == "owner_view05.py" and proof["whole_byte_inverse_exact"] is True,
         "complete original Adapter derivation identity")
    restored = derived
    for row in reversed(edits):
        before, after = bytes.fromhex(row["before_hex"]), bytes.fromhex(row["after_hex"])
        need(restored.count(after) == row["count"], "one exact complete original inverse count")
        restored = restored.replace(after, before, row["count"])
    need(restored == original, "every original Owner reader byte recovered")
    old_defs, new_defs = basis.definitions(original), basis.definitions(derived)
    need(old_defs.keys() == new_defs.keys(), "every original Owner definition retained")
    changed = [name for name in old_defs if old_defs[name] != new_defs[name]]
    need(set(changed) == {"pin_profile", "decode_owner"} and proof["changed_definitions"] == changed,
         "all original verifier and resource predicates unchanged")
    unchanged = {name: sha(raw) for name, raw in old_defs.items() if name not in changed}
    need(proof["unchanged_definitions"] == unchanged, "all original unchanged definition pins retained")
    return dict(original_bytes=len(original), original_sha256=OWNER, derived_bytes=len(derived), derived_sha256=sha(derived),
        complete_inverse_exact=True, edits=edits, changed_definitions=changed, unchanged_definitions=unchanged,
        entire_original_verify_snapshot_sha256=sha(old_defs["verify_snapshot"]))


def evaluate(directory, bind, header):
    basis = helpers()
    current = source_census(bind, basis)
    need(header["source_before"] == header["source_after"] == current, "every complete live source is the fixed capture source")
    preserved = directory / "repository"
    for name, row in current.items():
        _, stored = basis.read(preserved / name, bind, (row["bytes"], row["sha256"]))
        need(stored == row, "all copied original/producer bytes and actual modes preserved")
    raw, _ = basis.read(preserved / PREFIX / "resource_backward_mark_domain.py", bind,
                        PRODUCERS["resource_backward_mark_domain.py"])
    domain = load_module(preserved / PREFIX / "resource_backward_mark_domain.py", raw,
                         "backward_saved_complete_source_domain")
    sources = {}
    for name, expected in INPUTS.items():
        packed, _ = basis.read(directory / name, bind)
        value = basis.unpack(packed, expected[0])
        need((len(value), sha(value)) == expected, "all complete fixed original/actual HIA input bytes")
        sources[name] = value
    original, original_pin = basis.read(preserved / OWNER_RELATIVE, bind, ORIGINALS[OWNER_RELATIVE])
    derived, derived_pin = basis.read(directory / "owner/derived-owner.py", bind)
    proof_raw, _ = basis.read(directory / "owner/derivation.json", bind)
    proof = json.loads(proof_raw)
    need(encoded(proof) == encoded(header["original_owner_derivation"]), "entire original Adapter provenance retained")
    need(Path(proof["original_path"]) == Path(header["original_repository"]) / OWNER_RELATIVE
         and original_pin == header["original_owner_source"]
         and derived_pin == header["original_derived_owner_source"],
         "all original Owner source identities, including their actual file modes")
    inverse = owner_inverse(original, derived, proof, basis)
    owner = load_module(directory / "owner/derived-owner.py", derived, "backward_saved_original_full_Owner")
    need(owner.SOURCE == SOURCE and owner.IMAGE == IMAGE and owner.PROFILE == "current800-resource7-backward",
         "complete original backward observer explicitly names the actual image")
    packed, _ = basis.read(directory / "owner/raw.owner.gz", bind)
    raw_owner = basis.unpack(packed, header["raw_owner"]["bytes"])
    need(dict(bytes=len(raw_owner), sha256=sha(raw_owner)) == header["raw_owner"], "whole original supplied raw Owner")
    snapshot = owner.decode_owner(raw_owner, 0)
    before = encoded(snapshot)
    verification = owner.verify_snapshot(snapshot)
    need(encoded(snapshot) == before and snapshot["full_sha256"] == sha(raw_owner)
         and snapshot["length"] == len(raw_owner) and snapshot["pointer"] == 0,
         "full original decode/verify keeps every bound snapshot field unchanged")
    geometry_raw, _ = basis.read(directory / "owner/original-geometry-proof.json", bind)
    arguments_raw, _ = basis.read(directory / "owner/original-geometry-arguments.json", bind)
    geometry, arguments = json.loads(geometry_raw), json.loads(arguments_raw)
    need(dict(bytes=len(geometry_raw), sha256=sha(geometry_raw)) == header["complete_original_geometry_proof"]
         and dict(bytes=len(arguments_raw), sha256=sha(arguments_raw)) == header["complete_original_geometry_arguments"],
         "all original returned geometry fields and all original call arguments")
    obligations, _ = basis.read(preserved / OBLIGATIONS_RELATIVE, bind, ORIGINALS[OBLIGATIONS_RELATIVE])
    fixture, _ = basis.read(preserved / FIXTURE_RELATIVE, bind, ORIGINALS[FIXTURE_RELATIVE])
    static = domain.prove(sources["sources/actual.hepta.gz"], sources["sources/canonical.hepta.gz"], obligations, fixture)
    observed = domain.prove_observed_graph(sources["sources/actual.hepta.gz"], sources["sources/canonical.hepta.gz"],
                                           snapshot, geometry, raw_owner, arguments)
    need(encoded(snapshot) == before, "all decoded Owner fields unchanged by source interpretation")
    need(source_census(bind, basis) == current, "all complete live readers unchanged after replay")
    for name, row in current.items():
        _, after = basis.read(preserved / name, bind, (row["bytes"], row["sha256"]))
        need(after == row, "every preserved reader/input unchanged after full replay")
    return normalized(dict(decoded_snapshot=snapshot, complete_original_verification=verification,
        complete_original_owner_inverse=inverse, complete_original_geometry_arguments=arguments,
        complete_original_returned_geometry_proof=geometry, complete_static_marker_proof=static,
        complete_observed_marker_proof=observed, entire_original_decode_and_verify_executed=True,
        original_complete_geometry_source_reexecuted=True, host_pointer_observed_by_this_reader=False,
        decoded_pointer_is_raw_only_placeholder=True, native_or_Torch_executed=False,
        original_native_allocation_rollback_and_recovery_assertions_separately_required=True,
        complete_original7_qualification=False, full_pytorch_rewrite_complete=False))


def capture(repository, target, actual_source_bytes, canonical_source_bytes, obligations_bytes,
            fixture_bytes, raw_owner, geometry_proof, original_arguments, bind, *,
            original_owner_derivation, owner_directory):
    need(__debug__ and not sys.flags.optimize, "all original and new assertions enabled")
    repository = Path(repository).resolve(strict=True)
    need(ROOT == repository, "complete source-bound isolated repository")
    need(all(type(raw) is bytes for raw in (actual_source_bytes, canonical_source_bytes, obligations_bytes, fixture_bytes, raw_owner)),
         "complete explicit actual/original source, fixture, obligations and raw Owner bytes")
    basis = helpers()
    before = source_census(bind, basis)
    for relative, raw in ((FIXTURE_RELATIVE, fixture_bytes), (OBLIGATIONS_RELATIVE, obligations_bytes)):
        physical, _ = basis.read(repository / relative, bind, ORIGINALS[relative])
        need(physical == raw, "full supplied original fixture/obligation equals bound physical bytes")
    proof = normalized(original_owner_derivation)
    original_path = Path(proof["original_path"]).resolve(strict=True)
    need(original_path == repository / OWNER_RELATIVE, "fixed complete original backward Owner reader path")
    original, original_pin = basis.read(original_path, bind, ORIGINALS[OWNER_RELATIVE])
    derived_path = Path(owner_directory).resolve(strict=True) / "owner_view05.py"
    derived, derived_pin = basis.read(derived_path, bind)
    owner_inverse(original, derived, proof, basis)
    target = Path(target).resolve(strict=False)
    need(not target.exists() and not target.is_symlink(), "fresh unique observed-backward-geometry destination")
    need(not target.is_relative_to(repository), "evidence never enters or mutates bound repository")
    target.mkdir(parents=True, exist_ok=False)
    target = target.resolve(strict=True)
    for name in ("repository", "sources", "owner"):
        (target / name).mkdir()
    for relative, row in before.items():
        raw, actual = basis.read(repository / relative, bind, (row["bytes"], row["sha256"]))
        need(actual == row, "whole source unchanged before mode-preserving copy")
        destination = target / "repository" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        basis.save(destination, raw, row["mode"])
    for name, raw in (("sources/actual.hepta.gz", actual_source_bytes), ("sources/canonical.hepta.gz", canonical_source_bytes)):
        need((len(raw), sha(raw)) == INPUTS[name], "complete actual/canonical source bytes before capture")
        basis.save(target / name, gzip.compress(raw, compresslevel=1, mtime=0))
    basis.save(target / "owner/derived-owner.py", derived, derived_pin["mode"])
    basis.save(target / "owner/derivation.json", encoded(proof))
    basis.save(target / "owner/raw.owner.gz", gzip.compress(raw_owner, compresslevel=1, mtime=0))
    geometry_raw, arguments_raw = encoded(geometry_proof), encoded(original_arguments)
    basis.save(target / "owner/original-geometry-proof.json", geometry_raw)
    basis.save(target / "owner/original-geometry-arguments.json", arguments_raw)
    after = source_census(bind, basis)
    need(before == after and basis.read(original_path, bind)[1] == original_pin
         and basis.read(derived_path, bind)[1] == derived_pin, "every complete source input unchanged through capture")
    header = dict(schema=SCHEMA, source_sha256=SOURCE, canonical_source_sha256=CANONICAL, native_sha256=IMAGE,
        scope="original_backward_private_preserve_allocation_oom_recovery_geometry_hook",
        original_repository=str(repository), original_owner_directory=str(derived_path.parent),
        original_owner_derivation=proof, original_owner_source=original_pin, original_derived_owner_source=derived_pin,
        raw_owner=dict(bytes=len(raw_owner), sha256=sha(raw_owner)),
        complete_original_geometry_proof=dict(bytes=len(geometry_raw), sha256=sha(geometry_raw)),
        complete_original_geometry_arguments=dict(bytes=len(arguments_raw), sha256=sha(arguments_raw)),
        source_before=before, source_after=after, original_decoder_and_verifier_unchanged=True,
        native_or_Torch_executed=False, numerical_qualification_transferred=False)
    basis.save(target / "source.json", encoded(header))
    computed = evaluate(target, bind, header)
    for name, key in OUTPUTS.items():
        basis.save(target / name, gzip.compress(encoded(computed[key]), compresslevel=1, mtime=0))
    basis.save(target / "complete-computation.json.gz", gzip.compress(encoded(computed), compresslevel=1, mtime=0))
    manifest = dict(schema=SCHEMA, files=basis.census(target, bind), all_original_inputs_and_full_results_preserved=True)
    basis.save(target / "manifest.json", encoded(manifest))
    result = readback(target, bind)
    need(encoded(result["complete_recomputed_result"]) == encoded(computed), "capture and complete independent replay equal in all fields/types")
    return result


def readback(directory, bind):
    need(__debug__ and not sys.flags.optimize, "complete original assertions remain enabled")
    directory = Path(directory).resolve(strict=True)
    basis = helpers()
    manifest_raw, manifest_pin = basis.read(directory / "manifest.json", bind)
    manifest = json.loads(manifest_raw)
    need(manifest["schema"] == SCHEMA and manifest["all_original_inputs_and_full_results_preserved"] is True,
         "complete original backward Owner capture manifest")
    expected = {"source.json", "owner/derived-owner.py", "owner/derivation.json", "owner/raw.owner.gz",
        "owner/original-geometry-proof.json", "owner/original-geometry-arguments.json", "complete-computation.json.gz"}
    expected |= set(INPUTS) | set(OUTPUTS)
    expected |= {"repository/" + path.relative_to(ROOT).as_posix() for path in source_paths()}
    before = basis.census(directory, bind, skip=("manifest.json",))
    need(set(before) == expected and before == manifest["files"], "entire exact capture tree, including modes, with no missing/extra file")
    raw, _ = basis.read(directory / "source.json", bind)
    header = json.loads(raw)
    need(header["schema"] == SCHEMA and header["source_sha256"] == SOURCE
         and header["canonical_source_sha256"] == CANONICAL and header["native_sha256"] == IMAGE
         and header["scope"] == "original_backward_private_preserve_allocation_oom_recovery_geometry_hook"
         and header["original_decoder_and_verifier_unchanged"] is True
         and header["native_or_Torch_executed"] is False and header["numerical_qualification_transferred"] is False,
         "all actual original graph/source qualification boundaries retained")
    computed = evaluate(directory, bind, header)
    for name, key in OUTPUTS.items():
        raw, _ = basis.read(directory / name, bind)
        need(encoded(json.loads(basis.unpack(raw, 128 << 20))) == encoded(computed[key]),
             "every complete recorded result field and scalar type independently recomputes: " + name)
    raw, _ = basis.read(directory / "complete-computation.json.gz", bind)
    need(encoded(json.loads(basis.unpack(raw, 128 << 20))) == encoded(computed), "entire complete computation independently recomputes")
    need(basis.census(directory, bind, skip=("manifest.json",)) == before
         and basis.read(directory / "manifest.json", bind)[0] == manifest_raw,
         "all original evidence bytes, modes and manifest unchanged after independent readback")
    return dict(schema="heptatorch.actual2831.original-backward-complete-marker-owner-readback.v1",
        status="PASS_COMPLETE_ORIGINAL_BACKWARD_OWNER_GEOMETRY_AND_MARKER_READBACK", manifest=manifest_pin,
        source_sha256=SOURCE, native_sha256=IMAGE, complete_preserved_file_census=before,
        complete_recomputed_result=computed, all_original_fields_and_scalar_types_compared=True,
        full_raw_Owner_sha256=header["raw_owner"]["sha256"], full_raw_Owner_bytes=header["raw_owner"]["bytes"],
        native_or_Torch_executed=False, complete_original7_qualification=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
