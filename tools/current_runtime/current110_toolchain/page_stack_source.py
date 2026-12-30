"""Derive a source-level Image16 session linker with a proved page-sized stack.

The original linker still checks every ABI, object, machine call and stack path.
Only its header emitter and the caller's handling of that emitter's refusal
change.  This module performs no compilation, linking, native execution or I/O.
"""
import hashlib
import re

ORIGINAL = {"bytes": 307129, "sha256": "cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c"}
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
PAGE = 4096
MAXIMUM_STACK = 8388608
RESERVE = 4096
MAXIMUM_PATH = 8384512
PATCH_FIELDS = (
    (248, 4, 8396800, "stack_mapping_bytes"),
    (305, 4, 8396800, "stack_mapping_bytes"),
    (317, 4, 8388608, "usable_stack_bytes"),
    (353, 4, 8392704, "stack_top_offset"),
)


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


HEADER_BEFORE = b'''  v560:u64 = const() {"value":372}
  v561:u64 = call(v1,v35) {"function":"f13"}
  v562:u64 = int.add.wrap(v561,v38)
  v563:u64 = call(v0,v560,v562) {"function":"f15"}
  ret(v2)
end
'''

HEADER_AFTER = b'''  v560:u64 = const() {"value":372}
  v561:u64 = call(v1,v35) {"function":"f13"}
  page_stack_path_limit:u64 = const() {"value":8384512}
  page_stack_path_ok:bool = compare.le(v561,page_stack_path_limit)
  branch page_stack_path_ok page_stack_layout(v0,v561) page_stack_refuse()
block page_stack_layout(page_stack_out:mutbuf,page_stack_path:u64)
  page_stack_page:u64 = const() {"value":4096}
  page_stack_page_minus_one:u64 = const() {"value":4095}
  page_stack_page_mask:u64 = const() {"value":18446744073709547520}
  page_stack_limit:u64 = const() {"value":8388608}
  page_stack_required:u64 = int.add.wrap(page_stack_path,page_stack_page)
  page_stack_round_input:u64 = int.add.wrap(page_stack_required,page_stack_page_minus_one)
  page_stack_usable:u64 = bit.and(page_stack_round_input,page_stack_page_mask)
  page_stack_covers:bool = compare.ge(page_stack_usable,page_stack_required)
  page_stack_within:bool = compare.le(page_stack_usable,page_stack_limit)
  page_stack_valid:bool = bool.and(page_stack_covers,page_stack_within)
  branch page_stack_valid page_stack_emit(page_stack_out,page_stack_required,page_stack_usable) page_stack_refuse()
block page_stack_emit(page_stack_output:mutbuf,page_stack_exact:u64,page_stack_rounded:u64)
  page_stack_guard:u64 = const() {"value":4096}
  page_stack_guards:u64 = const() {"value":8192}
  page_stack_map:u64 = int.add.wrap(page_stack_rounded,page_stack_guards)
  page_stack_top:u64 = int.add.wrap(page_stack_rounded,page_stack_guard)
  page_stack_budget_at:u64 = const() {"value":372}
  page_stack_budget_write:u64 = call(page_stack_output,page_stack_budget_at,page_stack_exact) {"function":"f15"}
  page_stack_word:u64 = const() {"value":4}
  page_stack_mmap_at:u64 = const() {"value":248}
  page_stack_mmap_write:u64 = call(page_stack_output,page_stack_mmap_at,page_stack_map,page_stack_word) {"function":"f14"}
  page_stack_saved_length_at:u64 = const() {"value":305}
  page_stack_saved_length_write:u64 = call(page_stack_output,page_stack_saved_length_at,page_stack_map,page_stack_word) {"function":"f14"}
  page_stack_mprotect_at:u64 = const() {"value":317}
  page_stack_mprotect_write:u64 = call(page_stack_output,page_stack_mprotect_at,page_stack_rounded,page_stack_word) {"function":"f14"}
  page_stack_top_at:u64 = const() {"value":353}
  page_stack_top_write:u64 = call(page_stack_output,page_stack_top_at,page_stack_top,page_stack_word) {"function":"f14"}
  page_stack_success:u64 = const() {"value":0}
  ret(page_stack_success)
block page_stack_refuse()
  page_stack_failure:u64 = const() {"value":1}
  ret(page_stack_failure)
end
'''

CALLER_BEFORE = b'''  v589:u64 = call(v573,v574) {"function":"f6"}
  jump b57(v572,v573,v574,v578,v585)
block b57'''

CALLER_AFTER = b'''  v589:u64 = call(v573,v574) {"function":"f6"}
  page_stack_header_refused:bool = compare.ne(v589,v585)
  branch page_stack_header_refused page_stack_header_error() b57(v572,v573,v574,v578,v585)
block page_stack_header_error()
  page_stack_header_error_word:u64 = const() {"value":4294967295}
  page_stack_header_error_u32:u32 = int.cast(page_stack_header_error_word) {"mode":"wrap"}
  ret(page_stack_header_error_u32)
block b57'''


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    found = {m[1].decode(): m[0] for m in matches}
    need(len(found) == len(matches) == 44, "complete original44 linker functions")
    need(list(found) == ["f" + str(i) for i in range(44)], "exact original function order")
    need(raw[:matches[0].start()] == b"hia-asm.v1 hepta.hia.program.v8 cpu_generator_entropy_linker\nexports(f0)\n",
         "complete original exported entry header")
    need(all(not raw[a.end():b.start()] for a, b in zip(matches, matches[1:])), "no unparsed between functions")
    need(not raw[matches[-1].end():], "no unparsed final bytes")
    return found


def derive(original):
    need(pin(original) == ORIGINAL, "complete fixed Image16 linker source")
    before = functions(original)
    result = original
    edits = []
    for name, old, new, purpose in (
        ("f6", HEADER_BEFORE, HEADER_AFTER, "page-round native-checked whole-path bound; preserve all guards and cleanup"),
        ("f0", CALLER_BEFORE, CALLER_AFTER, "propagate header refusal through the original u32 linker rejection"),
    ):
        body = functions(result)[name]
        need(body.count(old) == 1 and result.count(old) == 1 and new not in result,
             "one exact source edit: " + name)
        next_value = result.replace(old, new, 1)
        edits.append({"function": name, "purpose": purpose, "before": pin(result), "after": pin(next_value),
                      "old_utf8": old.decode(), "new_utf8": new.decode()})
        result = next_value
    after = functions(result)
    need([name for name in before if before[name] != after[name]] == ["f0", "f6"],
         "only header emitter and its caller change")
    recovered = result
    for row in reversed(edits):
        old, new = row["old_utf8"].encode(), row["new_utf8"].encode()
        need(pin(recovered) == row["after"] and recovered.count(new) == 1, "exact inverse source endpoint")
        recovered = recovered.replace(new, old, 1)
        need(pin(recovered) == row["before"], "exact inverse whole source")
    need(recovered == original, "whole original linker source restored")
    abi = lambda body: body.split(b"\n", 1)[0]
    need(all(abi(before[n]) == abi(after[n]) for n in before), "all44 complete function ABI headers unchanged")
    return result, {
        "schema": "r54.image16.proved-page-stack.source-relation.v1",
        "original": dict(pin(original), whole_utf8=original.decode()),
        "candidate": dict(pin(result), whole_utf8=result.decode()),
        "changes": edits,
        "complete_original_whole_source_inverse": True,
        "functions": [{"name": n, "before": pin(before[n]), "after": pin(after[n]),
                       "changed": before[n] != after[n], "abi_unchanged": True} for n in before],
        "unchanged_complete_functions": 42,
        "maximum_stack_bytes": MAXIMUM_STACK,
        "maximum_path_bytes": MAXIMUM_PATH,
        "reserve_bytes": RESERVE,
        "guard_bytes_each": PAGE,
        "output_immediates": [{"offset": o, "width": w, "original": v, "derived": k} for o, w, v, k in PATCH_FIELDS],
        "source_not_binary_patch": True,
        "compiler_changed": False,
        "original_linker_object_ABI_DAG_machine_call_and_stack_admission_unchanged": True,
        "native_tool_rebuilt": False,
        "application_native_built": False,
        "numerical_qualification": None,
        "SOURCE_qualification": None,
    }
