"""Exact complete 3395-to-canonical800 textual inverse; no numerical transfer."""
import hashlib
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "fc490a6d79ef389fb86b2fa4ba7a398589ef7931a8bfe0477a0bd8403ea86795"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
PARSER = "744ce8479fd598af7f81dc44509799806afb1722d89123a6b3b69bf4960d491a"
DELTA = "7d16640389e47e70908e4e4a48d05a46b6191ba984211d85d10263071f17b1f1"

def need(value, message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def verify(actual, bind):
    bind(Path(__file__).resolve())
    need(type(actual) is bytes and sha(actual) == SOURCE, "fixed entire actual3395 source")
    path = ROOT / "tests/common2019_sum_f32_v1/source_binding.py"
    raw = bind(path, PARSER)
    parser = types.ModuleType("image16_original_function_parser")
    parser.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), parser.__dict__)
    original = bind(ROOT / "tools/current_runtime/source/runtime.hepta", CANONICAL)
    old_delta = json.loads(bind(ROOT / "tests/common2019_sum_f32_v1/source-delta.json", DELTA))
    header, current = parser.functions(actual, 3395)
    old_header, old = parser.functions(original, 800)
    need(old.keys() <= current.keys(), "no original function deleted or renamed")
    modified = {n:dict(before_sha256=sha(old[n]),after_sha256=sha(current[n]))
                for n in old if current[n] != old[n]}
    added = {n:sha(b) for n,b in current.items() if n not in old}
    need(len(added) == 2595 and set(modified) <= set(old) and len(old) == 800,
         "complete exact disjoint function inventory")
    core = old_delta["unchanged_numerical_core"]
    need(len(core) == 68 and all(current[n] == old[n] and sha(current[n]) == pin
         for n,pin in core.items()), "all 68 complete original numerical bodies")
    restored = old_header + b"".join(old[n] if n in modified else current[n] for n in old)
    forward = header + b"".join(current[n] if n in modified or n in added else old[n] for n in current)
    need(restored == original and forward == actual, "entire original inverse and forward roundtrip")
    proof = dict(schema="heptatorch.successor-image16.complete3395-to800-inverse.v1",
        source_sha256=SOURCE, source_bytes=len(actual), functions=3395,
        canonical_source_sha256=CANONICAL, canonical_bytes=len(original), canonical_functions=800,
        modified=modified, added=added, unchanged_functions=len(old)-len(modified),
        actual_header_sha256=sha(header), canonical_header_sha256=sha(old_header),
        actual_order_sha256=sha(parser.encoded(list(current))),
        canonical_order_sha256=sha(parser.encoded(list(old))),
        all_68_original_numerical_bodies_byte_identical=True,
        whole_actual_to_original800_source_chain_verified=True,
        whole_forward_roundtrip_verified=True,
        source_inverse_is_textual_ancestry_not_automatic_behavior_equivalence=True,
        compiler_executed=False, Torch_executed=False, native_execution_performed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    need(bind(path,PARSER) == raw, "the entire original parser remains unchanged")
    return restored, proof
