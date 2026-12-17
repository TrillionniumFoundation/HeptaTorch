#!/usr/bin/env python3
"""Cold-build2711 with the entire fixed2699 compiler/linker driver preserved."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL_COMMON = HERE.parent / "rankn_retained_leaf_layout_v1/build.py"
ORIGINAL_COMMON_SHA = "800bcfec144b322c13fdc0b3d8a3641bf29d47da6b75c942d84800e53ce896ac"
EDITS = (
    ("common2699", "common2711"),
    ("828bf589d544ed5a8480402de209ae98d34ff333e16f17682457a84787fb15b7",
     "0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503"),
    ("unified-retained-leaf-layout2699-v1", "unified-clone-leaf-overlap2711-v1"),
    ("hiaret2699", "hiaclo2711"),
)
raw = ORIGINAL_COMMON.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_COMMON_SHA:
    raise ValueError("complete frozen common2699 builder")
source, edits = raw.decode(), []
for before, after in EDITS:
    count = source.count(before)
    if count == 0 or after in source:
        raise ValueError("unambiguous whole cold-builder specialization")
    source = source.replace(before, after)
    edits.append(dict(before=before, after=after, occurrences=count))
inverse = source
for edit in reversed(edits):
    if inverse.count(edit["after"]) != edit["occurrences"]:
        raise ValueError("every whole builder inverse site")
    inverse = inverse.replace(edit["after"], edit["before"])
if inverse.encode() != raw:
    raise ValueError("entire original2699 builder recovered")
WRAPPER_DERIVATION = dict(original_path=str(ORIGINAL_COMMON), original_bytes=len(raw),
    original_sha256=ORIGINAL_COMMON_SHA, derived_bytes=len(source.encode()),
    derived_sha256=hashlib.sha256(source.encode()).hexdigest(), edits=edits,
    complete_original_common2699_builder_inverse=True,
    all_original_compiler_linker_partition_process_and_source_predicates_preserved=True)
scope = dict(__name__="clone_overlap_complete_original_cold_builder", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(HERE / "derived-original2699-build.py"), "exec"), scope)
_derive = scope["derive"]


def derive():
    derived, proof = _derive()
    if ORIGINAL_COMMON.read_bytes() != raw:
        raise ValueError("complete original2699 builder unchanged")
    return derived, dict(proof, complete_common2699_builder_inverse=WRAPPER_DERIVATION)


scope["derive"] = derive


def main():
    result = scope["main"]()
    if ORIGINAL_COMMON.read_bytes() != raw:
        raise ValueError("whole original2699 builder unchanged after all cold work")
    return result


if __name__ == "__main__":
    raise SystemExit(main())
