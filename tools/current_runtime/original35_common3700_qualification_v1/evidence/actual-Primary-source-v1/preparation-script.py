#!/usr/bin/env python3
"""Freeze a separately named original qualification reader capsule."""
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HERE = ROOT / "package/source"
spec = importlib.util.spec_from_file_location("prepare_original_qualification_capsule", HERE / "capsule.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
def put(name, raw):
    path = HERE / name
    if path.exists():
        assert path.read_bytes() == raw, name
        return
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(0o644)
    assert C.read(path) == raw
intake = json.loads((ROOT / "preparation-intake.json").read_bytes())
files = {p.name:C.read(p) for p in HERE.iterdir()}
bridge, qraw, braw, qi, bi, recipe = C.derive(files)
put("derived-qualification.py", qraw)
put("derived-build.py", braw)
put("qualification-inverse.json", C.enc(qi))
put("builder-inverse.json", C.enc(bi))
source_map = dict(intake["source_members"])
for relative, entry in intake["physical_copy_sources"].items():
    assert relative not in source_map
    source_map[relative] = entry["pin"]
def nested(entry):
    return dict(path=entry["path"], pin=dict(bytes=entry["bytes"], sha256=entry["sha256"]))
policy = dict(
    schema="heptatorch.original35.current3700.original-qualification-policy.v1",
    profile_root=intake["profile_root"], profile_repository=intake["profile_repository"],
    output_root=str(C.OUTPUT_ROOT),
    candidate_repository=str(C.OUTPUT_ROOT / "qualification-admission/candidate-repository"),
    original_profile_sources=source_map,
    physical_copy_sources=intake["physical_copy_sources"],
    original_profile_script=nested(intake["original_profile_script"]),
    callback_sha256=intake["callback_sha256"],
    callback_lock_sha256=intake["callback_lock_sha256"],
    actual_profile_report=nested(intake["actual_profile_report"]),
    actual_profile=nested(intake["actual_profile"]),
    actual_admission=nested(intake["actual_admission"]),
    original_qualification_complete_inverse=qi,
    original_builder_complete_inverse=bi,
    original_profile_actual_ref="f91df397b8c40ec0c402420678fbd7594bcb19be",
    profile_source_ref="966a8f44ae1090a0bea3c59671b6636f9734943f",
    source_and_files_only=True, old_original35_numeric_gate_still_required=True,
    original_fourteen_field_gate_still_required=True,
    same_image_F64_1124_1175_188_and_11_still_required=True)
put("policy.json", C.enc(policy))
put("README.md", b"""# Original qualification reader for the actual common3700 image

This independent source/file capsule preserves every byte of the original 7,806-byte qualification reader through the five explicit adaptations already specified by the complete builder bridge. It preserves the complete 18,770-byte source checker through its original four adaptations. Every other qualification function remains byte-equivalent, and the original build, source, object, stack, EOF, link-request and tool identity predicates execute.

The qualification source manifest is the real original partition manifest. Both native directories and their existing build.json files remain unchanged. The five candidate Python/source files are created only in a new candidate-repository. No replacement build.json, reconstructed historical inode, Git HEAD, or numerical observation is manufactured.

The actual runner first rereads all 75 original profile sources and all 24 physical copy origins. It executes the entire observed profile main entry again with the same callback and physical builds. The complete profile and admission must reproduce the earlier original bytes. It then executes the full derived qualification admit_build entry once for each original build, preserving every one of the 146 file roles per build and 250 distinct roles across both. The original complete receipts are returned without projection, and all file bytes and identities are reread.

The complete original profile source gate and callback source gate remain separate required controller phases. Each of the original three child phases keeps its 1,200-second budget; the outer controller retains 3,600 seconds. The final phase contains both the original full profile replay and the new file-reader entry. There is no compiler, native runtime, Torch, process-memory, or Owner-capture execution.

A successful result establishes source and recorded-build-file admission only. Original35/16,365 numerical cases, the original fourteen fields and Owner/lifecycle gates, the same-image F64 1,124/1,175 cases, all original 188 references and eleven provenance checks remain independently required. The original 206/221/2,829 source populations and coordinator-specific full source inverses still need migration. Public twelve-field matrices do not substitute for those requirements.
""")
files = {p.name:C.read(p) for p in HERE.iterdir()}
lock = dict(schema=C.SCHEMA, files={n:C.pin(r) for n,r in sorted(files.items())})
put("source-lock.json", C.enc(lock))
print(json.dumps(dict(source_files=len(files)+1, source_lock=C.pin(C.enc(lock)),
    qualification=C.pin(qraw), builder=C.pin(braw), whole_inverses=[len(qi["edits"]),len(bi["edits"])]), sort_keys=True))
