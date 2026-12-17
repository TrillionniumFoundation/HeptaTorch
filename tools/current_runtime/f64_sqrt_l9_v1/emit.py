#!/usr/bin/env python3
"""Integer HIA for an explicit Intel L9 F64 sqrt evaluation profile.

The 8192 entries are RSQRT primitive seeds, exhaustively measured over
2**24 positive binary32 inputs. They are not binary64 sqrt answers.
All binary64 arithmetic below runs through the inherited software helpers.
"""
import base64
import hashlib
import importlib.util
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PARENT_SHA = "13697c1c0314010b4b54f5db1616b3bc882e15026032212b662d6f61b31d0cbc"
PRIMITIVE_SHA = "bf2a49af94bde8c58edf9116faad36004dcc4eca101a620b3d489eebef352181"
GENERATOR_SHA = "c4de006f8da2a3cccd8749b499795e49d441b4e338e310d2911708ea8a4db67e"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)

ORDINARY = b'''  sign_bit:u64 = const() {"value":9223372036854775808}
  negative_square:u64 = bit.xor(reciprocal_square,sign_bit)
  one_float:u64 = const() {"value":4607182418800017408}
  residual:u64 = call(negative_square,input_word,one_float) {"function":"native_elu_fma64"}
  coefficient3:u64 = const() {"value":4598597432852581563}
  coefficient2:u64 = const() {"value":4599301122424832473}
  coefficient1:u64 = const() {"value":4600427019358961910}
  coefficient0:u64 = const() {"value":4602678819172646513}
  polynomial0:u64 = call(coefficient3,residual,coefficient2) {"function":"native_elu_fma64"}
  polynomial1:u64 = call(polynomial0,residual,coefficient1) {"function":"native_elu_fma64"}
  polynomial2:u64 = call(polynomial1,residual,coefficient0) {"function":"native_elu_fma64"}
  polynomial3:u64 = call(polynomial2,residual) {"function":"mul64"}
  polynomial4:u64 = call(polynomial3,reciprocal) {"function":"mul64"}
  correction:u64 = call(polynomial4,input_word) {"function":"mul64"}
  ordinary_answer:u64 = call(reciprocal,input_word,correction) {"function":"native_elu_fma64"}
  ret(ordinary_answer)
end
'''

RARE_REFINEMENT = b'''  sign_bit:u64 = const() {"value":9223372036854775808}
  negative_h0:u64 = bit.xor(h0,sign_bit)
  e0:u64 = call(negative_h0,g0,half) {"function":"native_elu_fma64"}
  h1:u64 = call(e0,h0,h0) {"function":"native_elu_fma64"}
  g1:u64 = call(e0,g0,g0) {"function":"native_elu_fma64"}
  negative_h1:u64 = bit.xor(h1,sign_bit)
  e1:u64 = call(negative_h1,g1,half) {"function":"native_elu_fma64"}
  h2:u64 = call(e1,h1,h1) {"function":"native_elu_fma64"}
  g2:u64 = call(e1,g1,g1) {"function":"native_elu_fma64"}
  negative_h2:u64 = bit.xor(h2,sign_bit)
  e2:u64 = call(negative_h2,g2,half) {"function":"native_elu_fma64"}
  h3:u64 = call(e2,h2,h2) {"function":"native_elu_fma64"}
  g3:u64 = call(e2,g2,g2) {"function":"native_elu_fma64"}
  split_constant:u64 = const() {"value":4728779608772575232}
  split:u64 = call(split_constant,g3) {"function":"mul64"}
  intermediate:u64 = call(split,g3) {"function":"sub64"}
  high:u64 = call(split,intermediate) {"function":"sub64"}
  low:u64 = call(g3,high) {"function":"sub64"}
  negative_high:u64 = bit.xor(high,sign_bit)
  error_high:u64 = call(negative_high,high,reduced) {"function":"native_elu_fma64"}
  mixed:u64 = call(high,low) {"function":"mul64"}
  negative_two:u64 = const() {"value":13835058055282163712}
  error_mixed:u64 = call(mixed,negative_two,error_high) {"function":"native_elu_fma64"}
  negative_low:u64 = bit.xor(low,sign_bit)
  error_low:u64 = call(negative_low,low,error_mixed) {"function":"native_elu_fma64"}
  corrected:u64 = call(error_low,h3,g3) {"function":"native_elu_fma64"}
  answer:u64 = call(corrected,scale) {"function":"mul64"}
  ret(answer)
end
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError(message)


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(result) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)),
         "complete unique function inventory")
    return result


def replace_once(raw, before, after):
    need(raw.count(before) == 1 and after not in raw, "one exact whole substitution")
    out = raw.replace(before, after, 1)
    need(out.count(after) == 1 and out.replace(after, before, 1) == raw,
         "whole substitution inverse")
    return out


def generate(parent):
    need(sha(parent) == PARENT_SHA, "exact complete shared VML2475 parent")
    before = functions(parent)
    need(len(before) == 2475, "whole parent function census")
    generator = HERE / "primitive/generate_table.py"
    generator_raw = generator.read_bytes()
    need(sha(generator_raw) == GENERATOR_SHA, "whole original primitive table generator")
    spec = importlib.util.spec_from_file_location("f64_sqrt_l9_original_seed_generator", generator)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    encoded = (HERE / "primitive/rsqrt-seeds.bin.base64").read_bytes()
    need(encoded.endswith(b"\n") and encoded.count(b"\n") == 1, "canonical primitive encoding")
    primitive = base64.b64decode(encoded[:-1], validate=True)
    need(len(primitive) == 32768 and sha(primitive) == PRIMITIVE_SHA,
         "whole independently measured Intel RSQRT primitive")
    original_table = module.table_source(primitive)
    table = original_table.replace(b"exha_amd_", b"l9_sqrt_")
    need(table.replace(b"l9_sqrt_", b"exha_amd_") == original_table,
         "complete original generated-table namespace inverse")
    need(len(functions(table)) == 28, "all 28 logarithmic lookup functions")

    old_word = before["exha_amd_f64_sqrt_word"]
    marker = b"  split_mask:u64 = const()"
    need(old_word.count(marker) == 1, "whole ordinary arithmetic boundary")
    word = old_word.split(marker, 1)[0] + ORDINARY
    word = replace_once(word, b"fn exha_amd_f64_sqrt_word(", b"fn l9_f64_sqrt_word(")
    word = replace_once(word, b'"function":"exha_amd_seed"', b'"function":"l9_sqrt_seed"')
    word = replace_once(word, b'"function":"exha_amd_rare"', b'"function":"l9_f64_sqrt_rare"')
    old_rare = before["exha_amd_rare"]
    rare_marker = b"  gh0:u64 = call(g0,h0)"
    need(old_rare.count(rare_marker) == 1, "whole rare refinement boundary")
    rare = old_rare.split(rare_marker, 1)[0] + RARE_REFINEMENT
    rare = replace_once(rare, b"fn exha_amd_rare(", b"fn l9_f64_sqrt_rare(")
    need(b'"function":"exha_amd_rare_seed"' in rare,
         "original exact integer 512-bin seed recipe retained")
    old_dispatch = before["native_f64_sqrt"]
    dispatch = replace_once(old_dispatch, b'"function":"exha_amd_f64_sqrt_word"',
                            b'"function":"l9_f64_sqrt_word"')
    kernels = table + rare + word
    authored = functions(kernels)
    need(len(authored) == 30 and b"".join(authored.values()) == kernels,
         "complete 30 authored functions, no hidden source")
    need(not (set(authored) & set(before)), "all new profile names unassigned")
    need(parent.endswith(b"end\n"), "whole parent source terminator")
    source = replace_once(parent, old_dispatch, dispatch) + kernels
    after = functions(source)
    need(len(after) == 2505 and set(after) == set(before) | set(authored),
         "exact complete successor inventory")
    changed = [name for name in before if before[name] != after[name]]
    need(changed == ["native_f64_sqrt"], "only the one public F64 sqrt call target changes")
    need(source[:-len(kernels)].replace(dispatch, old_dispatch, 1) == parent,
         "complete exact parent recovers byte for byte")
    need(generator.read_bytes() == generator_raw and
         (HERE / "primitive/rsqrt-seeds.bin.base64").read_bytes() == encoded,
         "whole primitive producer inputs unchanged")
    return source, kernels, {
        "schema": "heptatorch.f64-sqrt-l9.source.v1",
        "status": "PASS_COMPLETE_SOURCE_INVERSE",
        "parent": {"bytes": len(parent), "sha256": sha(parent)},
        "source": {"bytes": len(source), "sha256": sha(source)},
        "source_sha256": sha(source), "source_bytes": len(source),
        "parent_functions": 2475, "functions": 2505,
        "changed_parent_functions": changed,
        "unchanged_parent_functions": 2474,
        "added_functions": list(authored),
        "complete_parent_inverse": True,
        "original_table_namespace_inverse": True,
        "primitive": {"bytes": len(primitive), "sha256": PRIMITIVE_SHA,
                      "entries": 8192, "domain_binary32_words": 16777216,
                      "output_is_rsqrt_seed_not_binary64_sqrt_answer": True},
        "original_generator_sha256": GENERATOR_SHA,
        "profile": "explicit_intel_l9_avx2_vml_ha",
        "automatic_cpu_dispatch": False,
        "old_amd_profile_functions_unchanged": True,
        "opcode": 3, "action": 11, "dtype": 4, "rank_bounds": [0, 4],
        "autograd": False,
        "host_numeric_runtime": False,
        "new_allocations_or_host_calls": False,
        "parent_native_acceptance_inherited": False,
        "native_executed": False, "runtime_qualified": False,
        "full_pytorch_rewrite_complete": False,
        "changed_dispatch_before": {"bytes": len(old_dispatch), "sha256": sha(old_dispatch)},
        "changed_dispatch_after": {"bytes": len(dispatch), "sha256": sha(dispatch)},
        "authored_functions": {name: {"bytes": len(body), "sha256": sha(body)}
                               for name, body in authored.items()},
    }
