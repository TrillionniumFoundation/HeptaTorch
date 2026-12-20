"""Semantic negative controls for the standalone current lookup component."""
import hashlib


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def run(a, G, modules, legacy, current):
    results = []

    def reject(name, function, needle, replacement, callback, first_only=False):
        before = a[function]
        count = before.count(needle)
        current.need(count >= 1 if first_only else count == 1,
                     "one declared whole-body negative control anchor: " + name)
        after = before.replace(needle, replacement, 1)
        current.need(after != before, "negative control changes actual source")
        changed = dict(a)
        changed[function] = after
        try:
            callback(changed)
        except ValueError as error:
            results.append(dict(name=name, function=function,
                                original_sha256=sha(before),
                                mutated_bytes=len(after), mutated_sha256=sha(after),
                                original_anchor=needle.decode(),
                                replacement=replacement.decode(),
                                anchor_occurrences=count,
                                complete_mutated_body=after.decode(),
                                exception=type(error).__name__, reason=str(error),
                                outcome="REJECTED"))
        else:
            raise ValueError("negative control was accepted: " + name)

    selected = "scanad3845_selected"
    selector = lambda changed: current.prove_selector(changed, G, modules["lemmas"])
    for name, before, after, first in [
        ("selector-lower-bound", b"compare.gt(start_node,a3)", b"compare.ge(start_node,a3)", False),
        ("selector-upper-bound", b"compare.lt(start_node,a2)", b"compare.le(start_node,a2)", False),
        ("selector-first-kind", b'{"value":63320}', b'{"value":63322}', False),
        ("selector-second-kind", b'{"value":63321}', b'{"value":63319}', False),
        ("selector-conjunction", b"bool.or(a12,a14)", b"bool.and(a12,a14)", False),
        ("selector-reversed-selection", b"select(a15,a16,a17)", b"select(a15,a17,a16)", False),
        ("selector-wrong-field", b'{"value":40}', b'{"value":48}', False),
        ("selector-mutation-call", b'{"function":"getw"}', b'{"function":"putw"}', True),
    ]:
        reject(name, selected, before, after, selector, first)

    wrapper = lambda changed: current.prove_wrapper(changed, G)
    reject("zero-result-became-nonzero", "public_node",
           b'  a11:u64 = const() {"value":0}\n',
           b'  a11:u64 = const() {"value":1}\n', wrapper)
    reject("bypassed-rank-wrapper", "public_node",
           b'{"function":"scanad3845_previous_public_node"}',
           b'{"function":"rankn_previous_public_node"}', wrapper)
    reject("reversed-nonscan-selection", "public_node",
           b"compare.eq(a4,a5)", b"compare.ne(a4,a5)", wrapper)

    prior = "scanad3845_previous_public_node"
    reject("rank-four-refused", prior,
           b"compare.gt(v5,v6)", b"compare.ge(v5,v6)", wrapper)
    reject("rank-five-admitted", prior,
           b'  v6:u64 = const() {"value":4}\n',
           b'  v6:u64 = const() {"value":5}\n', wrapper)
    reject("wrong-rank-error", prior,
           b'  v8:u64 = const() {"value":7}\n',
           b'  v8:u64 = const() {"value":1}\n', wrapper)
    reject("wrong-rank-field-origin", prior,
           b"call(s_inspect,v4)", b"call(s_inspect,r_inspect)", wrapper)

    errors = lambda changed: current.prove_error_writer(changed, G)
    reject("error-writer-nonzero-return", "terror",
           b'  v13:u64 = const() {"value":0}\n',
           b'  v13:u64 = const() {"value":1}\n', errors)
    reject("error-writer-overwrites-sticky-error", "terror",
           b"branch v4 b1(v0,v1) b3(v0)", b"branch v4 b3(v0) b1(v0,v1)", errors)
    reject("putw-wrong-logical-offset", "putw",
           b'call(v0,v1) {"function":"object_address"}',
           b'call(v0,v2) {"function":"object_address"}', errors)
    reject("putw-ninth-byte", "putw",
           b'  v9:u64 = const() {"value":8}\n',
           b'  v9:u64 = const() {"value":9}\n', errors)
    reject("getw-missing-eighth-byte", "getw",
           b'  v8:u64 = const() {"value":8}\n',
           b'  v8:u64 = const() {"value":7}\n', errors)
    reject("getw-overlapping-byte-bits", "getw",
           b'  v22:u64 = const() {"value":8}\n',
           b'  v22:u64 = const() {"value":7}\n', errors)

    readonly = lambda changed: current.validate_success_readonly(changed, G, legacy)
    reject("alias-error-tail-returned-code", "rankn_previous_public_node",
           b"  ret(v21)\n", b"  ret(v20)\n", readonly)
    reject("resolver-error-tail-returned-code", "resolve_handle",
           b"  ret(v44)\n", b"  ret(v43)\n", readonly)
    reject("duplicate-resolver", "rankn_previous_public_node",
           b'  v11:u64 = call(v7,v10) {"function":"so_tensor_live"}\n',
           b'  second_resolution:u64 = call(v7,v8) {"function":"resolve_handle"}\n'
           b'  v11:u64 = call(v7,v10) {"function":"so_tensor_live"}\n', readonly)
    reject("transitive-load-added-store", "getw",
           b"  v20:u8 = buffer.load(v10,v19)\n",
           b"  v20:u8 = buffer.load(v10,v19)\n"
           b"  _ = buffer.store(v10,v19,v20)\n", readonly)
    missing = dict(a)
    del missing["so_slot_lookup"]
    try:
        readonly(missing)
    except ValueError as error:
        results.append(dict(name="missing-complete-owner-callee",
                            omitted_function="so_slot_lookup",
                            omitted_sha256=sha(a["so_slot_lookup"]),
                            exception=type(error).__name__, reason=str(error),
                            outcome="REJECTED"))
    else:
        raise ValueError("missing complete owner callee was accepted")
    current.need(len(results) == 26, "complete declared semantic negative-control denominator")
    return dict(status="PASS_ALL_26_NEGATIVE_CONTROLS_REJECTED",
                count=len(results), controls=results,
                actual_compiled_source_modified=False,
                native_mutants_executed=False)
