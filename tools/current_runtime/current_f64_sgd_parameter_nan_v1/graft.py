"""Preserve the complete actual3150 runtime while quieting signaling parameter NaNs in SGD."""
import hashlib
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", re.M)
PARENT = {"bytes": 10302012, "sha256": "c10a6fbb04ea49ed4ad0d7cb3357786ac6fd35b2bba4f55ae0d255d104d7e2b3"}
CHANGED = ("f64sgd2971_value",)
ALIAS = "f64sgd3150_previous_value"
PROTECTED = ("sgd", "f64sgd2971_step", "f64sgd2971_selected", "f64sgd3146_previous_value",
 "zero_grad", "command_argument", "f64opt3147_retained_enabled", "f64opt3147_parameter_valid",
 "f64opt3147_retained_row", "f64zero3143_zero_grad", "f64inplacead_leaf_valid", "clone",
 "f64ad_backward", "f64ad_seed", "f64ad_node_valid", "f64ad_chain_check", "f64ad_step", "f64ad_accumulate",
 "matmul", "gradient_binding", "gradient_detach_inplace", "retained_parameter_blocker", "version_can_bump",
 "bump_version", "tensor_row_release", "graph_node_release", "dtype_original_graph_node_release",
 "f64savedfix_accumulate", "f64savedfix_accumulate_body", "f64savedfix_retained_sum",
 "f64savedjoin_canonical_backward", "f64savedjoin_seed_layout", "f64seedstride_seed",
 "native_elu_fma64", "add64", "mul64")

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
  need(match.start() == cursor, "every top-level byte consumed")
  name = match[1].decode()
  need(name not in result, "unique entire function body")
  result[name] = match[0]
  cursor = match.end()
 need(cursor == len(raw) and len(result) == count, "entire source and complete function population")
 return result

def declaration(raw, name):
 return re.sub(rb"^fn \w+\(", b"fn " + name.encode() + b"(", raw, count=1)

def generate(parent):
 need(pin(parent) == PARENT, "whole actual current3150 source identity")
 original = bodies(parent, 3150)
 old = original[CHANGED[0]]
 basis = (HERE / "basis-sgd-value3150.hepta").read_bytes()
 need(old == basis and len(old) == 847 and ALIAS not in original, "entire actual original value and unused alias")
 callers = sorted(name for name, raw in original.items() if b'"function":"f64sgd2971_value"' in raw)
 need(callers == ["f64sgd2971_step"], "complete private callers retain original learning-rate and lifecycle admission")
 alias = declaration(old, ALIAS)
 need(declaration(alias, CHANGED[0]) == old, "complete original value fallback inverse")
 entry = (HERE / "sgd-value.hepta").read_bytes()
 need(entry.startswith(b"fn f64sgd2971_value(") and entry.endswith(b"end\n"), "entire literal selected value")
 need(parent.count(old) == 1, "one whole original SGD value body")
 candidate = parent.replace(old, entry, 1) + alias
 current = bodies(candidate, 3151)
 restored = candidate[:-len(alias)]
 need(restored.count(entry) == 1, "one whole replacement to reverse")
 restored = restored.replace(entry, old, 1)
 need(restored == parent, "every original3150 byte recovered")
 need(all(current[name] == raw for name, raw in original.items() if name not in CHANGED), "all3149 other current functions unchanged")
 need(all(current[name] == original[name] for name in PROTECTED), "complete optimizer admission, lifecycle, Saved and old arithmetic unchanged")
 return candidate, {"schema": "heptatorch.current-f64-sgd-parameter-nan.graft.v1", "parent": PARENT,
  "source": pin(candidate), "functions": 3151, "changed": list(CHANGED), "added": [ALIAS],
  "complete_current_parent_inverse": True, "whole_original_SGD_value_inverse": True,
  "original_value": pin(old), "fallback": {"name": ALIAS, **pin(alias)},
  "all_current_value_callers": callers, "protected_current_bodies": {name: pin(original[name]) for name in PROTECTED},
  "scope": {"signaling_parameter_NaN_and_nonNaN_gradient_only": True,
   "quiet_parameter_NaN_paths_use_complete_original_value": True,
   "NaN_gradient_priority_uses_complete_original_value": True,
   "finite_parameter_and_infinite_parameter_paths_use_complete_original_value": True,
   "all_public_layout_rank_learning_rate_and_lifecycle_predicates_unchanged": True,
   "runtime_qualified": False}}
