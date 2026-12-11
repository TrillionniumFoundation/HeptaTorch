#!/usr/bin/env python3
"""Conditional source proof for the original resource fixtures on activation1173.

Reads complete source and before-budget Owner descriptors. No native command,
changed budget, or native PASS can be produced by this module.
"""
import hashlib
import json
import re

SOURCE = "241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
ALIAS = "scalar_previous_incoming_mark_preserve_targets"
ACTUAL_ALIAS = "93027b5597df3bb4399f811a9968700e1abf887cb0338f88f0dd91ed2e736f56"
HISTORICAL_ALIAS = "c45e68298da075eb7d81533230b54e7f0b0340a007d5a35cbc57d0f05476d619"
WRAPPER = "incoming_mark_preserve_targets"
WRAPPER_SHA = "6e2f58898d8cb398354626a6a6492f7b30beffa4b66dbb5583946ed501d9a05e"
INNER = "layout_previous_incoming_mark_preserve_targets"
INNER_SHA = "ff114450d4df3892fe38cdd9f15d1d6271b7fb1fef21465b936cc71aabf38b8e"
HISTORICAL_WRAPPER = "8c4c0237279b24a1ce676535fe8f81884b7951d15dc1df7760731f904ae55fa7"
MERGE = "native_incoming_mark_merge_preserve_targets"
MUL = "native_f32_mul_same_shape_operand"
PREDICATE_OPS = frozenset((44,62,66,69,70,71,72,73,74,75,76,79,80,81,82,83))
OLD_PREDICATE = b"  v63:bool = compare.eq(v61,v62)\n"
OP_READ = (b'  v59:u64 = const() {"value":40}\n'
    b'  v60:u64 = int.add.wrap(v53,v59)\n'
    b'  v61:u64 = call(v49,v60) {"function":"getw"}\n'
    b'  v62:u64 = const() {"value":44}\n')
BRANCH = b"  branch v63 b10(v49,v50,v51,v52,v53) b11(v49,v50,v51,v52,v63)\n"
U64 = (1 << 64) - 1
# Filled once from the independently read complete source closure.
SOURCE_PINS = {'dptr': '627f829d54a0c64dd485990989efbcb37d34f56b23d6e6e819dd110f9c12f038', 'ensure_backward_work': '6bc14c91e736f304bb671d8c491e5901a559df45671f1897574ebb1fd0b842b9', 'getw': 'ae8d61616fc02c7358714c3a2cb13e54fc36872f329ddd4fe59fe733799b6a3a', 'gradient_parent_at': '1fe4e030a517a017f1f642c4bbbcc18ca2f9cdfab32c568ba1b9c7e1ebd16db3', 'gradient_parent_count': 'a320a98f12baa9b41dab1413c4c46a83542fd4e8690e1047eaf6ae5ea78fc961', 'gradient_workspace_size': '58a5918e412f5045e03015ffac8fb520032daec8727331109398efa8e99e7e46', 'graph_edge_enabled': 'ea5090289dc8f0cab758b5408be62faa94a62312ee08ecf721c8a5afb901b2b1', 'graph_parent_at': 'd2ed07f97ee48e714eca3c05c51760953a5fd5dd466e75671ef018229cfd6efa', 'history_backward_root': '15c2ae344f25f35a780739bd3882c4a211cb92007f32f401e7da31563d35dec0', 'history_order': 'bc036036054cfe1c1bf05be2d405c16eb43f15cb87d69048a24a6dd345a33220', 'history_push': 'ce354c66d366ed9cd8e47e08017f0beb387f8973e33895d73fd540bbeaa267da', 'incoming_same_shape': 'e1c860de3c30821c34b4a26d07c8e29973e97ce21050f688c2f485e1069f0891', 'native_f32_mul_same_shape_operand': 'ae781bf4d23bb14dff6dff6f5fb43f31bd35bfed5fa762a0ea678cb355c621f8', 'native_incoming_mark_merge_preserve_targets': 'c87bf7b4533c62999c01eddf530658bccd5bfd72000cdc780ca7f0edab37af01', 'object_address': '84dcf6bf58740d7859664891ed463c1024a46c75d13c1364d372eef319afd549', 'partial_admit': 'eb0944a9d867975d07d6f49fb68cd04ed92dac6e259c3b2c54ee4a42c7af4e83', 'partial_execute': '11e3c5ef304443c63444ddccb6305b77607cea6c59ca7ca709932e7d79014fbb', 'partial_mark': 'eb38b0b3de57b685c362d8ed8a518281af0a7bac124fd6cfeab90bc488acf490', 'putw': 'ad1771458252263f6f203cbf0780f949bba9288de5f367b088b908d6b851ba19', 'so_data_base': 'e01481f439eb4446995d12b0948145b7832d7ecaf870333bd5b50565761e57d5', 'so_uget': '41ea0dd28fa72487c072b7d43035518a434917acd03543ab613723c4903904cf', 'tensor_dtype': '357e064da75d4c12f9d75e51647b993a8465a50f8aa2640cd805536a227ecc18', 'terror': 'ca2fb5ca86e859a3557392147009ee27974dbb7232ffa77ab448759f205e8837'}
MARKER_CLOSURE = ['dptr', 'getw', 'gradient_parent_at', 'gradient_parent_count', 'graph_edge_enabled', 'graph_parent_at', 'incoming_same_shape', 'native_f32_mul_same_shape_operand', 'native_incoming_mark_merge_preserve_targets', 'object_address', 'putw', 'so_data_base', 'so_uget', 'tensor_dtype', 'terror']
CALLERS = ['ensure_backward_work', 'gradient_workspace_size', 'history_backward_root', 'history_order', 'history_push', 'partial_admit', 'partial_execute', 'partial_mark']


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError("activation1173 original resource domain: " + message)


def functions(raw):
    matches = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",raw,re.M|re.S))
    result = {m[1].decode():m[0] for m in matches}
    need(len(matches) == len(result), "unique complete HIA definitions")
    return result


def specialize(actual, historical):
    need(sha(actual) == ACTUAL_ALIAS and sha(historical) == HISTORICAL_ALIAS,
         "complete actual1173 and canonical800 scalar marker bodies")
    need(actual.count(OP_READ) == actual.count(BRANCH) == 1, "exact graph-op read and controlling branch")
    begin = actual.index(OP_READ) + len(OP_READ); end = actual.index(BRANCH,begin)
    block = actual[begin:end]; constants = {"v62":44}; predicates = {}; definitions = {"v61","v62"}; classes = set()
    for line in block.decode().splitlines():
        const = re.fullmatch(r'  ([A-Za-z_][A-Za-z0-9_]*):u64 = const\(\) \{"value":([0-9]+)\}',line)
        eq = re.fullmatch(r'  ([A-Za-z_][A-Za-z0-9_]*):bool = compare.eq\(v61,([A-Za-z_][A-Za-z0-9_]*)\)',line)
        either = re.fullmatch(r'  ([A-Za-z_][A-Za-z0-9_]*):bool = bool.or\(([A-Za-z_][A-Za-z0-9_]*),([A-Za-z_][A-Za-z0-9_]*)\)',line)
        match = const or eq or either
        need(match is not None, "pure constant/graph-equality/boolean-union predicate")
        name = match[1]; need(name not in definitions, "unique predicate SSA definition"); definitions.add(name)
        if const:
            value = int(const[2]); need(0 <= value <= U64, "unsigned64 graph constant")
            constants[name] = value; classes.add("const")
        elif eq:
            need(eq[2] in constants, "graph equality with an already defined constant")
            predicates[name] = frozenset((constants[eq[2]],)); classes.add("compare.eq")
        else:
            need(either[2] in predicates and either[3] in predicates, "union of already defined predicates")
            predicates[name] = predicates[either[2]] | predicates[either[3]]; classes.add("bool.or")
    need(predicates.get("v63") == PREDICATE_OPS, "complete symbolic branch truth set")
    restored = actual[:begin] + OLD_PREDICATE + actual[end:]
    need(restored == historical and restored.replace(OP_READ+OLD_PREDICATE,OP_READ+block,1) == actual,
         "whole body round trip including every call, write, branch and return")
    need(re.findall(rb'call\([^\n]*',actual) == re.findall(rb'call\([^\n]*',historical),
         "all call arguments and order unchanged")
    need(PREDICATE_OPS & {0,3,44} == {44}, "equivalence over both original operation domains")
    return restored,dict(actual_function=ALIAS,actual_sha256=ACTUAL_ALIAS,historical_sha256=HISTORICAL_ALIAS,
        predicate_graph_ops=sorted(PREDICATE_OPS),original_domain_graph_ops=[0,3,44],specialized_graph_ops=[44],
        changed_instruction_classes=sorted(classes),graph_field_byte_offset=40,
        complete_specialized_body_equals_canonical800=True,complete_actual_body_round_trip_exact=True,
        unchanged_call_arguments_and_order=True,changed_instructions_have_no_reads_writes_allocations_or_calls=True,
        historical_body_substituted_for_native_execution=False)


ROOT_FUNCTION = "history_backward_root"
ROOT_PREVIOUS = "softmin_output_previous_backward_root"
ROOT_PREVIOUS_SHA = "83cb73de63e40d1e8b26ed5d97fce3e357e811e5434612a36525475e7d37d405"
ROOT_HISTORICAL_SHA = "83dd21d0e48648fb82452f59d8fbe30520b16a3675b8865dd74238f1ff428a49"
ROOT_WRAPPER_SHA = "15c2ae344f25f35a780739bd3882c4a211cb92007f32f401e7da31563d35dec0"

def root_source_relation(actual,historical):
    body=actual[ROOT_FUNCTION];previous=actual[ROOT_PREVIOUS]
    need(sha(body)==ROOT_WRAPPER_SHA and sha(previous)==ROOT_PREVIOUS_SHA,
         "complete actual history-root wrapper and retained previous function")
    restored=previous.replace(("fn "+ROOT_PREVIOUS+"(").encode(),("fn "+ROOT_FUNCTION+"(").encode(),1)
    need(restored==historical[ROOT_FUNCTION] and sha(restored)==ROOT_HISTORICAL_SHA,
         "whole original history root restored byte for byte")
    need(body.count(b'{"function":"'+ROOT_PREVIOUS.encode()+b'"}')==1,
         "original history root called once before the exact alias discriminator")
    return dict(actual_wrapper_sha256=ROOT_WRAPPER_SHA,retained_previous_sha256=ROOT_PREVIOUS_SHA,
        historical_body_sha256=ROOT_HISTORICAL_SHA,whole_original_body_inverse_exact=True,
        conditional_original_requested_root_graph_ops=[3,44],alias_graph84_branch_absent_from_original_domain=True,
        previous_failure_zero_return_preserved=True,additional_reads_only_root_descriptor_graph40=True,
        native_body_substituted=False,native_executed=False)


def verify_source(actual,historical):
    need(len(actual) == 1247 and len(historical) == 800,"fixed complete function denominators")
    need(SOURCE_PINS is not None and MARKER_CLOSURE is not None and CALLERS is not None,"frozen complete source inventory")
    specialized,relation = specialize(actual[ALIAS],historical[ALIAS])
    need(sha(actual[WRAPPER]) == WRAPPER_SHA and sha(actual[INNER]) == INNER_SHA,"both complete nested wrappers")
    restored = actual[INNER].replace(("fn "+INNER+"(").encode(),("fn "+WRAPPER+"(").encode(),1)
    need(restored == historical[WRAPPER] and sha(restored) == HISTORICAL_WRAPPER,"entire original wrapper retained under one changed name")
    calls = lambda raw:[x.decode() for x in re.findall(rb'"function":"([A-Za-z_][A-Za-z0-9_]*)"',raw)]
    need(calls(actual[WRAPPER]) == [INNER,MERGE],"exact previous-then-merge call order")
    for name,pin in SOURCE_PINS.items():
        need(name in actual and sha(actual[name]) == pin,"complete actual support body: "+name)
        if name not in (MERGE,MUL,ROOT_FUNCTION):
            need(name in historical and actual[name] == historical[name],"byte-identical old support/caller: "+name)
    root_relation = root_source_relation(actual,historical)
    extra = ("valid","alloc","memory_fill","dtype_backward_admit","dtype_original_partial_admit")
    for name in extra:
        need(actual[name] == historical[name],"complete unchanged original setup body: "+name)
    closure = set(); todo = [MERGE,MUL]
    while todo:
        name = todo.pop()
        if name in closure:continue
        need(name in SOURCE_PINS,"no undeclared transitive marker helper: "+name)
        closure.add(name);todo.extend(calls(actual[name]))
    need(closure == set(MARKER_CLOSURE),"exact complete transitive helper closure")
    allowed = {"const","call","compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge",
        "bool.and","bool.or","int.add.wrap","int.sub.wrap","int.mul.wrap","int.cast","int.shl.checked",
        "int.shr.checked","ret","bit.and","bit.or","select","buffer.load","buffer.store"}
    opcodes = {}
    for name in sorted(closure):
        ops = set(x.decode() for x in re.findall(rb'^  (?:[A-Za-z_][A-Za-z0-9_]*:[A-Za-z0-9_]+ = )?([A-Za-z0-9_.]+)\(',actual[name],re.M))
        need(ops <= allowed,"no allocation/resize/syscall/unreviewed primitive: "+name)
        need("buffer.store" not in ops or name == "putw","only exact original 8-byte store helper writes")
        opcodes[name] = sorted(ops)
    return dict(schema="heptatorch.original35.activation1173.marker-source.v1",source_sha256=SOURCE,
        canonical_sha256=CANONICAL,functions=1247,scalar_predicate=relation,
        previous_wrapper_sha256=HISTORICAL_WRAPPER,renamed_previous_wrapper_sha256=INNER_SHA,
        actual_wrapper_sha256=WRAPPER_SHA,complete_marker_helper_closure=sorted(closure),
        complete_body_sha256=SOURCE_PINS,unchanged_original_setup_bodies={n:sha(actual[n]) for n in extra},
        complete_unchanged_epoch_and_allocation_callers=[name for name in CALLERS if name != ROOT_FUNCTION],
        conditional_history_root_relation=root_relation,helper_primitives=opcodes,
        caller_order=["original admission","root selection","fresh epoch global+1","enabled-parent closure marking",
            "original workspace allocation","old marker","extra merge","original reserve allocation"],
        success_condition="full before-budget Owner domain checked again for each original recipe",
        original_failed_marker_returns_before_extra_merge=True,extra_merge_has_no_allocator_or_external_observer=True,
        proof_only_specialized_alias_sha256=sha(specialized),native_executed=False,native_or_resource_PASS_granted=False)


def validate_domain(facts,role,reachable=None,context=None):
    need(facts and role in ("backward","r3"),"nonempty explicit original resource domain")
    need(isinstance(context,dict),"physical Owner epoch, errno, bound and root context required")
    epoch = context.get("epoch"); max_id = context.get("max_id")
    need(type(epoch) is int and 0 <= epoch < U64 and type(max_id) is int and 0 < max_id < U64,
         "fresh epoch without wrap and exact positive descriptor bound")
    need(context.get("errno") == 0 and context.get("pending") == 0,"zero original errno and empty marking queue")
    rows = {}; allowed = {0,3} if role == "backward" else {0,44}; dtypes = {0,3} if role == "backward" else {0}
    for row in facts:
        n = row.get("node"); w = row.get("raw84Q")
        need(type(n) is int and 0 < n <= max_id and n not in rows,"unique live descriptors within bound")
        need(isinstance(w,list) and len(w) == 84 and all(type(v) is int and 0 <= v <= U64 for v in w),"complete actual unsigned84Q")
        need(w[38] == 1 and row.get("op") == w[5] and row.get("dtype") == w[72]
             and row.get("epoch") == w[21] and row.get("numel") == w[1],"summary equals physical live descriptor")
        need(w[5] in allowed and w[72] in dtypes,"all live descriptors retain original op/dtype domain")
        need((w[5] in PREDICATE_OPS) == (w[5] == 44),"pure scalar predicate equivalent for every scanned descriptor")
        need(w[21] <= epoch,"no stale live descriptor already has future active epoch")
        rows[n] = row
    wanted = set(reachable or ())
    need(wanted and wanted <= rows.keys() and {r["node"] for r in facts if r.get("reachable")} == wanted,
         "exact original reachable set remains live")
    for n in wanted:
        w = rows[n]["raw84Q"]
        need(w[72] == 0 and w[68] in (0,1) and w[52] == w[55] == 0,"active F32 with no pending history or transient marker")
        need(w[1] > 0 and (role != "r3" or w[1] <= 4),"nonempty active fixture nodes with unchanged R3 bound")
    targets = {rows[n]["raw84Q"][6] for n in wanted if rows[n]["raw84Q"][5] and rows[n]["raw84Q"][9]}
    roots = wanted-targets;need(len(roots) == 1,"one original backward root");root = next(iter(roots))
    need(context.get("root",root) == root and rows[root]["op"] == (3 if role == "backward" else 44),
         "nonleaf original root bypasses leaf-accumulator redirect")
    if role == "backward":
        leaf = context.get("leaf"); scalar = context.get("scalar")
        need(context.get("count") == 65536 and wanted == {root,leaf},"exact frozen scalar-Mul active geometry")
        rw = rows[root]["raw84Q"];lw = rows[leaf]["raw84Q"]
        need(lw[5] == 0 and rw[0] == lw[0] == 1 and rw[1] == lw[1] == 65536,"unchanged rank1/65536 leaf and output")
        need(rw[6] == leaf and rw[7] == scalar and scalar in rows,"actual Saved scalar and enabled leaf identities")
        sw = rows[scalar]["raw84Q"]
        need(sw[72] == 3 and sw[0] == 0 and sw[1] == 1,"live rank0 F64 makes added F32-Mul helper return zero")
    active = set();todo = [root];coverage = []
    while todo:
        n = todo.pop()
        if n in active:continue
        need(n in wanted,"enabled closure stays in original reachable set")
        active.add(n);w = rows[n]["raw84Q"]
        if w[5] == 0:continue
        need(w[9] == 1 and w[10] == 0 and w[6] in wanted,"one enabled first parent and disabled second edge")
        if role == "r3":need(w[7] == 0,"original R3 second edge exactly [0,0]")
        parent = w[6];pw = rows[parent]["raw84Q"]
        need((pw[79] or pw[40]) < (w[79] or w[40]),"strictly decreasing original history order")
        need(pw[1] > 0,"preceding marker covers every extra-merge target")
        coverage.append(dict(source=n,target=parent,source_op=w[5],source_numel=w[1],target_numel=pw[1],
            old_layer="scalar view marker" if w[5] == 44 else "F64 scalar-Mul layout marker",
            old_layer_sets_target_mark=1,extra_merge_preserves_existing_one=True,special_F32_mul_helper_false=True))
        todo.append(parent)
    need(active == wanted,"fresh-epoch active set equals complete enabled reachable set")
    return dict(role=role,allowed_graph_ops=sorted(allowed),observed_graph_ops=sorted({r["op"] for r in facts}),
        actual_live_descriptors=facts,actual_reachable_nodes=sorted(wanted),root=root,epoch_before=epoch,
        fresh_epoch=epoch+1,max_id=max_id,context=context,complete_old_layer_target_coverage=coverage,
        scalar_predicate_results_unchanged=True,graph66_absent=True,added_activation_graphs_absent=True,
        all_active_sources_and_targets_nonempty=True,
        active_set_proved_by_complete_unchanged_partial_mark_and_history_push=True,
        extra_merge_each_nonempty_target_already_one=True,extra_merge_never_introduces_transient_two=True,
        extra_merge_success_net_owner_bytes_unchanged=True,
        conditional_on_original_admission_workspace_and_old_marker_success=True,
        original_numeric_or_allocation_budget_changed=False,native_or_resource_PASS_granted_by_this_domain_check=False)

# This suffix binds the checked source relation to one complete physical Owner.
import lzma
import struct
from pathlib import Path
IMAGE = '__ACTUAL1173_IMAGE_REQUIRED__'
OWNER_BASE = 139264


def dump(path, value):
    with Path(path).open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')


def physical_domain(state, role, requests, reachable=None):
    """Derive every fact and actual requested root from the same full raw Owner."""
    raw = bytes(state.raw)
    need(raw[64:72] == b'HTSINT02' and raw[OWNER_BASE:OWNER_BASE+8] == b'HTOSIN02',
         'complete actual1173 Owner and backing format tags')
    def q(at):
        need(type(at) is int and 0 <= at <= len(raw)-8, 'bounded physical u64 read')
        return struct.unpack_from('<Q',raw,at)[0]
    slots, pool = q(OWNER_BASE+16), q(OWNER_BASE+24)
    data = OWNER_BASE + 144 + 552*slots
    need(slots > 0 and len(raw) == data+pool and (slots,pool,data) == (state.slots,state.pool,state.data),
         'entire same Owner extent and original decoder geometry')
    next_id = q(8)
    need(next_id == state.next and 1 < next_id <= 65536, 'entire bounded original descriptor scan')
    all_words = {}; pages = {}
    for node in range(1,next_id):
        page_index = node >> 8; page = q(4096+8*page_index)
        need(page >> 63 == 1, 'every scanned descriptor has an actual tagged page')
        base = data+(page & ((1<<63)-1)); at = base+(node & 255)*672
        need(data <= base and base+256*672 <= len(raw) and data <= at <= len(raw)-672,
             'complete actual descriptor page and all84Q lie in this same Owner')
        words = struct.unpack_from('<84Q',raw,at)
        need(words == tuple(state.node(node)), 'all84Q agree with unchanged original physical decoder')
        need(words[38] in (0,1), 'every scanned descriptor live flag is canonical')
        all_words[node] = words; pages[page_index] = dict(tagged=page,absolute_byte_offset=base)
    def tensor(handle):
        need(type(handle) is int and 0 < handle <= U64, 'actual original public Tensor handle')
        kind, slot = (handle >> 24)&255, handle&0xffffff
        need(kind == 1 and 1 <= slot <= slots, 'actual Tensor table row')
        at = OWNER_BASE+128+(slot-1)*64
        row = struct.unpack_from('<8Q',raw,at)
        need(row[0] == handle>>32 and row[1] == 1 and row[6] in all_words,
             'live actual Tensor generation and descriptor from same raw Owner')
        node = row[6];words = all_words[node]
        need(words[24] == handle and words[38] == 1,'exact reciprocal live Tensor descriptor')
        need(state.tensor_node(handle) == (node,words),'unchanged original handle decoder agrees')
        return node
    need(isinstance(requests,dict),'explicit actual original request operands')
    context = dict(epoch=q(24),errno=q(0),pending=q(3984),max_id=next_id-1)
    if role == 'backward':
        need(set(requests) == {'x','y','seed','count'},'all original backward geometry operands')
        leaf,root,seed = tensor(requests['x']),tensor(requests['y']),tensor(requests['seed'])
        context.update(root=root,leaf=leaf,seed=seed,scalar=all_words[root][7],count=requests['count'])
        wanted = {leaf,root}
        need(reachable is None or set(reachable) == wanted,'actual backward roots agree with enabled fixture')
    else:
        need(role == 'r3' and set(requests) == {'root','root_tensor'},'original R3 root and actual public request handle')
        root = tensor(requests['root_tensor'])
        need(root == requests['root'],'original recipe root resolves from the actual request handle')
        context['root'] = root;wanted = set(reachable or ())
    facts = [dict(node=node,op=w[5],dtype=w[72],epoch=w[21],numel=w[1],
                  reachable=node in wanted,raw84Q=list(w))
             for node,w in all_words.items() if w[38]]
    need(bytes(state.raw) == raw and state.next == next_id,'one unchanged full physical Owner snapshot')
    result = validate_domain(facts,role,wanted,context)
    result.update(physical_owner_sha256=sha(raw),physical_owner_bytes=len(raw),
        complete_scanned_descriptors=next_id-1,physical_descriptor_pages=pages,
        actual_request_operands=requests,actual_requested_root_verified_from_tensor_table=True,
        summaries_all_derived_from_same_full_owner=True)
    return raw,result


class MarkerProof:
    def __init__(self, adapter, admission):
        need(re.fullmatch(r'[0-9a-f]{64}',IMAGE) is not None,'actual cold native image must be externally bound')
        self.adapter = adapter
        self.directory = adapter.out/'actual-preserve-marker-source'
        self.directory.mkdir()
        self.checks = []
        raw = adapter.bind(adapter.build/'runtime.hepta',SOURCE)
        adapter.bind(adapter.build/'heptatorch',IMAGE)
        actual = functions(raw)
        need(actual == adapter.hia and len(actual) == 1247,'complete actual1173 function inventory')
        canonical,inverse = admission.restore_canonical(raw,adapter.bind)
        need(sha(canonical) == CANONICAL and inverse == adapter.actual_current_inverse,
             'complete physical actual1173-to-original800 source inverse')
        historical = functions(canonical)
        self.composition = verify_source(actual,historical)
        self.specialized,self.relation = specialize(actual[ALIAS],historical[ALIAS])
        self.actual,self.historical = actual,historical
        domain = adapter.fusion_source_path_proof
        need(domain['source_sha256'] == SOURCE and domain['functions'] == 1247
             and domain['original_resource_requests_must_exclude_unary_opcode'] == 3
             and domain['historical_bodies_substituted_for_actual_bodies'] is False
             and domain['original_numeric_or_resource_assertions_modified'] is False,
             'complete separately checked original7 command-domain proof')
        for name in sorted(set(SOURCE_PINS)|{ALIAS,WRAPPER,INNER,ROOT_PREVIOUS}):
            (self.directory/(name+'.actual.hepta')).write_bytes(actual[name])
        for name,data in (('canonical800-marker.hepta',historical[ALIAS]),
                          ('conditional-specialization-proof-only.hepta',self.specialized),
                          ('canonical800-outer-wrapper.hepta',historical[WRAPPER])):
            (self.directory/name).write_bytes(data)
        self.proof = dict(schema='heptatorch.original35.activation1173.actual-marker-specialization.v1',
            actual_source_sha256=SOURCE,actual_native_sha256=IMAGE,canonical_source_sha256=CANONICAL,
            actual_current_source_inverse=inverse,marker=self.relation,complete_nested_wrapper_proof=self.composition,
            original_resource_command_domain=domain,original_resource_commands_must_exclude_unary_opcode=3,
            native_execution_source_is_complete_actual1173=True,historical_specialization_is_source_proof_only=True,
            old_marker_success_is_required_before_added_merge=True,allocation_budgets_or_resource_assertions_changed=False)
        dump(self.directory/'source-proof.json',self.proof)

    def backward_obligation(self,parsed,name,pin):
        need(name in parsed and parsed[name] == self.actual[name],
             'allocation obligation names the actual executed source body')
        if name == ALIAS:
            need(pin == HISTORICAL_ALIAS,'unchanged original backward marker obligation pin')
            specialized,relation = specialize(parsed[name],self.historical[name])
            need(sha(specialized) == pin,'entire original backward scalar marker conditionally recovered')
            row = dict(name=name,actual_sha256=sha(parsed[name]),original_sha256=pin,
                relation='complete scalar source specialization under the actual original recipe domain',
                conditional_source_proof=relation)
        elif name == ROOT_FUNCTION:
            need(pin == ROOT_HISTORICAL_SHA,"unchanged original history-root obligation")
            row = dict(name=name,actual_sha256=sha(parsed[name]),original_sha256=pin,
                relation="complete previous root plus read-only graph84 discriminator, conditionally identical on actual original nonleaf3/44 roots",
                conditional_source_proof=root_source_relation(self.actual,self.historical),
                actual_before_budget_owner_root_domain_required=True)
        elif name == WRAPPER:
            row = dict(name=name,actual_sha256=sha(parsed[name]),original_sha256=pin,
                relation='complete old wrapper then no-allocation merge preserving actual old covered targets',
                conditional_source_proof=self.r3_outer(parsed,name,pin))
        else:
            need(sha(parsed[name]) == pin,'every other original backward allocation body is byte-identical')
            row = dict(name=name,actual_sha256=sha(parsed[name]),original_sha256=pin,relation='byte-identical')
        self.adapter.obligations.append(row)

    def r3_outer(self,parsed,name,pin):
        need(name in parsed and parsed[name] == self.actual[name],'complete actual R3 outer wrapper')
        if name != WRAPPER:
            need(sha(parsed[name]) == pin,'every other reviewed R3 wrapper byte-identical')
            return None
        need(pin == HISTORICAL_WRAPPER and sha(parsed[name]) == WRAPPER_SHA,
             'complete actual and historical wrapper identities')
        restored = parsed[INNER].replace(('fn '+INNER+'(').encode(),('fn '+WRAPPER+'(').encode(),1)
        need(restored == self.historical[WRAPPER] and sha(restored) == pin,
             'whole original wrapper retained before the added merge')
        return dict(actual_wrapper_sha256=WRAPPER_SHA,renamed_previous_wrapper_sha256=INNER_SHA,
            historical_wrapper_sha256=pin,source_composition=self.composition,
            conditional_on_actual_before_budget_owner_domain=True,conditional_on_original_marker_success=True,
            extra_merge_has_no_allocation=True,covered_targets_remain_one=True,
            historical_body_substituted_for_native_execution=False)

    def observed_domain(self,case,state,role,requests,reachable=None):
        raw,result = physical_domain(state,role,requests,reachable)
        target = self.directory/('owner-'+sha(raw)+'.xz')
        if not target.exists():
            with target.open('xb') as stream:stream.write(lzma.compress(raw,preset=1))
        packed = target.read_bytes()
        need(lzma.decompress(packed) == raw,'complete physical Owner capture and lossless readback')
        result.update(owner=dict(path=str(target),bytes=len(raw),sha256=sha(raw),compressed_bytes=len(packed),compressed_sha256=sha(packed)),
            case_directory=str(case.out),predicate=self.relation,no_native_command_added=True,
            original_numeric_budget_unchanged=True)
        self.checks.append(result)
        dump(self.directory/('actual-domain-%03d.json'%len(self.checks)),result)
        return result

    def backward_geometry(self,original,case,x,y,seed,count):
        state,proof = original(case,x,y,seed,count)
        observed = self.observed_domain(case,state,'backward',dict(x=x,y=y,seed=seed,count=count))
        ctx = observed['context']
        need(all(proof[k] == ctx[v] for k,v in (('leaf_node','leaf'),('output_node','root'),('seed_node','seed'),('scalar_node','scalar'))),
             'every original geometry identity agrees with same physical requested-root binding')
        need(proof['highest_descriptor'] == ctx['max_id'],'same original complete descriptor bound')
        return state,proof

    def r3_alias(self,parsed,alias,expected_alias,case,state,nodes,root,root_tensor):
        need(alias in parsed and parsed[alias] == self.actual[alias],'R3 alias is the actual native body')
        if alias != ALIAS:
            need(sha(parsed[alias]) == expected_alias,'unchanged complete original R3 alias')
            return parsed[alias],None
        need(expected_alias == HISTORICAL_ALIAS,'unchanged original R3 scalar alias pin')
        observed = self.observed_domain(case,state,'r3',dict(root=root,root_tensor=root_tensor),nodes)
        specialized,relation = specialize(parsed[alias],self.historical[alias])
        return specialized,dict(**relation,actual_domain_check=len(self.checks),
            actual_owner_sha256=observed['owner']['sha256'],actual_requested_root=observed['root'],
            extra_merge_success_net_owner_bytes_unchanged=True,conditional_on_original_marker_success=True)

    def finish(self):
        summary = dict(**self.proof,actual_domain_checks=self.checks,actual_domain_check_count=len(self.checks),
            domain_check_roles={role:sum(x['role'] == role for x in self.checks) for role in ('backward','r3')},
            source_only_when_actual_domain_check_count_is_zero=True,native_execution_or_resource_PASS_granted_by_source_proof=False)
        dump(self.directory/'complete-proof.json',summary)
        return summary
