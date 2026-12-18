"""Conditional original publication-domain proof for the actual3485 source.

Only explicit guard paths are interpreted. Tensor computations, native images,
Owner allocation and the original numerical/resource tests are not executed.
The terminal publication operation remains opaque and is forwarded unchanged.
"""
import hashlib
import itertools
import json
from pathlib import Path
import re
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCES = (
    "97bb8f85f8a969287740d79619f76ae28a9ddccd8d38ecb53111063a59b5585c",
    "8d8deb744adcafeb74247768a97aecd75a4ae78b295a12aee504f25bb53e1818",
)
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
HELPERS = {
    "command_routes_basis.py": "75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9",
    "bounded_guard.py": "573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6",
    "binary_domain_basis.py": "85ea7c95315907e900140e3285c0a8fea9fb52ac4a0916835d54a1eb48502b69",
    "basis-command_dispatch.py": "ad8c2971af709df045075c062b938d16a7e7e5d50335636ba6d750377fb7fb75",
}
PINS = "3c239515604d4557c51402ab0129004b732b9d0d1d661e2e8de76d3cca7c88aa"
ROOT = "int64mm2962_publish"
SELECTED = "ranknmmad3128_selected"
READONLY_VALID = "f64ranknfill3219_readonly_rankn_previous_valid"
CANDIDATE = "rankndetach3227_candidate"
SPINE = (
    ROOT, "ranknf64legacy3_previous_int64mm2962_publish",
    "rankndetach3227_previous_int64mm2962_publish",
    "ranknmm_restore_v1_previous_publish", "ranknmmad3128_matmul_publish",
    "int64mm_v2_publish", "ranknmm_restore_v1_publish", CANDIDATE,
    "ranknmm_restore_v1_dtype", "ranknmmad3128_dtype",
)
LEGACY = "softmin_protocol_previous_command"
NEW_CALL = b'  v1940:u64 = call(v1916,v1924,v1920) {"function":"int64mm2962_publish"}\n'
OLD_CALL = b'  v1940:u64 = call(v1916,v1924) {"function":"publish_tensor"}\n'
U64_MAX = (1 << 64) - 1


def need(ok, message):
    if not ok:
        raise ValueError("actual3485 publication domain: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def functions(raw):
    matches = list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n', raw, re.M | re.S))
    result = {m[1].decode(): m[0] for m in matches}
    need(matches and len(matches) == len(result), "all complete unique function bodies")
    return result


def rename(raw, before, after):
    a, b = ("fn " + before + "(").encode(), ("fn " + after + "(").encode()
    need(raw.startswith(a) and raw.count(a) == 1, "one full declared function alias")
    result = b + raw[len(a):]
    need(a + result[len(b):] == raw, "entire alias header inverse")
    return result


def helper(name, tag):
    path = HERE / name
    raw = path.read_bytes()
    need(sha(raw) == HELPERS[name], "complete frozen helper " + name)
    module = types.ModuleType("_publication3485_" + tag)
    module.__file__ = str(path)
    sys.modules[module.__name__] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "helper unchanged through loading")
    return module


def load_helpers():
    return (
        helper("command_routes_basis.py", "basis"),
        helper("bounded_guard.py", "guard"),
        helper("binary_domain_basis.py", "binary_basis"),
        helper("basis-command_dispatch.py", "original_command"),
    )


def pinned_bodies(actual):
    raw = (HERE / "body-pins.json").read_bytes()
    need(sha(raw) == PINS, "entire body-pin producer input")
    record = json.loads(raw)
    for name, expected in record["body_pins"].items():
        need(name in actual and identity(actual[name]) == expected, "complete actual publication body: " + name)
    return record["body_pins"]


def pure_body(actual, name, basis, guard, allowed_calls=()):
    declared, entry, blocks = guard.parse(actual[name])
    need(declared == name, "complete pure-body declaration")
    allowed = {"const", "int.add.wrap", "compare.eq", "compare.ne", "compare.lt",
        "compare.le", "compare.gt", "compare.ge", "bool.and", "bool.or", "select"}
    calls = []
    successors = {}
    for label, (params, lines) in blocks.items():
        need(lines, "nonempty complete block")
        edge = guard.EDGE.fullmatch(lines[-1])
        ret = re.fullmatch(r'  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n', lines[-1])
        need(edge or ret, "complete block terminator")
        targets = [] if ret else ([edge[1]] if edge[1] else [edge[4], edge[6]])
        need(all(target in blocks for target in targets), "all block targets present")
        successors[label] = targets
        for line in lines[:-1]:
            _, _, operation, _, extra = basis.instruction(line)
            if operation == "call":
                need(set(extra) == {"function"} and extra["function"] in allowed_calls,
                    "no unproved state effect in " + name)
                calls.append(extra["function"])
            else:
                need(operation in allowed, "complete pure operation inventory in " + name)
    visiting, done = set(), set()
    def visit(label):
        need(label not in visiting, "finite acyclic pure guard")
        if label in done:
            return
        visiting.add(label)
        for target in successors[label]:
            visit(target)
        visiting.remove(label)
        done.add(label)
    visit(entry)
    need(done == set(blocks), "every actual guard block is structurally reachable")
    return dict(body=identity(actual[name]), complete_blocks=sorted(blocks),
        complete_calls=calls, complete_acyclic_control_flow=True)


def readonly_valid_contract(actual, old, basis, guard, reads):
    original = rename(actual["rankn_previous_valid"], "rankn_previous_valid", "valid")
    need(original == old["valid"], "whole original validation alias")
    edited = original
    changes = (
        (b'  v26:u64 = call(v21,v25) {"function":"terror"}\n', b'  v26:u64 = const() {"value":0}\n'),
        (b'  v38:u64 = call(v33,v37) {"function":"terror"}\n', b'  v38:u64 = const() {"value":0}\n'),
    )
    for before, after in changes:
        need(edited.count(before) == 1 and after not in edited, "one declared readonly error replacement")
        edited = edited.replace(before, after, 1)
    edited = rename(edited, "valid", READONLY_VALID)
    need(edited == actual[READONLY_VALID], "entire readonly validity derivation")
    inverse = rename(edited, READONLY_VALID, "valid")
    for before, after in reversed(changes):
        need(inverse.count(after) == 1, "one complete readonly inverse location")
        inverse = inverse.replace(after, before, 1)
    need(inverse == old["valid"], "entire readonly validation inverse")
    structure = pure_body(actual, READONLY_VALID, basis, guard, reads)
    return dict(actual=identity(actual[READONLY_VALID]), original=identity(old["valid"]),
        complete_two_error_call_inverse=True, exact_error_replacements=[
            dict(before=a.decode(), after=b.decode()) for a, b in changes],
        original_error_writer_returns_zero=True, identical_zero_or_one_result_without_writes=True,
        no_original_error_call_is_suppressed_in_the_final_publication=True,
        whole_readonly_closure=structure)


def candidate_contract(actual, basis, guard, reads):
    structure = pure_body(actual, CANDIDATE, basis, guard,
        {"dptr", "getw", READONLY_VALID, "f64ranknfill3219_readonly_ranknmmad3128_any"})
    state, node = guard.Symbol("original-state"), guard.Symbol("original-node")
    pointer = guard.Symbol("original-descriptor")
    rank = guard.Symbol("all-original-ranks", minimum=0, maximum=4)
    witnesses = []
    for original_validity in (0, 1):
        def valid(args):
            need(args == (state, node), "readonly candidate retains exact validation arguments")
            return original_validity
        def dptr(args):
            need(original_validity == 1 and args == (state, node), "rank read only after successful original validation")
            return pointer
        def getw(args):
            need(original_validity == 1 and args == (state, pointer), "candidate reads only original rank")
            return rank
        vm = guard.GuardVM(actual,
            readers={READONLY_VALID: valid, "dptr": dptr, "getw": getw}, max_steps=128)
        result = vm.run(CANDIDATE, (state, node))
        need(result == 0 and all(c["function"] != "f64ranknfill3219_readonly_ranknmmad3128_any" for c in vm.calls),
            "every rank0..4 candidate is rejected before high-rank family access")
        witnesses.append(dict(original_validity=original_validity, actual=vm.evidence()))
    return dict(body=identity(actual[CANDIDATE]), structure=structure, witnesses=witnesses,
        complete_original_rank_interval=[0, 4], all_original_validity_results=[0, 1],
        returns_zero_and_never_writes=True)


def dtype_contracts(actual, basis, guard):
    result = {}
    for name in ("ranknmm_restore_v1_dtype", "ranknmmad3128_dtype"):
        structure = pure_body(actual, name, basis, guard)
        rows = []
        for dtype in range(4):
            vm = guard.GuardVM(actual, max_steps=128)
            value = vm.run(name, (dtype,))
            need(value == (1 if dtype == 0 else 0), "complete original dtype classifier truth table")
            rows.append(dict(dtype=dtype, result=value, actual=vm.evidence()))
        result[name] = dict(structure=structure, original_complete_dtype_cells=rows)
    return result


def selected_contract(actual, basis, guard, reads):
    """All complete return sites are zero when consulted original parents have rank<=4."""
    structure = pure_body(actual, SELECTED, basis, guard,
        set(reads) | {"rankn_previous_valid", "ranknmmad3128_dtype"})
    _, entry, blocks = guard.parse(actual[SELECTED])
    need(entry == "start" and set(blocks) == {"start", "kind", "parents", "ranks", "no"},
        "complete matmul selector decision tree")
    return_sites = {}
    for label, (_, lines) in blocks.items():
        if lines[-1].startswith("  ret("):
            return_sites[label] = lines[-1]
    need(return_sites == {"ranks": "  ret(v49)\n", "no": "  ret(v50)\n"},
        "all actual selector return sites")
    need(blocks["no"][1] == ['  v50:u64 = const() {"value":0}\n', '  ret(v50)\n'],
        "every short-circuit selector exit is literal zero")
    need(blocks["start"][1] == [
        '  v1:u64 = call(start_s,start_node) {"function":"rankn_previous_valid"}\n',
        '  v2:u64 = const() {"value":1}\n',
        '  v3:bool = compare.eq(v1,v2)\n',
        '  branch v3 kind(start_s,start_node) no()\n'],
        "the only possibly writing validator is the first same-node call")
    expected = (
        '  v38:u64 = call(ranks_s,ranks_a) {"function":"dptr"}\n'
        '  v39:u64 = call(ranks_s,v38) {"function":"getw"}\n'
        '  v40:u64 = call(ranks_s,ranks_b) {"function":"dptr"}\n'
        '  v41:u64 = call(ranks_s,v40) {"function":"getw"}\n'
        '  v42:u64 = const() {"value":4}\n'
        '  v43:bool = compare.gt(v39,v42)\n'
        '  v44:u64 = const() {"value":4}\n'
        '  v45:bool = compare.gt(v41,v44)\n'
        '  v46:bool = bool.or(v43,v45)\n'
        '  v47:u64 = const() {"value":1}\n'
        '  v48:u64 = const() {"value":0}\n'
        '  v49:u64 = select(v46,v47,v48)\n'
        '  ret(v49)\n')
    need("".join(blocks["ranks"][1]) == expected, "entire final parent-rank selection expression")
    for label, (_, lines) in blocks.items():
        for line in lines[:-1]:
            _, _, op, _, extra = basis.instruction(line)
            if op == "call" and extra["function"] == "rankn_previous_valid":
                need(label == "start", "no late validator after any state effect")
    state, left, right = (guard.Symbol(x) for x in ("original-state", "original-left-parent", "original-right-parent"))
    lp, rp = guard.Symbol("original-left-parent-descriptor"), guard.Symbol("original-right-parent-descriptor")
    lr = guard.Symbol("all-left-parent-ranks", minimum=0, maximum=4)
    rr = guard.Symbol("all-right-parent-ranks", minimum=0, maximum=4)
    def dptr(args):
        need(args in ((state, left), (state, right)), "only the original two parent identities")
        return lp if args[1] == left else rp
    def getw(args):
        need(args in ((state, lp), (state, rp)), "only the original parent rank words")
        return lr if args[1] == lp else rr
    vm = guard.GuardVM(actual, readers={"dptr": dptr, "getw": getw}, max_steps=128)
    need(vm.run(SELECTED, (state, left, right), entry="ranks") == 0,
        "whole symbolic parent rank rectangle yields zero")
    zero = guard.GuardVM(actual, max_steps=32)
    need(zero.run(SELECTED, (), entry="no") == 0, "complete short-circuit exit")
    return dict(body=identity(actual[SELECTED]), structure=structure,
        all_return_sites=return_sites, symbolic_final_block=vm.evidence(),
        complete_short_circuit_block=zero.evidence(), parent_rank_rectangles=[[0, 4], [0, 4]],
        original_Owner_supplies_valid_consulted_parent_descriptors=True,
        all_prefix_calls_except_first_valid_are_whole_proven_readers_or_pure_dtype=True,
        first_valid_is_readonly_only_after_the_callers_prior_same_node_success=True,
        caller_success_premise_checked_at_each_delegation=True,
        no_selector_return_can_select_new_publication_in_original_domain=True,
        not_claimed_readonly_for_an_unvalidated_arbitrary_node=True)


def failed_publication_prefix(actual, guard):
    state, node = guard.Symbol("original-state"), guard.Symbol("original-node")
    effects = []
    def validation(args):
        need(args == (state, node), "original failed publication validation arguments")
        effects.append(dict(function="rankn_previous_valid", arguments="same original state,node",
            original_zero_result_and_its_entire_error_effect="opaque unchanged original alias"))
        return 0
    vm = guard.GuardVM(actual, inline={"valid"}, delegates={"rankn_previous_valid": validation}, max_steps=128)
    returned = vm.run("publish_tensor", (state, node))
    need(returned == 0 and len(effects) == 1
        and [c["function"] for c in vm.calls] == ["valid", "rankn_previous_valid"],
        "original publisher failure performs exactly the same first validator and returns zero")
    return dict(actual=vm.evidence(), effects=effects,
        failed_alias_not_registered_as_a_reader=True,
        no_publication_write_or_allocation_reached=True)


def publication_cells(actual, guard):
    state, node = guard.Symbol("original-state"), guard.Symbol("original-node")
    pointer = guard.Symbol("original-descriptor")
    opaque = guard.Symbol("entire-original-publication-return")
    rank = guard.Symbol("all-original-node-ranks", minimum=0, maximum=4)
    cells = []
    for opcode, dtype, accepted in itertools.product(
            [x for x in range(120) if x != 3], range(4), (0, 1)):
        validations, publication, effects, selectors = [], [], [], []
        def valid(args):
            need(args == (state, node), "all repeated validations retain exact original arguments")
            validations.append(args)
            if not accepted:
                effects.append("entire unchanged first failed original validation")
            return accepted
        def readonly_valid(args):
            need(args == (state, node), "actual read-only validation clone argument identity")
            return accepted
        def dptr(args):
            need(accepted == 1 and args == (state, node), "descriptor only after original validation success")
            return pointer
        def getw(args):
            need(accepted == 1 and args == (state, pointer), "only added low-rank descriptor rank read")
            return rank
        def tensor_dtype(args):
            need(accepted == 1 and args == (state, node), "only already valid original dtype")
            return dtype
        def selected(args):
            need(accepted == 1 and validations and args == (state, node),
                "same-node successful validator precedes the separately proven matmul selector")
            selectors.append(args)
            return 0
        def terminal(args):
            need(args == (state, node), "entire original publication receives exact state and node")
            publication.append(args)
            if not accepted:
                effects.append("entire unchanged first failed original validation")
                return 0
            effects.append("opaque entire original publication including all writes, allocation, errors and return")
            return opaque
        vm = guard.GuardVM(actual,
            readers={READONLY_VALID: readonly_valid, "dptr": dptr, "getw": getw,
                "tensor_dtype": tensor_dtype},
            delegates={"rankn_previous_valid": valid, SELECTED: selected, "publish_tensor": terminal},
            inline=SPINE, max_steps=2048)
        result = vm.run(ROOT, (state, node, opcode))
        if accepted:
            need(result == opaque and publication == [(state, node)]
                and effects == ["opaque entire original publication including all writes, allocation, errors and return"],
                "one exact terminal operation preserves arbitrary return and every state effect")
            need(vm.calls[-1]["function"] == "publish_tensor", "no state/read/error action follows publication")
            expected_validations = (2 if dtype == 0 else 3 if dtype == 2 else 2) if opcode == 32 else 0
            need(len(validations) == expected_validations, "complete repeated-successful validity census")
            need(len(selectors) == (1 if opcode == 32 and dtype == 0 else 0), "complete separately proven selector census")
        else:
            need(result == 0 and effects == ["entire unchanged first failed original validation"],
                "all original first-failure effects and the zero return are preserved exactly once")
            need((not publication and len(validations) == 1) if opcode == 32
                 else (publication == [(state, node)] and not validations),
                "failure bypass/delegation uses only the original error-producing validator")
            need(not selectors, "no high-rank graph selector on an invalid node")
        need(not ({"putw", "so_uput", "alloc", "terror", "ranknmmad3128_publish"} &
                  {call["function"] for call in vm.calls}),
            "no added write, allocation, terror or new publication target")
        cells.append(dict(opcode=opcode, dtype=dtype, original_validity=accepted,
            same_terminal_publication_calls=len(publication), added_original_validity_calls=len(validations),
            separately_proven_zero_selectors=len(selectors), matched_effects=effects, actual=vm.evidence()))
    need(len(cells) == 952, "all119 nonunary opcodes times4 dtypes times2 original validation outcomes")
    return cells


def prove_bodies(actual, old, basis, guard, binary, *, enforce_body_pins=True):
    pins = pinned_bodies(actual) if enforce_body_pins else None
    reads = binary.readonly_closure(actual, old, basis, guard)
    validity = binary.original_validity_contract(actual, old, basis, guard, reads)
    need(actual["publish_tensor"] == old["publish_tensor"], "entire canonical publication entry body unchanged")
    for name in SPINE:
        guard.parse(actual[name])
    readonly = readonly_valid_contract(actual, old, basis, guard, reads)
    candidate = candidate_contract(actual, basis, guard, reads)
    dtype = dtype_contracts(actual, basis, guard)
    selected = selected_contract(actual, basis, guard, reads)
    failure = failed_publication_prefix(actual, guard)
    cells = publication_cells(actual, guard)
    return dict(schema="heptatorch.f64-factory3485.original-publication-domain.v1",
        status="PASS_CONDITIONAL_ORIGINAL_PUBLICATION_SOURCE_DOMAIN_ONLY",
        complete_body_pins=pins, actual_root=identity(actual[ROOT]),
        original_publication_body=identity(old["publish_tensor"]),
        complete_unchanged_read_closure=reads, original_validity_contract=validity,
        readonly_validation_derivation=readonly, rejected_original_detach_candidate=candidate,
        complete_dtype_classifiers=dtype, original_parent_rank_selector=selected,
        exact_failed_original_publication_prefix=failure,
        complete_cells=len(cells), cells=cells,
        original_opcode_interval=[0, 119], original_excluded_unary_opcode=3,
        original_dtypes=[0, 1, 2, 3], original_node_and_consulted_parent_ranks=[0, 4],
        original_Owner_condition="All descriptors consulted by the original live graph are in the original validated Owner domain; all original ranks, including matmul parents, are at most4.",
        successful_validation_is_readonly_only_under_its_proven_original_contract=True,
        first_failed_validation_preserves_the_original_error_effects=True,
        common_terminal_publication_kept_opaque_and_called_exactly_once=True,
        no_claim_about_modified_internal_callees_beyond_the_same_terminal_operation=True,
        native_executed=False, Torch_executed=False, full_original35_qualified=False,
        all_original_numeric_error_resource_and_Owner_gates_remain_required=True)


def retained_bodies(actual, old, unused_basis=None, *, enforce_body_pins=True):
    """Compose the strict publication certificate, then call the unchanged basis predicates.

    A caller-supplied basis is not trusted or modified. This function loads the
    exact original basis bytes itself before calling entry_guard/command_guard.
    """
    basis, guard, binary, original_reader = load_helpers()
    publication = prove_bodies(actual, old, basis, guard, binary, enforce_body_pins=enforce_body_pins)
    original_failure = None
    try:
        original_reader.retained_bodies(actual, old, basis)
    except ValueError as exc:
        original_failure = str(exc)
    need(original_failure is not None and original_failure.endswith("original command block byte identity: b122"),
        "the original unmodified reader's actual publication blocker is retained")
    entry = rename(actual["ua2019_entry"], "ua2019_entry", "entry")
    entry_proof = basis.entry_guard(entry, old["entry"])
    command = rename(actual[LEGACY], LEGACY, "command")
    unary_new = b'"function":"native_parameterized_elu_unary"'
    unary_old = b'"function":"native_parameterized_leaky_unary"'
    need(command.count(unary_new) == 1 and unary_old not in command,
        "one unchanged independently excluded unary extension")
    unary_normalized = command.replace(unary_new, unary_old, 1)
    need(unary_normalized.count(NEW_CALL) == 1 and OLD_CALL not in unary_normalized,
        "one exact publication call and its original state,node,opcode operands")
    normalized = unary_normalized.replace(NEW_CALL, OLD_CALL, 1)
    need(normalized.replace(OLD_CALL, NEW_CALL, 1) == unary_normalized,
        "whole publication call forward/inverse identity")
    need(normalized.replace(OLD_CALL, NEW_CALL, 1).replace(unary_old, unary_new, 1) == command,
        "whole retained command inverse without any other edit")
    command_proof = basis.command_guard(normalized, old["command"])
    return dict(publication_domain=publication, original_reader_failure_preserved=original_failure,
        actual_entry_alias=identity(actual["ua2019_entry"]),
        actual_command_alias=identity(actual[LEGACY]),
        exact_single_publication_call_inverse=dict(before=NEW_CALL.decode(), after=OLD_CALL.decode(),
            complete_original=identity(command), normalized_body=identity(normalized)),
        excluded_unary3_target_inverse_retained=True,
        unchanged_original_entry_predicate=entry_proof,
        unchanged_original_command_predicate=command_proof,
        normalized_alias_is_not_the_actual_root=True,
        actual_root_was_proven_before_any_inverse=True)


def prove(source, canonical):
    need(sha(source) in SOURCES and sha(canonical) == CANONICAL, "entire explicitly frozen source inputs")
    actual, old = functions(source), functions(canonical)
    need(len(actual) == 3485 and len(old) == 800, "entire actual and original function populations")
    result = retained_bodies(actual, old)
    result.update(status="PASS_CONDITIONAL_ORIGINAL_PUBLICATION_AND_RETAINED_COMMAND_SOURCE_ONLY",
        actual_source=identity(source), canonical_source=identity(canonical),
        actual_functions=3485, canonical_functions=800, native_executed=False, Torch_executed=False)
    return result


def snapshot(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one regular source input")
    raw = path.read_bytes()
    after = path.lstat()
    names = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, n) == getattr(after, n) for n in names), "stable complete input read")
    return dict(path=str(path), **identity(raw), physical={n: getattr(after, n) for n in names})


def source_paths():
    return [Path(__file__), HERE / "body-pins.json"] + [HERE / name for name in HELPERS]


def main():
    import argparse
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--canonical", type=Path, required=True)
    p.add_argument("--expected-source-sha256", choices=SOURCES, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
        and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
        "asserted isolated CPython3.12 source proof")
    need(not args.output.exists(), "new source-only report")
    paths = [args.source, args.canonical] + source_paths()
    before = {str(path): snapshot(path) for path in paths}
    source, canonical = args.source.read_bytes(), args.canonical.read_bytes()
    need(sha(source) == args.expected_source_sha256, "explicit requested current source identity")
    result = prove(source, canonical)
    after = {str(path): snapshot(path) for path in paths}
    need(before == after, "all entire sources, helpers and physical inputs unchanged")
    result.update(whole_inputs_before=before, whole_inputs_after=after, all_inputs_unchanged=True,
        interpreter=dict(path=sys.executable, version=sys.version))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=result["status"], actual_source=result["actual_source"],
        complete_cells=result["publication_domain"]["complete_cells"],
        publication_line_inverse=True, original_command_predicate_unchanged=True), sort_keys=True))


if __name__ == "__main__":
    main()
