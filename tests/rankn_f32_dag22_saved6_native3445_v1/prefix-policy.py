"""Exact two-case Saved6 error-prefix observation contract.

This module only reads actual complete Owner snapshots and observations.
It does not execute HIA, call Torch, change Owner bytes, or erase gradients.
"""
import hashlib
import json

SOURCE = {"bytes":11342766,"sha256":"79ff500283b3ef68021f6a0b2839f809e7c875a5efcae0fd4f4cc8cc286f6932"}
FIELDS = ("dtype", "element_size", "shape", "strides", "numel", "storage_bytes",
          "storage_offset_elements", "version", "requires_grad", "is_leaf", "is_view",
          "logical_bytes", "logical_bytes_hex", "storage_bytes_hex")
POLICIES = json.loads(r'''{"13":{"case_index":13,"recipe_identity":{"bytes":1443,"sha256":"eaf43a602803a17ac2ecfe84eefce522fbf3ddbc3f1eb21463fb871abf7d6fce"},"name":"f32-inner-Saved-Version-mutation-audited-Saved6-prefix-commit","policy":"audited-Saved6-prefix-leaf-commit","event_label":"backward-first-retained","event_ordinal":0,"expected_status":6,"opcode":57,"retain":1,"bound_leaf":"c","unbound_leaves":["a","b"],"expected_tensor":{"dtype":"torch.float32","element_size":4,"shape":[1,1,1,2,2],"strides":[4,4,4,2,1],"numel":4,"storage_bytes":16,"storage_offset_elements":0,"version":0,"requires_grad":false,"is_leaf":true,"is_view":false,"logical_bytes":16,"logical_bytes_hex":"0000f0bd0000a03d0000dabe0000183f","storage_bytes_hex":"0000f0bd0000a03d0000dabe0000183f"},"independent_math":{"rows":2,"cols":2,"values":[-0.1171875,0.078125,-0.42578125,0.59375],"logical_hex":"0000f0bd0000a03d0000dabe0000183f","exact_dyadics":[{"numerator":"-15","power2":-7,"significand_bits":4},{"numerator":"5","power2":-6,"significand_bits":3},{"numerator":"-109","power2":-8,"significand_bits":7},{"numerator":"19","power2":-5,"significand_bits":5}]}},"21":{"case_index":21,"recipe_identity":{"bytes":1709,"sha256":"6d107a0e5f5ae8c93099c660a51436f3f989904bcfc5a409819c495939d4df14"},"name":"f32-three-matmul-deep-Saved-Version-mutation-audited-Saved6-prefix-commit","policy":"audited-Saved6-prefix-leaf-commit","event_label":"backward-first-retained","event_ordinal":1,"expected_status":6,"opcode":57,"retain":1,"bound_leaf":"c","unbound_leaves":["a","b"],"expected_tensor":{"dtype":"torch.float32","element_size":4,"shape":[1,1,1,2,2],"strides":[4,4,4,2,1],"numel":4,"storage_bytes":16,"storage_offset_elements":0,"version":0,"requires_grad":false,"is_leaf":true,"is_view":false,"logical_bytes":16,"logical_bytes_hex":"008010bf0000603e008080be006003c0","storage_bytes_hex":"008010bf0000603e008080be006003c0"},"independent_math":{"rows":2,"cols":2,"values":[-0.564453125,0.21875,-0.2509765625,-2.052734375],"logical_hex":"008010bf0000603e008080be006003c0","exact_dyadics":[{"numerator":"-289","power2":-9,"significand_bits":9},{"numerator":"7","power2":-5,"significand_bits":3},{"numerator":"-257","power2":-10,"significand_bits":9},{"numerator":"-1051","power2":-9,"significand_bits":11}]}}}''')


def need(ok, message):
    if not ok:
        raise AssertionError("Saved6 prefix contract: " + message)


def identity(raw):
    need(type(raw) is bytes, "complete immutable bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def selected(item):
    index = item["plan"]["index"]
    if str(index) not in POLICIES:
        need("saved6_prefix_contract" not in item, "no implicit compatibility policy for any other case")
        return None
    expected = POLICIES[str(index)]
    need(item["saved6_prefix_contract"] == expected
         and identity(canonical(item["recipe"])) == expected["recipe_identity"]
         and item["recipe"]["name"] == expected["name"]
         and item["recipe"]["no_gradient_committed_on_refusal"] is False
         and item["recipe"]["backward_expected_error"] == 6,
         "complete separately named recipe and one explicit new error contract")
    need(item["recipe"]["inputs"]["c"]["shape"] == expected["expected_tensor"]["shape"]
         and expected["independent_math"]["logical_hex"] == expected["expected_tensor"]["logical_bytes_hex"],
         "independent exact dyadic prefix and entire target shape")
    return expected


def request(commands, label, policy):
    need(type(policy) is dict and str(policy.get("case_index")) in POLICIES
         and policy == POLICIES[str(policy["case_index"])]
         and label == policy["event_label"], "one exact named Saved6 event")
    need(len(commands) == 1 and len(commands[0]) == 4,
         "one ordinary57 command with no hidden command suffix")
    opcode, root, seed, retain = commands[0]
    need(opcode == 57 and retain == 1 and type(root) is int and type(seed) is int
         and 0 < root < 1 << 64 and 0 < seed < 1 << 64 and root != seed,
         "literal nonzero public handles and retain1 only")


def snapshot(raw, handles, item, memory_type):
    policy = selected(item)
    need(policy is not None, "only two fixed source-derived prefix cases")
    memory = memory_type(raw)
    need(memory.q(0) == memory.q(80) == memory.q(96) == memory.q(104) == 0
         and memory.q(3968) == memory.q(3976) == 0 and memory.q(4088) & 255 == 0,
         "clean committed semantic header, alias, scratch and GC queue")
    expected_roles = list(item["recipe"]["inputs"]) + ["seed"]
    expected_roles += [row["name"] for row in item["recipe"]["operations"]]
    if "wrong_seed" in item["recipe"]:
        expected_roles += ["wrong-seed"]
    need(set(handles) == set(expected_roles) and len(set(handles.values())) == len(handles),
         "every original public role and no aliases supplied to the reader")
    tensors = {name: memory.capture(handles[name])["complete"] for name in expected_roles}
    need(all(int(value["complete_descriptor_words"][52]) == 0
             for value in tensors.values()), "all original public graph marks cleared")
    saved = {}
    for operation in item["recipe"]["operations"]:
        name = operation["name"]
        d = list(map(int, tensors[name]["complete_descriptor_words"]))
        need(d[5] == 25 and d[41] == 0 and d[20] == d[32] == 0
             and d[35] != 0 and d[36] != 0,
             "original high-rank op25 graph remains retained without legacy work")
        saved[name] = {}
        for side, token in (("a", d[35]), ("b", d[36])):
            saved_row = memory.row(5, token)
            version_row = memory.row(3, saved_row[3])
            saved[name][side] = dict(token=str(token), complete_Saved_row=list(map(str, saved_row)),
                                     complete_Version_row=list(map(str, version_row)),
                                     current_version=str(version_row[2]),
                                     expected_version=str(saved_row[4]),
                                     fresh=version_row[2] == saved_row[4])
    live_nodes = {}
    for node in range(1, memory.q(8)):
        d = memory.node(node)
        if d[38]:
            need(d[52] == 0 and d[20] == d[32] == 0,
                 "no live descriptor retains traversal marks or legacy work")
            live_nodes[str(node)] = list(map(str, d))
    tables = {}
    base = 139264
    for kind in range(1, 9):
        live = {}
        for slot in range(1, memory.slots + 1):
            row = memory.words(base + 128 + ((kind - 1) * memory.slots + slot - 1) * 64, 8)
            need(row[1] in (0, 1), "complete live-row domain")
            if row[1]:
                need(0 < row[0] <= 0xffffffff, "complete live generation")
                token = row[0] << 32 | kind << 24 | slot
                live[str(token)] = list(map(str, row))
        tables[str(kind)] = live
    bindings = {}
    for name, literal in item["recipe"]["inputs"].items():
        if literal["requires"]:
            d = list(map(int, tensors[name]["complete_descriptor_words"]))
            need(d[5] == 0 and d[4] == 1 and d[6] == 0,
                 "owning required high-rank input with no legacy gradient slot")
            bindings[name] = dict(node=str(d[48]), incarnation=str(d[49]), flag=str(d[45]))
    return dict(schema="heptatorch.saved6-prefix.actual-boundary.v1", owner=identity(raw),
                original_role_tensors=tensors, complete_graph_Saved=saved,
                complete_required_leaf_bindings=bindings,
                complete_live_nodes=live_nodes, complete_eight_live_tables=tables,
                slot_capacity=memory.slots, pool_capacity=memory.pool,
                all_live_marks_and_legacy_work_zero=True)


def transition(before, after, policy):
    need(before["schema"] == after["schema"] == "heptatorch.saved6-prefix.actual-boundary.v1"
         and before["owner"] != after["owner"], "actual changed complete committed Owner")
    need(list(before["complete_required_leaf_bindings"]) == list(after["complete_required_leaf_bindings"])
         == ["a", "b", "c"], "all three required leaves in original order")
    empty = dict(node="0", incarnation="0", flag="0")
    need(all(v == empty for v in before["complete_required_leaf_bindings"].values()),
         "all original bindings genuinely empty before the selected first backward")
    need(after["complete_required_leaf_bindings"]["a"] == after["complete_required_leaf_bindings"]["b"] == empty,
         "both ancestors retain complete empty bindings after the real error")
    binding = after["complete_required_leaf_bindings"]["c"]
    node = binding["node"]
    need(binding["flag"] == "1" and node != "0" and binding["incarnation"] != "0",
         "exact current high-rank c gradient binding")
    before_nodes, after_nodes = before["complete_live_nodes"], after["complete_live_nodes"]
    need(set(after_nodes) - set(before_nodes) == {node} and set(before_nodes) <= set(after_nodes),
         "one new live bound gradient and no hidden live intermediate")
    g = list(map(int, after_nodes[node]))
    need(str(g[40]) == binding["incarnation"] and g[5] == g[4] == 0
         and g[25] == 0 and g[26] == g[50] == 1 and g[45] == g[48] == g[49] == 0,
         "unpublished privately bound owning gradient, exact one binding, no history")
    cnode = after["original_role_tensors"]["c"]["node"]
    for key, old in before_nodes.items():
        want = list(old)
        if key == cnode:
            need(want[45] == want[48] == want[49] == "0", "original empty c binding")
            want[45], want[48], want[49] = "1", node, binding["incarnation"]
        need(after_nodes[key] == want, "all original descriptor words and exact three c binding writes")
    for name, old in before["original_role_tensors"].items():
        now = after["original_role_tensors"][name]
        for field in old:
            if field == "complete_descriptor_words":
                continue
            need(now[field] == old[field], "entire original Tensor/Storage/Version/geometry/data unchanged")
    need(after["complete_graph_Saved"] == before["complete_graph_Saved"],
         "retain1 preserves every original Saved row, expected Version and live Version row")
    need(before["complete_graph_Saved"]["m"]["a"]["fresh"] is False
         and all(value["fresh"] for name, row in before["complete_graph_Saved"].items()
                 for side, value in row.items() if (name, side) != ("m", "a")),
         "the actual stale inner Saved and fresh outer roots remain explicit")
    old_tables, new_tables = before["complete_eight_live_tables"], after["complete_eight_live_tables"]
    for kind, rows in old_tables.items():
        for token, row in rows.items():
            need(new_tables[kind].get(token) == row, "every pre-existing live object row unchanged")
    need(new_tables["5"] == old_tables["5"], "no Saved object created, released, or rewritten")
    geometry_hold = str(g[13])
    need(g[0] > 4 and set(new_tables["6"]) - set(old_tables["6"]) == {geometry_hold}
         and set(old_tables["6"]) <= set(new_tables["6"]), "only the bound gradient geometry Hold remains new")
    hold = list(map(int, new_tables["6"][geometry_hold]))
    need(hold[3:] == [1, 4, int(node), g[40], 64 + 16 * g[0]],
         "exact retained geometry Hold, no heap/work reservation survives")
    return dict(policy=policy["policy"], before=before, after=after,
                actual_partial_gradient_node=node, all_original_Saved_retained=True,
                all_original_inputs_and_complete_object_rows_preserved=True,
                one_new_live_gradient_only=True, work_Holds_released=True)


def gradient(observed, policy):
    need({key: observed[key] for key in FIELDS} == policy["expected_tensor"]
         and observed["grad_fn"] is None,
         "every original14 field and independent exact c derivative")
    return {key: observed[key] for key in FIELDS}


def cleared(before, after, held, policy):
    empty = dict(node="0", incarnation="0", flag="0")
    need(all(value == empty for value in after["complete_required_leaf_bindings"].values()),
         "all three bindings cleared through the original public92/91 path")
    need(after["original_role_tensors"] == before["original_role_tensors"]
         and after["complete_graph_Saved"] == before["complete_graph_Saved"],
         "all original descriptors, Tensor/Storage/Version/geometry and Saved fully restored")
    need(held["complete_descriptor_words"][25] == "1"
         and held["complete_descriptor_words"][26] == held["complete_descriptor_words"][50] == "0",
         "held complete public gradient has zero private and graph bindings")
    return dict(all_required_bindings_empty=True, original_inputs_and_Saved_exact=True,
                actual_held_gradient_handle=held["handle"], independent_math=policy["independent_math"])
