"""Admit SGD no-op for valid non-trainable F64 leaves with no gradient."""
import hashlib
import re
from pathlib import Path

HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", re.M)
PARENT = {"bytes": 10302012, "sha256": "c10a6fbb04ea49ed4ad0d7cb3357786ac6fd35b2bba4f55ae0d255d104d7e2b3"}
CHANGED = ("sgd",)
ADDED = ("f64sgd3150_previous_sgd", "f64sgd3150_empty_leaf")
SELECTORS = ("f64sgd3150_empty_leaf",)
SELECTION_CALLEES = ("f64ad_node_valid", "dptr", "getw")
PROTECTED = ("f64sgd2971_step", "f64sgd2971_value", "f64sgd2971_selected",
 "f64sgd3146_previous_value", "command_argument", "zero_grad", "zero_grad_none",
 "f64opt3147_parameter_valid", "f64opt3147_retained_row", "f64opt3147_retained_enabled",
 "f64ad_node_valid", "gradient_binding", "gradient_unbind", "gradient_detach_inplace",
 "version_can_bump", "bump_version", "clone", "matmul", "tensor_row_release",
 "graph_node_release", "dtype_original_graph_node_release", "f64savedfix_accumulate",
 "f64savedfix_accumulate_body", "f64savedfix_retained_sum", "f64savedjoin_canonical_backward",
 "f64savedjoin_seed_layout", "f64seedstride_seed", "native_elu_fma64", "add64", "mul64")

def need(value, message):
 if not value:
  raise ValueError(message)

def pin(raw):
 return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def bodies(raw, count):
 cursor = len(HEADER)
 need(raw[:cursor] == HEADER, "complete production envelope")
 result = {}
 for match in FUNCTION.finditer(raw):
  need(match.start() == cursor, "every top-level byte consumed")
  name = match[1].decode()
  need(name not in result, "unique complete function")
  result[name] = match[0]
  cursor = match.end()
 need(cursor == len(raw) and len(result) == count, "complete source and function population")
 return result

def generate(parent):
 need(pin(parent) == PARENT, "whole actual current3150 source")
 original = bodies(parent, 3150)
 need(not set(ADDED).intersection(original), "unused private addition names")
 here = Path(__file__).resolve().parent
 previous = (here / "previous-sgd.hepta").read_bytes()
 need(previous == original["sgd"], "entire original SGD wrapper")
 literal = (here / "empty-gradient-sgd.hepta").read_bytes()
 definitions = bodies(HEADER + literal, 3)
 need(set(definitions) == set(CHANGED + ADDED), "exact literal HIA population")
 alias = definitions[ADDED[0]]
 need(alias.count(b"fn f64sgd3150_previous_sgd(") == 1 and
      alias.replace(b"fn f64sgd3150_previous_sgd(", b"fn sgd(", 1) == previous,
      "full previous dispatch recovered by declaration-only inverse")
 replacement = definitions["sgd"]
 need(parent.count(previous) == 1, "one complete original wrapper")
 suffix = b"".join(definitions[name] for name in ADDED)
 candidate = parent.replace(previous, replacement, 1) + suffix
 current = bodies(candidate, 3152)
 inverse = candidate[:-len(suffix)]
 need(inverse.count(replacement) == 1, "one complete wrapper inverse")
 inverse = inverse.replace(replacement, previous, 1)
 need(inverse == parent, "every current3150 source byte recovered")
 need(all(current[name] == body for name, body in original.items() if name not in CHANGED),
      "all3149 other current functions byte-identical")
 need(all(current[name] == original[name] for name in PROTECTED), "all protected current bodies retained")
 return candidate, {
  "schema": "heptatorch.current-f64-sgd-empty.graft.v1",
  "parent": PARENT, "source": pin(candidate), "functions": 3152,
  "changed": list(CHANGED), "added": list(ADDED),
  "complete_current_parent_inverse": True,
  "entire_previous_sgd_dispatch_declaration_inverse": True,
  "all3149_other_functions_unchanged": True,
  "complete_literal_functions": {name: pin(definitions[name]) for name in CHANGED + ADDED},
  "protected_current_bodies": {name: pin(original[name]) for name in PROTECTED},
  "scope": {
   "admitted_parameters": "existing f64ad_node_valid domain, leaf operation0, requires_grad0, absent flag/binding/incarnation",
   "learning_rate": "unchanged finite nonnegative F32 domain including negative zero",
   "accepted_path_has_no_stores_allocations_gradient_mutation_or_Version_bump": True,
   "all_other_calls_use_complete_original_dispatch": True,
   "selection_closure_must_be_readonly": True,
   "runtime_qualified": False}}
