"""Bind the whole Half/BFloat descriptor wrapper to the original dtype domain.

All original three unsigned-requires partitions are retained and reexecuted.
The actual outer and retained F64 wrapper bodies are then interpreted together.
The original constructor is an effectful opaque continuation, never assumed pure.
"""
import hashlib

U64_MAX = (1 << 64) - 1
OUTER_ALIAS = "unifiedhalf2876_previous_typed_descriptor"
ORIGINAL_ALIAS = "f64ad_previous_typed_descriptor"
PINS = {
    "typed_descriptor": (2049, "95efe6a0948606c84fb22b5a4da6a30b029715b48d79ae46ed18dadf06e65807"),
    OUTER_ALIAS: (1954, "588e1fa4b258ab2623914a8edc8973073ff3d09d82fa8ab32a2e43e246904f6e"),
    ORIGINAL_ALIAS: (712, "02732f75146f37f2417b16c3df1a153cee5333ac46f5a84e53135e72a41e7958"),
    "scalar_previous_typed_descriptor": (14438, "41358513e833d2299683cdfe003221a15671f3562c65989a88059f74151710e8"),
}
OLD = (697, "04cfe7f40cf76c7370c5cbab816341b354bf955195affcd56bbebd517c1a25c5")
PREVIOUS = (1929, "1fe646c294a60fc6f38fe5b9ccb494daec75363f228fd5fff1f0dcddaef57d83")


def need(value, message):
    if not value:
        raise ValueError("complete original typed descriptor successor: " + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def alias(body, before, after):
    prefix = ("fn " + before + "(").encode()
    need(body.startswith(prefix) and body.count(prefix) == 1, "whole unique declared alias")
    return ("fn " + after + "(").encode() + body[len(prefix):]


def semantic_paths(actual, g):
    state, rank, shape, own = (g.Symbol("state"), g.Symbol("rank"), g.Symbol("shape"), g.Symbol("ownership"))
    dtype = g.Symbol("original-dtype", minimum=0, maximum=3)
    returned = g.Symbol("whole-original-effectful-constructor-return")
    rows = []
    expected_path = [("typed_descriptor", "start"), ("typed_descriptor", "legacy"),
                     (OUTER_ALIAS, "start"), (OUTER_ALIAS, "legacy")]
    for lower, upper in ((0, 0), (1, 1), (2, U64_MAX)):
        requires = g.Symbol("whole-requires-word", minimum=lower, maximum=upper)
        arguments = (state, rank, shape, requires, own, dtype)
        observed = []
        def original(call_arguments):
            need(call_arguments == arguments, "all six original effectful continuation arguments remain identical")
            observed.append(call_arguments)
            return returned
        vm = g.GuardVM(actual, inline=(OUTER_ALIAS,), delegates={ORIGINAL_ALIAS: original}, max_steps=64)
        value = vm.run("typed_descriptor", arguments)
        need(value == returned and observed == [arguments], "one original effectful invocation and its entire return value")
        need(vm.path == expected_path, "entire actual outer and retained F64 wrappers take only original legacy edges")
        need([row["function"] for row in vm.calls] == [OUTER_ALIAS, ORIGINAL_ALIAS]
             and all(row["arguments"] == arguments for row in vm.calls),
             "exact wrapper call sequence with unchanged argument order and no additional calls")
        rows.append(dict(dtype_interval=[0, 3], requires_interval=[lower, upper],
                         complete_actual_path=vm.evidence(),
                         only_original_constructor_may_have_effects=True,
                         additional_write_allocation_error_or_call=False,
                         opaque_original_return_preserved=True))
    need([row["requires_interval"] for row in rows] == [[0, 0], [1, 1], [2, U64_MAX]],
         "exhaustive disjoint full unsigned requires domain")
    return rows


def prove(actual, old, g, previous_typed_paths):
    for name, (size, sha256) in PINS.items():
        need(pin(actual[name]) == dict(bytes=size, sha256=sha256), "whole actual required body: " + name)
    need(pin(old["typed_descriptor"]) == dict(bytes=OLD[0], sha256=OLD[1]), "whole original typed descriptor")
    original = alias(actual[ORIGINAL_ALIAS], ORIGINAL_ALIAS, "typed_descriptor")
    need(original == old["typed_descriptor"], "entire original constructor alias inverse")
    need(actual["scalar_previous_typed_descriptor"] == old["scalar_previous_typed_descriptor"],
         "entire unchanged original scalar constructor body including every block")
    prior = alias(actual[OUTER_ALIAS], OUTER_ALIAS, "typed_descriptor")
    need(pin(prior) == dict(bytes=PREVIOUS[0], sha256=PREVIOUS[1]),
         "entire previously published F64 constructor recovered by one declaration rename")
    view = dict(actual)
    view["typed_descriptor"] = prior
    need(set(view) == set(actual) and all(view[name] == body for name, body in actual.items() if name != "typed_descriptor"),
         "proof-only view changes exactly one complete constructor body")
    historical = previous_typed_paths(view, old, g)
    need(historical["entire_original_alias_inverse"] is True
         and historical["all_unsigned_requires_words_covered"] is True
         and len(historical["complete_partitions"]) == 3,
         "all original constructor predicates and full requires partitions actually reexecuted")
    complete = semantic_paths(actual, g)
    return dict(actual_body_sha256=pin(actual["typed_descriptor"])["sha256"],
                original_body_sha256=pin(old["typed_descriptor"])["sha256"],
                alias_sha256=pin(actual[ORIGINAL_ALIAS])["sha256"],
                entire_original_alias_inverse=True,
                all_unsigned_requires_words_covered=True,
                rank_shape_ownership_and_return_cover_full_unsigned_word=True,
                complete_partitions=complete,
                retained_original_constructor_proof=historical,
                complete_actual_body_pins={name: pin(actual[name]) for name in PINS},
                entire_retained_F64_body_inverse=dict(actual_alias=pin(actual[OUTER_ALIAS]),
                    restored_previous=pin(prior), declaration_rename_only=True,
                    all_other_actual_function_bytes_unchanged=True),
                effectful_original_constructor_not_assumed_pure=True,
                conditional_original_dtype_domain=[0, 1, 2, 3],
                normal_tensor_program_semantics_only=True,
                physical_memory_or_family_invariance_not_claimed=True,
                actual_tensor_native_executed=False, Torch_executed=False,
                original7_qualified=False, original35_qualified=False)
