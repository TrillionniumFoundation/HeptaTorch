"""Local original-dtype route proof for the tracked-F64 clone-release source.

The original NG checker and route evaluator remain separate immutable inputs.
This proves only the to_command dispatch prefix under the original dtype facts.
It does not discharge constructor provenance, lookup semantics or owner lifetime.
"""
import hashlib
import itertools
import sys

SOURCE = "36e91ef9c68841ced1b990c5408b280c41ecede770f32f0314c5f42daf7081f5"
NG_SOURCE = "0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3"
PREVIOUS = "8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
ACTUAL_FUNCTION = (4599, "148c1d3494939fac665da0d9f56ce1f7071faa56b17bbd47a48df55f8201af2c")
NG_FUNCTION = (3914, "027946daa80541c19f167a5d47a2daeed718277564bc35404d9a7b4c9e4440dd")
OLD = b'''  branch fr_untracked b4(fr_input,fr_output,fr_state,fr_command,fr_cursor,fr_floor) b3(fr_state,fr_output,fr_cursor,fr_opcode)
'''
NEW = b'''  branch fr_untracked b4(fr_input,fr_output,fr_state,fr_command,fr_cursor,fr_floor) f64_tracked_reshape(fr_input,fr_output,fr_state,fr_command,fr_cursor,fr_floor,fr_opcode,fr_node)
block f64_tracked_reshape(ft_input:readbuf,ft_output:mutbuf,ft_state:mutbuf,ft_command:u64,ft_cursor:u64,ft_floor:u64,ft_opcode:u64,ft_node:u64)
  ft_source:u64 = call(ft_state,ft_node) {"function":"f64permview_source_v1"}
  ft_contiguous:u64 = call(ft_state,ft_node) {"function":"is_contiguous"}
  ft_one:u64 = const() {"value":1}
  ft_source_ok:bool = compare.eq(ft_source,ft_one)
  ft_contiguous_ok:bool = compare.eq(ft_contiguous,ft_one)
  ft_supported:bool = bool.and(ft_source_ok,ft_contiguous_ok)
  branch ft_supported b4(ft_input,ft_output,ft_state,ft_command,ft_cursor,ft_floor) b3(ft_state,ft_output,ft_cursor,ft_opcode)
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def need(ok, message):
    if not ok:
        raise ValueError("clone original-dtype to_command: " + message)


def source_identity(source, ng, previous, canonical):
    need((sha(source), sha(ng), sha(previous), sha(canonical)) ==
         (SOURCE, NG_SOURCE, PREVIOUS, CANONICAL),
         "four complete immutable source identities")


def inverse(actual, old):
    need(actual.count(NEW) == old.count(OLD) == 1,
         "one complete tracked reshape extension")
    need(actual.replace(NEW, OLD, 1) == old,
         "every byte outside the tracked reshape extension is unchanged")
    need(old.replace(OLD, NEW, 1) == actual,
         "complete forward reconstruction of the actual function")
    return dict(inverse_exact=True, forward_exact=True,
                actual=NEW.decode(), previous=OLD.decode())


def selector(actual, C):
    _, parsed = C.blocks(actual)
    lines = parsed["b2"]["lines"][-4:-1]
    need(len(lines) == 3, "complete three-instruction selector")
    ins = [C.instruction(line) for line in lines]
    need(ins[0] == ("f64_reshape_opcode", "u64", "const", [], {"value": 113}),
         "exact selector opcode 113")
    need(ins[1] == ("is_reshape_command", "bool", "compare.eq",
                    ["v19", "f64_reshape_opcode"], {}),
         "selector compares the original full unsigned opcode")
    need(ins[2] == ("is_f64_reshape_command", "bool", "bool.and",
                    ["v45", "is_reshape_command"], {}),
         "selector requires both F64 and reshape")
    facts = []
    for flag, opcode in itertools.product((False, True), (0, 112, 113, 114, (1 << 64) - 1)):
        values, literals = C.pure(lines, {"v45": flag, "v19": opcode})
        need(literals == [113] and values["is_f64_reshape_command"] is (flag and opcode == 113),
             "complete selector truth partition")
        facts.append(dict(dtype_equals4=flag, opcode=opcode,
                          selected=values["is_f64_reshape_command"]))
    return dict(cases=len(facts), facts=facts,
                comparison_partition="all unsigned64 intervals induced by equality with 113",
                dtype_fact="v45 equals (tensor_dtype result == 4)")


def routes(actual, old, C):
    args = tuple(("argument", i) for i in range(6))
    node = ("resolved-original-node",)
    facts = []
    for opcode, dtype, resolved, target_dtype in itertools.product(range(108, 120), range(4), (False, True), (0, 1)):
        def reader(target, operands):
            if target == "getr":
                need(operands[0] == args[0], "original request buffer")
                fields = {args[3]: opcode,
                          C.add(args[3], 8): ("original-token",),
                          C.add(args[3], 40): target_dtype}
                need(operands[1] in fields, "only original request fields before delegation")
                return True, fields[operands[1]]
            if target == "scalar_peek_public":
                need(operands == (args[2], ("original-token",)),
                     "complete unchanged token lookup arguments")
                return True, node if resolved else 0
            if target == "tensor_dtype":
                need(resolved and operands == (args[2], node),
                     "dtype read from the resolved original node")
                return True, dtype
            return False, None
        target, operands, path = C.trace(actual, args, reader)
        old_target, old_operands, old_path = C.trace(old, args, reader)
        need(target == old_target == "f64_previous_to_command" and
             operands == old_operands == args,
             "same terminal delegation with all six original arguments")
        need(path["reads"] == old_path["reads"], "all prefix reads and lookup arguments unchanged")
        need(not ({"f64_untracked_reshape", "f64_tracked_reshape"} & set(path["blocks"])),
             "both F64-only blocks unreachable on the original dtype domain")
        facts.append(dict(opcode=opcode, dtype=dtype, resolved=resolved,
                          target_dtype_equals1=bool(target_dtype),
                          actual_path=path, ng_previous_path=old_path))
    need(len(facts) == 192, "all original command/dtype/token/target cases")
    return dict(cases=len(facts), facts=facts, parameter_count=6,
                argument_order_preserved=True, unresolved_tokens_preserved=True,
                prefix_reads_identical=True, additional_writes_or_allocations=False,
                original_dtype_domain=[0, 1, 2, 3], original_opcodes=list(range(108, 120)),
                target_dtype_partition="equals1 versus all other unsigned64 values",
                both_F64_only_blocks_unreachable=True)


def negative_controls(source, ng, previous, canonical, A, N, C, original):
    controls = []
    def reject(name, call, expected):
        try:
            call()
        except ValueError as error:
            need(expected in str(error), "negative control rejected for an unexpected reason: " + name)
            controls.append(dict(name=name, status="REJECTED", error=str(error),
                                 expected_reason=expected))
            return
        raise ValueError("negative control accepted: " + name)
    body, old = A["to_command"], N["to_command"]
    def mutate(before, after):
        need(body.count(before) == 1, "one negative-control source anchor")
        return body.replace(before, after, 1)
    reject("original_NG_whole_current_source_identity",
           lambda: original.prove(ng + b"\n", previous, canonical, C),
           "three complete immutable source identities")
    reject("actual_whole_current_source_identity",
           lambda: source_identity(source + b"\n", ng, previous, canonical),
           "four complete immutable source identities")
    bad = mutate(b'  v32:u64 = const() {"value":108}\n',
                 b'  v32:u64 = const() {"value":110}\n')
    reject("whole_function_change_outside_extension", lambda: inverse(bad, old),
           "every byte outside the tracked reshape extension is unchanged")
    bad = mutate(b'  f64_reshape_opcode:u64 = const() {"value":113}\n',
                 b'  f64_reshape_opcode:u64 = const() {"value":112}\n')
    reject("wrong_selector_opcode", lambda: selector(bad, C), "exact selector opcode 113")
    bad = mutate(b'  is_f64_reshape_command:bool = bool.and(v45,is_reshape_command)\n',
                 b'  is_f64_reshape_command:bool = bool.or(v45,is_reshape_command)\n')
    reject("selector_allows_non_F64", lambda: selector(bad, C),
           "selector requires both F64 and reshape")
    bad = mutate(b'  v44:u64 = const() {"value":4}\n',
                 b'  v44:u64 = const() {"value":3}\n')
    reject("old_dtype_enters_F64_block", lambda: routes(bad, old, C),
           "delegation result must be returned directly")
    call = b'  v52:u64 = call(v25,v26,v27,v28,v29,v30) {"function":"f64_previous_to_command"}\n'
    bad = mutate(call, b'  v52:u64 = call(v25,v26,v27,v29,v28,v30) {"function":"f64_previous_to_command"}\n')
    reject("terminal_delegate_argument_order", lambda: routes(bad, old, C),
           "same terminal delegation with all six original arguments")
    bad = mutate(call, b'  injected_write:u64 = call(v27,v28,v29) {"function":"putw"}\n' + call)
    reject("prefix_writer_before_delegation", lambda: routes(bad, old, C),
           "delegation result must be returned directly")
    need(len(controls) == 8, "all eight local and retained historical controls")
    return controls


def prove(source, ng, previous, canonical, C, original):
    need(__debug__ and not sys.flags.optimize, "all source assertions enabled")
    source_identity(source, ng, previous, canonical)
    historical = original.prove(ng, previous, canonical, C)
    need(historical["cases"] == historical["original_helper_proof"]["cases"] == 192,
         "both original NG and historical 192-case proofs retained separately")
    A, N = C.functions(source), C.functions(ng)
    actual, old = A["to_command"], N["to_command"]
    need((len(actual), sha(actual)) == ACTUAL_FUNCTION and
         (len(old), sha(old)) == NG_FUNCTION, "both entire function identities")
    changes = inverse(actual, old)
    dependencies = {}
    for name in ("getr", "scalar_peek_public", "tensor_dtype", "f64_previous_to_command"):
        need(A[name] == N[name], "complete immediate dependency body unchanged: " + name)
        dependencies[name] = pin(A[name])
    selection = selector(actual, C)
    actual_routes = routes(actual, old, C)
    controls = negative_controls(source, ng, previous, canonical, A, N, C, original)
    return dict(schema="heptatorch.clone-release.to-command-original-domain.v1",
                status="PASS_ACTUAL_COMPLETE_192_ORIGINAL_ROUTES",
                source_sha256=SOURCE, ng_source_sha256=NG_SOURCE,
                previous_source_sha256=PREVIOUS, canonical_source_sha256=CANONICAL,
                actual_function=pin(actual), ng_function=pin(old),
                actual_function_substituted=False, complete_function_inverse=changes,
                immediate_dependencies_unchanged=dependencies,
                actual_routes=actual_routes, selector=selection,
                unchanged_original_NG_proof=historical, negative_controls=controls,
                native_executed=False, Torch_executed=False,
                F64_reshape_execution_claimed=False,
                lookup_return_facts_are_explicit_premises=True,
                constructor_population_proved=False, owner_lifetime_proved=False,
                complete_asstrided16_admitted=False, complete_resource7_admitted=False,
                source33_admitted=False, original35_qualified=False,
                default_promoted=False, full_pytorch_rewrite_complete=False)
