"""Complete textual 2019-to-800 inverse and explicitly bounded current Sum paths.

Historical bodies are inverse inputs only. Native execution always uses the full
fixed 2019 image. The inverse is not a claim that its 74 changed functions are
universally behavior-equivalent. The unchanged original runtime assertions and
the observed Owner domain remain necessary.
"""
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
BASELINE = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
DELTA = "7d16640389e47e70908e4e4a48d05a46b6191ba984211d85d10263071f17b1f1"
CHANGED_CLOSURE = {
    "history_route_new_edges", "private_tensor", "public_node", "record_body",
    "retained_row_release_original", "so_saved_live", "so_tensor_live",
    "to_view_base_node", "to_view_base_release", "valid", "view_previous_record",
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def functions(raw, count):
    matches = list(re.finditer(
        rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n",
        raw, re.M | re.S))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(matches) == len(result) == count, "complete unique HIA function census")
    header = raw[:matches[0].start()]
    need(header + b"".join(result.values()) == raw, "whole HIA source byte coverage")
    return header, result


def calls(body):
    result = []
    for line in body.splitlines():
        if b" = call(" not in line:
            need(b'{"function":' not in line, "no unparsed function attribute")
            continue
        attributes = json.loads(line[line.index(b"{"):])
        need(set(attributes) == {"function"} and isinstance(attributes["function"], str),
             "complete static HIA call attribute")
        result.append(attributes["function"])
    need(len(result) == len(re.findall(rb"\bcall\(", body)), "every HIA call parsed")
    return sorted(set(result))


def closure(f, root):
    seen, pending, external = set(), [root], set()
    while pending:
        name = pending.pop()
        if name in seen:
            continue
        if name not in f:
            external.add(name)
            continue
        seen.add(name)
        pending.extend(calls(f[name]))
    need(not external, "complete inline Sum closure has no unbound external call")
    return seen


def rename(body, old, new):
    first = ("fn " + old + "(").encode()
    need(body.startswith(first) and body.count(first) == 1, "single entire declaration inverse")
    return body.replace(first, ("fn " + new + "(").encode(), 1)


def replace(body, after, before, label):
    need(body.count(after) == 1 and after != before, "one exact source edit: " + label)
    return body.replace(after, before, 1)


def between(body, first, last, replacement, label):
    need(body.count(first) == body.count(last) == 1, "one complete source block: " + label)
    start, stop = body.index(first), body.index(last)
    need(start < stop, "ordered complete source block")
    return body[:start] + replacement + body[stop:]


def prove_current_routes(actual, original):
    proofs = {}
    aliases = {
        "private_tensor": "rankn_previous_private_tensor",
        "valid": "rankn_previous_valid",
        "retained_row_release_original": "rankn_previous_retained_row_release_original",
        "history_route_new_edges": "softmin_output_previous_route_new_edges",
    }
    for target, alias in aliases.items():
        need(rename(actual[alias], alias, target) == original[target],
             "retained whole original function: " + target)
        proofs[target] = dict(alias=alias, alias_sha256=sha(actual[alias]),
                              whole_declaration_inverse_exact=True)
    alias = "rankn_previous_public_node"
    normalized = rename(actual[alias], alias, "public_node")
    before = (b'  v87:u64 = const() {"value":1}\n'
              b'  v88:bool = compare.ne(v86,v87)\n')
    after = (b'  public_count:u64 = call(v86) {"function":"native_softmin_protocol_public_count"}\n'
             b'  v87:u64 = const() {"value":0}\n'
             b'  v88:bool = compare.eq(public_count,v87)\n')
    need(replace(normalized, after, before, "public count") == original["public_node"],
         "whole original public lookup inverse")
    decoder = actual["native_softmin_protocol_public_count"]
    need(sha(decoder) == "c8ae50b421c06628547930e8d99b0cb02a099923bfc7a98f00563b6353371621",
         "entire public count decoder")
    proofs["public_node"] = dict(alias=alias, alias_sha256=sha(actual[alias]),
        whole_body_inverse_exact=True, observed_public_count_domain=[0, 1])
    for name in ("to_view_base_node", "to_view_base_release"):
        need(replace(actual[name], b'"function":"rankn_adview_common_private_base"',
                     b'"function":"private_tensor"', name) == original[name],
             "whole view-base call inverse")
        proofs[name] = dict(whole_body_inverse_exact=True,
            gateway="rankn_adview_common_private_base", low_rank_callee="private_tensor")
    need(calls(actual["rankn_adview_common_private_base"]) ==
         ["rankn_views_base_private", "u1542_rankn_adview_private_base"], "complete shared base gateway")
    need(b'  branch inline old(rc_s,rc_node,rc_inc) extended(rc_s,rc_node,rc_pointer)\n'
         in actual["rankn_views_base_private"] and
         b'  original:u64 = call(old_s,old_node,old_inc) {"function":"private_tensor"}\n'
         in actual["rankn_views_base_private"], "rank-at-most-four original private-base route")
    before = b'  v51:bool = compare.gt(v46,v50)\n'
    after = (b'  offset_above_limit:bool = compare.gt(v46,v50)\n'
             b'  empty_span_zero:u64 = const() {"value":0}\n'
             b'  saved_span_nonempty:bool = compare.ne(v49,empty_span_zero)\n'
             b'  v51:bool = bool.and(saved_span_nonempty,offset_above_limit)\n')
    need(replace(actual["so_saved_live"], after, before, "empty saved offset") == original["so_saved_live"],
         "whole Saved lookup inverse")
    proofs["so_saved_live"] = dict(whole_body_inverse_exact=True, observed_max_offset=1073741824)
    body = between(actual["so_tensor_live"], b'block encoded_empty(', b'block ordinary_offset(',
        b'block encoded_empty(ee_s:mutbuf,ee_row:u64,ee_storage:u64)\n'
        b'  ee_valid:u64 = call(ee_s,ee_row,ee_storage) {"function":"so_f64_empty_offset_live"}\n'
        b'  ret(ee_valid)\n', "encoded empty Tensor")
    body = replace(body,
        b'  branch v51 large_f32_offset(ob_s,ob_row,ob_storage,ob_offset,ob_span) b8(ob_s,ob_row,ob_storage,ob_offset,ob_span)\n'
        b'block large_f32_offset(lf_s:mutbuf,lf_row:u64,lf_storage:u64,lf_offset:u64,lf_span:u64)\n'
        b'  lf_live:u64 = call(lf_s,lf_row,lf_storage,lf_offset,lf_span) {"function":"native_float_empty_byte_offset_live"}\n'
        b'  ret(lf_live)\n',
        b'  branch v51 b7(ob_s) b8(ob_s,ob_row,ob_storage,ob_offset,ob_span)\n',
        "large empty Tensor offset")
    need(body == original["so_tensor_live"], "whole Tensor lookup inverse")
    proofs["so_tensor_live"] = dict(whole_body_inverse_exact=True, observed_max_offset=1073741824)
    body = actual["record_body"]
    body = between(body, b'  square_op:u64 = const()', b'  v379:u64 = const()',
                   b'  v378:u64 = select(v376,v377,v363)\n', "new input Saved selectors")
    body = between(body, b'  logsigmoid_previous_save_b:u64 = select(', b'  v382:u64 = const()',
                   b'  v381:u64 = select(v380,v362,v364)\n', "new secondary Saved selectors")
    body = between(body, b'  reciprocal_graph_op:u64 = const()', b'  v403:u64 = const()',
                   b'  v402:u64 = select(v401,v377,v365)\n', "new output Saved selectors")
    need(body == original["record_body"], "complete original record-body inverse")
    proofs["record_body"] = dict(whole_body_inverse_exact=True, observed_graph_operations=[0, 3, 44])
    body = replace(actual["view_previous_record"],
        b'  binary_original_selected:bool = bool.or(v22,v24)\n'
        b'  rrelu_saved_graph:u64 = const() {"value":81}\n'
        b'  rrelu_saved_selected:bool = compare.eq(v16,rrelu_saved_graph)\n'
        b'  v25:bool = bool.or(binary_original_selected,rrelu_saved_selected)\n',
        b'  v25:bool = bool.or(v22,v24)\n', "RReLU Saved selector")
    need(body == original["view_previous_record"], "whole original view Saved inverse")
    proofs["view_previous_record"] = dict(whole_body_inverse_exact=True, excluded_graph_operation=81)
    need(set(proofs) == CHANGED_CLOSURE, "all eleven changed Sum closure functions accounted for")
    return proofs


def restore_canonical(source, bind):
    bind(Path(__file__).resolve())
    delta = json.loads(bind(HERE / "source-delta.json", DELTA))
    need(sha(source) == SOURCE == delta["current_source_sha256"], "entire actual current2019 source")
    baseline = bind(ROOT / "tools/current_runtime/source/runtime.hepta", BASELINE)
    new_header, actual = functions(source, 2019)
    old_header, original = functions(baseline, 800)
    need(delta["schema"] == "heptatorch.current2019-to800.complete-source-delta.v1"
         and delta["baseline_source_sha256"] == BASELINE
         and delta["current_functions"] == 2019 and delta["baseline_functions"] == 800
         and delta["removed"] == [] and delta["unchanged_count"] == 726,
         "explicit complete source-inverse denominator")
    modified, added = delta["modified"], delta["added"]
    need(len(modified) == 74 and len(added) == 1219 and set(original) <= set(actual)
         and set(actual) - set(original) == set(added)
         and {n for n in original if actual[n] != original[n]} == set(modified),
         "all and only74 changed,1219 added and726 unchanged complete functions")
    for name, pin in modified.items():
        need(sha(original[name]) == pin["before_sha256"] and sha(actual[name]) == pin["after_sha256"],
             "both entire declared function bodies: " + name)
    for name, pin in added.items():
        need(sha(actual[name]) == pin, "entire declared current added body: " + name)
    need(new_header.hex() == delta["current_header_hex"] and old_header.hex() == delta["baseline_header_hex"]
         and sha(encoded(list(actual))) == delta["current_order_sha256"]
         and sha(encoded(list(original))) == delta["baseline_order_sha256"], "complete headers and function orders")
    restored = old_header + b"".join(original[n] if n in modified else actual[n] for n in original)
    forward = new_header + b"".join(actual[n] if n in modified or n in added else original[n] for n in actual)
    need(restored == baseline and sha(restored) == BASELINE and forward == source,
         "complete actual-current source inverse and full forward roundtrip")
    core = delta["unchanged_numerical_core"]
    need(len(core) == 68 and all(actual[n] == original[n] and sha(actual[n]) == pin for n, pin in core.items()),
         "all68 original integer/cast/logical/Sum numerical functions remain whole-byte-identical")
    old_closure, new_closure = closure(original, "sf_sum_f32"), closure(actual, "sf_sum_f32")
    need(len(old_closure) == 144 and len(new_closure) == 174
         and new_closure & set(modified) == CHANGED_CLOSURE
         and len(new_closure & set(added)) == 29, "entire direct Sum dependency census")
    routes = prove_current_routes(actual, original)
    proof = dict(schema="heptatorch.common2019.sumf32.complete-source-inverse.v1",
        source_sha256=SOURCE, restored_source_sha256=BASELINE, source_delta_sha256=DELTA,
        current_functions=2019, historical_functions=800, unchanged_functions=726,
        modified_functions=sorted(modified), added_functions=sorted(added), removed_functions=[],
        whole_inverse_exact=True, whole_forward_roundtrip_exact=True,
        historical_source_is_explicit_inverse_input=True, historical_body_presented_as_executable=False,
        numerical_core=core, original_sum_dependency_count=144, current_sum_dependency_count=174,
        changed_current_sum_dependencies=routes,
        current_added_sum_dependencies={n:sha(actual[n]) for n in sorted(new_closure & set(added))},
        source_relation_is_textual_not_universal_behavior_equivalence=True,
        required_observed_rank_domain=[0,4], required_observed_dtype_domain=[0,1,2,3],
        required_observed_graph_operations=[0,3,44], required_observed_public_counts=[0,1],
        required_maximum_Tensor_and_Saved_byte_offset=1073741824,
        all_original_numerical_Owner_and_resource_assertions_still_required=True,
        native_executed=False, runtime_qualification_transferred=False)
    return restored, proof


def verify_observed_domain(snapshot):
    """Additional bounded-source applicability after the original full Owner read."""
    need(isinstance(snapshot,dict) and isinstance(snapshot.get("nodes"),dict), "complete captured Owner")
    empty_owner = snapshot.get("length") == 0
    if empty_owner:
        need(snapshot.get("pointer") == 0 and snapshot.get("full_sha256") == hashlib.sha256(b"").hexdigest()
             and snapshot.get("tables") == {} and snapshot["nodes"] == {}
             and snapshot.get("header") == dict(epoch=0,incarnation=0,keep=0,next=1,pool=0,resize_epoch=0,slots=0)
             and snapshot.get("sum_plan_raw_hex") == "", "exact original zero-length initial Owner")
    operations, dtypes, ranks, public = set(), set(), set(), set()
    live = 0
    for node in snapshot["nodes"].values():
        need(isinstance(node,(list,tuple)) and len(node) == 84, "all original84 descriptor words")
        if not node[38]:
            continue
        live += 1
        need(0 <= node[0] <= 4 and node[72] in (0,1,2,3) and node[5] in (0,3,44)
             and node[25] in (0,1), "actual finite Sum rank/dtype/graph/public-count source domain")
        operations.add(node[5]);dtypes.add(node[72]);ranks.add(node[0]);public.add(node[25])
    maximum_offset = 0
    if not empty_owner:
        for kind in ("1","4"):
            for row in snapshot["tables"][kind]:
                if row[1]:
                    need(0 <= row[4] <= 1073741824, "original inline Tensor/Saved byte-offset domain")
                    maximum_offset = max(maximum_offset,row[4])
        for row in snapshot["tables"]["6"]:
            if row[1]:
                need(row[4] in (0,1,2,3), "no new rankN geometry Hold in original Sum corpus")
    return dict(empty_owner=empty_owner,live_nodes=live,graph_operations=sorted(operations),dtypes=sorted(dtypes),
        ranks=sorted(ranks),public_counts=sorted(public),maximum_byte_offset=maximum_offset,
        original_full_owner_read_retained=True,original_snapshot_mutated=False)
