#!/usr/bin/env python3
"""Explicit fixed1007 source-only adapter for exercising successor admission."""
import hashlib
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "1f49120febf66ea28b94efc14d451a6159d516e5d6d773e983305b6feb2756e8"
PINS = {
    "tools/current_runtime/canonical1007_activations/project.py": "60dda13468a0a41936368c16678ed3118ba633e050c38294016e7a8c91bfc212",
    "tools/current_runtime/canonical1007_activations/source-contract.json": "90ecc50dec16e6ead3689e61c0c631aa4af3dac2304897cf5d3b1c63cbf18c85",
    "tools/current_runtime/canonical1006_activations/project.py": "7fdb221e4dce95f0514ab3bb9b98fd07df1a3edafeb931ce612a28c9dbe26d62",
    "tools/current_runtime/canonical1006_activations/source-contract.json": "3d2d7c82a92be4e71a70a25d05417b85388ad3384a94df92390773a5fee5bf38",
    "tools/current_runtime/portable_ancestry/runtime.py": "4d93dde7b94de8e1c0d2052c56e48c96ef7972a257c6e3f3d69b0ec9c3810649",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verify(source, bind):
    if sha(source) != SOURCE:
        raise ValueError("this source adapter admits only the complete fixed1007 source")
    values = {ROOT / relative: bind(ROOT / relative, digest) for relative, digest in PINS.items()}

    def module(relative, role):
        path = ROOT / relative
        result = types.ModuleType("successor1007_" + role)
        result.__file__ = str(path)
        exec(compile(values[path], str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
        return result

    current = module("tools/current_runtime/canonical1007_activations/project.py", "original_projector")
    for path, raw in current.verify_inputs().items():
        if bind(path, sha(raw)) != raw:
            raise ValueError("complete original1007 component source inputs")
        values[path] = raw
    parent = current.recover_parent(source)
    parent_projector = module("tools/current_runtime/canonical1006_activations/project.py", "original_parent")
    ancestor = parent_projector.recover_parent(parent)
    actual_proof = current.verify(parent, source)
    parent_proof = parent_projector.verify(ancestor, parent)
    portable = module("tools/current_runtime/portable_ancestry/runtime.py", "portable_original800")
    canonical, ancestry = portable.verify(ancestor, bind)
    if not (actual_proof["whole_source_inverse_verified"]
            and parent_proof["whole_source_inverse_verified"]
            and ancestry["whole_actual972_to_original800_source_chain_verified"]):
        raise ValueError("all complete source inverses must actually verify")
    for path, raw in values.items():
        if bind(path, sha(raw)) != raw:
            raise ValueError("all fixed source inputs remain unchanged")
    return canonical, dict(schema="heptatorch.successor.actual-to-original800-source.v1",
        source_sha256=SOURCE, functions=1007, canonical_source_sha256=sha(canonical),
        whole_actual_to_original800_source_chain_verified=True,
        actual1007_to1006=actual_proof, actual1006_to972=parent_proof, actual972_to800=ancestry,
        numerical_qualification_transferred=False, native_execution_performed=False,
        full_pytorch_rewrite_complete=False)
