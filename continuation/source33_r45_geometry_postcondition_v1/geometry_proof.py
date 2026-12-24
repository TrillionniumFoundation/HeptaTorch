"""Exact dtype0..3 HIA guard repair; no native qualification or guessed branches."""
import hashlib
import json
import re
import sys
import types

R45_ROOT = "r45_f64leafview_geometry"
R45_STRUCTURAL = "typed_autograd217_gradient_structure"
R45_GUARD_SHA256 = "573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6"
R45_MAX = (1 << 64) - 1


def r45_need(ok, message):
    if not ok:
        raise ValueError("r45 original-dtype source guard: " + message)


def r45_sha(raw):
    return hashlib.sha256(raw).hexdigest()


def r45_identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=r45_sha(raw))


R45_BEFORE = "fn r45_f64leafview_geometry(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(start_s:mutbuf,start_node:u64)\n  v1:u64 = call(start_s,start_node) {\"function\":\"typed_autograd217_gradient_structure\"}\n  v2:u64 = const() {\"value\":1}\n  v3:bool = compare.eq(v1,v2)\n  branch v3 inline(start_s,start_node) no()\nblock inline(inline_s:mutbuf,inline_node:u64)\n  v4:u64 = call(inline_s,inline_node) {\"function\":\"dptr\"}\n  v5:u64 = call(inline_s,v4) {\"function\":\"f64selection_low_state_word_r43_v1\"}\n  v6:u64 = const() {\"value\":576}\n  v7:u64 = int.add.wrap(v4,v6)\n  v8:u64 = call(inline_s,v7) {\"function\":\"f64selection_low_state_word_r43_v1\"}\n  v9:u64 = const() {\"value\":4}\n  v10:bool = compare.le(v5,v9)\n  v11:u64 = const() {\"value\":4}\n  v12:bool = compare.eq(v8,v11)\n  v13:u64 = const() {\"value\":64}\n  v14:u64 = int.add.wrap(v4,v13)\n  v15:u64 = call(inline_s,v14) {\"function\":\"f64selection_low_state_word_r43_v1\"}\n  leaf_owner_valid:u64 = call(inline_s,inline_node,v15) {\"function\":\"r45_f64leafview_owner\"}\n  leaf_owner_one:u64 = const() {\"value\":1}\n  v16:bool = compare.eq(leaf_owner_valid,leaf_owner_one)\n  v17:u64 = const() {\"value\":320}\n  v18:u64 = int.add.wrap(v4,v17)\n  v19:u64 = call(inline_s,v18) {\"function\":\"f64selection_low_state_word_r43_v1\"}\n  v20:u64 = const() {\"value\":0}\n  v21:bool = compare.gt(v19,v20)\n  v22:u64 = const() {\"value\":32}\n  v23:u64 = int.add.wrap(v4,v22)\n  v24:u64 = call(inline_s,v23) {\"function\":\"f64selection_low_state_word_r43_v1\"}\n  v25:u64 = const() {\"value\":1}\n  v26:bool = compare.le(v24,v25)\n  v27:u64 = const() {\"value\":224}\n  v28:u64 = int.add.wrap(v4,v27)\n  v29:u64 = call(inline_s,v28) {\"function\":\"f64selection_low_state_word_r43_v1\"}\n  v30:u64 = call(inline_s,v29) {\"function\":\"so_version_live\"}\n  v31:u64 = const() {\"value\":0}\n  v32:bool = compare.ne(v30,v31)\n  v33:bool = bool.and(v10,v12)\n  v34:bool = bool.and(v33,v16)\n  v35:bool = bool.and(v34,v21)\n  v36:bool = bool.and(v35,v26)\n  v37:bool = bool.and(v36,v32)\n  v38:u64 = const() {\"value\":1}\n  v39:u64 = const() {\"value\":0}\n  v40:u64 = select(v37,v38,v39)\n  ret(v40)\nblock no()\n  v41:u64 = const() {\"value\":0}\n  ret(v41)\nend\n".encode()
R45_AFTER = "fn r45_f64leafview_geometry(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(start_s:mutbuf,start_node:u64)\n  v1:u64 = call(start_s,start_node) {\"function\":\"typed_autograd217_gradient_structure\"}\n  v2:u64 = const() {\"value\":1}\n  v3:bool = compare.eq(v1,v2)\n  branch v3 inline(start_s,start_node) no()\nblock inline(guard_s:mutbuf,guard_node:u64)\n  guard_descriptor:u64 = call(guard_s,guard_node) {\"function\":\"dptr\"}\n  v5:u64 = call(guard_s,guard_descriptor) {\"function\":\"f64selection_low_state_word_r43_v1\"}\n  v6:u64 = const() {\"value\":576}\n  v7:u64 = int.add.wrap(guard_descriptor,v6)\n  v8:u64 = call(guard_s,v7) {\"function\":\"f64selection_low_state_word_r43_v1\"}\n  v9:u64 = const() {\"value\":4}\n  guard_rank_valid:bool = compare.le(v5,v9)\n  v11:u64 = const() {\"value\":4}\n  guard_f64:bool = compare.eq(v8,v11)\n  original_dtype:bool = compare.lt(v8,v11)\n  branch original_dtype no() owner_fields(guard_s,guard_node,guard_descriptor,guard_rank_valid,guard_f64)\nblock owner_fields(inline_s:mutbuf,inline_node:u64,v4:u64,v10:bool,v12:bool)\n  v13:u64 = const() {\"value\":64}\n  v14:u64 = int.add.wrap(v4,v13)\n  v15:u64 = call(inline_s,v14) {\"function\":\"f64selection_low_state_word_r43_v1\"}\n  leaf_owner_valid:u64 = call(inline_s,inline_node,v15) {\"function\":\"r45_f64leafview_owner\"}\n  leaf_owner_one:u64 = const() {\"value\":1}\n  v16:bool = compare.eq(leaf_owner_valid,leaf_owner_one)\n  v17:u64 = const() {\"value\":320}\n  v18:u64 = int.add.wrap(v4,v17)\n  v19:u64 = call(inline_s,v18) {\"function\":\"f64selection_low_state_word_r43_v1\"}\n  v20:u64 = const() {\"value\":0}\n  v21:bool = compare.gt(v19,v20)\n  v22:u64 = const() {\"value\":32}\n  v23:u64 = int.add.wrap(v4,v22)\n  v24:u64 = call(inline_s,v23) {\"function\":\"f64selection_low_state_word_r43_v1\"}\n  v25:u64 = const() {\"value\":1}\n  v26:bool = compare.le(v24,v25)\n  v27:u64 = const() {\"value\":224}\n  v28:u64 = int.add.wrap(v4,v27)\n  v29:u64 = call(inline_s,v28) {\"function\":\"f64selection_low_state_word_r43_v1\"}\n  v30:u64 = call(inline_s,v29) {\"function\":\"so_version_live\"}\n  v31:u64 = const() {\"value\":0}\n  v32:bool = compare.ne(v30,v31)\n  v33:bool = bool.and(v10,v12)\n  v34:bool = bool.and(v33,v16)\n  v35:bool = bool.and(v34,v21)\n  v36:bool = bool.and(v35,v26)\n  v37:bool = bool.and(v36,v32)\n  v38:u64 = const() {\"value\":1}\n  v39:u64 = const() {\"value\":0}\n  v40:u64 = select(v37,v38,v39)\n  ret(v40)\nblock no()\n  v41:u64 = const() {\"value\":0}\n  ret(v41)\nend\n".encode()
R45_LITERAL_BEFORE = "block inline(inline_s:mutbuf,inline_node:u64)\n  v4:u64 = call(inline_s,inline_node) {\"function\":\"dptr\"}\n  v5:u64 = call(inline_s,v4) {\"function\":\"f64selection_low_state_word_r43_v1\"}\n  v6:u64 = const() {\"value\":576}\n  v7:u64 = int.add.wrap(v4,v6)\n  v8:u64 = call(inline_s,v7) {\"function\":\"f64selection_low_state_word_r43_v1\"}\n  v9:u64 = const() {\"value\":4}\n  v10:bool = compare.le(v5,v9)\n  v11:u64 = const() {\"value\":4}\n  v12:bool = compare.eq(v8,v11)\n".encode()
R45_LITERAL_AFTER = "block inline(guard_s:mutbuf,guard_node:u64)\n  guard_descriptor:u64 = call(guard_s,guard_node) {\"function\":\"dptr\"}\n  v5:u64 = call(guard_s,guard_descriptor) {\"function\":\"f64selection_low_state_word_r43_v1\"}\n  v6:u64 = const() {\"value\":576}\n  v7:u64 = int.add.wrap(guard_descriptor,v6)\n  v8:u64 = call(guard_s,v7) {\"function\":\"f64selection_low_state_word_r43_v1\"}\n  v9:u64 = const() {\"value\":4}\n  guard_rank_valid:bool = compare.le(v5,v9)\n  v11:u64 = const() {\"value\":4}\n  guard_f64:bool = compare.eq(v8,v11)\n  original_dtype:bool = compare.lt(v8,v11)\n  branch original_dtype no() owner_fields(guard_s,guard_node,guard_descriptor,guard_rank_valid,guard_f64)\nblock owner_fields(inline_s:mutbuf,inline_node:u64,v4:u64,v10:bool,v12:bool)\n".encode()
R45_PINS = json.loads("{\"so_uget\":{\"blob_sha\":\"2b099dd85dce65ad2f654d2804c3411c760154a6\",\"bytes\":827,\"sha256\":\"41ea0dd28fa72487c072b7d43035518a434917acd03543ab613723c4903904cf\"},\"so_data_base\":{\"blob_sha\":\"2f1039e7bffc609ae05db5ab6e537a2cc15fd64e\",\"bytes\":227,\"sha256\":\"e01481f439eb4446995d12b0948145b7832d7ecaf870333bd5b50565761e57d5\"},\"object_address\":{\"blob_sha\":\"78f0481ef6d71fa8e6aca006f2ee580a89b949d7\",\"bytes\":607,\"sha256\":\"84dcf6bf58740d7859664891ed463c1024a46c75d13c1364d372eef319afd549\"},\"getw\":{\"blob_sha\":\"a1f5cee0e5c940cc92fcaa77ca2f68b29742a835\",\"bytes\":809,\"sha256\":\"ae8d61616fc02c7358714c3a2cb13e54fc36872f329ddd4fe59fe733799b6a3a\"},\"so_slot_at\":{\"blob_sha\":\"64a241a06cb2548cf45ae333898a7497a1884114\",\"bytes\":499,\"sha256\":\"87f3950735aec7163a2ea8f81ccba005ca67a2250989f46a6c32851d021d6bec\"},\"so_slot_lookup\":{\"blob_sha\":\"3effd552137043ae39177c1fc02ae15833a965bb\",\"bytes\":2260,\"sha256\":\"c46c6cfc8d96d5bf5a33f3504d8a60e4318b2150cc0ea55f11c8fa1e84930ab4\"},\"so_storage_live\":{\"blob_sha\":\"61630af62fbf0187b8777f53b4ecaf4e75e5958a\",\"bytes\":1257,\"sha256\":\"7db4e501d11f7bde8e2ba2b5960bb0c47365b48eaf35bb3781ab80feaac978d7\"},\"so_version_live\":{\"blob_sha\":\"dbcb5c670e02fd5f05d2b3ed0e6ecec8f69cd285\",\"bytes\":603,\"sha256\":\"ede6776f7f1bb7ae73a2b201133f348cdf6ea4bb1ee18a8a43a2fb38a84603ce\"},\"dptr\":{\"blob_sha\":\"5b91116e3d8f316fdb9748d6fde20d7e00e2c908\",\"bytes\":475,\"sha256\":\"627f829d54a0c64dd485990989efbcb37d34f56b23d6e6e819dd110f9c12f038\"},\"native_f32_empty_byte_offset_live\":{\"blob_sha\":\"5cc1d44163923221a2727d8051cedfa50f1c9843\",\"bytes\":5635,\"sha256\":\"3f5de7a57af37692818d870829bba67cb9c2a08ba0f8a3fea279cea250addc14\"},\"native_half_empty_byte_offset_live\":{\"blob_sha\":\"3a0e476dc6df1ff30571d9d29bfd0aa4600eef39\",\"bytes\":5721,\"sha256\":\"a5772300cb5d0b0b1540906fd01b324311298fcff765c0640742f59f948cdf57\"},\"native_float_empty_byte_offset_live\":{\"blob_sha\":\"4434df176979df5e87bad61bfb38064d693d5159\",\"bytes\":640,\"sha256\":\"32b0a3556a6721539054b74aa19cff6c4930d7c100c5531ef62d94e582f19296\"},\"so_f64_empty_offset_live\":{\"blob_sha\":\"2c0769e3cabae6fcd2639a676518ef29919995ae\",\"bytes\":36983,\"sha256\":\"50556feb19efcd57970ad416b339397f46de279dda382e9d674f0cebf87617cd\"},\"so_tensor_live\":{\"blob_sha\":\"2d3a97affd804ccdba621397393a77edb4197348\",\"bytes\":6543,\"sha256\":\"870008810c809a4039bca043f8f07e407109722daaedadd165caf808125ca83b\"},\"private_hold\":{\"blob_sha\":\"b70446b8da9fc2ca382b46a9a0b1642919f693ea\",\"bytes\":1603,\"sha256\":\"3f0c4adaf775e3b51ddcfc31612d47f3915b61e5ca7f103834f006fa5d63ed04\"},\"dtype_width\":{\"blob_sha\":\"1b6a774980a87b4b32ae43fcf9b3eaeaed65f933\",\"bytes\":1366,\"sha256\":\"6e531f5fedef3367946e08cdddfa243e92b9c31c10ed93caead1e3ca119359f5\"},\"rankn_shape_base\":{\"blob_sha\":\"4d14fc7608784d16c62d0227cd40053a64a7310a\",\"bytes\":893,\"sha256\":\"e26016cf778bfc6e538b4476abf491f2710970c2f129e6abd3112367112ad33c\"},\"rankn_stride_base\":{\"blob_sha\":\"8088a680a804a80ec0a50b10c662d20287340add\",\"bytes\":1005,\"sha256\":\"b553080fa95f022d6ae68fb7b254b6510b0899494ff5614940f9c49b97848fb2\"},\"u1555_rankn_geometry_count\":{\"blob_sha\":\"ac483affcf1fec2a6729ea855eaa1789f6fd47d9\",\"bytes\":6508,\"sha256\":\"09117eae07aaf3a55f96be4c66d553958f8b55f761ca53f7b2ff5ae819efbc34\"},\"typed_autograd217_gradient_structure\":{\"blob_sha\":\"b136724066f445cda6a01c651a28a02c014b4d7f\",\"bytes\":23060,\"sha256\":\"4e4533ae43ea12d00e7a89ad42af82ac4380e9cef17e41ec70aabcfca012a7dd\"},\"f64selection_low_state_word_r43_v1\":{\"blob_sha\":\"eb37a9a6015cdc86c88b6550c0a82a5d101ae7be\",\"bytes\":839,\"sha256\":\"7c9d238cac89c798e40bea33feeae20644e4be9ba68d295ab95a0554c7149b26\"}}")


def r45_readonly_closure(bodies,root,G):
    allowed={'const','call','compare.eq','compare.ne','compare.lt','compare.le',
             'compare.gt','compare.ge','bool.or','bool.and','bool.not','select',
             'int.add.wrap','int.sub.wrap','int.mul.wrap','bit.and','bit.or',
             'int.cast','int.div.checked','int.rem.checked','int.shl.checked',
             'int.shr.checked','buffer.load'}
    pending=[root];seen={};loads=[];calls={}
    while pending:
        name=pending.pop()
        if name in seen:continue
        r45_need(name in bodies,'every complete transitive callee supplied')
        actual,entry,blocks=G.parse(bodies[name]);r45_need(actual==name,'complete declaration')
        seen[name]=dict(bytes=len(bodies[name]),sha256=r45_sha(bodies[name]));calls[name]=[]
        for label,(_,lines)in blocks.items():
            for index,line in enumerate(lines):
                if G.EDGE.fullmatch(line)or re.fullmatch(r'  ret\([A-Za-z_][A-Za-z0-9_]*\)\n',line):
                    r45_need(index==len(lines)-1,'final terminator');continue
                match=G.ASSIGN.fullmatch(line);r45_need(match is not None,'every SSA instruction parsed')
                op=match[3];r45_need(op in allowed,'read-only operation: '+op)
                extra=json.loads(match[5])if match[5]else{}
                if op=='buffer.load':
                    r45_need(name in('getw','so_uget'),'only complete primitive loads memory')
                    loads.append(dict(function=name,block=label,instruction=line))
                if op=='call':
                    r45_need(set(extra)=={'function'},'one static callee')
                    callee=extra['function'];calls[name].append(callee);pending.append(callee)
    done=set()
    def acyclic(name,stack):
        r45_need(name not in stack,'acyclic transitive calls')
        if name in done:return
        for child in calls[name]:acyclic(child,stack+(name,))
        done.add(name)
    acyclic(root,())
    return dict(root=root,complete_function_count=len(seen),complete_functions=seen,
                all_instructions_parsed=True,only_memory_operation='buffer.load',
                no_state_error_write_allocation_or_tensor_kernel=True,
                acyclic_static_call_graph=True,primitive_loads=loads,
                actual_memory_trap_numeric_and_resource_observations_still_required=True)


def r45_verify_inputs(a, G):
    reader_call = b'{"function":"f64selection_low_state_word_r43_v1"}'
    normalized_after = R45_AFTER.replace(reader_call, b'{"function":"getw"}')
    normalized_before = R45_BEFORE.replace(reader_call, b'{"function":"getw"}')
    r45_need(a[R45_ROOT] in (R45_AFTER, normalized_after), "exact whole repaired geometry")
    selected_after = a[R45_ROOT]
    selected_before = R45_BEFORE if selected_after == R45_AFTER else normalized_before
    r45_need(R45_BEFORE.count(R45_LITERAL_BEFORE) == 1
             and R45_AFTER.count(R45_LITERAL_AFTER) == 1
             and R45_BEFORE.replace(R45_LITERAL_BEFORE, R45_LITERAL_AFTER) == R45_AFTER
             and R45_AFTER.replace(R45_LITERAL_AFTER, R45_LITERAL_BEFORE) == R45_BEFORE,
             "complete forward/reverse one-literal HIA derivation")
    for name, pin in R45_PINS.items():
        r45_need(name in a and r45_identity(a[name]) == pin, "whole fixed readonly body: " + name)
    alias = b"fn f64selection_low_state_word_r43_v1("
    r45_need(a["f64selection_low_state_word_r43_v1"].count(alias) == 1
             and a["f64selection_low_state_word_r43_v1"].replace(alias, b"fn getw(", 1) == a["getw"],
             "complete low-state primitive is exactly getw with only its declaration renamed")
    closures = {name: r45_readonly_closure(a, name, G)
                for name in (R45_STRUCTURAL, "dptr", "so_version_live")}
    r45_need(len(closures[R45_STRUCTURAL]["complete_functions"]) == 20,
             "complete current structural readonly closure")
    _, entry, blocks = G.parse(a[R45_STRUCTURAL])
    returns = []
    for label, (_, lines) in blocks.items():
        match = re.fullmatch(r"  ret\((\w+)\)\n", lines[-1])
        if match:
            literal = re.fullmatch(r"  " + re.escape(match[1]) + r':u64 = const\(\) \{"value":([01])\}\n',
                                   lines[-2])
            r45_need(literal is not None, "every complete structural return is literal zero or one")
            returns.append(dict(block=label, value=int(literal[1]), instruction=lines[-2],
                                terminator=lines[-1]))
    r45_need(sorted(row["value"] for row in returns) == [0, 1], "entire structural return range")
    _, _, old = G.parse(selected_before)
    _, _, new = G.parse(selected_after)
    r45_need(set(old) == {"start", "inline", "no"}
             and set(new) == {"start", "inline", "owner_fields", "no"}, "exact complete block census")
    r45_need(old["start"] == new["start"] and old["no"] == new["no"], "original entry and rejection blocks")
    old_tail = old["inline"][1][9:]
    r45_need(tuple(new["owner_fields"][0]) == ("inline_s", "inline_node", "v4", "v10", "v12"),
             "every live original tail value is explicitly passed")
    r45_need(old_tail == new["owner_fields"][1], "complete original tail instruction bytes")
    all_definitions = []
    for params, lines in new.values():
        all_definitions.extend(params)
        for line in lines:
            m = G.ASSIGN.fullmatch(line)
            if m:
                all_definitions.append(m[1])
    r45_need(len(all_definitions) == len(set(all_definitions)) == 53,
             "complete function-wide SSA names remain unique")
    defined = set(new["owner_fields"][0])
    for line in new["owner_fields"][1]:
        m = G.ASSIGN.fullmatch(line)
        if m:
            arguments = [x for x in m[4].split(",") if x]
            r45_need(all(x in defined for x in arguments), "each original tail SSA use is in block scope")
            r45_need(m[1] not in defined, "unique block-local SSA definition")
            defined.add(m[1])
        else:
            ret = re.fullmatch(r"  ret\((\w+)\)\n", line)
            r45_need(ret is not None and ret[1] in defined, "complete tail return use")
    return dict(readonly_closures=closures, structural_returns=returns,
                same_complete_low_word_reader=True, original_tail_complete=True,
                exact_live_block_arguments=list(new["owner_fields"][0]),
                whole_before=r45_identity(selected_before), whole_after=r45_identity(selected_after),
                source_only_getw_alias_normalized=selected_after != R45_AFTER,
                complete_reader_alias_before=r45_identity(a["f64selection_low_state_word_r43_v1"]),
                complete_reader_alias_after=r45_identity(a["getw"]),
                conditional_normal_return_domain=True,
                structural_traps_and_termination_not_replaced=True)


def r45_partition_run(a, G, dtype, rank, structural_result):
    state = G.Symbol("complete-original-state")
    node = G.Symbol("every-original-node")
    pointer = G.Symbol("same-complete-descriptor")
    def structural(args):
        r45_need(args == (state, node), "identical arguments to proven complete structural return partition")
        return structural_result
    def dptr(args):
        r45_need(args == (state, node), "same complete original node")
        return pointer
    def word(args):
        r45_need(args[0] == state and isinstance(args[1], G.Symbol)
                 and args[1].name == pointer.name, "same descriptor read origin")
        if args[1].offset == 0:
            return rank
        if args[1].offset == 576:
            return dtype
        raise ValueError("r45 original-dtype source guard: unexpected read after the dtype boundary")
    vm = G.GuardVM(a, inline={R45_ROOT}, readers={
        R45_STRUCTURAL: structural, "dptr": dptr, "f64selection_low_state_word_r43_v1": word, "getw": word})
    value = vm.run(R45_ROOT, (state, node))
    r45_need(type(value) is int and value == 0, "entire original-dtype partition returns literal zero")
    r45_need(all(row["function"] in (R45_STRUCTURAL, "dptr", "f64selection_low_state_word_r43_v1", "getw")
                 for row in vm.calls), "no Owner/view/error/version/allocator call executed")
    r45_need(vm.max_steps == 4096 and vm.depth == 0, "unchanged original complete guard limits")
    return dict(value=value, structural_result=structural_result,
                evidence=vm.evidence(), maximum_steps=4096, maximum_depth=128)


def r45_prove(a, G):
    binding = r45_verify_inputs(a, G)
    dtype = G.Symbol("complete-original-dtype-domain", minimum=0, maximum=3)
    ranks = (G.Symbol("all-ranks0-through4", minimum=0, maximum=4),
             G.Symbol("all-ranks5-through-UINT64_MAX", minimum=5, maximum=G.U64_MAX))
    rows = []
    for rank in ranks:
        for structural_result in (0, 1):
            rows.append(r45_partition_run(a, G, dtype, rank, structural_result))
    witnesses = []
    for dt in range(4):
        for rank in (0, 4, 5, G.U64_MAX):
            for result in (0, 1):
                witnesses.append(dict(dtype=dt, rank=rank, structural_result=result,
                                      result=r45_partition_run(a, G, dt, rank, result)))
    r45_need(len(rows) == 4 and len(witnesses) == 32, "complete two rank intervals and both return outcomes")
    r45_need(G.compare("lt", G.Symbol("every-other-dtype", minimum=4, maximum=G.U64_MAX), 4) is False,
             "whole dtype4-through-UINT64_MAX interval follows the unchanged original tail")
    return dict(schema="heptatorch.source33.r45-original-dtype-geometry.v1",
                status="PASS_ORIGINAL_G_COMPLETE_DTYPE0_TO3_GEOMETRY_SOURCE_ONLY",
                source_only=True, numerical_execution=False, native_execution=False,
                original_guard_unchanged=True, original_unsigned_dtype_domain=[0, 3],
                all_unsigned_rank_intervals=[[0, 4], [5, G.U64_MAX]],
                structural_return_domain=[0, 1], complete_input_binding=binding,
                complete_partition_runs=rows, concrete_boundary_witnesses=witnesses,
                dtype4_through_UINT64_MAX_original_tail_unchanged=True,
                added_blocks=1, added_functions=0, added_calls=0,
                actual_original_SOURCE33_still_required=True)


def r45_load_original_guard(raw, filename):
    r45_need(type(raw) is bytes and r45_sha(raw) == R45_GUARD_SHA256, "whole original G")
    name = "_source33_r45_unmodified_original_G"
    module = types.ModuleType(name)
    module.__file__ = str(filename)
    sys.modules[name] = module
    exec(compile(raw, str(filename), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def r45_concrete_structural_guard(raw, filename):
    # Only the concrete structural precondition witness needs these two unsigned
    # operations. The complete domain proof above always uses unmodified G.
    before = b'                    elif op == "int.add.wrap":\n'
    after = (b'                    elif op in ("int.div.checked", "int.rem.checked"):\n'
             b'                        need(kind == "u64" and len(args) == 2 and not extra and all(type(x) is int and 0 <= x <= U64_MAX for x in args), "exact concrete unsigned division operands")\n'
             b'                        need(args[1] != 0, "concrete division denominator is nonzero")\n'
             b'                        value = args[0] // args[1] if op == "int.div.checked" else args[0] % args[1]\n'
             + before)
    r45_need(r45_sha(raw) == R45_GUARD_SHA256 and raw.count(before) == 1, "complete concrete arithmetic extension anchor")
    derived = raw.replace(before, after, 1)
    r45_need(derived.count(after) == 1 and derived.replace(after, before, 1) == raw,
             "whole concrete witness G inverse")
    name = "_source33_r45_concrete_unsigned_division_witness_only"
    module = types.ModuleType(name)
    module.__file__ = str(filename) + ".explicit-concrete-division"
    sys.modules[name] = module
    exec(compile(derived, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, dict(before=before.decode(), after=after.decode(), count=1,
                        original=r45_identity(raw), derived=r45_identity(derived),
                        primary_domain_proof_uses_unmodified_G=True,
                        mutation_and_unknown_call_guards_unchanged=True)


def r45_witness_memory():
    # Complete bounded memory fixture. No native runtime or historical state is
    # substituted: the actual full HIA structural body must return 1 on these bytes.
    words = {}
    def word(address, value):
        r45_need(type(address) is int and address % 8 == 0 and 0 <= address <= 149992,
                 "aligned concrete witness word")
        r45_need(type(value) is int and 0 <= value <= R45_MAX, "concrete unsigned witness word")
        r45_need(address not in words, "one concrete word definition")
        words[address] = value
    p = 100000
    word(0, 0); word(8, 65536); word(4096, p - 2 * 672)
    tensor, storage, version = ((1 << 32) | (kind << 24) | 1 for kind in (1, 2, 3))
    descriptor = {0:0, 8:1, 16:1 << 63, 40:0, 64:1, 96:0,
                  192:tensor, 216:storage, 224:version, 232:0, 240:1,
                  304:1, 320:1, 408:1, 576:0, 640:0, 648:0, 664:1}
    for offset, value in descriptor.items():
        word(p + offset, value)
    owner = 139264
    word(owner + 16, 1)
    for row in (128, 192, 256):
        word(owner + row, 1); word(owner + row + 8, 1)
    for offset, value in {16:storage, 24:version, 32:0, 40:4, 48:2}.items():
        word(owner + 128 + offset, value)
    for offset, value in {16:0, 24:4, 40:1, 48:1, 56:0}.items():
        word(owner + 192 + offset, value)
    word(owner + 256 + 24, 1)
    raw = bytearray(150000)
    for address, value in words.items():
        raw[address:address + 8] = value.to_bytes(8, "little")
    return bytes(raw), dict(node=2, descriptor=p, explicit_words=[
        dict(address=address, value=value) for address, value in sorted(words.items())],
        all_other_bytes=0, bytes=len(raw))


def r45_memory_readers(a, memory, state):
    aliases = ("f64selection_low_state_word_r43_v1", "r43_local_getw_alpha_f64_partition_r39_v1")
    for name in aliases:
        prefix = ("fn " + name + "(").encode()
        r45_need(a[name].count(prefix) == 1
                 and a[name].replace(prefix, b"fn getw(", 1) == a["getw"], "complete concrete primitive alias " + name)
    reads = []
    def load(address):
        r45_need(type(address) is int and 0 <= address <= len(memory) - 8, "whole concrete eight-byte read bound")
        return int.from_bytes(memory[address:address + 8], "little")
    def getw(args):
        r45_need(args[0] == state and type(args[1]) is int and 0 <= args[1] <= R45_MAX, "concrete whole-word arguments")
        address = args[1]
        if address >= 1 << 63:
            capacity = load(139264 + 16)
            address = (139264 + 144 + 552 * capacity + (address & ((1 << 63) - 1))) & R45_MAX
        value = load(address); reads.append(dict(role="getw", input=args[1], physical=address, value=value))
        return value
    def so_uget(args):
        r45_need(args[0] == state and type(args[1]) is int and 0 <= args[1] <= R45_MAX, "concrete Owner whole-word arguments")
        address = (139264 + args[1]) & R45_MAX
        value = load(address); reads.append(dict(role="so_uget", input=args[1], physical=address, value=value))
        return value
    return dict(getw=getw, so_uget=so_uget, **{name:getw for name in aliases}), reads


def r45_before_counterexample(a, G, guard_raw):
    # The numeric HIA kernels are never run. This proves the old source-domain
    # claim fails on a concrete structurally admitted descriptor and captures
    # the original G's refusal exactly at the known state writer.
    memory, fixture = r45_witness_memory()
    state = "complete-concrete-memory-fixture"
    readers, reads = r45_memory_readers(a, memory, state)
    concrete_G, arithmetic = r45_concrete_structural_guard(guard_raw, G.__file__)
    structural = concrete_G.GuardVM(a, inline=set(a) - set(readers) - {"putw", "terror", "so_uput"},
                                   readers=readers)
    result = structural.run(R45_STRUCTURAL, (state, 2))
    r45_need(type(result) is int and result == 1, "actual entire structural predicate accepts the exact concrete memory")
    structural_reads = list(reads)
    before = dict(a)
    before[R45_ROOT] = R45_BEFORE if a[R45_ROOT] == R45_AFTER else R45_BEFORE.replace(
        b'{"function":"f64selection_low_state_word_r43_v1"}', b'{"function":"getw"}')
    def validated_structural(args):
        r45_need(args == (state, 2), "identical complete concrete precondition witness arguments")
        return result
    readers[R45_STRUCTURAL] = validated_structural
    vm = G.GuardVM(before, inline=set(before) - set(readers) - {"putw", "so_uput"},
                   readers=readers)
    try:
        vm.run(R45_ROOT, (state, 2))
    except ValueError as error:
        r45_need(str(error) == "bounded source guard: unadmitted call: putw",
                 "original G rejects at the exact state write boundary")
        refusal = str(error)
    else:
        raise ValueError("r45 original-dtype source guard: original state-write counterexample was not rejected")
    r45_need(vm.calls[-1] == dict(function="putw", arguments=(state, 0, 9)),
             "exact error-word zero-to-nine write would be called")
    r45_need(b"  _ = buffer.store(v11,v23,v24)\n" in a["putw"],
             "whole actual writer contains its memory store")
    after_vm = G.GuardVM(a, inline={R45_ROOT, "dptr"}, readers=readers)
    r45_need(after_vm.run(R45_ROOT, (state, 2)) == 0, "same complete witness is now rejected before Owner path")
    r45_need(not any(row["function"] in ("r45_f64leafview_owner", "to_view_base_node", "terror", "putw")
                     for row in after_vm.calls), "repaired witness has no late effect")
    return dict(fixture=fixture, complete_memory_identity=r45_identity(memory),
                complete_structural_predicate=result, structural_original_body=r45_identity(a[R45_STRUCTURAL]),
                structural_readonly_evidence=structural.evidence(), structural_reads=structural_reads,
                exact_concrete_division_extension=arithmetic,
                original_G_refusal=refusal, before_evidence=vm.evidence(),
                after_evidence=after_vm.evidence(), complete_word_reads=reads,
                native_memory_execution=False, real_view_constructor_acceptance_not_claimed=True)


def r45_source_controls(a, G, guard_raw):
    proof = r45_prove(a, G)
    witness = r45_before_counterexample(a, G, guard_raw)
    controls = []
    def refused(name, action, expected):
        try:
            action()
        except ValueError as error:
            r45_need(expected in str(error), "specific negative control boundary: " + name)
            controls.append(dict(name=name, status="REJECTED", error=str(error)))
        else:
            raise ValueError("r45 original-dtype source guard: negative control accepted: " + name)
    missing = dict(a); missing.pop("so_slot_lookup")
    refused("missing-transitive-current-structural-body", lambda:r45_prove(missing, G), "whole fixed readonly body")
    changed = dict(a); changed["dptr"] += b"\n"
    refused("changed-whole-descriptor-reader", lambda:r45_prove(changed, G), "whole fixed readonly body")
    old = dict(a); old[R45_ROOT] = R45_BEFORE
    refused("unrepaired-whole-function", lambda:r45_prove(old, G), "exact whole repaired geometry")
    inverse = dict(a); inverse[R45_ROOT] = R45_AFTER.replace(
        b"  branch original_dtype no() owner_fields(", b"  branch original_dtype owner_fields(")
    refused("changed-whole-branch-targets", lambda:r45_prove(inverse, G), "exact whole repaired geometry")
    bypass = dict(a); bypass[R45_ROOT] = R45_BEFORE
    refused("original-path-reaches-forbidden-late-descriptor-read-before-zero",
            lambda:r45_partition_run(bypass, G, 0, 0, 1), "unexpected read after the dtype boundary")
    shifted = dict(a); shifted[R45_ROOT] = R45_AFTER.replace(
        b"  original_dtype:bool = compare.lt(v8,v11)\n",
        b"  original_dtype:bool = compare.eq(v8,v11)\n")
    refused("wrong-dtype-comparison-reaches-forbidden-late-descriptor-read",
            lambda:r45_partition_run(shifted, G, 3, 0, 1), "unexpected read after the dtype boundary")
    poisoned = dict(a); poisoned["dtype_width"] = poisoned["dtype_width"].replace(
        b"  v5:u64 = const() " + b'{"value":4}\n',
        b'  v5:u64 = call(v0,v0,v0) {"function":"putw"}\n', 1)
    refused("readonly-closure-rejects-real-writer", lambda:r45_readonly_closure(poisoned, R45_STRUCTURAL, G),
            "every SSA instruction parsed")
    refused("known-writer-cannot-be-a-readonly-reader",
            lambda:G.GuardVM(a, readers={"putw":lambda args:0}), "known mutation primitives")
    refused("unresolved-unsigned-comparison-remains-rejected",
            lambda:G.compare("lt", G.Symbol("x"), G.Symbol("y")), "comparison is not decided")
    refused("changed-original-G-whole-hash",
            lambda:r45_load_original_guard(guard_raw + b"\n", G.__file__), "whole original G")
    r45_need(len(controls) == 10, "all specific refusal controls")
    return dict(schema="heptatorch.source33.r45-geometry-controls.v1",
                status="PASS_ORIGINAL_G_GEOMETRY_REPAIR_AND_REFUSALS_SOURCE_ONLY",
                complete_domain_proof=proof, before_structural_counterexample=witness,
                complete_rejection_controls=controls, rejection_control_count=10,
                original_G_partition_runs=4, original_G_boundary_witnesses=32,
                native_compilation=False, tensor_kernels_executed=False,
                original_SOURCE33_qualification_transferred=False)
