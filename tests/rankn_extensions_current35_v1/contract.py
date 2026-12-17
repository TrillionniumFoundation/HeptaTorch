"""Run the whole original source-contract verifier with explicit 2434 metadata."""
from pathlib import Path
from rankn_extensions_current35_v1 import image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/triangle_write_views_current35_v1/contract.py"
ORIGINAL_SHA = "2476596bca4a4894d9e2582955542fd366b8415d6cf24b94deb761f2039d839a"
OLD_SHA = "1ea5a01c8b3f4994b53d1a4db3a9c7a6aeb6915ee92d063421460a7c8b7aa063"
NEW_SHA = "3d0f9fa6fd4f149775a32d1a3de0b20f6ce316c1fba568dacb9cf31d882b92b0"


def derive():
    raw = image.base.read(ORIGINAL, ORIGINAL_SHA)
    edits = [
        (b"9c27409e4a541173732fafb22734f81c87b07c381a170447f64f220ffe1b6fb7", NEW_SHA.encode(), 1,
         "whole reviewed2434 contract identity"),
        (b"2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a", image.SOURCE.encode(), 1,
         "whole actual2434 HIA source"),
        (b"f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e", image.IMAGE.encode(), 1,
         "whole actual2434 native image"),
        (b"2350", b"2434", 6, "actual function census and image labels"),
        (b'new["units"] == 42', b'new["units"] == 44', 1, "actual complete cold native unit census"),
    ]
    body, proof = image.base.edited(raw, edits, allowed_functions={"verify"})
    proof.update(original_typed_and_untyped_opcode_allowlists_unchanged=True,
                 original_contract_inverse_fields_unchanged=True,
                 original_graph_reset_predicate_unchanged=True,
                 semantic_compatibility_inferred=False)
    return body, proof


def verify(source, utility):
    body, inverse = derive()
    module = utility.module(body, HERE / "contract.py", "readonly2434_original_contract")
    return dict(original_verifier_derivation=inverse, contract=module.verify(source, utility))
