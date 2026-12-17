"""Retain the whole current runtime while correcting SGD NaN propagation."""
import hashlib
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", re.M)
PARENT = {"bytes": 10296955, "sha256": "f0b408a350fcf899dcc474a2efed52e7d9ea14a8da0a68d79b59b05d2ecb7824"}
ORIGINAL_VALUE = {"bytes": 3429, "sha256": "114a29313e30d6e23f24edae8d068d32cb7f2621b9a5ad60e6670721d01f30b8"}
CHANGED = ("f64sgd2971_value",)
ALIAS = "f64sgd3146_previous_value"
PROTECTED = ("sgd", "f64sgd2971_step", "f64sgd2971_selected", "zero_grad", "command_argument",
 "f64zero3143_zero_grad", "f64inplacead_leaf_valid", "clone", "f64ad_backward", "f64ad_seed",
 "f64ad_node_valid", "f64ad_chain_check", "f64ad_step", "f64ad_accumulate", "matmul",
 "gradient_binding", "gradient_detach_inplace", "retained_parameter_blocker", "version_can_bump",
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
 need(pin(parent) == PARENT, "whole current3146 source identity")
 original = bodies(parent, 3146)
 old = original[CHANGED[0]]
 need(pin(old) == ORIGINAL_VALUE and ALIAS not in original, "entire original SGD value and unused alias")
 callers = sorted(name for name, raw in original.items() if b'"function":"f64sgd2971_value"' in raw)
 need(callers == ["f64sgd2971_step"], "complete private value callers retain the existing finite learning-rate predicate")
 alias = declaration(old, ALIAS)
 need(declaration(alias, CHANGED[0]) == old, "complete original SGD arithmetic fallback inverse")
 entry = (HERE / "sgd-value.hepta").read_bytes()
 need(entry.startswith(b"fn f64sgd2971_value(") and entry.endswith(b"end\n"), "complete literal selected value")
 need(parent.count(old) == 1, "single complete current SGD value body")
 candidate = parent.replace(old, entry, 1) + alias
 current = bodies(candidate, 3147)
 restored = candidate[:-len(alias)]
 need(restored.count(entry) == 1, "one whole replacement for inverse")
 restored = restored.replace(entry, old, 1)
 need(restored == parent, "every original3146 byte recovered")
 need(all(current[name] == raw for name, raw in original.items() if name not in CHANGED),
      "all3145 other current functions byte-identical")
 need(all(current[name] == original[name] for name in PROTECTED), "complete current lifecycle and finite arithmetic retained")
 return candidate, {"schema": "heptatorch.current-f64-sgd-nan.graft.v1", "parent": PARENT,
  "source": pin(candidate), "functions": 3147, "changed": list(CHANGED), "added": [ALIAS],
  "complete_current_parent_inverse": True, "whole_original_SGD_value_inverse": True,
  "original_value": ORIGINAL_VALUE, "fallback": {"name": ALIAS, **pin(alias)},
  "all_current_value_callers": callers,
  "protected_current_bodies": {name: pin(original[name]) for name in PROTECTED},
  "scope": {"selected": "existing F64 SGD value calculation; public rank, layout, learning-rate and lifecycle predicates unchanged",
   "NaN_gradient_preserves_sign_and_payload_and_sets_quiet_bit": True,
   "all_nonNaN_gradient_paths_preserved": True,
   "all_nonNaN_parameter_and_gradient_paths_preserved": True, "runtime_qualified": False}}
