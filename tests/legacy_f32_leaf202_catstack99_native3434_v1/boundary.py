"""Read-only complete Owner census for the fixed ordinary99 cat/stack profile.

The original Memory class and its public-handle guard remain unchanged.
capture_owned reads the independently owned private gradient before public91
publishes it. No method writes Owner memory or invokes HIA/native code.
"""
import hashlib
import math
import struct

BASE = 139264
TAG = 1 << 63


def need(ok, message):
    if not ok:
        raise AssertionError("normal cat/stack boundary: " + message)


def identity(raw):
    need(type(raw) is bytes, "complete immutable actual Owner bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def public_count(word):
    need(type(word) is int and 0 <= word < 1 << 64, "whole packed original public count")
    if word in (0, 1):
        return word
    low = word & 0xffffffff
    need(word >> 32 == 1 and low >= 2, "canonical original public count")
    return low


def capture_owned(memory, token):
    """Same whole inline fields as original capture, also for an unpublished private gradient."""
    tensor = memory.row(1, token)
    node = tensor[6]
    d = memory.node(node)
    rank, dtype = d[0], d[72]
    need(dtype == 0 and 0 <= rank <= 4 and d[24] == token
         and d[30] == d[38] == 1 and d[40] > 0, "full live owning inline F32 descriptor")
    sw, physical = memory.storage(d[27])
    vw = memory.row(3, d[28])
    need(d[29] % 4 == 0 and len(physical) % 4 == 0 and vw[3] > 0,
         "aligned complete physical bytes and live Version")
    need(tensor[2:] == [d[27], d[28], d[29], max(0, sw[3] - d[29]), node, 0]
         and d[2] == TAG + sw[2] + d[29], "all Tensor and logical pointer fields bound to Storage")
    shape, strides = d[12:12 + rank], d[16:16 + rank]
    count = math.prod(shape)
    need(count == d[1] and 0 <= count <= 10000, "entire original finite materialization domain")
    logical = bytearray(count * 4)
    for index in range(count):
        remaining, at = index, d[29]
        for axis in range(rank - 1, -1, -1):
            need(shape[axis] > 0, "nonempty indexed axis")
            at += remaining % shape[axis] * strides[axis] * 4
            remaining //= shape[axis]
        need(remaining == 0 and 0 <= at <= len(physical) - 4, "entire strided read extent")
        logical[index * 4:(index + 1) * 4] = physical[at:at + 4]
    need(d[51] == d[83] == 0, "these ordinary tensors are owning, not views")
    query = [1, dtype, rank, d[1], d[29] // 4, sw[3] // 4, d[27], d[28], vw[2],
             d[4], d[51], 0, 0, 0, *shape, *strides]
    result = dict(handle=str(token), node=str(node), complete_descriptor_words=list(map(str, d)),
                  complete_tensor_row=list(map(str, tensor)), complete_storage_row=list(map(str, sw)),
                  complete_Version_row=list(map(str, vw)), rank=rank, dtype=dtype, width=4,
                  numel=str(count), shape=shape, strides=strides, offset_bytes=str(d[29]),
                  requires_grad=str(d[4]), physical_hex=physical.hex(), logical_hex=bytes(logical).hex(),
                  geometry=None, complete_expected_public_query=list(map(str, query)))
    if public_count(d[25]) == 1:
        need(result == memory.capture(token)["complete"],
             "all complete public tensor fields equal the unchanged original Memory capture")
    return result


def content(capture):
    storage, version = list(capture["complete_storage_row"]), list(capture["complete_Version_row"])
    storage[5] = version[3] = "INDEPENDENT_ALL_LIVE_ROW_REFERENCE_CENSUS"
    return dict(dtype=capture["dtype"], shape=capture["shape"], strides=capture["strides"],
                offset_bytes=capture["offset_bytes"], requires_grad=capture["requires_grad"],
                complete_tensor_row=capture["complete_tensor_row"], complete_storage_row=storage,
                complete_Version_row=version, physical_hex=capture["physical_hex"],
                logical_hex=capture["logical_hex"])


def observe(raw, boundary, tokens, live_roles, baselines, table_baselines,
            gradient_baselines, work_baselines, plan, memory_type):
    before = identity(raw)
    memory = memory_type(raw)
    q, slots, pool, base, end = memory.q, memory.slots, memory.pool, memory.start, memory.q(8)
    need(0 < end <= 65536, "whole original descriptor population")

    def row(kind, token, live=True):
        token = int(token)
        slot = token & 0xffffff
        need(token >> 24 & 255 == kind and 1 <= slot <= slots, "whole typed row and bounded slot")
        at = BASE + 128 + ((kind - 1) * slots + slot - 1) * 64
        value = memory.words(at, 8)
        current = value[0] == token >> 32 and value[1] == 1
        if live:
            need(current, "exact live row generation")
        return dict(token=str(token), offset=at, complete_words=list(map(str, value)),
                    original_generation_still_live=current)

    def descriptor(node):
        node = int(node)
        value = memory.node(node)
        page = q(4096 + 8 * (node >> 8))
        at = base + (page & (TAG - 1)) + 672 * (node & 255)
        return dict(node=str(node), offset=at, words=value)

    def storage(token):
        record = row(2, token)
        value = list(map(int, record["complete_words"]))
        at = base + value[2]
        need(value[3] <= value[4] and value[5] > 0 and value[7] == 0
             and base <= at <= len(raw) - value[4], "whole original Storage extent")
        return dict(**record, physical_offset=at, complete_bytes_hex=raw[at:at + value[3]].hex())

    census, descriptors = {}, []
    for kind in range(1, 9):
        live = []
        for slot in range(1, slots + 1):
            at = BASE + 128 + ((kind - 1) * slots + slot - 1) * 64
            value = memory.words(at, 8)
            need(value[1] in (0, 1), "every original table liveness domain")
            if value[1]:
                need(0 < value[0] <= 0xffffffff, "every live generation domain")
                token = (value[0] << 32) | (kind << 24) | slot
                live.append(dict(slot=slot, token=str(token), offset=at, complete_words=list(map(str, value))))
        census[str(kind)] = live
    for node in range(1, end):
        record = descriptor(node)
        d = record["words"]
        need(d[38] in (0, 1) and d[52] == 0, "all descriptor liveness and restored audit markers")
        descriptors.append(dict(node=str(node), offset=record["offset"], complete_words=list(map(str, d))))
    live_rows = {kind: {record["token"]: record for record in rows} for kind, rows in census.items()}
    conservation = dict(all_live_Tensor_captures={}, Storage_referrers={}, Version_referrers={})

    def add_reference(key, token, referrer):
        conservation[key].setdefault(str(token), []).append(referrer)

    for kind in (4, 5, 7, 8):
        need(census[str(kind)] == [], "fixed normal fixture has no other Saved/lease/RNG/optimizer owners")
    for record in descriptors:
        d = list(map(int, record["complete_words"]))
        if d[38] != 1:
            continue
        token = str(d[24])
        tensor = live_rows["1"].get(token)
        need(tensor is not None and tensor["complete_words"][6] == record["node"],
             "all live descriptors reverse-bound to complete Tensor rows")
        captured = capture_owned(memory, int(token))
        need(captured["node"] == record["node"]
             and captured["complete_descriptor_words"] == record["complete_words"]
             and token not in conservation["all_live_Tensor_captures"],
             "one full descriptor per complete actual Tensor")
        conservation["all_live_Tensor_captures"][token] = captured
        add_reference("Storage_referrers", d[27], dict(kind=1, token=token, node=record["node"], offset_bytes=str(d[29])))
        add_reference("Version_referrers", d[28], dict(kind=1, token=token, node=record["node"]))
    need(set(conservation["all_live_Tensor_captures"]) == set(live_rows["1"]),
         "all live Tensor rows have exactly one complete descriptor")
    for hold in census["6"]:
        hw = list(map(int, hold["complete_words"]))
        need(hw[3] <= 1 and hw[4] <= 3 and (hw[3] != 1 or hw[4] == 0)
             and hw[5:] == [0, 0, 0], "all original ordinary Hold role words")
        row(2, hw[2])
        add_reference("Storage_referrers", hw[2], dict(kind=6, token=hold["token"]))
    need(set(conservation["Storage_referrers"]) == set(live_rows["2"])
         and set(conservation["Version_referrers"]) == set(live_rows["3"]),
         "every live Storage/Version row reverse-accounted by all actual owners")
    for token, refs in conservation["Storage_referrers"].items():
        sw = list(map(int, live_rows["2"][token]["complete_words"]))
        need(sw[5] == len(refs) and sw[6] == 1 and sw[7] == 0,
             "whole Storage reference/owner counts from independent all-row census")
        storage(token)
    for token, refs in conservation["Version_referrers"].items():
        vw = list(map(int, live_rows["3"][token]["complete_words"]))
        need(vw[3] == len(refs) and vw[4:] == [0, 0, 0, 0],
             "whole Version reference counts and metadata from independent all-row census")

    tensors, tables, bindings, retired, work_records = {}, {}, {}, {}, {}
    requirements = boundary["requirements"]
    for role in live_roles:
        captured = capture_owned(memory, tokens[role])
        d = list(map(int, captured["complete_descriptor_words"]))
        need(captured["dtype"] == 0 and captured["rank"] <= 4 and public_count(d[25]) == 1
             and captured["complete_tensor_row"][7] == "0",
             "normal public inline F32 owning tensor with exactly one public reference")
        need(d[35:38] == [0, 0, 0], "no ordinary Saved rows for this exact cat/stack fixture")
        tensors[role] = captured
        if role in baselines:
            need(content(captured) == content(baselines[role]),
                 "whole Tensor/Storage/Version/data unchanged with independently conserved references: " + role)

    completed = [event for event in plan["events"]
                 if event["index"] <= boundary["after_event"] and event.get("ordinary_original57")]
    for role in ("a", "b", "cat", "stack"):
        if role not in tensors:
            continue
        captured = tensors[role]
        d = list(map(int, captured["complete_descriptor_words"]))
        first = baselines.get(role)
        need(first is not None and first["node"] == captured["node"],
             "original complete public creation capture for work ownership")
        visited_epoch = len(completed) if role in ("a", "b") else next(
            (index + 1 for index, event in enumerate(completed) if event["words"][1] == "$" + "{" + role + "}"), 0)
        saved = work_baselines.get(role)
        if visited_epoch == 0:
            need(d[20] == int(first["complete_descriptor_words"][20])
                 and d[32] == int(first["complete_descriptor_words"][32])
                 and d[20] > 0 and d[32] > 0 and d[21] == 0,
                 "unvisited original work allocation and traversal epoch remain exact")
            hold = row(6, d[32])
            hw = list(map(int, hold["complete_words"]))
            current_storage = storage(hw[2])
            sw = list(map(int, current_storage["complete_words"]))
            need(hw[3:] == [1, 0, 0, 0, 0] and d[20] == TAG + sw[2] and sw[3] == d[1] * 4,
                 "complete original work Hold/Storage span")
            original = dict(role=role, node=captured["node"], incarnation=captured["complete_descriptor_words"][40],
                            pointer=str(d[20]), hold_token=str(d[32]), complete_Hold=hold,
                            storage_token=str(hw[2]), complete_Storage=current_storage)
            if saved is not None:
                need(saved == original, "every byte and generation of unvisited work remains unchanged")
            work_records[role] = dict(visited_epoch="0", original_baseline=original,
                                     current_work_pointer=str(d[20]), current_work_hold=str(d[32]), original_hold_retired=False)
        else:
            need(saved is not None and saved["node"] == captured["node"]
                 and saved["incarnation"] == captured["complete_descriptor_words"][40],
                 "complete earlier unvisited work witness")
            need(d[21] == visited_epoch and all(d[index] == 0 for index in (20, 32, 60, 67, 68, 69, 70, 71)),
                 "visited ordinary57 epoch and every incoming-drop-cache field")
            hold = row(6, saved["hold_token"], False)
            current_storage_row = row(2, saved["storage_token"], False)
            need(hold["original_generation_still_live"] is False, "original visited work Hold retired")
            live_storage, referrers = None, []
            if current_storage_row["original_generation_still_live"]:
                live_storage = storage(saved["storage_token"])
                referrers = conservation["Storage_referrers"].get(saved["storage_token"], [])
                need(referrers and all(ref["kind"] == 1 for ref in referrers),
                     "retired work Storage survives only through fully conserved live Tensor references")
                for index in range(8):
                    if index != 5:
                        need(live_storage["complete_words"][index] == saved["complete_Storage"]["complete_words"][index],
                             "complete adopted work Storage metadata except independently counted references")
                for ref in referrers:
                    tensor = conservation["all_live_Tensor_captures"].get(ref["token"])
                    need(tensor is not None and tensor["requires_grad"] == "0"
                         and tensor["complete_descriptor_words"][5] == "0",
                         "every adopted work Storage owner is a complete plain gradient Tensor")
            else:
                need(saved["storage_token"] not in conservation["Storage_referrers"],
                     "retired work Storage generation has no live referrer")
            work_records[role] = dict(visited_epoch=str(visited_epoch), original_baseline=saved,
                                     current_work_pointer="0", current_work_hold="0", original_hold_retired=True,
                                     current_original_Hold_row=hold, current_original_Storage_row=current_storage_row,
                                     complete_live_adopted_Storage=live_storage, complete_remaining_Storage_referrers=referrers)
    for role in ("a", "b"):
        if role not in tensors:
            continue
        captured = tensors[role]
        d = list(map(int, captured["complete_descriptor_words"]))
        prior = baselines.get(role)
        need(d[5] == 0 and d[4] == 1 and d[8] == int(captured["node"]) and d[50] == 0,
             "original required owning leaf family")
        if prior is not None:
            for index in range(84):
                if index not in (11, 20, 21, 26, 32, 45, 48, 49):
                    need(captured["complete_descriptor_words"][index] == prior["complete_descriptor_words"][index],
                         "complete stable leaf descriptor field: " + role + ":" + str(index))
        if "input_private_parent_refs" in requirements:
            need(d[26] == requirements["input_private_parent_refs"][role], "per-occurrence private parent references")
        if "input_captured_leaf_edges" in requirements:
            need(d[11] == requirements["input_captured_leaf_edges"][role], "per-occurrence captured required-leaf edges")
        epoch = requirements.get("input_epoch")
        if epoch == 0:
            need(d[21] == 0, "initial leaf traversal epoch")
        if isinstance(epoch, dict) and epoch.get("positive") or requirements.get("input_epoch_still_positive"):
            need(0 < d[21] <= q(24), "normal traversal epoch within the complete original global epoch")
        if isinstance(epoch, dict) and epoch.get("increments_per_original_backward") == 1:
            need(d[21] == (1 if boundary["label"].endswith(":cat") else 2), "each distinct backward advances epoch once")
        if requirements.get("input_binding") == "absent":
            need(d[45] == d[48] == d[49] == 0, "all three gradient binding fields cleared")
        if requirements.get("input_binding") == "active":
            need(d[45] == 1 and d[48] > 0 and d[49] > 0, "all three active gradient binding fields")
            gradient = descriptor(d[48])
            gd = gradient["words"]
            gs, gv = storage(gd[27]), row(3, gd[28])
            need(gd[38] == gd[30] == 1 and gd[40] == d[49] and gd[4] == gd[5] == gd[72] == 0,
                 "entire gradient binding node/incarnation/type")
            need(gd[50] == gd[26] == 1 and gd[0] == 1 and gd[1] == gd[12] == 2 and gd[16] == 1,
                 "one private gradient reference and complete original gradient geometry")
            sw = list(map(int, gs["complete_words"]))
            gc = conservation["all_live_Tensor_captures"].get(str(gd[24]))
            need(gc is not None and gc["node"] == str(d[48]) and gc["complete_descriptor_words"] == list(map(str, gd)),
                 "all gradient descriptor words match independent whole Tensor capture")
            need(gd[2] == TAG + sw[2] + gd[29] and gd[29] % 4 == 0
                 and gd[29] + 8 <= sw[3] and gv["complete_words"][3] != "0", "complete gradient Storage slice/Version binding")
            phase = "cat" if boundary["label"].endswith(":cat") else "stack"
            expected = plan["reference"]["gradients"][phase][role]
            need(gc["logical_hex"] == expected["logical_hex"] and gc["physical_hex"] == gs["complete_bytes_hex"],
                 "all actual active gradient logical bits and complete shared Storage")
            count = public_count(gd[25])
            tensor_row = None if gd[24] == 0 else row(1, gd[24])
            need(count <= 1 and (count == 0 or tensor_row is not None), "canonical optional gradient publication")
            bindings[role] = dict(owner_node=captured["node"], owner_incarnation=captured["complete_descriptor_words"][40],
                                  gradient_node=str(d[48]), gradient_incarnation=str(d[49]),
                                  complete_gradient_descriptor_words=list(map(str, gd)),
                                  complete_gradient_Storage=gs, complete_gradient_Version=gv,
                                  complete_gradient_Tensor=tensor_row, complete_gradient_capture=gc,
                                  public_count=str(count), expected_complete_logical_hex=expected["logical_hex"])

    for name in (role for role in ("cat", "stack") if role in live_roles):
        captured = tensors[name]
        d = list(map(int, captured["complete_descriptor_words"]))
        operation = 37 if name == "cat" else 38
        need(d[5] == operation and d[4] == 1 and d[22] == 0 and d[23] > 0 and d[33] > 0,
             "complete original cat/stack descriptor and parent table")
        hold = row(6, d[33])
        hw = list(map(int, hold["complete_words"]))
        current_storage = storage(hw[2])
        sw = list(map(int, current_storage["complete_words"]))
        need(hw[3:] == [1, 0, 0, 0, 0] and sw[3] == 56 and sw[5] == sw[6] == 1 and d[23] == TAG + sw[2],
             "entire exact parent-table private Hold/Storage span")
        actual = memory.words(current_storage["physical_offset"], 7)
        expected = [3, int(tensors["a"]["node"]), 1, int(tensors["b"]["node"]), 1, int(tensors["a"]["node"]), 1]
        need(actual == expected, "all seven table words including each duplicate parent and edge flag")
        value = dict(root_node=captured["node"], root_handle=captured["handle"],
                     root_incarnation=captured["complete_descriptor_words"][40], internal_operation=str(operation),
                     logical_pointer=str(d[23]), hold_token=str(d[33]), complete_Hold=hold,
                     storage_token=str(hw[2]), complete_Storage=current_storage, complete_table_words=list(map(str, actual)))
        if name in table_baselines:
            need(value == table_baselines[name], "entire live parent table allocation, generation and bytes unchanged")
        tables[name] = value
        need(all(str(hw[2]) != tensor["complete_descriptor_words"][27] for tensor in tensors.values()),
             "table Storage independent of every public data Storage")
    if "cat" in tables and "stack" in tables:
        need(tables["cat"]["hold_token"] != tables["stack"]["hold_token"]
             and tables["cat"]["storage_token"] != tables["stack"]["storage_token"], "distinct two complete table allocations")
    for role in requirements.get("retired_table_roles", []):
        old = table_baselines[role]
        hold, current_storage = row(6, old["hold_token"], False), row(2, old["storage_token"], False)
        root = descriptor(old["root_node"])
        need(hold["original_generation_still_live"] is False and current_storage["original_generation_still_live"] is False
             and root["words"][38] == 0, "table Hold/Storage generations and owning descriptor retired")
        retired[role] = dict(original=old, current_Hold_row=hold, current_Storage_row=current_storage,
                             current_root_descriptor_words=list(map(str, root["words"])))
    for role, prior in gradient_baselines.items():
        if role not in tensors:
            continue
        current = tensors[role]
        d = list(map(int, current["complete_descriptor_words"]))
        need(content(current) == content(prior), "all held gradient values/layout/Storage/Version remain unchanged")
        for index in range(84):
            if index not in (26, 50):
                need(current["complete_descriptor_words"][index] == prior["complete_descriptor_words"][index],
                     "every stable held gradient descriptor field")
        cycle = "cat" if role.startswith("cat_") else "stack"
        name = "clear:" + cycle + ":" + role.rsplit("_", 1)[1]
        clear_event = [event for event in plan["events"] if event["label"] == name]
        need(len(clear_event) == 1, "one exact original clear event for every held gradient")
        if boundary["after_event"] >= clear_event[0]["index"]:
            need(d[26] == d[50] == 0, "cleared private reference with retained public reference")

    empty = None
    if requirements.get("original_empty_owner_predicate"):
        need(not live_roles, "all ten acquired public references released")
        empty = memory.empty()
        need(all(record["complete_words"][38] == "0" for record in descriptors), "no live descriptor remains")
    need(q(0) == 0 and identity(raw) == before, "complete readonly reader preserves every Owner byte and error")
    return dict(label=boundary["label"], after_event=boundary["after_event"], complete_state=before,
                requirements=requirements, slots=slots, pool=pool, descriptor_end=str(end), global_traversal_epoch=str(q(24)),
                tensors=tensors, table_records=tables, active_gradient_bindings=bindings, retired_table_records=retired,
                complete_eight_live_kind_tables=census, complete_descriptor_census=descriptors,
                complete_reference_conservation=conservation, complete_original_work_lifecycle=work_records,
                complete_original_empty_Owner=empty, HIA_VM_invoked_by_reader=False, Owner_modified_by_reader=False)
