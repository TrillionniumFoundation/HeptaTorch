"""F64 leaf zero_grad with the complete current gradient lifecycle retained."""
import hashlib
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", re.M)
PARENT = {"bytes": 10291637, "sha256": "7c14a4703005a6500274744403f32a5b0a1ce976d3c7f9c92f2324477d842e6c"}
ORIGINAL_ZERO = {"bytes": 2522, "sha256": "cbd04af8a87b068e5fde285616549b518e3b584d517ed7c87414917dc52e3d69"}
ORIGINAL_ARGUMENT = {"bytes": 2097, "sha256": "cbdbdf406b1f875335f56b72a82abc7b8addc60fe56e45a8ba1e07c8eb2f05b2"}
CHANGED = ("zero_grad", "command_argument")
ALIASES = {"zero_grad": "f64zero3143_previous_zero_grad", "command_argument": "f64zero3143_previous_argument"}
PROTECTED = ("sgd", "f64sgd2971_value", "clone", "f64ad_backward", "f64ad_seed",
 "f64ad_node_valid", "f64ad_chain_check", "f64ad_step", "f64ad_accumulate", "matmul",
 "gradient_binding", "gradient_detach_inplace", "retained_parameter_blocker", "version_can_bump",
 "bump_version", "tensor_row_release", "graph_node_release", "dtype_original_graph_node_release",
 "f64inplacead_leaf_valid", "f64savedfix_accumulate", "f64savedfix_accumulate_body",
 "f64savedfix_retained_sum", "f64savedjoin_canonical_backward", "f64savedjoin_seed_layout", "f64seedstride_seed",
 "f64clonejoin_previous_clone", "f64clonejoin_previous_argument", "f64clonejoin_previous_backward")
ARGUMENT_EDITS = (
 (b'clone_opcode', b'zero_opcode', 2),
 (b'clone_selected', b'zero_selected', 2),
 (b'{"value":18}', b'{"value":8}', 1),
 (b'"function":"f64clonejoin_parent_valid"', b'"function":"f64inplacead_leaf_valid"', 1),
 (b'"function":"f64clonejoin_previous_argument"', b'"function":"f64zero3143_previous_argument"', 1),
)

def need(value, message):
 if not value:
  raise ValueError(message)

def pin(raw):
 return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def bodies(raw, count):
 cursor = len(HEADER)
 need(raw[:cursor] == HEADER, "complete fixed production envelope")
 result = {}
 for match in FUNCTION.finditer(raw):
  need(match.start() == cursor, "all top-level bytes consumed")
  name = match[1].decode()
  need(name not in result, "unique entire function body")
  result[name] = match[0]
  cursor = match.end()
 need(cursor == len(raw) and len(result) == count, "entire source and function population")
 return result

def declaration(raw, name):
 return re.sub(rb"^fn \w+\(", b"fn " + name.encode() + b"(", raw, count=1)

def generate(parent):
 need(pin(parent) == PARENT, "whole current3143 source identity")
 original = bodies(parent, 3143)
 need(pin(original["zero_grad"]) == ORIGINAL_ZERO, "entire original zero_grad body")
 need(pin(original["command_argument"]) == ORIGINAL_ARGUMENT, "entire current command argument body")
 additions = {new: declaration(original[old], new) for old, new in ALIASES.items()}
 for old, new in ALIASES.items():
  need(declaration(additions[new], old) == original[old], "entire current fallback inverse " + old)
 body = declaration(original["zero_grad"], "f64zero3143_zero_grad")
 old_store = b'"function":"put4"'
 new_store = b'"function":"putw"'
 need(body.count(old_store) == 1 and body.count(new_store) == 0, "exact one original four-byte zero store")
 body = body.replace(old_store, new_store, 1)
 need(declaration(body.replace(new_store, old_store, 1), "zero_grad") == original["zero_grad"], "whole lifecycle restored after sole width edit")
 additions["f64zero3143_zero_grad"] = body
 need(not set(additions).intersection(original), "all three private names absent from current source")
 argument = original["command_argument"]
 for before, after, count in ARGUMENT_EDITS:
  need(argument.count(before) == count and argument.count(after) == 0, "counted argument edit " + before.decode())
  argument = argument.replace(before, after)
 restored_argument = argument
 for before, after, count in reversed(ARGUMENT_EDITS):
  need(restored_argument.count(after) == count, "counted argument inverse " + after.decode())
  restored_argument = restored_argument.replace(after, before)
 need(restored_argument == original["command_argument"], "whole command argument inverse")
 entry = (HERE / "zero-grad-entry.hepta").read_bytes()
 need(entry.startswith(b"fn zero_grad(") and entry.endswith(b"end\n"), "complete literal selected entry")
 replacements = {"zero_grad": entry, "command_argument": argument}
 candidate = parent
 for name in CHANGED:
  need(candidate.count(original[name]) == 1, "one complete current entry " + name)
  candidate = candidate.replace(original[name], replacements[name], 1)
 suffix = b"".join(additions[name] for name in sorted(additions))
 candidate += suffix
 current = bodies(candidate, 3146)
 restored = candidate[:-len(suffix)]
 for name in reversed(CHANGED):
  need(restored.count(replacements[name]) == 1, "one complete inverse entry")
  restored = restored.replace(replacements[name], original[name], 1)
 need(restored == parent, "every original3143 byte recovered")
 need(all(current[name] == raw for name, raw in original.items() if name not in CHANGED), "all3141 other current functions byte-identical")
 need(all(current[name] == original[name] for name in PROTECTED), "all original Saved SGD clone lifecycle bodies protected")
 return candidate, {
  "schema": "heptatorch.current-f64-zero-grad.graft.v1", "parent": PARENT,
  "source": pin(candidate), "functions": 3146, "changed": list(CHANGED), "added": sorted(additions),
  "complete_current_parent_inverse": True, "complete_current_argument_inverse": True,
  "complete_original_zero_grad_inverse_after_one_store_width_change": True,
  "original_zero_grad": ORIGINAL_ZERO, "original_command_argument": ORIGINAL_ARGUMENT,
  "fallbacks": {old: {"alias": new, "original": pin(original[old]), "alias_identity": pin(additions[new])} for old, new in ALIASES.items()},
  "protected_current_bodies": {name: pin(original[name]) for name in PROTECTED},
  "scope": {"selected": "F64 requiring-gradient leaves, existing rank0..4 and numel<=256 predicate",
   "command_opcode": 8, "command_argument_position": 1, "store_bytes": 8,
   "current_binding_detach_version_and_Owner_lifecycle_retained": True,
   "all_nonselected_current_paths_preserved": True, "runtime_qualified": False}}
