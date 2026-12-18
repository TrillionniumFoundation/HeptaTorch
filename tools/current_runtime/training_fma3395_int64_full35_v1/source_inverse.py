"""Complete I64 argument -> FMA3395 -> original3395 -> canonical800 source chain."""
import hashlib
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad"
PARENT = "b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
ORIGINAL_READER = "51727ff53cbdd9a255de66ae4d68ca082a319af9e4c6a93cf90ef697acf13d01"
PARSER = "744ce8479fd598af7f81dc44509799806afb1722d89123a6b3b69bf4960d491a"


def need(value, message):
    if not value:
        raise ValueError("complete I64 original source inverse: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, expected, bind, role):
    raw = bind(path, expected)
    module = types.ModuleType(role)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(bind(path, expected) == raw, "entire original inverse helper unchanged")
    return module


def verify(actual, bind):
    bind(Path(__file__).resolve())
    need(type(actual) is bytes and len(actual) == 11118177 and sha(actual) == SOURCE,
         "entire fixed actual I64 successor")
    parent_path = Path("/tmp/HeptaTorch-f32-tanh-vjp-fma-paired-v1/build/composed/aggregate.hepta")
    parent = bind(parent_path, PARENT)
    need(len(parent) == 11117679, "entire original FMA parent")
    before = bind(HERE / "before.hepta",
                  "a01990a2128719007bacc14a714a3ce893181b0328c402c3dcf0c53220a80ac2")
    after = bind(HERE / "argument.hepta",
                 "6a851dd2e822c035fe22a7cdca43ffa04c8d7eceeccc31b3c38142beee05fe17")
    need((len(before),len(after)) == (1976,2474)
         and parent.count(before) == actual.count(after) == 1
         and actual.replace(after,before,1) == parent
         and parent.replace(before,after,1) == actual,
         "both entire sources and full argument-body forward inverse")
    parser = load(ROOT / "tests/common2019_sum_f32_v1/source_binding.py",
                  PARSER, bind, "_I64_complete_original_function_parser")
    header, current = parser.functions(actual, 3395)
    parent_header, parent_functions = parser.functions(parent, 3395)
    target = "ranknmm_restore_v1_previous_argument"
    need(current[target] == after and parent_functions[target] == before
         and header == parent_header and list(current) == list(parent_functions)
         and [name for name in current if current[name] != parent_functions[name]] == [target],
         "only the entire declared argument body differs; all3394 other bodies unchanged")
    original_reader = load(HERE / "basis-source-inverse-fma.py", ORIGINAL_READER, bind,
                           "_I64_entire_original_FMA_source_inverse")
    canonical, original_proof = original_reader.verify(parent, bind)
    need(len(canonical) == 2664217 and sha(canonical) == CANONICAL
         and original_proof["source_sha256"] == PARENT
         and original_proof["whole_actual_to_original800_source_chain_verified"] is True
         and original_proof["whole_forward_roundtrip_verified"] is True,
         "entire original FMA-to3395-to800 inverse executes unchanged")
    old_header, old = parser.functions(canonical, 800)
    need(old.keys() <= current.keys() and target not in old,
         "all original800 names retained and the changed target is a later helper")
    modified = {name:dict(before_sha256=sha(old[name]),after_sha256=sha(current[name]))
                for name in old if current[name] != old[name]}
    added = {name:sha(body) for name,body in current.items() if name not in old}
    need(len(added) == 2595 and len(old) == 800, "entire disjoint original and successor populations")
    restored = old_header + b"".join(old[name] if name in modified else current[name] for name in old)
    forward = header + b"".join(current[name] if name in modified or name in added else old[name]
                                for name in current)
    need(restored == canonical and forward == actual, "every byte of current and canonical full roundtrip")
    need(all(current[name] == parent_functions[name] for name in old),
         "the complete original800 projection is unchanged by the new helper")
    argument = dict(path=str(parent_path), bytes=len(parent), sha256=PARENT, changed_function=target,
        old_body_sha256=sha(before), new_body_sha256=sha(after),
        whole_parent_inverse=True, whole_forward_roundtrip=True,
        all3394_other_functions_byte_identical=True, source_only=True,
        mixed_invalid_operand_error_priority_not_generalized=True)
    return canonical, dict(
        schema="heptatorch.successor-image16.complete3395-I64-to-FMA-to3395-to800-inverse.v1",
        source_sha256=SOURCE, source_bytes=len(actual), functions=3395,
        complete_I64_argument_parent_inverse=argument, complete_original_FMA_inverse=original_proof,
        canonical_source_sha256=CANONICAL, canonical_bytes=len(canonical), canonical_functions=800,
        modified=modified, added=added, unchanged_functions=len(old)-len(modified),
        actual_header_sha256=sha(header), canonical_header_sha256=sha(old_header),
        actual_order_sha256=sha(parser.encoded(list(current))),
        canonical_order_sha256=sha(parser.encoded(list(old))),
        all_68_original_numerical_bodies_byte_identical=True,
        whole_actual_to_original800_source_chain_verified=True, whole_forward_roundtrip_verified=True,
        source_inverse_is_textual_ancestry_not_automatic_behavior_equivalence=True,
        compiler_executed=False, Torch_executed=False, native_execution_performed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
