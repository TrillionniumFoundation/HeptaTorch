"""Complete actual2019/frozen800 source relation and bounded no-AD F64 routes.

Structural source inversion is not a claim of whole-runtime semantic equality.
Every original numerical, Owner, process and raw-replay predicate remains required.
"""
import difflib
import hashlib
import json
from pathlib import Path
import re
import types

SOURCE = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
ORIGINAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
DIFF_SHA = "ea9dcb90a33039274ab5efe5f6c846a7e9f51cd59dbf513d12a45368bc42bac6"
CHANGED = ["entry","command","valid","scalar_binary","binary","unary","softmax_group","softmax","back_softmax_group","back_softmax","conv2d","graph_reset","public_node","drop_tensor","data_alias","command_argument","inspect_command","so_tensor_live","so_saved_live","so_audit_records","so_audit","partial_apply_node","gradient_direct","record_body","private_tensor","optimizer_group_inventory","optimizer_state_inventory","gradient_accumulate","incoming_bind","incoming_describe_alias","incoming_can_accumulate","incoming_construct","incoming_merge_edge","owned_adam_group_inventory","owned_adam_state_inventory","incoming_mark_preserve_targets","retained_row_release_original","retained_publish_original","retained_enable","history_accumulate_source","history_audit","history_backward_root","history_route_new_edges","binary_saved_audit","binary_saved_needed","binary_saved_get","to_original_incoming_describe","to_command","to_strided_view","view_previous_record","to_view_base_node","to_view_base_release","to_sum_lane3","to_sum_value3","to_sum_lane2","to_sum_value2","to_sum_lane1","to_sum_value1","to_sum_lane0","to_sum_value0","to_sum_route","dview_output_value","dview_construct_incoming","scalar_previous_dtype_audit","scalar_previous_incoming_mark_preserve_targets","scalar_peek_public","f64_dtype_audit","f64_previous_to_command","half_dtype_audit","predicate_command","half_neg_tensor","typed_relu_tensor","softmax_forward_group","public_f64_empty_strided_view"]
REVIEWED = ("to_command","to_strided_view","f64_dtype_audit","public_f64_empty_strided_view",
            "to_view_base_node","to_view_base_release","private_tensor","public_node",
            "drop_tensor","inspect_command","so_tensor_live")
ROOT = Path(__file__).resolve().parents[3]

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))

def functions(raw, count):
    found = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", raw, re.M))
    result = {m[1].decode("ascii"):m[0] for m in found}
    require(len(found) == len(result) == count and raw == HEADER + b"".join(result.values()),
            "complete unique source envelope, order and body census")
    return result

def apply_reviewed(raw, delta):
    lines = raw.decode().splitlines(keepends=True)
    patch = delta.splitlines(keepends=True)
    require(patch[0].startswith("--- ") and patch[1].startswith("+++ "), "exact diff headers")
    position = 0
    output = []
    i = 2
    while i < len(patch):
        m = re.fullmatch(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@\n", patch[i])
        require(m is not None, "whole explicit diff hunk header")
        start, old_count, new_start, new_count = int(m[1])-1, int(m[2] or 1), int(m[3])-1, int(m[4] or 1)
        require(position <= start <= len(lines), "ordered complete diff input")
        output += lines[position:start]
        require(len(output) == new_start, "exact output hunk position")
        position = start
        consumed = produced = 0
        i += 1
        while i < len(patch) and not patch[i].startswith("@@ "):
            line = patch[i]
            require(line[:1] in (" ", "+", "-"), "complete diff line grammar")
            content = line[1:]
            if line[:1] in (" ", "-"):
                require(position < len(lines) and lines[position] == content, "whole original context/deletion")
                position += 1
                consumed += 1
            if line[:1] in (" ", "+"):
                output.append(content)
                produced += 1
            i += 1
        require((consumed, produced) == (old_count, new_count), "complete hunk sizes")
    return "".join(output + lines[position:]).encode()

def block(body, name):
    m = re.search(r"^block " + re.escape(name) + r"\([^\n]*\n[\s\S]*?(?=^block |^end\n)", body.decode(), re.M)
    require(m is not None, "fixed source block " + name)
    return m[0]

def has(body, text):
    require(text.encode() in body, "exact reviewed expression: " + text)

def prove(actual_source, original_source, bind, build):
    bind(Path(__file__).resolve())
    require(type(actual_source) is bytes and sha(actual_source) == SOURCE, "actual whole2019 source")
    require(type(original_source) is bytes and sha(original_source) == ORIGINAL and len(original_source) == 2664217,
            "independently frozen whole800 input")
    current, old = functions(actual_source,2019), functions(original_source,800)
    require(set(old) <= set(current), "all800 original definitions physically present")
    changed = [n for n in old if old[n] != current[n]]
    require(changed == list(CHANGED), "complete exact74 changed-function set")
    unchanged = [n for n in old if n not in changed]
    added = [n for n in current if n not in old]
    require(len(unchanged) == 726 and len(added) == 1219, "complete structural populations")
    permutation = json.loads(bind(Path(__file__).with_name("declaration-permutation.json"),
        "79e534fce60cc8cd2f28cd572fabdae8a002c7cf4f2d71cec8c86466f107e13b"))
    require(permutation["schema"] == "heptatorch.common2019.frozen800.complete-declaration-permutation.v1"
            and permutation["source_sha256"] == SOURCE and permutation["original_source_sha256"] == ORIGINAL
            and permutation["original_functions"] == 800 and permutation["current_functions"] == 2019,
            "exact source-bound complete declaration permutation")
    original_order = list(old)
    current_original_order = [n for n in current if n in old]
    order = permutation["original_indices_in_current_order"]
    require(len(order) == 800 and all(type(i) is int for i in order) and sorted(order) == list(range(800))
            and permutation["original_order"] == original_order
            and permutation["current_original_declaration_order"] == current_original_order
            and [original_order[i] for i in order] == current_original_order,
            "all800 declarations mapped exactly, without dropping or duplicating any original definition")
    restored = HEADER + b"".join(old[n] if n in changed else current[n] for n in old)
    require(restored == original_source, "whole2019-to800 structural inverse")
    forward = HEADER + b"".join(current[n] if n in added or n in changed else old[n] for n in current)
    require(forward == actual_source, "whole800-to2019 structural roundtrip")
    callees = {n:sorted(set(x.decode() for x in re.findall(rb'"function":"([^"]+)"',b))) for n,b in current.items()}
    external = sorted(set().union(*(set(v) for v in callees.values())) - set(current))
    expected_external = ["cg_putw","rng_next","rng_next64","rng_restore","rng_seed","rng_unit32","rng_unit64","round_bf16","round_f16"]
    require(external == expected_external, "exact complete nine exported support callees")
    build = Path(build).resolve(strict=True)
    build_report = json.loads(bind(build / "build.json"))
    require(build_report["source_sha256"] == SOURCE
            and build_report["native_sha256"] == "babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c",
            "support unit belongs to the exact current source and native image")
    support_rows = [row for row in build_report["units"] if row["name"] == "rng03"]
    require(len(support_rows) == 1, "one actual linked rng03 support unit")
    support_row = support_rows[0]
    require(support_row["source_sha256"] == "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
            and support_row["functions"] == 18 and support_row["compiler_exit"] == 0,
            "complete original support source and real compile result")
    support = bind(build / "rng03.hepta", support_row["source_sha256"])
    support_functions = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", support, re.M))
    exports = re.findall(rb"^exports\(([^)]*)\)\n", support, re.M)
    require(len(support_functions) == 18 and len(exports) == 1
            and sorted(exports[0].decode().split(",")) == expected_external
            and set(expected_external) <= {m[1].decode() for m in support_functions},
            "every external call resolves to a complete actual exported HIA definition")
    object_paths = [p for p in build.iterdir() if p.is_file() and p.name.startswith("rng03")
                    and p.stat().st_size == support_row["object_bytes"]]
    require(len(object_paths) == 1, "one complete actual support object")
    support_object = bind(object_paths[0], support_row["object_sha256"])
    support_binding = dict(source=identity(support),object=identity(support_object),
        object_name=object_paths[0].name,exports=external,functions=18,
        full_current117_artifact_and_link_binding_required_in_profile=True)
    pins = json.loads(bind(Path(__file__).with_name("function-pins.json")))
    for n,pin in pins.items():
        require(identity(current[n]) == pin["current"], "whole actual reviewed body: " + n)
        if "old" in pin:
            require(identity(old[n]) == pin["old"], "whole original reviewed body: " + n)
    deltas = json.loads(bind(Path(__file__).with_name("reviewed-source-diffs.json"),DIFF_SHA))
    require(set(deltas) == set(REVIEWED) | {"u1524_rankn_leaf_geometry_valid"}, "all reviewed changes")
    relations = []
    for n in REVIEWED:
        delta = "".join(difflib.unified_diff(old[n].decode().splitlines(True),current[n].decode().splitlines(True),
                         fromfile=n+".old800",tofile=n+".current2019"))
        require(delta == deltas[n], "exact complete reviewed diff: " + n)
        require(apply_reviewed(old[n],delta) == current[n], "whole forward diff: " + n)
        inverse = "".join(difflib.unified_diff(current[n].decode().splitlines(True),old[n].decode().splitlines(True),
                           fromfile=n+".current2019",tofile=n+".old800"))
        require(apply_reviewed(current[n],inverse) == old[n], "whole inverse diff: " + n)
        relations.append(dict(name=n,original=identity(old[n]),actual=identity(current[n]),
                              inverse_exact=True,forward_exact=True,current_callees=callees[n]))
    require(current["u1524_rankn_leaf_geometry_valid"].decode() == deltas["u1524_rankn_leaf_geometry_valid"],
            "whole actual geometry helper including the inline rank<=4 route")

    # The one changed command predicate expands only Half/BF16 command111.
    has(current["to_command"], '  rejected_half:bool = bool.and(v84,other_f64_command)\n  v85:bool = bool.or(rejected_f64,rejected_half)\n')
    has(current["to_command"], '  as_strided_opcode:u64 = const() {"value":111}\n  other_f64_command:bool = compare.ne(v19,as_strided_opcode)\n')
    require(block(old["to_strided_view"],"f64_constructor") == block(current["to_strided_view"],"f64_constructor"),
            "complete original F64 constructor callee and arguments")
    changes = []
    for f64 in (False,True):
        for half in (False,True):
            if f64 and half:
                continue
            for other in (False,True):
                before,after = (f64 and other) or half, (f64 and other) or (half and other)
                if before != after:
                    changes.append(dict(is_f64=f64,is_half=half,other_than111=other))
                if f64:
                    require(before == after, "every F64 command predicate value")
    require(changes == [dict(is_f64=False,is_half=True,other_than111=False)], "exact predicate expansion")
    width = block(current["public_f64_empty_strided_view"],"offset_width_select")
    require('ow_f64_limit:u64 = const() {"value":134217728}' in width and
            'ow_previous_limit:u64 = select(ow_f32,ow_max_f32,ow_f64_limit)' in width and
            'ow_two:u64 = const() {"value":2}' in width and
            'ow_half:bool = compare.eq(ow_width,ow_two)' in width and
            'ow_limit:u64 = select(ow_half,ow_half_limit,ow_previous_limit)' in width,
            "dtype4/width8 selects exact original offset limit134217728")
    for n in ("public_f64_empty_descriptor","so_f64_empty_offset_live","bind_alias","tensor_row_release",
              "typed_descriptor","scalar_previous_typed_descriptor","dptr","object_address","so_data_base",
              "so_slot_at","init_state","state_header","so_state_init","so_state_header"):
        require(current[n] == old[n], "unchanged actual geometry/Owner body: " + n)

    # Additional empty helpers reject dtype4; their F64 fallback is the old body.
    has(current["native_f32_empty_byte_offset_live"], '  bad_dtype:bool = compare.ne(dtype,zero_d)\n')
    has(current["native_half_empty_byte_offset_live"], '  f16:u64 = const() {"value":5}\n  bf16:u64 = const() {"value":6}\n')
    has(current["native_half_empty_byte_offset_live"], '  bad_dtype:bool = bool.and(not_f16,not_bf16)\n')
    for n in ("native_f32_empty_byte_offset_live","native_half_empty_byte_offset_live"):
        has(current[n], '  bad_a:bool = bool.or(bad_rank,bad_dtype)\n')
        has(current[n], '  branch bad_k invalid() scan(')
        require(set(callees[n]) <= {"dptr","getw","so_uget","so_slot_lookup"}, "no write/error call in added helper")
    fallback = block(current["so_tensor_live"],"encoded_f64")
    for a,b in (("ef_s","ee_s"),("ef_row","ee_row"),("ef_storage","ee_storage"),("ef_valid","ee_valid"),("encoded_f64(","encoded_empty(")):
        fallback = fallback.replace(a,b)
    require(fallback == block(old["so_tensor_live"],"encoded_empty"), "complete F64 fallback and arguments")

    alias = current["rankn_previous_private_tensor"].replace(b"fn rankn_previous_private_tensor(",b"fn private_tensor(",1)
    require(alias == old["private_tensor"], "whole private body under declaration-only alias")
    has(current["private_tensor"], '  v5:u64 = const() {"value":4}\n')
    has(current["private_tensor"], '  v6:bool = compare.gt(v4,v5)\n  branch v6 refuse(s_inspect) done(r_inspect)\n')
    has(current["rankn_views_base_private"], '  inline:bool = compare.le(rank,four)\n  branch inline old(')
    has(current["u1542_rankn_adview_private_base"], '  av12:bool = compare.gt(av10,av11)\n  branch av12 extended(av6,av7,av9) previous(av6,av7,av8)\n')
    for n in ("rankn_views_base_private","u1542_rankn_adview_private_base"):
        require('"function":"private_tensor"' in current[n].decode(), "complete inline private route")
    for n in ("to_view_base_node","to_view_base_release"):
        require(current[n].replace(b'"function":"rankn_adview_common_private_base"',b'"function":"private_tensor"') == old[n],
                "only explicit private-base gateway substitution: " + n)

    # This extension really supports inline AD leaves; rank alone does not reject it.
    # Normal no-AD inputs have requires_grad0. Forged view grad1 still has view408.
    has(current["u1524_rankn_leaf_descriptor_valid"], '  one:u64 = const() {"value":1}\n  result:u64 = call(s,node,one) {"function":"u1524_rankn_leaf_state_valid"}\n')
    has(current["u1524_rankn_leaf_state_valid"], '  req_ok2:bool = compare.eq(req2,requires2)\n')
    has(current["u1524_rankn_leaf_state_valid"], '  off_29:u64 = const() {"value":408}\n')
    has(current["u1524_rankn_leaf_state_valid"], '  branch clean3 version(s3,p3) bad()\n')
    require(block(current["f64_dtype_audit"],"view_state") == block(old["f64_dtype_audit"],"view_state"),
            "original no-AD view-state branch")

    require(current["view_previous_inspect_command"] == old["view_previous_inspect_command"],
            "whole metadata13 encoder")
    has(current["inspect_command"], '  branch c_refresh b_refresh(cr,cw,cs,cc,co,ch) b_encode(cr,cw,cs,cc,co)\n')
    has(current["to_view_refresh"], '  v38:bool = compare.ne(v36,v37)\n  branch v38 b7(v29) b8(v29,v30,v31,v32)\n')
    require('"function":"putw"' not in block(current["to_view_refresh"],"b7"), "dtype4 refresh return before writes")
    has(current["native_softmin_protocol_public_count"], '  v1:u64 = const() {"value":1}\n  v2:bool = compare.eq(v0,v1)\n  branch v2 one(v1) encoded(v0)\n')

    path = ROOT / "tools/current_runtime/public_f64_view_source_transition.py"
    raw = bind(path)
    transition = types.ModuleType("f64_frozen800_complete797_inverse")
    transition.__file__ = str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),transition.__dict__)
    parent,oldproof = transition.restore_source(restored,bind)
    oldroute = transition.prove_original_domain(restored,bind)
    require(sha(parent) == transition.PARENT_SOURCE and oldproof["whole_source_inverse_exact"] is True
            and oldproof["whole_round_trip_exact"] is True, "unchanged original full800-to797 proof executes")
    return dict(schema="heptatorch.common2019.original-f64-noad.source-relations.v1",
        source_sha256=SOURCE,original_source_sha256=ORIGINAL,functions=2019,original_functions=800,
        unchanged_original_functions=726,changed_original_functions=changed,added_functions=added,
        whole2019_to800_structural_inverse_exact=True,whole800_to2019_structural_roundtrip_exact=True,
        complete_original_declaration_permutation=permutation,
        complete_original800_to797_inverse=oldproof,restored_original800_domain_proof=oldroute,
        complete_original_function_inventory={n:dict(original=identity(old[n]),actual=identity(current[n])) for n in old},
        complete_added_function_inventory={n:identity(current[n]) for n in added},
        reviewed_current_routes=relations, complete_exported_support_binding=support_binding,
        original_F64_command111_constructor_and_all_arguments_retained=True,F64_width8_offset_limit_retained=True,
        F64_tagged_empty_descriptor_and_Owner_validator_unchanged=True,all8_current_Owner_layout_bodies_equal_frozen800=True,
        inline_private_root_declaration_alias_inverse_exact=True,dtype4_raw_metadata_encoder_unchanged=True,
        noAD_strict_leaf_guard_requires_grad1=True,rank_le4_strict_leaf_rejection_claim=False,
        intentional_typed_direct_view_expansion=[[5,111],[6,111]],original19_protocol_outcomes_not_modified_here=True,
        no_numeric_or_Owner_predicate_changed=True,rank_capacity=4,no_AD_only=True,
        whole_runtime_semantic_equivalence_claimed=False,native_executed=False,Torch_executed=False,
        full_pytorch_rewrite_complete=False)
