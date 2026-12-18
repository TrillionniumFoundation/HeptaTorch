"""Complete a38 audit successor on the normal original tensor descriptor domain.

The new global audit differs from its whole predecessor only in its name and
one guarded predicate call. That call is reached only for dtype != 0. All old
equations, scans, effects and Owner obligations remain. Readonly calls retain
every normal U64 result; independent memory safety and termination are not
certified here.
"""
import hashlib
import json
import re


def need(value, message):
    if not value:
        raise ValueError("actual resource audit successor: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def once(raw, before, after):
    need(raw.count(before) == 1, "one complete explicit replacement")
    return raw.replace(before, after, 1)


def dtype_rejection(actual, guard, partition):
    dtype = guard.Symbol("original-nonzero-dtype", minimum=1, maximum=3)
    def make_vm():
        return guard.GuardVM(actual, max_steps=128)
    def check(value, vm):
        need(value == 0 and not vm.calls, "whole dtype predicate rejects the entire 1..3 interval")
        return dict(returned=0, selector_return_assumed=False)
    proof = partition.complete(guard, make_vm, "ranknmmad3128_dtype", (dtype,), check)
    return dict(root="ranknmmad3128_dtype", body=identity(actual["ranknmmad3128_dtype"]),
                interval=[1, 3], partition=proof)


def basic_rejection(actual, name, geometry, guard, f64):
    """Check a whole pure SSA conjunction containing a proved false conjunct.

    Every instruction and callee is checked by the complete readonly closure.
    Other conjuncts remain arbitrary booleans. The proof applies the identity
    false AND x == false to the actual complete SSA graph.
    """
    closure = f64.readonly_closure(actual, (name,), guard)
    declared, entry, blocks = guard.parse(actual[name])
    need(declared == name and entry == "start" and set(blocks) == {"start", "metadata", "no"},
         "entire basic function has exactly the proved three blocks")
    need(blocks["start"] == (["start_s", "start_node"], [
        '  v1:u64 = call(start_s,start_node) {"function":"' + geometry + '"}\n',
        '  v2:u64 = const() {"value":1}\n',
        '  v3:bool = compare.eq(v1,v2)\n',
        '  branch v3 metadata(start_s,start_node) no()\n']),
        "whole geometry prefix with both arbitrary normal return branches")
    params, lines = blocks["metadata"]
    need(params == ["metadata_s", "metadata_node"], "unchanged original metadata arguments")
    definitions = {}
    available = set(params)
    for line in lines[:-1]:
        m = guard.ASSIGN.fullmatch(line)
        need(m is not None, "every complete straight-line metadata instruction")
        name0, typ, op = m[1], m[2], m[3]
        arguments = tuple(m[4].split(",")) if m[4] else ()
        need(name0 not in available and all(a in available for a in arguments),
             "complete SSA definition order without hidden or repeated values")
        extra = json.loads(m[5]) if m[5] else {}
        definitions[name0] = (typ, op, arguments, extra, line)
        available.add(name0)
    def is_constant(name0, value):
        d = definitions.get(name0)
        return d is not None and d[:3] == ("u64", "const", ()) and d[3] == {"value":value}
    pointers = [n for n,d in definitions.items() if d[:3] == ("u64", "call", tuple(params))
                and d[3] == {"function":"dptr"}]
    need(len(pointers) == 1, "one actual original-node descriptor origin")
    pointer = pointers[0]
    dtype_words = []
    for n,d in definitions.items():
        if d[1] != "call" or d[3] != {"function":"getw"} or len(d[2]) != 2 or d[2][0] != params[0]:
            continue
        address = definitions.get(d[2][1])
        if address and address[1] == "int.add.wrap" and len(address[2]) == 2:
            if address[2][0] == pointer and is_constant(address[2][1], 576):
                dtype_words.append(n)
    need(len(dtype_words) == 1, "exact original dtype word at descriptor + 576")
    dtype_calls = [n for n,d in definitions.items() if d[:3] == ("u64", "call", (dtype_words[0],))
                   and d[3] == {"function":"ranknmmad3128_dtype"}]
    need(len(dtype_calls) == 1, "one actual proved dtype predicate")
    false_nodes = [n for n,d in definitions.items() if d[0:2] == ("bool", "compare.eq")
                   and len(d[2]) == 2 and d[2][0] == dtype_calls[0] and is_constant(d[2][1], 1)]
    need(len(false_nodes) == 1, "the actual zero result is compared with one")
    ret = re.fullmatch(r"  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n", lines[-1])
    need(ret is not None and ret[1] in definitions, "whole metadata return")
    result = definitions[ret[1]]
    need(result[0:2] == ("u64", "select") and len(result[2]) == 3
         and is_constant(result[2][1], 1) and is_constant(result[2][2], 0),
         "actual terminal selects exactly one or zero")
    seen, ancestry = set(), []
    def contains_false(node):
        need(node not in seen, "acyclic complete condition ancestry")
        if node == false_nodes[0]:
            ancestry.append(node)
            return True
        d = definitions.get(node)
        need(d is not None and d[0] == "bool", "typed boolean condition")
        if d[1] != "bool.and":
            return False
        need(len(d[2]) == 2, "binary boolean conjunction")
        seen.add(node)
        left = contains_false(d[2][0])
        right = contains_false(d[2][1])
        seen.remove(node)
        if left or right:
            ancestry.append(node)
        return left or right
    need(contains_false(result[2][0]), "complete AND tree contains proved false dtype conjunct")
    need(blocks["no"] == ([], ['  v271:u64 = const() {"value":0}\n', '  ret(v271)\n']),
         "entire failed geometry branch returns zero")
    return dict(root=name, body=identity(actual[name]), complete_readonly_closure=closure,
                blocks=list(blocks), metadata_instruction_count=len(definitions),
                descriptor_variable=pointer, dtype_variable=dtype_words[0],
                dtype_call=dtype_calls[0], false_boolean=false_nodes[0],
                complete_false_conjunction_ancestry=ancestry, terminal_result=ret[1],
                all_other_booleans_unconstrained=True, geometry_normal_return_interval=[0, (1 << 64)-1],
                every_normal_return=0, effect_instructions=0,
                premise="Normal completion on the original admitted complete descriptor and memory domain")


ROOTS = (
    "halfad2774_geometry", "ranknmmad3128_selected",
    "halfad2774_leaf_valid", "halfclone2806_clone_structure", "halfgraph2914_unary_structure",
    "halfscalar2975_multiply_structure", "halfmmad2962_node_valid", "halfclone2806_node_valid",
    "halfmmad2962_previous_halfclone2806_audit_node", "halfclone2806_audit_node",
    "ranknmmad3128_leaf", "ranknmmad3128_plain", "ranknf64suffix_previous_ranknmmad3128_node",
    "ranknf64suffix_matmul_held_body", "ranknmmad3128_node",
    "ranknf64suffix_previous_ranknmmad3128_any", "ranknf64suffix_local",
    "ranknf64prefix_previous_ranknf64suffix_chain", "ranknf64prefix_chain", "ranknf64suffix_chain",
    "ranknmmad3128_any", "ranknmmad3128_audit_dtype")


def live_row_valid(actual, guard, partition):
    """Prove the effectful legacy valid body is pure on an admitted live row.

    The complete original Owner domain supplies 1 <= node < next and life != 0.
    The global audit's b10/b13 path independently tests upper bound and life.
    No error return or mutation primitive is supplied as a reader.
    """
    state = guard.Symbol("original-live-row-state")
    node = guard.Symbol("original-live-row-index",minimum=1,maximum=guard.U64_MAX-1)
    count = guard.Symbol("original-live-row-upper-bound",minimum=2)
    descriptor = guard.Symbol("original-live-row-descriptor",minimum=1,maximum=guard.U64_MAX-672)
    life = guard.Symbol("original-live-row-life",minimum=1)
    original_compare = guard.compare
    def relational_compare(operation,left,right):
        if left == node and right == count and operation == "ge":
            return False
        return original_compare(operation,left,right)
    def make_vm():
        def get(args):
            need(args[0] == state, "live-row valid uses original state")
            if args[1] == 0:
                return guard.Symbol("original-error-word")
            if args[1] == 8:
                return count
            need(args[1] == guard.add(descriptor,304), "only actual live-row life read")
            return life
        def dp(args):
            need(args == (state,node), "actual original live-row descriptor origin")
            return descriptor
        return guard.GuardVM(actual,readers={"getw":get,"dptr":dp},max_steps=128)
    def check(value,vm):
        need(value in (0,1), "whole valid only returns actual zero or one on live-row domain")
        need(all(c["function"] in ("getw","dptr") for c in vm.calls),
             "complete valid path cannot reach terror or another mutation")
        return dict(returned=value,state_writes=0,error_writer_reached=False)
    guard.compare = relational_compare
    try:
        proof = partition.complete(guard,make_vm,"rankn_previous_valid",(state,node),check)
    finally:
        guard.compare = original_compare
    _,_,blocks = guard.parse(actual["halfclone2806_global_dtype_audit"])
    expected = {
        "b10":(["v50","v51","v52"],[
            '  v53:u64 = const() {"value":8}\n',
            '  v54:u64 = call(v50,v53) {"function":"getw"}\n',
            '  v55:bool = compare.lt(v52,v54)\n',
            '  branch v55 b11(v50,v51,v52) b12(v50,v51,v52,v55)\n']),
        "b11":(["v56","v57","v58"],[
            '  v64:u64 = const() {"value":0}\n',
            '  v65:bool = compare.eq(v57,v64)\n',
            '  jump b12(v56,v57,v58,v65)\n']),
        "b12":(["v60","v61","v62","v63"],[
            '  branch v63 b13(v60,v61,v62) b14(v60,v61)\n']),
        "b13":(["v66","v67","v68"],[
            '  v72:u64 = call(v66,v68) {"function":"dptr"}\n',
            '  v73:u64 = const() {"value":304}\n',
            '  v74:u64 = int.add.wrap(v72,v73)\n',
            '  v75:u64 = call(v66,v74) {"function":"getw"}\n',
            '  v76:u64 = const() {"value":0}\n',
            '  v77:bool = compare.ne(v75,v76)\n',
            '  branch v77 b15(v66,v67,v68,v72) b16(v66,v67,v68,v72)\n'])}
    for label,row in expected.items():
        need(blocks[label] == row, "whole global live-row domain transfer " + label)
    return dict(root="rankn_previous_valid",complete_body=identity(actual["rankn_previous_valid"]),
                partition=proof,normal_return_range=[0,1],no_mutation=True,
                explicit_relation=dict(operation="lt",left=partition.serial(node,guard),right=partition.serial(count,guard)),
                relation_origin="Original complete admitted Owner row indices and actual global b10/b13 tests",
                actual_global_blocks={k:dict(parameters=v[0],instructions=v[1]) for k,v in expected.items()},
                original_complete_owner_admission_separately_required=True)


def rejection_chain(actual, guard, partition, f64):
    dtype_proof = dtype_rejection(actual, guard, partition)
    basics = [basic_rejection(actual, "ranknmmad3128_basic", "ranknmmad3128_geometry", guard, f64),
              basic_rejection(actual, "ranknf64suffix_basic", "ranknf64suffix_geometry", guard, f64)]
    f64_proof = f64.prove_f64_rejection(actual, partition)
    live_valid = live_row_valid(actual,guard,partition)
    opaque_names = ("getw", "dptr", "typed_autograd217_gradient_structure", "so_version_live")
    opaque_closure = f64.readonly_closure(actual, opaque_names, guard)
    half_closure = f64.readonly_closure(actual, ("halfclone2806_audit_node",), guard)
    state = guard.Symbol("unchanged-original-state")
    node = guard.Symbol("original-node", minimum=1)
    pointer = guard.Symbol("admitted-original-descriptor", minimum=1, maximum=guard.U64_MAX-672)
    dtype = guard.Symbol("original-nonzero-dtype", minimum=1, maximum=3)
    rank = guard.Symbol("original-rank", minimum=0, maximum=4)
    fields = {offset:guard.Symbol("original-descriptor-field-" + str(offset)) for offset in range(0,672,8)}
    fields[0], fields[576] = rank, dtype
    proven = {"ranknmmad3128_basic", "ranknf64suffix_basic", "f64ad_node_valid"}
    facts = []
    for root in ROOTS:
        previous = frozenset(proven)
        def make_vm():
            def exact_node(args):
                need(args == (state,node), "proved guard applied to the same original node and state")
            def dp(args):
                exact_node(args)
                return pointer
            def get(args):
                need(args[0] == state, "read preserves original state")
                if args[1] == 8:
                    return guard.Symbol("original-next-node")
                for offset,value in fields.items():
                    if args[1] == guard.add(pointer,offset):
                        return value
                raise ValueError("actual resource audit successor: unadmitted descriptor read " + str(args))
            def opaque(name):
                def call(args):
                    if name == "so_version_live":
                        need(args == (state,fields[224]), "actual complete Version handle")
                    else:
                        exact_node(args)
                    return guard.Symbol("whole-readonly-return-" + name)
                return call
            def proved_zero(name):
                def call(args):
                    exact_node(args)
                    need(name in previous, "only an earlier completed zero-return theorem can be reused")
                    return 0
                return call
            readers = {"getw":get,"dptr":dp}
            readers.update({n:opaque(n) for n in opaque_names if n not in readers})
            def admitted_valid(args):
                exact_node(args)
                return guard.Symbol("whole-proved-live-row-valid-return",minimum=0,maximum=1)
            readers["rankn_previous_valid"] = admitted_valid
            readers.update({n:proved_zero(n) for n in previous})
            inline = set(ROOTS) | {"ranknmmad3128_dtype", "ranknf64prefix_leaf"}
            inline -= set(readers)
            return guard.GuardVM(actual, readers=readers, inline=inline, max_steps=8192)
        def check(value, vm):
            need(value == 0, "every complete actual original dtype1..3 path rejects")
            need(not any(row["function"] in {"putw","terror","so_uput","atomic_uput","reply_error"}
                         for row in vm.calls), "no mutation or error writer reached")
            return dict(returned=0, earlier_completed_theorems=sorted(previous),
                        opaque_return_assumptions=[], state_writes=0)
        proof = partition.complete(guard, make_vm, root, (state,node), check,
                                   maximum_leaves=128, maximum_attempts=1023)
        proof["root"] = root
        proof["complete_root_body"] = identity(actual[root])
        facts.append(proof)
        proven.add(root)
    return dict(dtype_predicate=dtype_proof, pure_conjunctions=basics,
                original_F64_rejection=f64_proof, complete_half_readonly_closure=half_closure,
                complete_opaque_readonly_closure=opaque_closure, original_live_row_valid=live_valid,
                actual_guard_partitions=facts,
                completed_leaves=sum(p["leaf_count"] for p in facts),
                unfinished_branches=0, discarded_branches=0, no_selector_return_assumed=True,
                original_nonzero_dtype_interval=[1,3], original_rank_interval=[0,4])


def global_inverse(actual, guard):
    old_name, new_name = "f64ad_global_dtype_audit", "halfclone2806_global_dtype_audit"
    old, new = actual[old_name], actual[new_name]
    edits = [(('fn '+new_name+'(').encode(), ('fn '+old_name+'(').encode()),
             (b'  f64ad_admitted:u64 = call(v95,v97) {"function":"ranknmmad3128_audit_dtype"}\n',
              b'  f64ad_admitted:u64 = call(v95,v97) {"function":"f64ad_node_valid"}\n')]
    restored = new
    for before,after in edits:
        restored = once(restored,before,after)
    need(restored == old, "entire global audit including every loop, counter write and error order inverse")
    replay = restored
    for before,after in reversed(edits):
        replay = once(replay,after,before)
    need(replay == new, "whole inverse is exactly bidirectional")
    _,_,blocks = guard.parse(new)
    need(blocks["b15"] == (["v78","v79","v80","v81"], [
        '  v86:u64 = const() {"value":576}\n',
        '  v87:u64 = int.add.wrap(v81,v86)\n',
        '  v88:u64 = call(v78,v87) {"function":"getw"}\n',
        '  v89:u64 = const() {"value":6}\n',
        '  v90:bool = compare.gt(v88,v89)\n',
        '  v91:u64 = const() {"value":9}\n',
        '  v92:u64 = select(v90,v91,v79)\n',
        '  v93:u64 = const() {"value":0}\n',
        '  v94:bool = compare.ne(v88,v93)\n',
        '  branch v94 b17(v78,v92,v80,v81) b18(v78,v92,v80,v81,v94)\n']),
        "whole dtype reader: dtype zero skips changed call and nonzero enters unchanged")
    predecessors = []
    for label,(_,lines) in blocks.items():
        edge = guard.EDGE.fullmatch(lines[-1])
        if edge and ((edge[1] and edge[1] == "b17") or (edge[4] == "b17" or edge[6] == "b17")):
            predecessors.append(label)
    need(predecessors == ["b15"], "the complete graph has only the checked incoming edge to changed call")
    return dict(old=identity(old),actual=identity(new),full_body_inverse_verified=True,
                edits=[dict(before=a.decode(),after=b.decode()) for a,b in edits],
                actual_blocks=len(blocks), dtype_zero_reaches_changed_call=False,
                original_changed_call_dtype_domain=[1,3],
                all_other_instructions_and_effect_order_byte_identical=True)


def prove(actual, guard, partition, f64, original_scalar_dispatch):
    rejection = rejection_chain(actual, guard, partition, f64)
    inverse = global_inverse(actual, guard)
    raw = actual["scalar_previous_dtype_audit"]
    before = b'  v8:u64 = call(current_s) {"function":"halfclone2806_global_dtype_audit"}\n'
    after = b'  v8:u64 = call(current_s) {"function":"f64ad_global_dtype_audit"}\n'
    projected = once(raw,before,after)
    need(once(projected,after,before) == raw, "whole scalar dispatch one-call inverse")
    legacy = original_scalar_dispatch(dict(actual, scalar_previous_dtype_audit=projected),guard,partition)
    targets = ("ua2019_scalar_previous_dtype_audit", "ua2077_scalar_previous_dtype_audit", "halfclone2806_global_dtype_audit")
    records = []
    for family in (0,217,220,1):
        state, returned = guard.Symbol("original-state"), guard.Symbol("whole-actual-scalar-audit-result")
        expected = targets[1] if family == 217 else targets[0] if family == 220 else targets[2]
        def make_vm():
            def get(args):
                need(args == (state,4088), "exact original family word")
                return family
            def delegate(args):
                need(args == (state,), "exact original scalar state")
                return returned
            return guard.GuardVM(actual, readers={"getw":get},
                inline=("ua_family","f64ad_previous_scalar_previous_dtype_audit"),
                delegates={name:delegate for name in targets})
        def check(value,vm):
            calls = [row for row in vm.calls if row["function"] in targets]
            need(value == returned and len(calls) == 1 and calls[0]["function"] == expected,
                 "one actual complete target and exact opaque return")
            return dict(target=expected,arguments_preserved=True,return_preserved=True)
        records.append(dict(family=family, **partition.complete(guard,make_vm,"scalar_previous_dtype_audit",(state,),check)))
    return dict(schema="heptatorch.original3397.resource-audit-successor.r151.v2",
                status="PASS_CONDITIONAL_ACTUAL_AUDIT_SUCCESSOR_ON_ORIGINAL_DTYPE_DOMAIN",
                actual_global_predicate_rejection=rejection, complete_global_inverse=inverse,
                original_scalar_dispatch_predicates_unchanged=legacy, actual_scalar_dispatches=records,
                scalar_dispatch_inverse=dict(actual=identity(raw),projected=identity(projected),
                    before=before.decode(),after=after.decode()),
                original_dtype_domain=[0,3], changed_predicate_dtype_domain=[1,3],
                required_original_family_domain=[0,217,220], other_family_control=1,
                prerequisite="Original complete admitted Owner/descriptor domain and normal completion of pinned readonly callees",
                independent_memory_safety_or_termination_certificate=False,
                original_family_state_proof_separately_required=True,
                shared_guard_changed=False,native_executed=False,Torch_executed=False,
                full_resource7_qualification_complete=False, original35_qualified=False)
