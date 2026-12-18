"""Exact repaired3395-to-parent3395-to-canonical800 inverses; no numerical transfer."""
import hashlib
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9"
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
    need(type(actual) is bytes and sha(actual) == SOURCE, "fixed entire actual3395fma source")
    path = ROOT / "tests/common2019_sum_f32_v1/source_binding.py"
    raw = bind(path, PARSER)
    parser = types.ModuleType("image16_original_function_parser")
    parser.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), parser.__dict__)
    original = bind(ROOT / "tools/current_runtime/source/runtime.hepta", CANONICAL)
    old_delta = json.loads(bind(ROOT / "tests/common2019_sum_f32_v1/source-delta.json", DELTA))
    header, current = parser.functions(actual, 3395)
    parent_path = Path("/tmp/HeptaTorch-training-f32-joint3395-paired-H-v1/build/composed/aggregate.hepta")
    parent = bind(parent_path, "fc490a6d79ef389fb86b2fa4ba7a398589ef7931a8bfe0477a0bd8403ea86795")
    need(len(parent) == 11117635 and len(actual) == 11117679,
         "whole original3395 and repaired3395 exact byte lengths")
    parent_header, parent_functions = parser.functions(parent, 3395)
    body_old = bind(HERE / "basis-vjp.hepta",
                    "e6b02edef6f695c62f3a541035f3c1662833a3997282c11ca5475953f2d51c0f")
    body_new = bind(HERE / "vjp.hepta",
                    "ff8469a57769514e4bcc1d62af3060d6769320e32cb73fac3dea6477a103fb77")
    target = "ranknf32nonleafmath_vjp_word"
    need((len(body_old),len(body_new)) == (1145,1189)
         and parent_functions[target] == body_old and current[target] == body_new,
         "both entire fixed VJP bodies")
    need(parent_header == header and list(parent_functions) == list(current)
         and [name for name in current if current[name] != parent_functions[name]] == [target],
         "all3394 other complete functions and full ordered population unchanged")
    need(parent.count(body_old) == actual.count(body_new) == 1
         and actual.replace(body_new,body_old,1) == parent
         and parent.replace(body_old,body_new,1) == actual,
         "entire3395 parent and repaired source forward inverse without omitted bytes")
    need(sha(parent_functions["fmaf"]) ==
         "b831013b4f0efb0e617dcb31820d90cf50547a1b5e080fca2735c0880ad77807"
         and current["fmaf"] == parent_functions["fmaf"],
         "entire original existing fused primitive retained")
    repaired_parent = dict(path=str(parent_path),bytes=len(parent),sha256=sha(parent),
        changed_function=target,old_body_sha256=sha(body_old),new_body_sha256=sha(body_new),
        whole_parent_inverse=True,whole_forward_roundtrip=True,
        all3394_other_functions_byte_identical=True,original_fmaf_byte_identical=True)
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
    proof = dict(schema="heptatorch.successor-image16.complete3395fma-to3395-to800-inverse.v1",
        source_sha256=SOURCE, source_bytes=len(actual), functions=3395,
        repaired_parent_inverse=repaired_parent,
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
