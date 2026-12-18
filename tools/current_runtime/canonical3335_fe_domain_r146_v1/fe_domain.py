"""Admit the actual 3335 wrappers for the original two complete FE packets.

The original 99-function proof is executed unchanged against its separately
identified canonical800 source. Actual 3335 is checked independently: 88
aggregate bodies and two linked leaves are unchanged; nine changed bodies
have full inverses or complete guarded delegation proofs. No canonical body
is presented as an actual body. The original numerical and complete Owner
predicate must still execute on the new ELF.
"""
import hashlib
import itertools
import json
from pathlib import Path
import re
import types

SOURCE = "07a3ea8703cc5a7ae5b4f79a60678495544ff35cd607396d33a8f2fc12f4ebad"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
BASIS = "82deed4509ad86400edb7bd4b8b6d843080b0d57c363d69409ca540604a732ac"
PARTITION = "d0ae20c11f2e3971c8bb02878b6926337b9d452eed28b0764858c80fdf02f54b"
CONTRACT_SEMANTIC = "51e858b94f581eb5848f5ced8a4249a8cdeee1377dd8eaf47a3bd470dd1f3cc8"
TOMBSTONE_SEMANTIC = "fd1dc63897ea7a91643da54e345a9763ac0036f05c277af45a469fb3b8013c08"
CHANGED = frozenset(("dtype_original_graph_node_release", "gradient_binding",
    "retained_publish_original", "retained_row_release_original",
    "scalar_previous_typed_from_wire", "tensor_row_release",
    "to_view_base_release", "typed_descriptor", "valid"))
ALIASES = {
    "ua2019_dtype_original_graph_node_release": "dtype_original_graph_node_release",
    "tb221_previous_graph_node_release": "dtype_original_graph_node_release",
    "ua2019_gradient_binding": "gradient_binding",
    "rankn_previous_retained_row_release_original": "retained_row_release_original",
    "f64ad_previous_scalar_previous_typed_from_wire": "scalar_previous_typed_from_wire",
    "tad218_previous_tensor_row_release": "tensor_row_release",
    "ua2019_tensor_row_release": "tensor_row_release",
    "tb221_previous_tensor_row_release": "tensor_row_release",
    "f64ad_previous_typed_descriptor": "typed_descriptor",
    "rankn_previous_valid": "valid",
}


def need(value, message):
    if not value:
        raise ValueError("actual successor FE99 domain: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def semantic(value):
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def source_paths():
    here = Path(__file__).resolve().parent
    return [here / name for name in
            ("fe_domain.py", "fe_partition.py", "fe_routes_basis.py", "bounded_guard.py")]


def load(name, expected, filename):
    path = Path(__file__).with_name(filename)
    raw = path.read_bytes()
    need(sha(raw) == expected, "complete dependency before import: " + filename)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "unchanged dependency after import: " + filename)
    return module


def functions(raw):
    rows = list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n', raw, re.M | re.S))
    result = {m[1].decode(): m[0] for m in rows}
    need(result and len(result) == len(rows), "all complete uniquely named HIA bodies")
    return result


def calls(body):
    return [x.decode() for x in re.findall(rb'call\([^\n]*\)\s+\{"function":"([^"]+)"\}', body)]


def identity(body):
    return dict(bytes=len(body), sha256=sha(body), calls=calls(body))


def rename(body, before, after):
    prefix = ("fn " + before + "(").encode()
    need(body.startswith(prefix), "exact alias declaration: " + before)
    return ("fn " + after + "(").encode() + body[len(prefix):]


def once(body, new, old):
    need(body.count(new) == 1, "one complete inverse occurrence")
    return body.replace(new, old, 1)


def block(body, label):
    matches = list(re.finditer(rb'^block ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\)\n', body, re.M))
    selected = [(i, m) for i, m in enumerate(matches) if m[1].decode() == label]
    need(len(selected) == 1, "one complete block: " + label)
    i, m = selected[0]
    end = matches[i + 1].start() if i + 1 < len(matches) else len(body) - len(b"end\n")
    return body[m.start():end]


def terminal_cut(body, label, value):
    """Explicit proof-only cut at an unchanged continuation, with full inverse."""
    original = block(body, label)
    header = original.splitlines(True)[0]
    replacement = header + ("  fe_cut:u64 = const() {\"value\":" + str(value)
                            + "}\n  ret(fe_cut)\n").encode()
    derived = once(body, original, replacement)
    need(once(derived, replacement, original) == body, "complete proof-only cut inverse")
    return derived, dict(block=label, original_sha256=sha(original),
                         replacement_sha256=sha(replacement), complete_inverse=True)


def complete_inverses(actual, old):
    aliases = {}
    for alias, original in ALIASES.items():
        need(rename(actual[alias], alias, original) == old[original],
             "entire canonical alias inverse: " + alias)
        aliases[alias] = dict(original=original, actual=identity(actual[alias]),
                              canonical=identity(old[original]), declaration_only=True,
                              complete_body_inverse=True)
    scalar_added = b'''  f64ad_four:u64 = const() {"value":4}
  f64ad_non_f64:bool = compare.ne(v110,f64ad_four)
  f64ad_non_float:bool = bool.and(v119,f64ad_non_f64)
  halfad_five:u64 = const() {"value":5}
  halfad_six:u64 = const() {"value":6}
  halfad_not_half:bool = compare.ne(v110,halfad_five)
  halfad_not_bf16:bool = compare.ne(v110,halfad_six)
  halfad_not_float1:bool = bool.and(f64ad_non_float,halfad_not_half)
  halfad_not_float2:bool = bool.and(halfad_not_float1,halfad_not_bf16)
  v121:bool = bool.and(halfad_not_float2,v120)
'''
    scalar = once(actual["scalar_previous_typed_from_wire"], scalar_added,
                  b"  v121:bool = bool.and(v119,v120)\n")
    need(scalar == old["scalar_previous_typed_from_wire"], "entire scalar wire guard inverse")
    view = once(actual["to_view_base_release"],
                b'{"function":"rankn_adview_common_private_base"}',
                b'{"function":"private_tensor"}')
    need(view == old["to_view_base_release"], "entire view-release single-callee inverse")
    grad = once(rename(actual["ua2071_gradient_binding"], "ua2071_gradient_binding", "gradient_binding"),
                b'{"function":"tb220_private_gradient"}', b'{"function":"private_tensor"}')
    need(grad == old["gradient_binding"], "entire family220 gradient single-callee inverse")
    publication = actual["retained_publish_original"]
    publication = once(publication,
        b"  branch v28 b5(v19,v20,v21) protocol_nonzero(v19,v21,v26)\n",
        b"  branch v28 b5(v19,v20,v21) b15(v19,v21)\n")
    protocol = b'''block protocol_nonzero(pns:mutbuf,pnp:u64,pnr:u64)
  pntwo:u64 = const() {"value":2}
  pnold:bool = compare.le(pnr,pntwo)
  branch pnold b15(pns,pnp) protocol_existing(pns,pnp,pnr)
block protocol_existing(pes:mutbuf,pep:u64,per:u64)
  pec:u64 = call(per) {"function":"native_softmin_protocol_public_count"}
  pez:u64 = const() {"value":0}
  pebad:bool = compare.eq(pec,pez)
  branch pebad protocol_invalid(pes) b15(pes,pep)
block protocol_invalid(pis:mutbuf)
  pie:u64 = const() {"value":9}
  pir:u64 = call(pis,pie) {"function":"terror"}
  ret(pir)
'''
    publication = once(publication, protocol, b"")
    new_write = b'''  previous_public_word:u64 = call(v158,v162) {"function":"getw"}
  previous_public_count:u64 = call(previous_public_word) {"function":"native_softmin_protocol_public_count"}
  already_public:bool = compare.ge(previous_public_count,v163)
  public_word:u64 = select(already_public,previous_public_word,v163)
  v164:u64 = call(v158,v162,public_word) {"function":"putw"}
'''
    publication = once(publication, new_write,
                       b'  v164:u64 = call(v158,v162,v163) {"function":"putw"}\n')
    need(publication == old["retained_publish_original"], "entire publication protocol inverse")
    return dict(exact_canonical_aliases=aliases, in_place_complete_inverses={
        "scalar_previous_typed_from_wire": dict(complete_inverse=True, edits=1, canonical_sha256=sha(scalar)),
        "to_view_base_release": dict(complete_inverse=True, edits=1, canonical_sha256=sha(view)),
        "ua2071_gradient_binding": dict(complete_inverse=True, declaration_and_one_callee=True,
                                        canonical_sha256=sha(grad)),
        "retained_publish_original": dict(complete_inverse=True, edits=3,
                                           canonical_sha256=sha(publication))})


def closure(bodies, root):
    pending, found = [root], set()
    while pending:
        name = pending.pop()
        if name in found:
            continue
        need(name in bodies, "complete actual call closure: " + name)
        found.add(name)
        pending.extend(calls(bodies[name]))
    return sorted(found)


def pure_closure(actual, support, contract):
    # The support unit has private definitions with aggregate names. Only the
    # two declared external leaves participate in the aggregate call graph.
    # Never shadow actual aggregate bodies with support-local names.
    need(not ({"round_f16", "round_bf16"} & set(actual)), "rounding leaves remain external")
    all_bodies = dict(actual, **{n:support[n] for n in ("round_f16", "round_bf16")})
    reports = {}
    for root, expected in contract['pure_subtrees_without_descriptor_constructors'].items():
        found = closure(all_bodies, root)
        normalized = sorted({"valid" if n == "rankn_previous_valid" else n for n in found})
        need(normalized == expected and not set(found).intersection({
            "typed_descriptor", "scalar_previous_typed_descriptor", "typed_from_wire",
            "scalar_previous_typed_from_wire"}), "entire actual FE pure subtree: " + root)
        need(set(found) - set(expected) <= {"rankn_previous_valid"},
             "only the full-inverse valid alias extends the original pure subtree")
        reports[root] = dict(actual_functions=found, canonical_functions=expected,
            complete_body_identities={n: identity(all_bodies[n]) for n in found},
            exact_alias_normalization={"rankn_previous_valid": "valid"},
            no_descriptor_constructor=True, unknown_names_discarded=False)
    return reports


def geometry_readonly(actual):
    names = closure(actual, "u1542_rankn_adview_geometry_valid")
    need(len(names) == 20, "entire original geometry predicate subtree")
    allowed = {"const", "call", "buffer.load", "bit.and", "bit.or", "bool.and", "bool.or",
               "compare.eq", "compare.ge", "compare.gt", "compare.le", "compare.lt", "compare.ne",
               "int.add.wrap", "int.sub.wrap", "int.mul.wrap", "int.div.checked", "int.rem.checked",
               "int.shl.checked", "int.shr.checked", "int.cast", "select"}
    identities = {}
    for name in names:
        body = actual[name]
        ops = {x.decode() for x in re.findall(rb'^  \w+:\w+ = ([A-Za-z0-9_.]+)\(', body, re.M)}
        need(ops <= allowed and not re.search(rb'buffer\.(?:store|fill|resize)', body),
             "all geometry operations are reads or pure checked arithmetic: " + name)
        identities[name] = dict(identity(body), operations=sorted(ops))
    # Its return is used by these complete entry blocks only as result == 1.
    # 0 represents every other return value, not a guessed geometry outcome.
    pattern = re.compile(rb'^block start\((\w+):mutbuf,(\w+):u64\)\n'
        rb'  (\w+):u64 = call\(\1,\2\) \{"function":"u1542_rankn_adview_geometry_valid"\}\n'
        rb'  (\w+):u64 = const\(\) \{"value":1\}\n'
        rb'  (\w+):bool = compare.eq\(\3,\4\)\n'
        rb'  branch \5 ok0\(\1,\2\) bad\(\)\n$')
    consumers = ("strided60015_header", "typedinline2757_previous_header", "typedinline2757_header")
    for name in consumers:
        need(pattern.fullmatch(block(actual[name], "start")) is not None,
             "full geometry-return equality partition and unchanged arguments: " + name)
    return dict(root="u1542_rankn_adview_geometry_valid", functions=identities,
                complete_readonly_closure=True, constructors_or_writes=False,
                return_partition=["equal to 1", "different from 1"],
                consumer_entries={n: sha(block(actual[n], "start")) for n in consumers},
                ordinary_FE_constructor_owner_invariants_required=True)


def guard_proofs(actual, old, partition, tombstone):
    g = partition.load_guard()
    S = g.Symbol("state")
    X = g.Symbol("allocated_descriptor_index", minimum=1)
    # dptr is a logical address and may carry the original bit63 pool tag.
    # A complete live/retired 672-byte descriptor fits without unsigned wrap;
    # this deliberately covers both tagged and untagged original addresses.
    D = g.Symbol("descriptor_address", minimum=1, maximum=g.U64_MAX - 672)
    T = g.Symbol("original_tensor_token", minimum=1)
    # The original full Owner predicate admits an entire 64-byte Tensor row,
    # so every read through +56 and its last byte fits without wrap as well.
    R = g.Symbol("original_tensor_row_address", minimum=1, maximum=g.U64_MAX - 64)
    INC = g.Symbol("original_incarnation", minimum=1)
    NEXT = g.Symbol("next_descriptor_index", minimum=1)
    LEGACY = g.Symbol("unmodified_legacy_return")
    SHAPE = g.Symbol("original_shape_address")
    reports = []
    zero_offsets = {24, 32, 40, 48, 56, 80, 88, 208, 312, 360, 384, 392, 400,
                    600, 608, 624, 632, 640, 648, 656, 664}
    # This check binds every zero used below to the complete 84-word original
    # tombstone/constructor contract; liveness/publication are partitioned.
    need(len(tombstone['expected_descriptor_words']) == 84
         and all(tombstone['expected_descriptor_words'][p // 8] == 0 for p in zero_offsets),
         "all guard zero fields occur in the entire original descriptor derivation")

    def run_case(name, dtype, family=0, life=1, owned=1, geometry=0,
                 public=2, valid_result=1, arguments=None, entry=None, bodies=None,
                 expected=None, expected_alias=None, alias_arguments=None):
        body_map = actual if bodies is None else bodies
        arguments = (S, X) if arguments is None else tuple(arguments)
        seen_runs = []

        def make_vm():
            read_log, delegated = [], []
            fields = {p: 0 for p in zero_offsets}
            fields.update({0: 1, 8: 2, 64: X, 96: 2, 128: 1, 192: T, 200: public,
                           224: g.Symbol("original_version_token", minimum=1),
                           240: life, 304: owned, 320: INC, 576: dtype})

            def dptr(args):
                need(args == (S, X), "dptr preserves the complete original state/node arguments")
                read_log.append(dict(function="dptr", arguments=partition.serial(args, g)))
                return D

            def getw(args):
                need(len(args) == 2 and args[0] == S, "read from the original state only")
                address = args[1]
                if type(address) is int:
                    need(address in (8, 4088), "explicit original state header field")
                    value = NEXT if address == 8 else family
                    origin = "original next descriptor bound" if address == 8 else "admitted entry family"
                else:
                    need(isinstance(address, g.Symbol) and address.name == D.name
                         and address.offset in fields, "explicit complete FE descriptor field")
                    value = fields[address.offset]
                    origin = "original constructor/retirement 84-word contract"
                read_log.append(dict(function="getw", address=partition.serial(address, g),
                                     value=partition.serial(value, g), origin=origin))
                return value

            def slot(args):
                need(args == (S, 1, T), "original Tensor kind/token lookup, no fabricated handle")
                return R

            def owner_get(args):
                need(len(args) == 2 and args[0] == S and isinstance(args[1], g.Symbol)
                     and args[1].name == R.name and args[1].offset in (48, 56),
                     "original complete owner row identity or flags")
                return X if args[1].offset == 48 else 0

            def geometry_result(args):
                need(args == (S, X), "full readonly geometry subtree receives unchanged arguments")
                return geometry

            def delegate(alias):
                def record(args):
                    if alias == "rankn_previous_valid":
                        need(args == (S, X), "original valid arguments")
                        value = valid_result
                    else:
                        need(expected_alias is not None and ALIASES[alias] == expected_alias
                             and args == tuple(alias_arguments or arguments),
                             "one expected full-inverse legacy delegate with every original argument")
                        value = LEGACY
                    delegated.append(dict(alias=alias, original=ALIASES[alias],
                                          arguments=partition.serial(args, g), returned=partition.serial(value, g)))
                    return value
                return record

            delegate_names = {n for n in ALIASES if ALIASES[n] in {
                "dtype_original_graph_node_release", "tensor_row_release", "typed_descriptor",
                "retained_row_release_original", "valid"}}
            readers = dict(dptr=dptr, getw=getw, so_slot_lookup=slot, so_uget=owner_get,
                           u1542_rankn_adview_geometry_valid=geometry_result)
            delegates = {n: delegate(n) for n in delegate_names}
            vm = g.GuardVM(body_map, readers=readers, delegates=delegates,
                           inline=set(body_map) - set(readers) - set(delegates), max_steps=4096)
            vm.fe_read_log, vm.fe_delegated = read_log, delegated
            seen_runs.append(vm)
            return vm

        def check(value, vm):
            if expected_alias is None:
                need(value == expected and not vm.fe_delegated,
                     "the entire actual path returns the expected guard result without mutation/delegation")
            else:
                need(value == LEGACY and len(vm.fe_delegated) == 1
                     and vm.fe_delegated[0]['original'] == expected_alias,
                     "exactly one complete original delegate and unchanged return identity: " +
                     json.dumps(dict(function=name, dtype=dtype, family=family, life=life,
                         owned=owned, geometry=geometry, public=public, expected_alias=expected_alias,
                         returned=partition.serial(value,g), delegated=vm.fe_delegated,
                         field_reads=vm.fe_read_log, evidence=vm.evidence()), sort_keys=True))
            return dict(field_reads=vm.fe_read_log, legacy_delegations=vm.fe_delegated,
                        original_arguments_preserved=True,
                        no_new_owner_or_tensor_mutation=True)

        proof = partition.complete(g, make_vm, name, arguments, check, entry=entry)
        # Every completed leaf has its own complete guard trace. Failed-prefix
        # replays are exploration bookkeeping, never counted as admitted leaves.
        proof.update(function=name, dtype=dtype, family=family, live=life, owned=owned,
                     geometry_return_class=geometry, public_marker=public,
                     expected_legacy=expected_alias, expected_return=partition.serial(expected, g),
                     field_contract="original exact FE 84-word constructor/retirement and all-eight-owner predicate")
        reports.append(proof)

    for dtype, family, life, owned, geometry in itertools.product((0, 5, 6), (0, 217, 220), (0, 1), (0, 1), (0, 1)):
        for name in ("dtype_original_graph_node_release", "tensor_row_release", "retained_row_release_original"):
            run_case(name, dtype, family, life, owned, geometry, expected_alias=name)
        run_case("gradient_binding", dtype, family, life, owned, geometry, expected=0)
        run_case("to_view_base_release", dtype, family, life, owned, geometry, expected=1)
    for dtype in (0, 5, 6):
        args = (S, 1, SHAPE, 0, 1, dtype)
        run_case("typed_descriptor", dtype, arguments=args, expected_alias="typed_descriptor")
    for old_result in (0, 1):
        def valid_case(dtype):
            # valid is a guard around an entire original validation call. The
            # original returns are exhausted without pretending to run it.
            def make_vm():
                def old_valid(args):
                    need(args == (S, X), "valid preserves original arguments")
                    return old_result
                def dp(args):
                    need(args == (S, X), "valid dptr arguments")
                    return D
                def rank(args):
                    need(args == (S, D), "valid reads only the original descriptor rank")
                    return 1
                return g.GuardVM(actual, readers={"dptr":dp,"getw":rank},
                    delegates={"rankn_previous_valid":old_valid},
                    inline={"valid"})
            p = partition.complete(g, make_vm, "valid", (S, X),
                lambda value, vm: need(value == old_result, "valid returns the entire old result unchanged"))
            p.update(function="valid", dtype=dtype, original_return=old_result)
            reports.append(p)
        valid_case(0)

    cuts = []
    # The three changed in-place regions have exact whole-body inverses above.
    # Cut only unchanged continuations, never a numeric or Owner assertion.
    for origin, body in (("actual", actual["scalar_previous_typed_from_wire"]),
                         ("canonical", old["scalar_previous_typed_from_wire"])):
        for label, result in (("b13", 13), ("b14", 14)):
            body, cut = terminal_cut(body, label, result)
            cuts.append(dict(function="scalar_previous_typed_from_wire", origin=origin, **cut))
        mapping = dict(actual, scalar_previous_typed_from_wire=body)
        for dtype in (0, 5, 6):
            args = (g.Symbol("wire"), S, dtype, g.Symbol("wire_offset"),
                    g.Symbol("wire_payload_floor"), 4 if dtype == 0 else 2, 1, 0)
            run_case("scalar_previous_typed_from_wire", dtype, arguments=args, entry="b12",
                     bodies=mapping, expected=14)
    for origin, body in (("actual", actual["retained_publish_original"]),
                         ("canonical", old["retained_publish_original"])):
        for label, result in (("b5", 5), ("b15", 15)):
            body, cut = terminal_cut(body, label, result)
            cuts.append(dict(function="retained_publish_original", origin=origin, **cut))
        mapping = dict(actual, retained_publish_original=body)
        for public in (0, 1, 2):
            run_case("retained_publish_original", 0, public=public, arguments=(S, X, D),
                     entry="b4", bodies=mapping, expected=5 if public == 0 else 15)
    body = actual["retained_publish_original"]
    original_tail = b'''  v164:u64 = call(v158,v162,public_word) {"function":"putw"}
  v165:u64 = const() {"value":192}
  v166:u64 = int.add.wrap(v160,v165)
  v167:u64 = call(v158,v166) {"function":"getw"}
  ret(v167)
'''
    replacement = b"  ret(public_word)\n"
    sliced = once(body, original_tail, replacement)
    need(once(sliced, replacement, original_tail) == body, "entire publication pre-store slice inverse")
    need(block(old["retained_publish_original"], "b15").count(
        b'  v164:u64 = call(v158,v162,v163) {"function":"putw"}\n') == 1,
        "canonical publication writes exactly one to the same state/address")
    cuts.append(dict(function="retained_publish_original", block="b15", purpose="prove exact pending store value",
                     original_tail_sha256=sha(original_tail), complete_inverse=True))
    for public in (0, 1, 2):
        run_case("retained_publish_original", 0, public=public, arguments=(S, D), entry="b15",
                 bodies=dict(actual, retained_publish_original=sliced), expected=1)
    return dict(domain=dict(factory_dtypes=[5, 6], promotion_and_result_dtype=0,
        rank=1, shape=[2], count=2, requires_grad=0, operation=0,
        family_partition=[0, 217, 220], live_partition=[0, 1], owned_partition=[0, 1],
        public_marker_partition=[0, 1, 2], no_gradient_or_parent_or_view_edges=True,
        descriptor_address_bounds=dict(minimum=1, maximum=g.U64_MAX-672, complete_bytes=672,
            bit63_tag_allowed=True, maximum_guard_offset=664, final_read_bytes=8,
            unsigned_address_wrap_excluded_by_complete_original_descriptor=True),
        tensor_row_address_bounds=dict(minimum=1, maximum=g.U64_MAX-64, complete_bytes=64,
            maximum_guard_offset=56, final_read_bytes=8,
            unsigned_address_wrap_excluded_by_complete_original_owner_row=True),
        dynamic_indices_tokens_incarnations_and_addresses="opaque full original values; no observed handles hardcoded"),
        complete_guard_proofs=reports, complete_guard_cases=len(reports),
        total_completed_leaves=sum(p['leaf_count'] for p in reports),
        unfinished_branches=0, discarded_branches=0, proof_only_continuation_cuts=cuts,
        no_mutation_primitive_admitted_as_reader=True, no_tensor_kernel_interpreted=True)


def prove_bodies(source, canonical, support, contract, tombstone, names):
    producer_before = {str(p): dict(bytes=len(p.read_bytes()), sha256=sha(p.read_bytes()))
                       for p in source_paths()}
    need(type(source) is bytes and len(source) == 10930800 and sha(source) == SOURCE,
         "entire fixed actual 3335 source, not a digest substituted for an inverse")
    need(type(canonical) is bytes and len(canonical) == 2664217 and sha(canonical) == CANONICAL,
         "entire separately identified canonical800 source")
    need(semantic(contract) == CONTRACT_SEMANTIC and semantic(tombstone) == TOMBSTONE_SEMANTIC,
         "every field of both fixed original allocation/retirement contracts")
    basis = load("_fe99_historical_basis", BASIS, "fe_routes_basis.py")
    partition = load("_fe99_partition", PARTITION, "fe_partition.py")
    # This call is intentionally historical. Actual source never enters it.
    historical = basis.prove_bodies(canonical, canonical, support, contract, tombstone, names)
    actual, old, linked = functions(source), functions(canonical), functions(support)
    requested = sorted(set(names))
    need(requested == basis.selected_names(contract, tombstone) and len(requested) == 99,
         "all 99 original selected functions, with no filtering")
    aggregate = sorted(set(requested) - set(basis.SUPPORT_LEAVES))
    need(len(actual) == 3335 and len(old) == 800 and len(linked) == 18
         and set(requested) - set(actual) == basis.SUPPORT_LEAVES,
         "complete actual/canonical/support census and exact two external leaves")
    changed = {name for name in aggregate if actual[name] != old[name]}
    need(changed == CHANGED and len(aggregate) - len(changed) == 88,
         "exactly the nine declared actual wrappers and 88 untouched bodies")
    inverses = complete_inverses(actual, old)
    pure = pure_closure(actual, linked, contract)
    geometry = geometry_readonly(actual)
    guards = guard_proofs(actual, old, partition, tombstone)
    producer_after = {str(p): dict(bytes=len(p.read_bytes()), sha256=sha(p.read_bytes()))
                      for p in source_paths()}
    need(producer_before == producer_after, "all four complete source-admission producers unchanged")
    return dict(schema="heptatorch.successor3335.actual-fe99-domain.r146.v1",
        selected_functions=99, aggregate_functions=97, linked_support_functions=2,
        actual_functions=3335, canonical_functions=800,
        actual_source_sha256=sha(source), canonical_source_sha256=sha(canonical),
        source_admission_producers_before_after=producer_before,
        historical800_only_complete_original_proof=historical,
        unchanged_actual_body_sha256={n:sha(actual[n]) for n in aggregate if n not in changed},
        changed_actual_body_identities={n:identity(actual[n]) for n in sorted(changed)},
        actual_linked_support_leaves=historical['actual_linked_support_leaves'],
        actual_pure_subtrees_without_descriptor_constructors=pure,
        complete_actual_wrapper_inverses=inverses, complete_geometry_readonly_subtree=geometry,
        actual_FE_domain=guards, original_descriptor_allocations=3,
        original_new_live_tensors=2, original_unpublished_promotion_retirements=1,
        original_complete_owner_tables=8, original_promotion_descriptor_words=84,
        original_numeric_FE_owner_and_tombstone_predicates_must_execute=True,
        actual_full_cold_object_and_link_binding_still_required=True,
        unknown_names_discarded=False, changed_bodies_admitted=True,
        historical_bodies_substituted_for_actual_bodies=False,
        native_execution_performed=False, Torch_executed=False,
        numerical_qualification_transferred=False)


def main():
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--canonical", type=Path, required=True)
    p.add_argument("--support", type=Path, required=True)
    p.add_argument("--contract", type=Path, required=True)
    p.add_argument("--tombstone", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    paths = (a.source, a.canonical, a.support, a.contract, a.tombstone)
    before = {str(x.resolve()):sha(x.read_bytes()) for x in paths}
    contract, tombstone = json.loads(a.contract.read_bytes()), json.loads(a.tombstone.read_bytes())
    basis = load("_fe99_names_basis", BASIS, "fe_routes_basis.py")
    result = prove_bodies(a.source.read_bytes(), a.canonical.read_bytes(), a.support.read_bytes(),
                          contract, tombstone, basis.selected_names(contract, tombstone))
    after = {str(x.resolve()):sha(x.read_bytes()) for x in paths}
    need(before == after, "all original full inputs unchanged before/after")
    need(not a.output.exists(), "new independent result destination")
    result['complete_input_before_after'] = before
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(dict(status="PASS_ACTUAL_FE99_SOURCE_DOMAIN_ONLY", output=str(a.output),
                          source_sha256=SOURCE, guard_cases=result['actual_FE_domain']['complete_guard_cases'],
                          leaves=result['actual_FE_domain']['total_completed_leaves'],
                          native_execution_performed=False), sort_keys=True))


if __name__ == "__main__":
    main()
