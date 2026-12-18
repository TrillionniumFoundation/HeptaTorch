"""Whole current parameter125/127 routing and legacy command restoration.

The original dispatcher proof is derived in exactly two complete functions.
Only the opcode domain becomes a concrete125 or127. No predicate result,
Owner state, numerical value, or expected native status is synthesized.
"""
import ast
import hashlib
import json
import sys
import types
DISPATCH_SHA = "753fb63c8a8e0315864338a6b395a03cc0da4cec0cc2859a87936dd0db5102b5"
DERIVED_SHA = "9bf26fdd4ce4febe88ed0fb6b4188dad0a0b6d275fabb9ec5f15dc3f04f907d7"
def need(value, message):
    if not value:
        raise ValueError("complete parameter125/127 route: " + message)
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))
def derived_dispatch(raw, path):
    need(type(raw) is bytes and len(raw) == 33843 and sha(raw) == DISPATCH_SHA,
         "entire original symbolic dispatch prover")
    changed = raw
    for edit in EDITS:
        old, new = edit["before"].encode(), edit["after"].encode()
        need(changed.count(old) == edit["count"] and new not in changed,
             "whole function forward anchor")
        changed = changed.replace(old, new, edit["count"])
    restored = changed
    for edit in reversed(EDITS):
        old, new = edit["before"].encode(), edit["after"].encode()
        need(restored.count(new) == edit["count"], "whole function inverse anchor")
        restored = restored.replace(new, old, edit["count"])
    need(restored == raw and len(changed) == 33804 and sha(changed) == DERIVED_SHA,
         "complete original dispatcher bytes recovered")
    def definitions(source):
        text = source.decode()
        return {node.name: ast.get_source_segment(text, node)
                for node in ast.parse(text).body
                if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    before, after = definitions(raw), definitions(changed)
    need(before.keys() == after.keys()
         and [name for name in before if before[name] != after[name]]
             == ["command_prefixes", "command_family_suffix"],
         "all other original proof functions unchanged")
    name = "_parameter125_127_complete_dispatch"
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    try:
        exec(compile(changed, str(path), "exec", dont_inherit=True, optimize=0),
             module.__dict__)
    finally:
        del sys.modules[name]
    return module, dict(original=identity(raw), derived=identity(changed),
                        edits=EDITS, whole_file_inverse_exact=True,
                        changed_definitions=["command_prefixes", "command_family_suffix"])
def prove(actual, basis, guard, dispatcher_raw, dispatcher_path):
    need(not sys.flags.optimize and __debug__, "all original assertions enabled")
    for name, pin in PINS.items():
        need(name in actual and identity(actual[name]) == pin,
             "complete fixed actual body: " + name)
    dispatch, inverse = derived_dispatch(dispatcher_raw, dispatcher_path)
    wrappers = {
        "ranknf64legacy3_previous_int64mm2962_publish",
        "rankndetach3227_previous_int64mm2962_publish",
        "ranknmm_restore_v1_previous_publish",
    }
    rows = []
    for opcode in (125, 127):
        prefix = dispatch.command_prefixes(actual, guard, opcode)
        family = dispatch.command_family_suffix(actual, guard, basis, opcode)
        state = guard.Symbol("arbitrary-original-state")
        node = guard.Symbol("arbitrary-original-result-including-zero")
        result = guard.Symbol("opaque-original-publish-result-including-zero")
        observed = []
        def publish(args):
            need(args == (state, node), "both original opaque publication arguments")
            observed.append(args)
            return result
        vm = guard.GuardVM(actual, inline=wrappers,
                           delegates={"publish_tensor": publish}, max_steps=256)
        value = vm.run("int64mm2962_publish", (state, node, opcode))
        need(value == result and len(observed) == 1
             and sum(call["function"] == "publish_tensor" for call in vm.calls) == 1,
             "exactly one unchanged original publication; no reads, writes or other effects")
        rows.append(dict(opcode=opcode, complete_outer_prefixes=prefix,
                         complete_family_partitions=family, publication=vm.evidence(),
                         publication_domain="all state/result values; no validity abstraction"))
    original = actual[dispatch.LEGACY]
    old = b'  v1940:u64 = call(v1916,v1924,v1920) {"function":"int64mm2962_publish"}\n'
    new = b'  v1940:u64 = call(v1916,v1924) {"function":"publish_tensor"}\n'
    need(original.count(old) == 1 and new not in original,
         "one complete actual publication call")
    normalized = original.replace(old, new, 1)
    need(normalized.replace(new, old, 1) == original,
         "whole publication call inverse")
    normalized = dispatch.rename(normalized, dispatch.LEGACY, "command")
    return normalized, dict(
        schema="heptatorch.fma3395.complete-parameter125-127-route.v1",
        status="PASS_COMPLETE_PARAMETER_SOURCE_ROUTE_ONLY", opcodes=[125, 127],
        actual_public_command=identity(actual["command"]),
        actual_legacy_command=identity(original),
        restored_legacy_before_original_unary_inverse=identity(normalized),
        complete_dispatch_prover_inverse=inverse, paths=rows, complete_actual_pins=PINS,
        old_publish_body=identity(actual["publish_tensor"]),
        publication_call_inverse=dict(before=old.decode(), after=new.decode(), count=1),
        all_original125_127_decoding_and_parameter_predicates_retained=True,
        original_error_and_owner_checks_not_replaced=True,
        native_execution_performed=False, numerical_qualification_transferred=False)

EDITS = json.loads(r'''[{"before":"def command_prefixes(actual, guard):\n    args = tuple(guard.Symbol(\"original-command-argument-\" + str(i)) for i in range(6))\n    opcode = guard.Symbol(\"original-full64-opcode\", minimum=0, maximum=119)\n    result = guard.Symbol(\"unchanged-original-command-result\")\n    inline = {n for n in actual if n.endswith(\"previous_command\")}\n    inline.update((\"command\", \"ua2019_command\", \"ua2077_command\", \"ua2071_command\"))\n    proofs = []\n    for root, terminal in ((\"command\", FAMILY_WRAPPER),\n                           (\"ua2019_command\", LEGACY),\n                           (\"ua2077_command\", LEGACY),\n                           (\"ua2071_command\", LEGACY)):\n        def getr(operands):\n            need(operands == (args[0], args[3]), \"prefix reads only the unchanged full64 opcode\")\n            return opcode\n\n        def delegate(operands):\n            need(operands == args, \"all six original arguments reach the exact next boundary\")\n            return result\n\n        vm = guard.GuardVM(actual, readers={\"getr\": getr},\n            inline=inline - {terminal}, delegates={terminal: delegate}, max_steps=4096)\n        value = vm.run(root, args)\n        need(value == result and sum(c[\"function\"] == terminal for c in vm.calls) == 1,\n             \"one unchanged terminal result, with no writes or extra calls\")\n        proofs.append(dict(root=root, terminal=terminal, opcode_interval=[0, 119],\n                           entire_interval_evaluated_symbolically=True,\n                           argument_order_and_return_identity_preserved=True,\n                           actual=vm.evidence()))\n    return proofs\n\n\n","after":"def command_prefixes(actual, guard, opcode_value):\n    args = tuple(guard.Symbol(\"original-command-argument-\" + str(i)) for i in range(6))\n    opcode = opcode_value\n    result = guard.Symbol(\"unchanged-original-command-result\")\n    inline = {n for n in actual if n.endswith(\"previous_command\")}\n    inline.update((\"command\", \"ua2019_command\", \"ua2077_command\", \"ua2071_command\"))\n    proofs = []\n    for root, terminal in ((\"command\", FAMILY_WRAPPER),\n                           (\"ua2019_command\", LEGACY),\n                           (\"ua2077_command\", LEGACY),\n                           (\"ua2071_command\", LEGACY)):\n        def getr(operands):\n            need(operands == (args[0], args[3]), \"prefix reads only the unchanged full64 opcode\")\n            return opcode\n\n        def delegate(operands):\n            need(operands == args, \"all six original arguments reach the exact next boundary\")\n            return result\n\n        vm = guard.GuardVM(actual, readers={\"getr\": getr},\n            inline=inline - {terminal}, delegates={terminal: delegate}, max_steps=4096)\n        value = vm.run(root, args)\n        need(value == result and sum(c[\"function\"] == terminal for c in vm.calls) == 1,\n             \"one unchanged terminal result, with no writes or extra calls\")\n        proofs.append(dict(root=root, terminal=terminal, opcode_interval=[opcode_value, opcode_value],\n                           complete_fixed_opcode_evaluated=True,\n                           argument_order_and_return_identity_preserved=True,\n                           actual=vm.evidence()))\n    return proofs\n\n\n","count":1},{"before":"def command_family_suffix(actual, guard, basis):\n    _, blocks = basis.blocks(actual[FAMILY_WRAPPER])\n    need(set(blocks) == {\"start\", \"ieee\", \"classify\", \"chain\", \"base\", \"complete\", \"effect\", \"claim\", \"return\"},\n         \"entire family wrapper block inventory\")\n    parameter = literal_partition(basis, blocks[\"effect\"][\"lines\"], \"v59\", {1, 2, 6, 7, 10},\n        [(\"compare.eq\", 1), (\"compare.eq\", 6), (\"compare.eq\", 7), (\"compare.eq\", 10), (\"compare.eq\", 2)])\n    reply = literal_partition(basis, blocks[\"effect\"][\"lines\"], \"v62\", {0}, [(\"compare.ne\", 0)])\n    status = literal_partition(basis, blocks[\"complete\"][\"lines\"], \"v47\", {0}, [(\"compare.eq\", 0)])\n    args = tuple(guard.Symbol(\"original-command-argument-\" + str(i)) for i in range(6))\n    opcode = guard.Symbol(\"original-full64-opcode\", minimum=0, maximum=119)\n    original_return = guard.Symbol(\"unchanged-original-command-result\")\n    roots = {0: \"ua2019_command\", 217: \"ua2077_command\", 220: \"ua2071_command\"}\n    witnesses = []\n    for family, param, reply_word, status_word in itertools.product(\n            roots, parameter[\"representatives\"], reply[\"representatives\"], status[\"representatives\"]):\n        def getr(operands):\n            need(operands[0] == args[0], \"original request buffer identity\")\n            if operands[1] == args[3]:\n                return opcode\n            need(operands[1] == guard.add(args[3], 16), \"only the declared original parameter word\")\n            return param\n\n        def getw(operands):\n            if operands == (args[2], 4088):\n                return family\n            if operands == (args[2], 0):\n                return status_word\n            need(operands == (args[1], guard.add(args[4], 16)), \"only the original reply token\")\n            return reply_word\n\n        def delegate(operands):\n            need(operands == args, \"all original family-selected command arguments\")\n            return original_return\n\n        vm = guard.GuardVM(actual, readers={\"getr\": getr, \"getw\": getw}, inline={\"ua_family\"},\n            delegates={n: delegate for n in roots.values()}, max_steps=1024)\n        value = vm.run(FAMILY_WRAPPER, args)\n        selected = [c for c in vm.calls if c[\"function\"] in roots.values()]\n        need(value == original_return and len(selected) == 1 and selected[0][\"function\"] == roots[family],\n             \"every complete cell returns the original selected result unchanged\")\n        need(all(c[\"function\"] != \"putw\" for c in vm.calls), \"no state-claim write on any original opcode\")\n        witnesses.append(dict(family=family, parameter=param, reply=reply_word, status=status_word,\n                              actual=vm.evidence()))\n    return dict(actual=identity(actual[FAMILY_WRAPPER]), opcode_interval=[0, 119],\n                accepted_frame_families=list(roots), parameter_partition=parameter,\n                reply_partition=reply, status_partition=status, complete_cells=len(witnesses),\n                cells=witnesses, all_original_arguments_and_results_unchanged=True,\n                mutation_calls_reachable=False, original_error_statuses_preserved=True)\n\n\n","after":"def command_family_suffix(actual, guard, basis, opcode_value):\n    _, blocks = basis.blocks(actual[FAMILY_WRAPPER])\n    need(set(blocks) == {\"start\", \"ieee\", \"classify\", \"chain\", \"base\", \"complete\", \"effect\", \"claim\", \"return\"},\n         \"entire family wrapper block inventory\")\n    parameter = literal_partition(basis, blocks[\"effect\"][\"lines\"], \"v59\", {1, 2, 6, 7, 10},\n        [(\"compare.eq\", 1), (\"compare.eq\", 6), (\"compare.eq\", 7), (\"compare.eq\", 10), (\"compare.eq\", 2)])\n    reply = literal_partition(basis, blocks[\"effect\"][\"lines\"], \"v62\", {0}, [(\"compare.ne\", 0)])\n    status = literal_partition(basis, blocks[\"complete\"][\"lines\"], \"v47\", {0}, [(\"compare.eq\", 0)])\n    args = tuple(guard.Symbol(\"original-command-argument-\" + str(i)) for i in range(6))\n    opcode = opcode_value\n    original_return = guard.Symbol(\"unchanged-original-command-result\")\n    roots = {0: \"ua2019_command\", 217: \"ua2077_command\", 220: \"ua2071_command\"}\n    witnesses = []\n    for family, param, reply_word, status_word in itertools.product(\n            roots, parameter[\"representatives\"], reply[\"representatives\"], status[\"representatives\"]):\n        def getr(operands):\n            need(operands[0] == args[0], \"original request buffer identity\")\n            if operands[1] == args[3]:\n                return opcode\n            need(operands[1] == guard.add(args[3], 16), \"only the declared original parameter word\")\n            return param\n\n        def getw(operands):\n            if operands == (args[2], 4088):\n                return family\n            if operands == (args[2], 0):\n                return status_word\n            need(operands == (args[1], guard.add(args[4], 16)), \"only the original reply token\")\n            return reply_word\n\n        def delegate(operands):\n            need(operands == args, \"all original family-selected command arguments\")\n            return original_return\n\n        vm = guard.GuardVM(actual, readers={\"getr\": getr, \"getw\": getw}, inline={\"ua_family\"},\n            delegates={n: delegate for n in roots.values()}, max_steps=1024)\n        value = vm.run(FAMILY_WRAPPER, args)\n        selected = [c for c in vm.calls if c[\"function\"] in roots.values()]\n        need(value == original_return and len(selected) == 1 and selected[0][\"function\"] == roots[family],\n             \"every complete cell returns the original selected result unchanged\")\n        need(all(c[\"function\"] != \"putw\" for c in vm.calls), \"no state-claim write on any original opcode\")\n        witnesses.append(dict(family=family, parameter=param, reply=reply_word, status=status_word,\n                              actual=vm.evidence()))\n    return dict(actual=identity(actual[FAMILY_WRAPPER]), opcode_interval=[opcode_value, opcode_value],\n                accepted_frame_families=list(roots), parameter_partition=parameter,\n                reply_partition=reply, status_partition=status, complete_cells=len(witnesses),\n                cells=witnesses, all_original_arguments_and_results_unchanged=True,\n                mutation_calls_reachable=False, original_error_statuses_preserved=True)\n\n\n","count":1}]''')

PINS = {
  "command": {
    "bytes": 909,
    "sha256": "cf9a9d7fa7a19c030b958a5a0790c58be61efb1f958101153a927504d2af2ce9"
  },
  "count_nonzero_previous_command": {
    "bytes": 3526,
    "sha256": "2d63250e9eda8869a45f4a9a72c42f3c11feda9b2fd5c070005a5e50e31a6850"
  },
  "floating_arg_axis_previous_command": {
    "bytes": 799,
    "sha256": "85e55f843ca2fd4c8f05b5f7e9a712c9eeed2378503473a9c470a506fa7e2722"
  },
  "integral_arg_axis_previous_command": {
    "bytes": 3584,
    "sha256": "536eb4cf28b880f3318a2ab1650be289a4376fd26335215342bfe3b97221917f"
  },
  "integral_axis_previous_command": {
    "bytes": 3225,
    "sha256": "ca831c4f2a70d20c1f10a4ccd72a5f1bee3230176a685cf805f286d4511ef42e"
  },
  "integral_extrema_axis_previous_command": {
    "bytes": 3125,
    "sha256": "6e15ad79596766785a76b819d0b7df4b9f4ec8b354ebde7b894ec183bf622335"
  },
  "integral_scan_axis_previous_command": {
    "bytes": 3631,
    "sha256": "ad9009a4a93323a1b44ecd85f8e877b8104c980333940d1c57e7460f30fc5180"
  },
  "is_set_to_previous_command": {
    "bytes": 1498,
    "sha256": "925104bc469f8432f1c4dc196fef4b9dfc79fe142c5847ad36c8c1392360a253"
  },
  "memory_formats_previous_command": {
    "bytes": 705,
    "sha256": "a2c91976cf26fe506e030959f0c974fc00d4f5d47b2f8e0605fd2f346c2c2479"
  },
  "rankn_adview_common_previous_command": {
    "bytes": 866,
    "sha256": "4927b4f2a955aadde1161ed529bb153b4bf1621d0e66f5fc7e2888884270b699"
  },
  "rankn_arg_reduce_previous_command": {
    "bytes": 1077,
    "sha256": "492b6be3894ab63180b860909d4a396982e3c8a78f0bd14f304d1a48719f69c9"
  },
  "rankn_as_strided_vjp_base_previous_command": {
    "bytes": 858,
    "sha256": "7644047ca314251ff592e89f27054fc973ffbc7bcc4f4110eed4268ec7fda671"
  },
  "rankn_as_strided_vjp_overlap_previous_command": {
    "bytes": 865,
    "sha256": "3a890ae6d6f159fc443749a728a90299d2973fca99cfb31a31bc34a206e4241f"
  },
  "rankn_as_strided_vjp_previous_command": {
    "bytes": 855,
    "sha256": "900bb91a93caa5cb69edcf8760924ffd59c729ce93139a056cc19405931c1c05"
  },
  "rankn_clone_ad_previous_command": {
    "bytes": 1079,
    "sha256": "f5ea49bd705b67010e12e0dc63c174f84841ff50b1eaffdbffb32480fcb97596"
  },
  "rankn_clone_common_previous_command": {
    "bytes": 2459,
    "sha256": "ecc2ae9541a4923880f2e32ce0354891f09fc2908fd5c8f300a199678a34293a"
  },
  "rankn_expand225_previous_command": {
    "bytes": 3358,
    "sha256": "b23f447dca35540f9f3714199bc77b386585c79da1649f46a5b56b34f3e0a0e8"
  },
  "rankn_f32_binary_previous_command": {
    "bytes": 771,
    "sha256": "86b4e5a5334acb893f58fa5b8934c18c978697e27b0244fd8ab5dcd1aa2a0054"
  },
  "rankn_f32_division_previous_command": {
    "bytes": 789,
    "sha256": "c9d51c123230d58c678197bf3bef04bfbdc8bf4c0f9c8dfea60ca75063134e5f"
  },
  "rankn_f32_unary_previous_command": {
    "bytes": 786,
    "sha256": "4988eb9ad6c800f7be2e679b1dc7d9849c5fbd39de4e112bc654eb8cbdda3b11"
  },
  "rankn_f64_binary_previous_command": {
    "bytes": 783,
    "sha256": "835e2fce21eb5c5db1459b43306714e9837cf9537f63d1438baeb4651bf777ab"
  },
  "rankn_f64_division_previous_command": {
    "bytes": 785,
    "sha256": "1c1a71c196ead4dfd61f0a500d3aecc61d656717ba3ec141d727bf179980c143"
  },
  "rankn_f64_unary_previous_command": {
    "bytes": 780,
    "sha256": "093210d58de641279fa6def939c0019ea9e042b8b2ed5d899fa2cfd018bb020e"
  },
  "rankn_fill_previous_command": {
    "bytes": 769,
    "sha256": "e313dddac88b7b6890437a6fecdfb725186b59c3acb997361316ba2503184d03"
  },
  "rankn_flip_previous_command": {
    "bytes": 847,
    "sha256": "020aaf0e7aba1d0d7f87b82f0a3376b4c3c54daab4e217136416d4db957741c2"
  },
  "rankn_flip_rawbool_previous_command": {
    "bytes": 855,
    "sha256": "1d038d58e739375a0e0486a8a4588d2b4acbacd4e3e8bb9460e247ac2f8b6ffc"
  },
  "rankn_float_classify_previous_command": {
    "bytes": 1245,
    "sha256": "e347b8ffa26eada1b103b852e780bb0094d9a412e1a6a2f478818cf178380551"
  },
  "rankn_float_compare_previous_command": {
    "bytes": 784,
    "sha256": "86c307f97e9f741026f0705ed578c37494cac6a0c774caf7a89fedce69c3b26b"
  },
  "rankn_float_copysign_previous_command": {
    "bytes": 1248,
    "sha256": "b9563111932e05bd27f1d21b4a0f67af0e8d05c828bd3b20f9f4ae7e278102b3"
  },
  "rankn_gather_previous_command": {
    "bytes": 781,
    "sha256": "302c03f33869b4c0b7b656fcf378049c08fdbf52b03ef277461503b66554b953"
  },
  "rankn_half_arithmetic_previous_command": {
    "bytes": 6704,
    "sha256": "759adf79cdeb8428631e0c4e5e6da9d78ddc1a972846e361c031f3ef1931be5b"
  },
  "rankn_half_classify_previous_command": {
    "bytes": 1244,
    "sha256": "8e77c5d01508849822f0ecdcdbea05ea4e372a55797db3ae19dc19fca213a67e"
  },
  "rankn_half_compare_previous_command": {
    "bytes": 1246,
    "sha256": "67e5339969b897b9a60a435bd86a2fd71f4c3898e3f3c7e6a8274214ceba5dcd"
  },
  "rankn_half_unary_previous_command": {
    "bytes": 1244,
    "sha256": "31e85ba012a5f7243413360183e9564678f6c7e4b572332af0a6088382312800"
  },
  "rankn_i64_binary_previous_command": {
    "bytes": 781,
    "sha256": "aee53b5dac57d9481902b482c7985f4a69411029adeef190e4bf0d82789f22c1"
  },
  "rankn_i64_bitwise_previous_command": {
    "bytes": 782,
    "sha256": "5179a72e7378a388a11353b47675df40bdc1f82a94ef0eee864a9e6d95516818"
  },
  "rankn_i64_compare_previous_command": {
    "bytes": 782,
    "sha256": "693a9b758d2e1106bbbb5b2d519b4f4029edf16015259ddab9083c15ac90c9fc"
  },
  "rankn_i64_default_previous_command": {
    "bytes": 784,
    "sha256": "f58332f1785ebb37ce4fb04011cafb5629281e32c773ea1804f5f9f91e4f5e97"
  },
  "rankn_i64_dim_previous_command": {
    "bytes": 782,
    "sha256": "fac1bddc2cf9a898ad845b2c1563430fb28126fc4027e237ca7f0e38b2cd13df"
  },
  "rankn_i64_gcd_lcm_previous_command": {
    "bytes": 728,
    "sha256": "cddc97b46a4cb875221a3e9b9fe9d99213c5267f0e35b421fae3f2b26bd4b0b1"
  },
  "rankn_i64_multi_previous_command": {
    "bytes": 776,
    "sha256": "d0bdad3bd679bec410ac397f5195a6105b1227b06c382a444986e6f95b3eced3"
  },
  "rankn_i64_reduce_previous_command": {
    "bytes": 855,
    "sha256": "17f781f516ebf7102814580e95350b59e444d1138e7a32904296e000ecc781d5"
  },
  "rankn_i64_unary_previous_command": {
    "bytes": 770,
    "sha256": "7b6c50f646e38c653b5f017b0cd841f3eb39b6b243494846cd3c266740fd9c70"
  },
  "rankn_index_select_previous_command": {
    "bytes": 787,
    "sha256": "cfa6093c2da826812c43daf76bd126bccb79e2ff7e6c72426d812de804662617"
  },
  "rankn_index_views_previous_command": {
    "bytes": 774,
    "sha256": "4906a508a69d0201acee0f30238f5c865af4c6c0e12dd4ac68aba058ccd00b84"
  },
  "rankn_inplace_not_previous_command": {
    "bytes": 796,
    "sha256": "b96028fc782b5455766d2fb840a63fa8f5de0498c3ac15833b4ad76a9da7b155"
  },
  "rankn_join_previous_command": {
    "bytes": 781,
    "sha256": "ce0bbb12cceeed746e313f469ccdd6b30b7080817a10070052f715650975e282"
  },
  "rankn_logical_binary_previous_command": {
    "bytes": 1085,
    "sha256": "5f7c4463072d81a0740cb701d4cf230b2f0db9b1f4a90db273fc43cebd6aaf62"
  },
  "rankn_logical_not_previous_command": {
    "bytes": 728,
    "sha256": "6769b122354387d3dc57ac699518b7b5713a612afa0e64b90e5d148847deaf4d"
  },
  "rankn_logical_reduce_previous_command": {
    "bytes": 823,
    "sha256": "3b101fde744dcf01b3fb295681b454ff83b41bd310c7f3a7667dfbe1e2c2842b"
  },
  "rankn_minmax_previous_command": {
    "bytes": 1013,
    "sha256": "f5fd2f64cc214c9362b7822efd8e7dc05fe407373cb77b868a769983796263b7"
  },
  "rankn_mixed_compare_previous_command": {
    "bytes": 714,
    "sha256": "ca9c1f58204fe84fa5bc4f520a542e18e3562a4622252432a5354048bcc16e36"
  },
  "rankn_previous_command": {
    "bytes": 689,
    "sha256": "150ebf8bb13724d3a70870594d868986653b1a75bb059cb08531235bbbec866d"
  },
  "rankn_relu_previous_command": {
    "bytes": 1244,
    "sha256": "be2dba7bd6cb6b58d98634449a6f30a759200db0825979c3faa62cf4109e04e9"
  },
  "rankn_repeat226_previous_command": {
    "bytes": 832,
    "sha256": "491901c77f6c5c37d6d579d4c4af382250eef78a6921d1161a45e9dd38303ee0"
  },
  "rankn_shape_views_previous_command": {
    "bytes": 786,
    "sha256": "19fc41374b306caa16b9e5bac9735e5fc42be8f43cfba3e060da531aba44ecbd"
  },
  "rankn_strided60014_previous_command": {
    "bytes": 869,
    "sha256": "cbc7537f6a368100cbdf4c69e61a32071d034d5b15ba1957835666f93ac9f8c3"
  },
  "rankn_to_copy_previous_command": {
    "bytes": 796,
    "sha256": "109cea7be5ba1b08150e662a1ced3f974eead1e16c3d520474513a267a2e03fe"
  },
  "rankn_transpose_copy_previous_command": {
    "bytes": 883,
    "sha256": "088c9a0c66acdcf62923d1bf00fc8df27c1a5b1f23d5fff88ab6d16d8e09ccf4"
  },
  "rankn_triangle60010_previous_command": {
    "bytes": 774,
    "sha256": "dce63359ed43a6a8b6a2e081bb9d6a5d11c9e90a158bf4f59762aeb04c951fb4"
  },
  "rankn_triidx60012_previous_command": {
    "bytes": 840,
    "sha256": "765cfd13559050265ea1f5717935e5a658dce163d2d8294ae4cb732a5db1b349"
  },
  "rankn_triwrite60013_overlap_previous_command": {
    "bytes": 862,
    "sha256": "c57526a3138303958028ebe1844918671b18434ef163840b3eca9e5b4d6914a6"
  },
  "rankn_triwrite60013_previous_command": {
    "bytes": 850,
    "sha256": "708336974ddd0a0b26445cfcfc8651331a012826813d6b76506e555729f519e7"
  },
  "rankn_typed_classify_previous_command": {
    "bytes": 725,
    "sha256": "820eb39c7ef4d62bc944390980a896d61fadbe9c0306803059654af3fc239aa9"
  },
  "rankn_unfold227_previous_command": {
    "bytes": 844,
    "sha256": "f84261e3751f0dab704193f8ba5a2af62f2fbc5b1a8558f54ec493584dce74a2"
  },
  "rankn_views_previous_command": {
    "bytes": 780,
    "sha256": "bce95504664ffb0abb543091a78eed4892bc391750d9ecd15693b40cdc9ddc52"
  },
  "rankn_vjp_geometry_previous_command": {
    "bytes": 871,
    "sha256": "7e04f6f1cd814f3319c3cbd662487f98bf39f3fa2d34224f3716b40e94b43c09"
  },
  "scalar_float_fill_previous_command": {
    "bytes": 836,
    "sha256": "ee74cc99ad1339d49f761cff6237fc2cf3e662a73ab00d5e9ce072f3136b66e5"
  },
  "scalar_i64_decimal_previous_command": {
    "bytes": 855,
    "sha256": "cf573f10282af03338c8ae765369fcabd46ce2ad46acf35372e68059c34688ed"
  },
  "scalartype3294_previous_command": {
    "bytes": 719,
    "sha256": "250181899b96154304364c69e6024b7532aaec0519c8a5a01047e13e179f5b7d"
  },
  "softmin_protocol_previous_command": {
    "bytes": 39821,
    "sha256": "e3c55f505491986f13e8bdaa90986a43e4b4cba378c2fa8a93e937e99b598f3d"
  },
  "strided60015_previous_command": {
    "bytes": 845,
    "sha256": "b3e48f8acbf8d2a9d14249553eb0437ebbfd0dc332f75612526acf7053243ab1"
  },
  "stridedchain2409_previous_command": {
    "bytes": 1069,
    "sha256": "25cacdc15126ed52c56efe487d38fb3f185f11c4e73e4b2904f9947fa6118cfe"
  },
  "stridedlayout60021_previous_command": {
    "bytes": 835,
    "sha256": "04af00d790df627b39da68f0b35b8346ab631e764f7d6bdf87e4c88560ead1df"
  },
  "stridedretain60025_previous_command": {
    "bytes": 727,
    "sha256": "d13921b135a0b333cb5bd4d5803c0eb341018ee7fd63990c085e7827c3336c44"
  },
  "tad218_previous_command": {
    "bytes": 1073,
    "sha256": "44f6c9877e628d9d0404dba4551fc1b539f8b0853ad266287b7184198072847e"
  },
  "targeted_grad_previous_command": {
    "bytes": 1099,
    "sha256": "9f530aa487044432a76f0336f30059433f83684897a6f1d98590bc634956b96a"
  },
  "tb220_previous_command": {
    "bytes": 2144,
    "sha256": "75312e6b3ead4766970ced043c3d9ac060e182638f73f51725baee29806d76ca"
  },
  "tb221_previous_command": {
    "bytes": 756,
    "sha256": "d17b7828ed3c8365516dcac5f5299878ea18596cc279275712e78ebba63c2ee2"
  },
  "tosgd_try_previous_command": {
    "bytes": 18256,
    "sha256": "0b3616f132c7478dc10ab255a9be25665c2fe1197e6734d28c89d568efe01c6e"
  },
  "triangle60011_previous_command": {
    "bytes": 848,
    "sha256": "2acfcd92fb1fffe32853930daa2b6135e1486ddc155457d79f4718e4786c237f"
  },
  "tsgd229_previous_command": {
    "bytes": 824,
    "sha256": "56072afa5471b2692f32a4eaecc186f553f6e45d2bad501ba51a1ad6de2edff0"
  },
  "tvjp213_previous_command": {
    "bytes": 785,
    "sha256": "5724d957a3322314fd7f3246e622ee989fd97063fbccf06cd1f7271cbb419dd1"
  },
  "tvjp216_previous_command": {
    "bytes": 785,
    "sha256": "4aabbbb08285c24258c864ef19c2db7a956ea803ba7b578ab10d827399fe9cf3"
  },
  "typed_autograd217_previous_command": {
    "bytes": 2156,
    "sha256": "601d1dc214cea9338b341f57bde7b0062d98d8d18da6c8c42c903ab9102dd579"
  },
  "typed_view_vjp_common_previous_command": {
    "bytes": 801,
    "sha256": "b65179415c13c11241164831ff6943b95a9293571bfd27a68fb819fc0812e612"
  },
  "typed_vjp_empty_alias_previous_command": {
    "bytes": 799,
    "sha256": "75531ee889b8b9a5514cd1b11a6e75bcb07d3432ba5b42e4114c978145d30aca"
  },
  "typed_vjp_zero_stride_previous_command": {
    "bytes": 799,
    "sha256": "ee3372c1702f92932059b897ee6e78da705ea3c5d9a781e91304b245887b7821"
  },
  "u1524_rankn_fill_previous_command": {
    "bytes": 1077,
    "sha256": "da22342fda4ad4e5d882f13fa9d10f4d8c4e03d699e86b48b0e1c207bba71dab"
  },
  "u1524_rankn_i64_arg_previous_command": {
    "bytes": 794,
    "sha256": "e394d8cf15e98e3ec0170fba99999b4609a5f7b6e66c5b29ec21e525f038ef84"
  },
  "u1524_rankn_i64_binary_previous_command": {
    "bytes": 799,
    "sha256": "52aefef52aa6b40a2127f24a1e59d67a028c614bdc99458147f67ffc49ef26aa"
  },
  "u1524_rankn_i64_count_nonzero_previous_command": {
    "bytes": 816,
    "sha256": "a90ae38776db2127b5bcfb5534bd6701b5a8290e757ee5e5dc22ea0cb6a1efe0"
  },
  "u1524_rankn_i64_cumextrema_previous_command": {
    "bytes": 807,
    "sha256": "d57a78e0ad58c64385352fda6e917c170f915e5c554f0bf4d888a6589d801335"
  },
  "u1524_rankn_i64_cumprod_previous_command": {
    "bytes": 802,
    "sha256": "048d1764035a6eff327068de83b987b34fd06819ca7b9aff703ea5f5eb0227fc"
  },
  "u1524_rankn_i64_cumsum_previous_command": {
    "bytes": 797,
    "sha256": "3c23bef6b5d10ddd8357810ff2a16bcdbd02a8cba2f82cb15977127a6f130fe1"
  },
  "u1524_rankn_i64_default_previous_command": {
    "bytes": 802,
    "sha256": "c01373dd1a44273edf4f8a6a4d531b524feab5ce0c33af05a59c273e812ede2b"
  },
  "u1524_rankn_i64_dim_previous_command": {
    "bytes": 800,
    "sha256": "f03a467313b8fdaab944f690d378c4fe5b57604f184ed50ac811197848b262ed"
  },
  "u1524_rankn_i64_dims_previous_command": {
    "bytes": 793,
    "sha256": "b9570f6d5a6145c3a6db536dd60623c7b8fe7ae642478d35a6967515c9cabde5"
  },
  "u1524_rankn_i64_nonzero_previous_command": {
    "bytes": 810,
    "sha256": "98b9eedd75e5bdafc7faaf17542244da1dce7b0e114b93d4885d525ae085aaf0"
  },
  "u1524_rankn_i64_prod_previous_command": {
    "bytes": 793,
    "sha256": "a25c3f4592003064c8b5e5524d65729ab3f7054aa9a8edbf8685722a5067de37"
  },
  "u1524_rankn_i64_reduce_previous_command": {
    "bytes": 861,
    "sha256": "c3e4df7a4ddeb45e3c6edaf427e33ea2786cb45c6eb06ab296139ec20ca939d7"
  },
  "u1524_rankn_leaf_previous_command": {
    "bytes": 1075,
    "sha256": "387de5c61cb017b7557996e80a3ec0d865f04ff18a81d7f76c0be81f65444034"
  },
  "u1524_rankn_masked_scatter_previous_command": {
    "bytes": 1103,
    "sha256": "dd8e09fd016b40460a97b761da5d0bc1f28ac5b138e4aff086c2acef6d6ee50d"
  },
  "u1524_rankn_masked_select_previous_command": {
    "bytes": 1323,
    "sha256": "9eb8a7a9458d87d2200b4230ee3d0bf3b584ff56335bdd0bfbb283b3a44c0b9a"
  },
  "u1524_rankn_where_previous_command": {
    "bytes": 1096,
    "sha256": "6c2150a84b9dd9fb9ecd32587a4b243e34b7c48e05bbd76274aef8d78137557a"
  },
  "unified_float_previous_command": {
    "bytes": 1232,
    "sha256": "17f8a32f7ea45eb7275ac7ebe84dfc6ec993b6b06d309642716b9a1949527074"
  },
  "view_ro211_previous_command": {
    "bytes": 6991,
    "sha256": "04add4f7564175873261d6b338ca5f7e4620be3d9fdbdb74bbc0db86ac4ad989"
  },
  "publish_tensor": {
    "bytes": 1732,
    "sha256": "70d58608335c6ef51adb51cc3258dd35034ff9aafa036756c4b10297fd1dc227"
  },
  "ua_family": {
    "bytes": 244,
    "sha256": "95146f601c71cbba1cb1435de2b43111c789ed9ba2a7b203e2ca4a02f2b3b26e"
  },
  "int64mm2962_publish": {
    "bytes": 957,
    "sha256": "5f9726f4556b4e3b5141f0d15cadbf05b8feda73cf40e966b75640fc95cf4be3"
  },
  "int64mm_v2_publish": {
    "bytes": 10243,
    "sha256": "212d6a0d692e4dccd51068abc1a92e8acbe7847243c19f4a3fc11e499251a523"
  },
  "rankndetach3227_previous_int64mm2962_publish": {
    "bytes": 1419,
    "sha256": "7d6eb71e9d83443a644349437aaa912a3804cdb13aa17da2719c0f909847349e"
  },
  "ranknf64legacy3_previous_int64mm2962_publish": {
    "bytes": 1866,
    "sha256": "995035d0053f00ba8050fe4d3e623653aa69ad2903ddb9865a8ee1d0540a5115"
  },
  "ranknmm_restore_v1_previous_publish": {
    "bytes": 1247,
    "sha256": "6e12876f40b7308f5b701303f9c03f5260921d9dde3c3e4070c867e4d115c640"
  },
  "ranknmm_restore_v1_publish": {
    "bytes": 10254,
    "sha256": "ebca1690a00db1eb4a1d2accf6ae808e537c7e6fd9c0cfd61cd3184387871a1e"
  },
  "ranknmmad3128_matmul_publish": {
    "bytes": 696,
    "sha256": "67ca874803654a09bbc1563d9dc4a7414d0bd3b8f6b3cf2aa65390ebaadac8de"
  }
}
