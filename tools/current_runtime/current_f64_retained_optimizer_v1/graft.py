"""Preserve current3147 while admitting retained F64 non-leaf optimizer parameters."""
import hashlib
import re
from pathlib import Path

HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", re.M)
PARENT = {"bytes": 10297811, "sha256": "3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0"}
CHANGED = ("f64sgd2971_step", "zero_grad", "command_argument")
ADDED = ("f64opt3147_retained_row", "f64opt3147_retained_enabled", "f64opt3147_parameter_valid")
PROTECTED = ("f64sgd2971_value", "f64sgd3146_previous_value", "f64sgd2971_selected",
 "f64inplacead_leaf_valid", "f64ad_node_valid", "f64zero3143_zero_grad",
 "f64zero3143_previous_zero_grad", "zero_grad_none", "retained_parameter_blocker",
 "retained_row", "retained_enabled", "gradient_binding", "gradient_unbind",
 "gradient_detach_inplace", "version_can_bump", "bump_version", "clone", "matmul",
 "tensor_row_release", "graph_node_release", "dtype_original_graph_node_release",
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

def edit(original, changes):
 current = original
 proof = []
 for before, after in changes:
  before, after = before.encode(), after.encode()
  need(current.count(before) == 1 and after not in current, "one exact forward replacement")
  current = current.replace(before, after, 1)
  proof.append({"before": before.decode(), "after": after.decode(), "count": 1})
 inverse = current
 for item in reversed(proof):
  before, after = item["before"].encode(), item["after"].encode()
  need(inverse.count(after) == 1, "one exact reverse replacement")
  inverse = inverse.replace(after, before, 1)
 need(inverse == original, "entire original function recovered")
 return current, proof

def retained_choice(node, state, old_compare, prefix):
 return old_compare + (
  '\n  ' + prefix + '_value:u64 = call(' + state + ',' + node + ') {"function":"f64opt3147_retained_enabled"}'
  '\n  ' + prefix + '_one:u64 = const() {"value":1}'
  '\n  ' + prefix + '_retained:bool = compare.eq(' + prefix + '_value,' + prefix + '_one)'
  '\n  ' + prefix + '_allowed:bool = bool.or(v9,' + prefix + '_retained)')

def generate(parent):
 need(pin(parent) == PARENT, "whole actual current3147 source")
 original = bodies(parent, 3147)
 need(not set(ADDED).intersection(original), "all private additions unused")
 changed = {}
 derivations = {}
 definitions = {
  "f64sgd2971_step": [
   ('  v9:bool = compare.eq(v7,v8)', retained_choice('leaf_node', 'leaf_s', '  v9:bool = compare.eq(v7,v8)', 'opt')),
   ('  v15:bool = bool.and(v9,v14)', '  v15:bool = bool.and(opt_allowed,v14)')],
  "zero_grad": [('"function":"f64inplacead_leaf_valid"', '"function":"f64opt3147_parameter_valid"')],
  "command_argument": [('"function":"f64inplacead_leaf_valid"', '"function":"f64opt3147_parameter_valid"')]
 }
 for name in CHANGED:
  changed[name], steps = edit(original[name], definitions[name])
  derivations[name] = {"original": pin(original[name]), "derived": pin(changed[name]), "edits": steps}
 helpers = {}
 helper_sources = {
  ADDED[0]: ("retained_row", [
   ('fn retained_row(', 'fn f64opt3147_retained_row('),
   ('  v65:u64 = call(v56,v64) {"function":"terror"}', '  v65:u64 = const() {"value":0}')]),
  ADDED[1]: ("retained_enabled", [
   ('fn retained_enabled(', 'fn f64opt3147_retained_enabled('),
   ('"function":"retained_row"', '"function":"f64opt3147_retained_row"'),
   ('  v26:u64 = call(v17,v25) {"function":"terror"}', '  v26:u64 = const() {"value":0}')]),
  ADDED[2]: ("f64inplacead_leaf_valid", [
   ('fn f64inplacead_leaf_valid(', 'fn f64opt3147_parameter_valid('),
   ('"function":"f64mmad2806_previous_f64ad_node_valid"', '"function":"f64ad_node_valid"'),
   ('  v9:bool = compare.eq(v7,v8)', retained_choice('fields_node', 'fields_s', '  v9:bool = compare.eq(v7,v8)', 'parameter')),
   ('  v20:bool = bool.and(v9,v14)', '  v20:bool = bool.and(parameter_allowed,v14)')])
 }
 for name in ADDED:
  basis, edits = helper_sources[name]
  helpers[name], steps = edit(original[basis], edits)
  derivations[name] = {"basis": basis, "original": pin(original[basis]), "derived": pin(helpers[name]), "edits": steps}
 candidate = parent
 for name in CHANGED:
  need(candidate.count(original[name]) == 1, "one entire changed function")
  candidate = candidate.replace(original[name], changed[name], 1)
 suffix = b"".join(helpers[name] for name in ADDED)
 candidate += suffix
 current = bodies(candidate, 3150)
 literal = (Path(__file__).resolve().parent / "retained-optimizer.hepta").read_bytes()
 need(literal == b"".join(current[name] for name in CHANGED + ADDED), "complete literal HIA optimizer source")
 inverse = candidate[:-len(suffix)]
 for name in reversed(CHANGED):
  need(inverse.count(changed[name]) == 1, "one entire replacement inverse")
  inverse = inverse.replace(changed[name], original[name], 1)
 need(inverse == parent, "every current3147 byte recovered")
 need(all(current[name] == raw for name, raw in original.items() if name not in CHANGED),
      "all3144 other current functions byte-identical")
 need(all(current[name] == original[name] for name in PROTECTED), "all protected actual lifecycle bodies retained")
 return candidate, {"schema": "heptatorch.current-f64-retained-optimizer.graft.v1",
  "parent": PARENT, "source": pin(candidate), "functions": 3150,
  "changed": list(CHANGED), "added": list(ADDED),
  "complete_current_parent_inverse": True, "complete_function_derivations": derivations,
  "all3144_other_functions_unchanged": True,
  "protected_current_bodies": {name: pin(original[name]) for name in PROTECTED},
  "scope": {"SGD": "existing F64 SGD domain with retained non-leaf parameters also admitted",
   "zero_grad": "original F64 gradient clearing plus admitted retained non-leaf parameters, at most256 elements",
   "existing_finite_learning_rate_and_layout_predicates_unchanged": True,
   "all_existing_parameter_and_gradient_arithmetic_unchanged": True,
   "selection_closures_must_be_readonly": True,
   "public_saved_version_and_release_lifecycles_unchanged": True,
   "runtime_qualified": False}}
