"""Admit the actual 3397 wrappers for the original two complete FE packets.

The original 99-function proof is executed unchanged against its separately
identified canonical800 source. Actual 3397 is checked independently: 88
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

SOURCE = "a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569"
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


def original_fe_release_preconditions(actual, old, partition, contract, tombstone):
    """Prove the caller predicates for extra validation before original FE release."""
    for name in ("graph_collect_since", "graph_node_release", "scalar_previous_typed_descriptor"):
        need(actual[name] == old[name], "whole original FE caller/allocator unchanged: " + name)
    callers = sorted(name for name, body in actual.items() if
                     b'{"function":"graph_node_release"}' in body)
    need(callers == ["graph_collect_since"], "all actual graph-release callers are the checked collector")
    need(contract["successful_descriptor_allocations"] == 3
         and contract["unpublished_released_temporaries"] == 1
         and contract["exact_input"]["requires_grad"] is False,
         "entire fixed successful original FE allocation domain")
    allocation = block(actual["scalar_previous_typed_descriptor"], "b37")
    owned_write = b'''  v481:u64 = const() {"value":304}
  v482:u64 = int.add.wrap(v458,v481)
  v483:u64 = const() {"value":1}
  v484:u64 = call(v446,v482,v483) {"function":"putw"}
'''
    need(allocation.count(owned_write) == 1, "successful original allocator sets owned before publication")
    next_block = b'''block b50(v759:mutbuf,v767:u64)
  v774:u64 = const() {"value":8}
  v775:u64 = const() {"value":1}
  v776:u64 = int.add.wrap(v767,v775)
  v777:u64 = call(v759,v774,v776) {"function":"putw"}
  ret(v767)
'''
    need(block(actual["scalar_previous_typed_descriptor"], "b50") == next_block,
         "whole successful original return advances next beyond its allocated index")
    g = partition.load_guard()
    S, X = g.Symbol("state"), g.Symbol("allocated_descriptor_index", minimum=1)
    D = g.Symbol("descriptor_address", minimum=1, maximum=g.U64_MAX-672)
    counter = g.Symbol("collector_counter")
    facts, cuts = [], []
    for entry, stop in (("b2", "b18"), ("b28", "b19")):
        body, cut = terminal_cut(actual["graph_collect_since"], stop, 0)
        cuts.append(dict(function="graph_collect_since", entry=entry, **cut))
        for owned, public, incoming in itertools.product((0,1), (0,1,2), (0,1)):
            reads, writes, called = [], [], []
            def dp(args):
                need(args == (S,X), "entire collector original state/index pair")
                return D
            def get(args):
                need(len(args) == 2 and args[0] == S and isinstance(args[1], g.Symbol)
                     and args[1].name == D.name, "collector reads only its original descriptor")
                off=args[1].offset
                fields={304:owned,200:public,208:incoming,312:0,400:0,88:0}
                need(off in fields, "all collector branch fields declared")
                reads.append(dict(offset=off,value=fields[off]))
                return fields[off]
            def write(args):
                need(len(args)==3 and args[0]==S and isinstance(args[1],g.Symbol)
                     and args[1].name==D.name and args[1].offset in (424,432) and args[2]==0,
                     "only the two original queue-link zero stores before release")
                writes.append(dict(offset=args[1].offset,value=0))
                return 0
            def target(name):
                def invoke(args):
                    need(args==(S,X) and owned==1 and public==0,
                         "every complete original release/enqueue callback has owned1/public0")
                    called.append(dict(function=name,arguments=partition.serial(args,g)))
                    return 1
                return invoke
            vm=g.GuardVM({"graph_collect_since":body},readers={"dptr":dp,"getw":get},
                delegates={"putw":write,**{name:target(name) for name in
                    ("gradient_gc_enqueue","tensor_row_release","graph_node_release")}},
                inline={"graph_collect_since"},max_steps=512)
            args=(S,counter,X) if entry=="b2" else (S,counter,X,D)
            returned=vm.run("graph_collect_since",args,entry=entry)
            need(returned==0 and len(called)==int(owned==1 and public==0),
                 "complete original collector ownership partition, including every unowned state")
            need([x["offset"] for x in writes]==([] if entry=="b2" else [424,432]),
                 "complete unchanged collector queue-write sequence")
            facts.append(dict(entry=entry,owned=owned,public=public,incoming=incoming,
                callbacks=called,reads=reads,writes=writes,evidence=vm.evidence()))
    return dict(actual_caller_identities={n:identity(actual[n]) for n in
        ("graph_collect_since","graph_node_release","scalar_previous_typed_descriptor")},
        all_graph_node_release_callers=callers,whole_original_caller_and_allocator_equality=True,
        collector_partition_cases=len(facts),cases=facts,proof_only_continuation_cuts=cuts,
        release_owned_domain=[1],unowned_zero_domain="observed post-retirement only; every checked collector path skips the release callback",
        allocated_index_relation="0 < index < state.next; original successful allocation advances next, and collector only visits allocated indices",
        successful_FE_state_error=0,original_allocation_failure_and_error_readers_still_required=True,
        original_complete_84_word_retirement_and_all8_owner_predicates_unchanged=True)


def original_valid_readonly_on_fe_entry(actual, old, partition, caller_proof):
    """Execute all of the actual validation body under the proved original caller domain."""
    need(caller_proof["whole_original_caller_and_allocator_equality"]
         and caller_proof["release_owned_domain"]==[1], "complete release-caller proof precedes validation")
    need(rename(actual["rankn_previous_valid"],"rankn_previous_valid","valid")==old["valid"],
         "whole actual validation declaration inverse")
    g=partition.load_guard()
    S=g.Symbol("state")
    X=g.Symbol("allocated_descriptor_index",minimum=1,maximum=g.U64_MAX-1)
    NEXT=g.Symbol("original_next_descriptor_bound",minimum=2)
    D=g.Symbol("descriptor_address",minimum=1,maximum=g.U64_MAX-672)
    reads, relations=[],[]
    def dp(args):
        need(args==(S,X),"validation uses the exact original state/index")
        return D
    def get(args):
        need(len(args)==2 and args[0]==S,"validation reads the original state")
        if args[1]==0: value=0
        elif args[1]==8: value=NEXT
        else:
            need(args[1]==g.add(D,304),"validation reads only original owned flag")
            value=1
        reads.append(dict(arguments=partition.serial(args,g),value=partition.serial(value,g)))
        return value
    original_compare=g.compare
    def allocated_relation(operation,left,right):
        if left==X and right==NEXT and operation=="ge":
            relations.append(dict(operation=operation,left=partition.serial(left,g),
                                  right=partition.serial(right,g),result=False,
                                  proof="whole original successful allocator and collector index domain"))
            return False
        return original_compare(operation,left,right)
    g.compare=allocated_relation
    try:
        vm=g.GuardVM(actual,readers={"dptr":dp,"getw":get},
                     inline={"rankn_previous_valid"},max_steps=128)
        returned=vm.run("rankn_previous_valid",(S,X))
    finally:
        g.compare=original_compare
    need(returned==1 and len(relations)==1
         and all(c["function"] in ("dptr","getw") for c in vm.calls),
         "entire actual validation returns1 without terror, mutation, or an opaque delegate")
    return dict(actual_validation=identity(actual["rankn_previous_valid"]),result=1,
        field_reads=reads,proved_relations=relations,actual_full_body_evidence=vm.evidence(),
        every_instruction_executed_on_original_entry_domain=True,
        delegated_mutator=False,validation_writes=False,
        exact_domain=dict(error=0,owned=1,index="0 < index < next"),
        invalid_or_retired_descriptors_admitted=False,shared_guard_file_modified=False)


def rankn_plain_predicate_readonly(actual):
    """Bind every reachable body before partitioning the extra pure rankN predicate."""
    root="ranknmmad3128_basic"
    names=closure(actual,root)
    allowed={"const","call","buffer.load","bit.and","bit.or","bit.xor","bool.and","bool.or","bool.not",
             "compare.eq","compare.ge","compare.gt","compare.le","compare.lt","compare.ne",
             "int.add.wrap","int.sub.wrap","int.mul.wrap","int.div.checked","int.rem.checked",
             "int.shl.checked","int.shr.checked","int.cast","select"}
    forbidden={"terror","putw","so_uput","memory_fill","alloc","so_slot_new","so_slot_drop"}
    need(not (set(names)&forbidden),"whole rankN predicate has no error writer, allocator, owner mutator or store helper")
    identities={}
    for name in names:
        body=actual[name]
        ops={x.decode() for x in re.findall(rb'^  \w+:\w+ = ([A-Za-z0-9_.]+)\(',body,re.M)}
        need(ops<=allowed and not re.search(rb'buffer\.(?:store|fill|resize)',body),
             "all complete rankN predicate operations are reads or pure checked integer arithmetic: "+name)
        identities[name]=dict(identity(body),operations=sorted(ops))
    expected=b'''block start(start_s:mutbuf,start_node:u64)
  v1:u64 = call(start_s,start_node) {"function":"ranknmmad3128_basic"}
  v2:u64 = const() {"value":1}
  v3:bool = compare.eq(v1,v2)
  branch v3 state(start_s,start_node) no()
'''
    need(block(actual["ranknmmad3128_plain"],"start")==expected,
         "entire actual consumer preserves both arguments and partitions only result==1")
    return dict(root=root,complete_readonly_closure=True,functions=identities,
        all_function_names_retained=True,unknown_names_discarded=False,
        constructors_error_writers_or_owner_stores=False,
        return_partition=["equal to 1","different from 1"],
        consumer="ranknmmad3128_plain",complete_consumer_entry_sha256=sha(expected),
        original_complete_owner_and_allocated_descriptor_bounds_required=True,
        runtime_trap_or_completion_qualification_transferred=False)


def unified_half_predicate_readonly(actual):
    """Bind the full actual selector closure before exhausting its return classes."""
    root = "unifiedhalf2876_selected"
    names = closure(actual, root)
    allowed = {"const","call","buffer.load","bit.and","bit.or","bit.xor","bool.and","bool.or","bool.not",
        "compare.eq","compare.ge","compare.gt","compare.le","compare.lt","compare.ne",
        "int.add.wrap","int.sub.wrap","int.mul.wrap","int.div.checked","int.rem.checked",
        "int.shl.checked","int.shr.checked","int.cast","select"}
    forbidden = {"terror","putw","so_uput","memory_fill","alloc","so_slot_new","so_slot_drop"}
    need(len(names) == 40 and not (set(names) & forbidden),
         "all forty actual half selector functions and no mutator or error writer")
    identities = {}
    for name in names:
        body = actual[name]
        ops = {x.decode() for x in re.findall(rb'^  \w+:\w+ = ([A-Za-z0-9_.]+)\(', body, re.M)}
        need(ops <= allowed and not re.search(rb'buffer\.(?:store|fill|resize)', body),
             "complete half selector operations are reads or pure checked arithmetic: " + name)
        identities[name] = dict(identity(body), operations=sorted(ops))
    need(sha(actual[root]) == "f50f486925798efe0fccef01cefb1395a904f8a0811fc4960de7f1e33fa935e4",
         "whole actual half selector identity")
    return dict(root=root, complete_readonly_closure=True, functions=identities,
        constructors_error_writers_or_owner_stores=False,
        return_partition=["equal to 1", "different from 1"],
        all_actual_consumer_bodies_interpreted_without_cuts=True,
        original_complete_owner_and_allocated_descriptor_bounds_required=True,
        runtime_trap_or_completion_qualification_transferred=False)


def owner_geometry_guard(partition):
    """Derive a private guard with exact checked unsigned quotient/remainder."""
    import sys
    frozen = partition.load_guard()
    raw = Path(frozen.__file__).read_bytes()
    marker = b'                    elif op == "int.cast":\n'
    added = b'''                    elif op in ("int.div.checked", "int.rem.checked"):
                        need(kind == "u64" and len(args) == 2 and not extra
                             and all(type(x) is int and 0 <= x <= U64_MAX for x in args)
                             and args[1] != 0, "defined checked unsigned division or remainder")
                        value = args[0] // args[1] if op == "int.div.checked" else args[0] % args[1]
'''
    need(raw.count(marker) == 1 and added not in raw, "one private arithmetic extension")
    derived = raw.replace(marker, added + marker, 1)
    need(derived.replace(added + marker, marker, 1) == raw, "entire frozen guard inverse")
    name = "_fe3397_owner_geometry_guard"
    need(name not in sys.modules, "independent private guard module")
    g = types.ModuleType(name)
    g.__file__ = frozen.__file__
    sys.modules[name] = g
    try:
        exec(compile(derived, name, "exec", dont_inherit=True, optimize=0), g.__dict__)
    finally:
        del sys.modules[name]
    need(Path(frozen.__file__).read_bytes() == raw, "shared original guard bytes unchanged")
    g.private_extension = dict(original=identity(raw), derived=identity(derived),
        original_whole_source_inverse=True, added_operations=["int.div.checked", "int.rem.checked"],
        admitted_argument_domain="two concrete u64 words; denominator strictly positive",
        symbolic_operands_and_zero_denominator_rejected=True, shared_file_modified=False)
    return g


def original_owner_geometry_domain(actual, old, contract, tombstone):
    """Bind the complete original allocation/retirement rules used by readers."""
    constructors = ("alloc", "so_slot_new", "so_slot_drop", "so_version_release",
                    "so_storage_release", "scalar_previous_typed_descriptor")
    readers = ("so_slot_lookup", "so_state_size", "so_storage_live", "so_version_live")
    for name in constructors + readers:
        need(actual[name] == old[name], "entire original Owner geometry rule: " + name)
    for name in constructors:
        need(sha(actual[name]) == tombstone['functions'][name]['sha256'],
             "complete constructor/retirement rule in the fixed original contract: " + name)
    need(contract['exact_input']['half_dtypes'] == [5, 6]
         and contract['exact_input']['left_shape'] == [2]
         and contract['exact_input']['right_dtype'] == 0
         and contract['exact_input']['right_shape'] == [2]
         and contract['exact_input']['requires_grad'] is False,
         "complete original fixed FE dtype, shape and ownership domain")
    need(tombstone['retired_rows']['expected'] == ['allocation_generation'] + [0] * 7
         and tombstone['retired_rows']['kinds'] == [1, 2, 3, 6],
         "complete original generation-preserving Tensor/Storage/Version/Hold retirement")
    need(sha(actual['so_state_size']) == '48848091fbd7683051aba74a68cdff5a6a1a1b49f8c92cbd8a84c2e2243de835',
         "whole original state-size predicate caps the aligned pool at 1 GiB")
    need(tombstone['expected_descriptor_words'][232 // 8] == 0,
         "original dense FE descriptor has zero byte offset and no empty-offset tag")
    return dict(original_contract_sha256=semantic(contract), tombstone_contract_sha256=semantic(tombstone),
        complete_unchanged_rules={n: identity(actual[n]) for n in constructors + readers},
        actual_tensor_liveness_body=identity(actual['so_tensor_live']),
        tensor_liveness_body_executed_without_substitution=True,
        owner_rows=dict(Tensor=['generation', 1, 'Storage token', 'Version token', 0, '2*dtype_width', 'index', 0],
            Storage=['generation', 1, 'extent offset', '2*dtype_width', 16, 1, 1, 0],
            Version=['generation', 1, 0, 1, 0, 0, 0, 0]),
        live_lookup='exact original kind and original token to its own complete64-byte row',
        retired_lookup='zero; original slot_drop clears liveness and preserves generation',
        descriptor_fields='all84 fields from the complete original contract; only enumerated dynamic constructor values',
        data_extent=dict(minimum=0, maximum=(1 << 30) - 16, capacity=16,
                         proof='whole original so_state_size cap plus successful full-extent allocation'),
        dynamic_tokens_rows_addresses_from_native_output=False,
        original_numeric_and_complete_all8_owner_and_tombstone_predicates_still_required=True)


def guard_proofs(actual, old, partition, tombstone, entry_proof, validation_proof, rankn_proof, half_proof):
    g = owner_geometry_guard(partition)
    S = g.Symbol("state")
    X = g.Symbol("allocated_descriptor_index", minimum=1)
    # dptr is a logical address and may carry the original bit63 pool tag.
    # A complete live/retired 672-byte descriptor fits without unsigned wrap;
    # this deliberately covers both tagged and untagged original addresses.
    D = g.Symbol("descriptor_address", minimum=1, maximum=g.U64_MAX - 672)
    T = g.Symbol("original_tensor_token", minimum=1)
    ST = g.Symbol("original_storage_token", minimum=1)
    VT = g.Symbol("original_version_token", minimum=1)
    EXTENT = g.Symbol("original_data_extent_offset", maximum=(1 << 30) - 16)
    # The original full Owner predicate admits an entire 64-byte Tensor row,
    # so every read through +56 and its last byte fits without wrap as well.
    R = g.Symbol("original_tensor_row_address", minimum=1, maximum=g.U64_MAX - 64)
    SR = g.Symbol("original_storage_row_address", minimum=1, maximum=g.U64_MAX - 64)
    VR = g.Symbol("original_version_row_address", minimum=1, maximum=g.U64_MAX - 64)
    INC = g.Symbol("original_incarnation", minimum=1)
    NEXT = g.Symbol("next_descriptor_index", minimum=1)
    LEGACY = g.Symbol("unmodified_legacy_return")
    SHAPE = g.Symbol("original_shape_address")
    reports = []
    zero_offsets = {24, 32, 40, 48, 56, 72, 80, 88, 208, 280, 288, 312, 328, 360, 384, 392, 400,
                    600, 608, 624, 632, 640, 648, 656, 664}
    # This check binds every zero used below to the complete 84-word original
    # tombstone/constructor contract; liveness/publication are partitioned.
    need(len(tombstone['expected_descriptor_words']) == 84
         and all(tombstone['expected_descriptor_words'][p // 8] == 0 for p in zero_offsets),
         "all guard zero fields occur in the entire original descriptor derivation")

    def run_case(name, dtype, family=0, life=1, owned=1, geometry=0,
                 public=2, valid_result=1, basic=0, half=0, arguments=None, entry=None, bodies=None,
                 expected=None, expected_alias=None, alias_arguments=None):
        body_map = actual if bodies is None else bodies
        arguments = (S, X) if arguments is None else tuple(arguments)
        seen_runs = []

        def make_vm():
            read_log, delegated, validations = [], [], []
            fields = {8 * i: value for i, value in enumerate(tombstone['expected_descriptor_words'])
                      if type(value) is int}
            fields.update({0: 1, 8: 2, 16: g.add(EXTENT, 1 << 63),
                           64: X, 96: 2, 128: 1, 192: T, 200: public,
                           216: ST, 224: VT,
                           240: life, 304: owned, 320: INC, 576: dtype})
            need(dtype in (0, 5, 6) and set(fields) == set(range(0, 672, 8)),
                 "all84 original words and every admitted FE dtype")
            byte_length = 8 if dtype == 0 else 4
            owner_rows = {
                R.name: {16: ST, 24: VT, 32: 0, 40: byte_length, 48: X, 56: 0},
                SR.name: {16: EXTENT, 24: byte_length, 32: 16, 40: 1, 48: 1, 56: 0},
                VR.name: {16: 0, 24: 1, 32: 0, 40: 0, 48: 0, 56: 0},
            }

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
                slots = {(S, 1, T): R, (S, 2, ST): SR, (S, 3, VT): VR}
                need(args in slots, "original complete Tensor/Storage/Version kind and token lookup")
                result = slots[args] if life else 0
                read_log.append(dict(function="so_slot_lookup", arguments=partition.serial(args, g),
                    value=partition.serial(result, g),
                    origin="complete original constructor and generation-preserving retirement contract"))
                return result

            def owner_get(args):
                need(len(args) == 2 and args[0] == S and isinstance(args[1], g.Symbol)
                     and args[1].name in owner_rows and args[1].offset in owner_rows[args[1].name]
                     and life == 1,
                     "original complete owner row identity or flags: "+json.dumps(dict(function=name,dtype=dtype,family=family,life=life,owned=owned,geometry=geometry,basic=basic,arguments=partition.serial(args,g),last_blocks=vm.path[-12:],last_calls=vm.evidence()["calls"][-8:]),sort_keys=True))
                result = owner_rows[args[1].name][args[1].offset]
                read_log.append(dict(function="so_uget", arguments=partition.serial(args, g),
                    value=partition.serial(result, g),
                    origin="all-eight-table original FE constructor and retirement contract"))
                return result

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

            def admitted_validation(args):
                need(args == (S,X) and owned == 1 and valid_result == 1
                     and validation_proof["result"] == 1 and not validation_proof["validation_writes"],
                     "additional actual validation only on the completely proved original release entry")
                validations.append(dict(function="rankn_previous_valid",
                    arguments=partition.serial(args,g),returned=1,
                    whole_actual_readonly_validation_proved=True))
                return 1

            def rankn_basic_result(args):
                need(args==(S,X) and rankn_proof["complete_readonly_closure"]
                     and not rankn_proof["constructors_error_writers_or_owner_stores"],
                     "complete actual rankN predicate receives only the unchanged original state/index")
                read_log.append(dict(function="ranknmmad3128_basic",
                    arguments=partition.serial(args,g),complete_readonly_closure_proved=True,
                    return_class="equal to 1" if basic==1 else "different from 1"))
                return basic

            def half_selector_result(args):
                need(args == (S, X) and half_proof["complete_readonly_closure"]
                     and not half_proof["constructors_error_writers_or_owner_stores"],
                     "whole actual half selector receives unchanged state and node")
                read_log.append(dict(function="unifiedhalf2876_selected",
                    arguments=partition.serial(args,g), complete_readonly_closure_proved=True,
                    return_class="equal to 1" if half == 1 else "different from 1"))
                return half

            delegate_names = {n for n in ALIASES if n != "rankn_previous_valid" and ALIASES[n] in {
                "dtype_original_graph_node_release", "tensor_row_release", "typed_descriptor",
                "retained_row_release_original", "valid"}}
            readers = dict(dptr=dptr, getw=getw, so_slot_lookup=slot, so_uget=owner_get,
                           rankn_previous_valid=admitted_validation,
                           ranknmmad3128_basic=rankn_basic_result,
                           unifiedhalf2876_selected=half_selector_result,
                           u1542_rankn_adview_geometry_valid=geometry_result)
            delegates = {n: delegate(n) for n in delegate_names}
            vm = g.GuardVM(body_map, readers=readers, delegates=delegates,
                           inline=set(body_map) - set(readers) - set(delegates), max_steps=4096)
            vm.fe_read_log, vm.fe_delegated, vm.fe_validations = read_log, delegated, validations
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
                        additional_proved_readonly_validations=vm.fe_validations,
                        original_arguments_preserved=True,
                        no_new_owner_or_tensor_mutation=True)

        proof = partition.complete(g, make_vm, name, arguments, check, entry=entry)
        # Every completed leaf has its own complete guard trace. Failed-prefix
        # replays are exploration bookkeeping, never counted as admitted leaves.
        proof.update(function=name, dtype=dtype, family=family, live=life, owned=owned,
                     geometry_return_class=geometry, rankn_basic_return_class=basic,
                     unified_half_return_class=half, public_marker=public,
                     expected_legacy=expected_alias, expected_return=partition.serial(expected, g),
                     field_contract="original exact FE 84-word constructor/retirement and all-eight-owner predicate")
        reports.append(proof)

    unreachable_release_entries = []
    for dtype, family, life, owned, geometry, basic, half in itertools.product((0, 5, 6), (0, 217, 220), (0, 1), (0, 1), (0, 1), (0, 1), (0, 1)):
        for name in ("dtype_original_graph_node_release", "tensor_row_release", "retained_row_release_original"):
            if owned == 0 and name in ("dtype_original_graph_node_release", "tensor_row_release"):
                need(entry_proof["release_owned_domain"] == [1]
                     and entry_proof["collector_partition_cases"] == 24,
                     "all unowned collector branches proved to skip original release callbacks")
                unreachable_release_entries.append(dict(function=name,dtype=dtype,family=family,
                    life=life,owned=owned,geometry=geometry,rankn_basic=basic,unified_half=half,
                    disposition="post-retirement observation; no original successful FE release entry",
                    proof="complete original collector ownership partition and complete allocation/retirement contract"))
            else:
                run_case(name, dtype, family, life, owned, geometry, basic=basic, half=half, expected_alias=name)
        run_case("gradient_binding", dtype, family, life, owned, geometry, basic=basic, half=half, expected=0)
        run_case("to_view_base_release", dtype, family, life, owned, geometry, basic=basic, half=half, expected=1)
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
        storage_and_version_row_address_bounds=dict(minimum=1, maximum=g.U64_MAX-64,
            complete_bytes=64, maximum_guard_offset=56, final_read_bytes=8,
            generation_checked_by_original_slot_lookup=True),
        dynamic_indices_tokens_incarnations_and_addresses="opaque full original values; no observed handles hardcoded"),
        complete_guard_proofs=reports, complete_guard_cases=len(reports),
        actual_owner_geometry_private_guard=g.private_extension,
        original_collector_release_entry_proof=entry_proof, actual_added_validation_proof=validation_proof,
        actual_rankn_basic_readonly_proof=rankn_proof, independent_geometry_return_class_partition=[0,1],
        actual_unified_half_readonly_proof=half_proof, independent_half_return_class_partition=[0,1],
        proved_unreachable_release_entry_combinations=unreachable_release_entries,
        original_guard_combinations_accounted_for=len(reports)+len(unreachable_release_entries),
        total_completed_leaves=sum(p['leaf_count'] for p in reports),
        unfinished_branches=0, discarded_branches=0, proof_only_continuation_cuts=cuts,
        no_mutation_primitive_admitted_as_reader=True, no_tensor_kernel_interpreted=True)


def prove_bodies(source, canonical, support, contract, tombstone, names):
    producer_before = {str(p): dict(bytes=len(p.read_bytes()), sha256=sha(p.read_bytes()))
                       for p in source_paths()}
    need(type(source) is bytes and len(source) == 11127081 and sha(source) == SOURCE,
         "entire fixed actual 3397 source, not a digest substituted for an inverse")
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
    need(len(actual) == 3397 and len(old) == 800 and len(linked) == 18
         and set(requested) - set(actual) == basis.SUPPORT_LEAVES,
         "complete actual/canonical/support census and exact two external leaves")
    changed = {name for name in aggregate if actual[name] != old[name]}
    need(changed == CHANGED and len(aggregate) - len(changed) == 88,
         "exactly the nine declared actual wrappers and 88 untouched bodies")
    inverses = complete_inverses(actual, old)
    pure = pure_closure(actual, linked, contract)
    geometry = geometry_readonly(actual)
    entry_proof = original_fe_release_preconditions(actual, old, partition, contract, tombstone)
    validation_proof = original_valid_readonly_on_fe_entry(actual, old, partition, entry_proof)
    rankn_proof = rankn_plain_predicate_readonly(actual)
    half_proof = unified_half_predicate_readonly(actual)
    owner_geometry = original_owner_geometry_domain(actual, old, contract, tombstone)
    guards = guard_proofs(actual, old, partition, tombstone, entry_proof, validation_proof, rankn_proof, half_proof)
    producer_after = {str(p): dict(bytes=len(p.read_bytes()), sha256=sha(p.read_bytes()))
                      for p in source_paths()}
    need(producer_before == producer_after, "all four complete source-admission producers unchanged")
    return dict(schema="heptatorch.successor3397.actual-fe99-domain.r151.v1",
        selected_functions=99, aggregate_functions=97, linked_support_functions=2,
        actual_functions=3397, canonical_functions=800,
        actual_source_sha256=sha(source), canonical_source_sha256=sha(canonical),
        source_admission_producers_before_after=producer_before,
        historical800_only_complete_original_proof=historical,
        unchanged_actual_body_sha256={n:sha(actual[n]) for n in aggregate if n not in changed},
        changed_actual_body_identities={n:identity(actual[n]) for n in sorted(changed)},
        actual_linked_support_leaves=historical['actual_linked_support_leaves'],
        actual_pure_subtrees_without_descriptor_constructors=pure,
        complete_actual_wrapper_inverses=inverses, complete_geometry_readonly_subtree=geometry,
        actual_FE_domain=guards, actual_original_owner_geometry_domain=owner_geometry,
        original_descriptor_allocations=3,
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
