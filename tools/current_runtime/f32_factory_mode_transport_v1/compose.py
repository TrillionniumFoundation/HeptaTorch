#!/usr/bin/env python3
"""Layer a distinct per-call F32 backward mode wire entry over the full2440 source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MODE_CONSTRUCTOR = ROOT / "tools/current_runtime/f32_factory_explicit_modes_v1/compose.py"
MODE_PIN = {"bytes":32042,"sha256":"2b37939c63b875b545bdd1a918b0b25a74bc64b995164bce4fe69ce9806aa4a5"}
PARENT = {"bytes":7567571,"sha256":"c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"}
MODE_PARENT = {"bytes":7653654,"sha256":"8383f0c7d5ce8d3075f41dc0ab4414ab8dd575b3367dbbe71ddb48bf3f87f3cd"}
CURRENT = {"bytes":7659142,"sha256":"34f2f0db30150564b197f834841b85e131e6f729de03b1103ba9dd7fc0362314"}
CHANGES = {"bytes":7549,"sha256":"53342c1531668475e534282e46654b7930686bc9d633cbb92303ea7bf4412294"}
RESERVATION_ROUTE = ["command","tt60011_previous_command","f32_public_ad_v2_previous_command","rankn_int32_reduce_previous_command","triangle60011_previous_command","rankn_triangle60010_previous_command","rankn_triidx32_previous_command","rankn_logical231_previous_command","rankn_logical230_previous_command","cross217220_previous_command","tsgd229_previous_command","rankn_roll_actual228_previous_command","rankn_roll228_previous_command","tb221_previous_command","tb220_previous_command","rankn_unfold227_previous_command","rankn_repeat226_previous_command","rankn_expand225_previous_command","tad218_previous_command","rankn_transpose_copy_previous_command","typed_autograd217_previous_command","tvjp216_previous_command","typed_view_vjp_common_previous_command","rankn_adview_common_previous_command","rankn_as_strided_vjp_base_previous_command","rankn_vjp_geometry_previous_command","rankn_as_strided_vjp_overlap_previous_command","rankn_as_strided_vjp_previous_command","rankn_flip_rawbool_previous_command","scalar_float_fill_previous_command","rankn_flip_previous_command","scalar_i64_decimal_previous_command","rankn_clone_common_previous_command","rankn_relu_previous_command","rankn_half_arithmetic_previous_command","unified_float_previous_command","rankn_half_unary_previous_command","rankn_half_classify_previous_command","rankn_half_compare_previous_command","rankn_float_copysign_previous_command","rankn_float_classify_previous_command","rankn_float_compare_previous_command","rankn_f64_unary_previous_command","rankn_f32_unary_previous_command","rankn_f32_division_previous_command","rankn_f64_division_previous_command","rankn_f64_binary_previous_command","rankn_f32_binary_previous_command","rankn_fill_previous_command","rankn_gather_previous_command","rankn_shape_views_previous_command","rankn_index_views_previous_command","rankn_views_previous_command","rankn_i64_bitwise_previous_command","rankn_i64_unary_previous_command","rankn_join_previous_command","rankn_index_select_previous_command","rankn_i64_compare_previous_command","rankn_i64_multi_previous_command","rankn_i64_dim_previous_command","rankn_i64_default_previous_command","rankn_i64_binary_previous_command","rankn_i64_reduce_previous_command","rankn_previous_command","is_set_to_previous_command","memory_formats_previous_command","targeted_grad_previous_command","softmin_protocol_previous_command","object_command","dtype_original_object_command"]
RESERVATION_FUNCTIONS = {"command":{"bytes":2061,"sha256":"dcec89e9961febaa72ce7635bfddfdc613f0188491f43a29f224c993a2e5cdc9"},"tt60011_previous_command":{"bytes":1779,"sha256":"b3e2307fd26c1622ce320000e7f31c011aba729ee07c1d9b8dca28e8a8030a31"},"f32_public_ad_v2_previous_command":{"bytes":789,"sha256":"e82596f4c02222fe81a0a2e9e1ff88cbfc80a0c1ea4c5761d0ac164420b23a5f"},"rankn_int32_reduce_previous_command":{"bytes":841,"sha256":"7c93b1b8c915fe69d1bc17c48972a4598ff760d9f8b49e0c7f6d1c7a65ef1924"},"triangle60011_previous_command":{"bytes":848,"sha256":"2acfcd92fb1fffe32853930daa2b6135e1486ddc155457d79f4718e4786c237f"},"rankn_triangle60010_previous_command":{"bytes":844,"sha256":"69a752523c3dc3252b5aaab3a8eba4fc6427409ee7a91927bc5c90f65274a60a"},"rankn_triidx32_previous_command":{"bytes":779,"sha256":"986cb1cd03a71c4379b7ef2ca550ed66a86e21d8c0b4986136c2cd1760af413c"},"rankn_logical231_previous_command":{"bytes":781,"sha256":"825cb7b161b3a8db427b983563cb7b22c40de784f79d794b3ff60109ac57b734"},"rankn_logical230_previous_command":{"bytes":768,"sha256":"f1bb97c7fb00c6f6514bf62bd37d5f0d114a86b364a4f86db409f8cd6d0502da"},"cross217220_previous_command":{"bytes":766,"sha256":"d70fd79fd9b2d0853ff32a9b9832d2001595339bba91fa270494fea4bc177a52"},"tsgd229_previous_command":{"bytes":836,"sha256":"4b61d6cb43e51f78156647f20448c08e2d45d4d3536d9cca5b553b42713cd8d2"},"rankn_roll_actual228_previous_command":{"bytes":835,"sha256":"287684bbed8cee3aa006f8e06d780278cae0bc6fd606d3fba576118fa818e956"},"rankn_roll228_previous_command":{"bytes":764,"sha256":"39caf9241f3fbaddbf6c1c3f1b9ed30cf996d29ff7c21572f1c307b47f040306"},"tb221_previous_command":{"bytes":756,"sha256":"d17b7828ed3c8365516dcac5f5299878ea18596cc279275712e78ebba63c2ee2"},"tb220_previous_command":{"bytes":822,"sha256":"cb4a42a27526c1e91e607b9e9b89dbd5b22c01e528292008c740f081d23f19ae"},"rankn_unfold227_previous_command":{"bytes":844,"sha256":"f84261e3751f0dab704193f8ba5a2af62f2fbc5b1a8558f54ec493584dce74a2"},"rankn_repeat226_previous_command":{"bytes":832,"sha256":"491901c77f6c5c37d6d579d4c4af382250eef78a6921d1161a45e9dd38303ee0"},"rankn_expand225_previous_command":{"bytes":884,"sha256":"67a6fe3afb5e36a7953bf551720e21a01e6ddf9a76ab6cbc738969f43c5fe1b9"},"tad218_previous_command":{"bytes":1073,"sha256":"44f6c9877e628d9d0404dba4551fc1b539f8b0853ad266287b7184198072847e"},"rankn_transpose_copy_previous_command":{"bytes":883,"sha256":"088c9a0c66acdcf62923d1bf00fc8df27c1a5b1f23d5fff88ab6d16d8e09ccf4"},"typed_autograd217_previous_command":{"bytes":2156,"sha256":"601d1dc214cea9338b341f57bde7b0062d98d8d18da6c8c42c903ab9102dd579"},"tvjp216_previous_command":{"bytes":785,"sha256":"4aabbbb08285c24258c864ef19c2db7a956ea803ba7b578ab10d827399fe9cf3"},"typed_view_vjp_common_previous_command":{"bytes":801,"sha256":"b65179415c13c11241164831ff6943b95a9293571bfd27a68fb819fc0812e612"},"rankn_adview_common_previous_command":{"bytes":866,"sha256":"4927b4f2a955aadde1161ed529bb153b4bf1621d0e66f5fc7e2888884270b699"},"rankn_as_strided_vjp_base_previous_command":{"bytes":858,"sha256":"7644047ca314251ff592e89f27054fc973ffbc7bcc4f4110eed4268ec7fda671"},"rankn_vjp_geometry_previous_command":{"bytes":871,"sha256":"7e04f6f1cd814f3319c3cbd662487f98bf39f3fa2d34224f3716b40e94b43c09"},"rankn_as_strided_vjp_overlap_previous_command":{"bytes":865,"sha256":"3a890ae6d6f159fc443749a728a90299d2973fca99cfb31a31bc34a206e4241f"},"rankn_as_strided_vjp_previous_command":{"bytes":855,"sha256":"900bb91a93caa5cb69edcf8760924ffd59c729ce93139a056cc19405931c1c05"},"rankn_flip_rawbool_previous_command":{"bytes":855,"sha256":"1d038d58e739375a0e0486a8a4588d2b4acbacd4e3e8bb9460e247ac2f8b6ffc"},"scalar_float_fill_previous_command":{"bytes":836,"sha256":"ee74cc99ad1339d49f761cff6237fc2cf3e662a73ab00d5e9ce072f3136b66e5"},"rankn_flip_previous_command":{"bytes":847,"sha256":"020aaf0e7aba1d0d7f87b82f0a3376b4c3c54daab4e217136416d4db957741c2"},"scalar_i64_decimal_previous_command":{"bytes":855,"sha256":"cf573f10282af03338c8ae765369fcabd46ce2ad46acf35372e68059c34688ed"},"rankn_clone_common_previous_command":{"bytes":2459,"sha256":"ecc2ae9541a4923880f2e32ce0354891f09fc2908fd5c8f300a199678a34293a"},"rankn_relu_previous_command":{"bytes":1244,"sha256":"be2dba7bd6cb6b58d98634449a6f30a759200db0825979c3faa62cf4109e04e9"},"rankn_half_arithmetic_previous_command":{"bytes":6704,"sha256":"759adf79cdeb8428631e0c4e5e6da9d78ddc1a972846e361c031f3ef1931be5b"},"unified_float_previous_command":{"bytes":1232,"sha256":"17f8a32f7ea45eb7275ac7ebe84dfc6ec993b6b06d309642716b9a1949527074"},"rankn_half_unary_previous_command":{"bytes":1244,"sha256":"31e85ba012a5f7243413360183e9564678f6c7e4b572332af0a6088382312800"},"rankn_half_classify_previous_command":{"bytes":1244,"sha256":"8e77c5d01508849822f0ecdcdbea05ea4e372a55797db3ae19dc19fca213a67e"},"rankn_half_compare_previous_command":{"bytes":1246,"sha256":"67e5339969b897b9a60a435bd86a2fd71f4c3898e3f3c7e6a8274214ceba5dcd"},"rankn_float_copysign_previous_command":{"bytes":1248,"sha256":"b9563111932e05bd27f1d21b4a0f67af0e8d05c828bd3b20f9f4ae7e278102b3"},"rankn_float_classify_previous_command":{"bytes":1245,"sha256":"e347b8ffa26eada1b103b852e780bb0094d9a412e1a6a2f478818cf178380551"},"rankn_float_compare_previous_command":{"bytes":784,"sha256":"86c307f97e9f741026f0705ed578c37494cac6a0c774caf7a89fedce69c3b26b"},"rankn_f64_unary_previous_command":{"bytes":780,"sha256":"093210d58de641279fa6def939c0019ea9e042b8b2ed5d899fa2cfd018bb020e"},"rankn_f32_unary_previous_command":{"bytes":786,"sha256":"4988eb9ad6c800f7be2e679b1dc7d9849c5fbd39de4e112bc654eb8cbdda3b11"},"rankn_f32_division_previous_command":{"bytes":789,"sha256":"c9d51c123230d58c678197bf3bef04bfbdc8bf4c0f9c8dfea60ca75063134e5f"},"rankn_f64_division_previous_command":{"bytes":785,"sha256":"1c1a71c196ead4dfd61f0a500d3aecc61d656717ba3ec141d727bf179980c143"},"rankn_f64_binary_previous_command":{"bytes":783,"sha256":"835e2fce21eb5c5db1459b43306714e9837cf9537f63d1438baeb4651bf777ab"},"rankn_f32_binary_previous_command":{"bytes":771,"sha256":"86b4e5a5334acb893f58fa5b8934c18c978697e27b0244fd8ab5dcd1aa2a0054"},"rankn_fill_previous_command":{"bytes":769,"sha256":"e313dddac88b7b6890437a6fecdfb725186b59c3acb997361316ba2503184d03"},"rankn_gather_previous_command":{"bytes":781,"sha256":"302c03f33869b4c0b7b656fcf378049c08fdbf52b03ef277461503b66554b953"},"rankn_shape_views_previous_command":{"bytes":786,"sha256":"19fc41374b306caa16b9e5bac9735e5fc42be8f43cfba3e060da531aba44ecbd"},"rankn_index_views_previous_command":{"bytes":774,"sha256":"4906a508a69d0201acee0f30238f5c865af4c6c0e12dd4ac68aba058ccd00b84"},"rankn_views_previous_command":{"bytes":780,"sha256":"bce95504664ffb0abb543091a78eed4892bc391750d9ecd15693b40cdc9ddc52"},"rankn_i64_bitwise_previous_command":{"bytes":782,"sha256":"5179a72e7378a388a11353b47675df40bdc1f82a94ef0eee864a9e6d95516818"},"rankn_i64_unary_previous_command":{"bytes":770,"sha256":"7b6c50f646e38c653b5f017b0cd841f3eb39b6b243494846cd3c266740fd9c70"},"rankn_join_previous_command":{"bytes":781,"sha256":"ce0bbb12cceeed746e313f469ccdd6b30b7080817a10070052f715650975e282"},"rankn_index_select_previous_command":{"bytes":787,"sha256":"cfa6093c2da826812c43daf76bd126bccb79e2ff7e6c72426d812de804662617"},"rankn_i64_compare_previous_command":{"bytes":782,"sha256":"693a9b758d2e1106bbbb5b2d519b4f4029edf16015259ddab9083c15ac90c9fc"},"rankn_i64_multi_previous_command":{"bytes":776,"sha256":"d0bdad3bd679bec410ac397f5195a6105b1227b06c382a444986e6f95b3eced3"},"rankn_i64_dim_previous_command":{"bytes":782,"sha256":"fac1bddc2cf9a898ad845b2c1563430fb28126fc4027e237ca7f0e38b2cd13df"},"rankn_i64_default_previous_command":{"bytes":784,"sha256":"f58332f1785ebb37ce4fb04011cafb5629281e32c773ea1804f5f9f91e4f5e97"},"rankn_i64_binary_previous_command":{"bytes":781,"sha256":"aee53b5dac57d9481902b482c7985f4a69411029adeef190e4bf0d82789f22c1"},"rankn_i64_reduce_previous_command":{"bytes":855,"sha256":"17f781f516ebf7102814580e95350b59e444d1138e7a32904296e000ecc781d5"},"rankn_previous_command":{"bytes":689,"sha256":"150ebf8bb13724d3a70870594d868986653b1a75bb059cb08531235bbbec866d"},"is_set_to_previous_command":{"bytes":1498,"sha256":"925104bc469f8432f1c4dc196fef4b9dfc79fe142c5847ad36c8c1392360a253"},"memory_formats_previous_command":{"bytes":705,"sha256":"a2c91976cf26fe506e030959f0c974fc00d4f5d47b2f8e0605fd2f346c2c2479"},"targeted_grad_previous_command":{"bytes":1099,"sha256":"9f530aa487044432a76f0336f30059433f83684897a6f1d98590bc634956b96a"},"softmin_protocol_previous_command":{"bytes":39810,"sha256":"346633b753de8861a2c01c6f6c2ef045331a75368c13a9d44376a0b96358bc2a"},"object_command":{"bytes":4287,"sha256":"94b2a16b1ae139e2d92037907ddc293b371e8de16df55a550d2af2d81baea50e"},"dtype_original_object_command":{"bytes":31625,"sha256":"e5411d52e33affceab21facbeecab40504e2b0fee8b5856573eb8d15d34cbc0e"}}
NEW_FUNCTIONS = ("f32_factory_modes_previous_command", "f32_factory_modes_wire_backward")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    if isinstance(raw, str):
        raw = raw.encode("ascii")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load_modes():
    raw = MODE_CONSTRUCTOR.read_bytes()
    need(identity(raw) == MODE_PIN, "entire frozen explicit factory-mode constructor")
    spec = importlib.util.spec_from_file_location("complete_f32_factory_mode_parent", MODE_CONSTRUCTOR)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(MODE_CONSTRUCTOR), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(MODE_CONSTRUCTOR.read_bytes() == raw, "whole unchanged physical parent constructor")
    return module, raw


def reservation(functions, modes):
    need(all(name in functions and identity(functions[name]) == expected
             for name, expected in RESERVATION_FUNCTIONS.items()),
         "all seventy complete original dispatch bodies match the source reservation proof")
    need(len(RESERVATION_ROUTE) == 70 and len(set(RESERVATION_ROUTE)) == 70
         and RESERVATION_ROUTE[0] == "command"
         and RESERVATION_ROUTE[-1] == "dtype_original_object_command",
         "complete original command chain through the ordinary unknown-opcode rejection")
    calls = modes.call_graph(functions, ("rng_seed", "rng_restore", "rng_next", "rng_next64",
        "rng_unit32", "rng_unit64", "round_f16", "round_bf16", "cg_putw"))
    need(all(after in calls[before] for before, after in zip(RESERVATION_ROUTE, RESERVATION_ROUTE[1:])),
         "every adjacent complete dispatch edge exists in the exact original source")
    declarations = [line for body in functions.values() for line in body.splitlines()
                    if re.search(r'= const\(\) \{"value":60012\}$', line)]
    need(not declarations, "the entire sealed2452 source contains no reserved60012 constant")
    terminal = functions["dtype_original_object_command"]
    need('  v20:u64 = const() {"value":59}\n'
         '  v21:bool = compare.gt(v5,v20)\n'
         '  v22:u64 = const() {"value":70}\n'
         '  v23:bool = compare.ne(v5,v22)\n'
         '  v24:bool = bool.and(v21,v23)\n' in terminal
         and '  v50:u64 = const() {"value":4}\n'
             '  v51:u64 = call(v28,v50) {"function":"terror"}\n' in terminal,
         "complete original unknown-opcode range and error4 source remain intact")
    return dict(opcode=60012, version=1, complete_original_route=RESERVATION_ROUTE,
        complete_original_dispatch_identities=RESERVATION_FUNCTIONS,
        original_constant_declarations=0, original_terminal_error=4,
        source_only_reservation=True, native_probe_executed=False,
        full_branch_constant_propagation_recorded_in_source_review=True)


def compose(parent_raw, rng_raw, owners_raw):
    need(identity(parent_raw) == PARENT, "complete original2440 sealed source")
    modes, mode_source_raw = load_modes()
    mode_raw, mode_proof = modes.compose(parent_raw, rng_raw, owners_raw)
    need(identity(mode_raw) == MODE_PARENT and mode_proof["source"] == MODE_PARENT,
         "complete actual2452 source and full original2440 derivation")
    mode_text, mode_functions, mode_order = modes.split_source(mode_raw)
    reserved = reservation(mode_functions, modes)
    changes_raw = (HERE / "changes.hepta").read_bytes()
    need(identity(changes_raw) == CHANGES, "entire frozen wire wrapper and complete handler bodies")
    _, replacements, replacement_order = modes.split_source(modes.HEADER.encode("ascii") + changes_raw)
    need(replacement_order == ["command", *NEW_FUNCTIONS]
         and not any(name in mode_functions for name in NEW_FUNCTIONS),
         "exact three replacement/added bodies without a current-name collision")
    old_command = mode_functions["command"]
    renamed = replacements["f32_factory_modes_previous_command"]
    rename_edit = dict(before="fn command(", after="fn f32_factory_modes_previous_command(", count=1)
    rename_inverse = modes.complete_inverse(old_command, [rename_edit], renamed)
    need(modes.signature(replacements["command"]) == modes.signature(old_command),
         "entire existing command argument and result ABI")
    appended = "".join(replacements[name] for name in NEW_FUNCTIONS)
    last = mode_functions[mode_order[-1]]
    wire_edits = [
        dict(before=old_command, after=replacements["command"], count=1),
        dict(before=last, after=last + appended, count=1),
    ]
    current = mode_text.replace(old_command, replacements["command"]) + appended
    need(identity(current) == CURRENT, "entire exact2454 candidate")
    wire_inverse = modes.complete_inverse(mode_text, wire_edits, current)
    whole_edits = mode_proof["whole_source_edits"] + wire_edits
    whole_inverse = modes.complete_inverse(parent_raw.decode("ascii"), whole_edits, current)
    _, current_functions, order = modes.split_source(current.encode("ascii"))
    need(len(current_functions) == 2454 and order == mode_order + list(NEW_FUNCTIONS),
         "every original function remains in order with exactly two added wire bodies")
    unchanged = {name: identity(body) for name, body in mode_functions.items() if name != "command"}
    need(len(unchanged) == 2451 and all(current_functions[name] == mode_functions[name] for name in unchanged),
         "all2451 other complete parent functions remain byte-identical")
    _, original_functions, _ = modes.split_source(parent_raw)
    original_unchanged = {name: identity(body) for name, body in original_functions.items()
                          if name not in ("command", "backward_command")}
    need(len(original_unchanged) == 2438 and
         all(current_functions[name] == original_functions[name] for name in original_unchanged),
         "all2438 unaffected complete original2440 bodies remain byte-identical")
    signatures = {name: modes.signature(body) for name, body in current_functions.items()}
    ssa = {name: modes.validate_ssa(replacements[name], signatures) for name in replacement_order}
    rng, owners = modes.support_unit(rng_raw, "rng03"), modes.support_unit(owners_raw, "owners")
    linked, bodies = modes.linked_source_closure(current_functions, rng, owners)
    dependencies = sorted(modes.reachable(linked, ["runtime:f32_factory_modes_wire_backward"]))
    need(len(dependencies) == 685, "entire complete handler-to-factory dependency closure")
    need(MODE_CONSTRUCTOR.read_bytes() == mode_source_raw
         and (HERE / "changes.hepta").read_bytes() == changes_raw,
         "all complete physical constructor and wire body inputs unchanged")
    proof = dict(schema="heptatorch.f32-factory-mode-transport.source-admission.v1",
        status="PASS_COMPLETE_F32_EXPLICIT_FACTORY_MODE_WIRE_SOURCE_AND_INVERSES",
        original_source=PARENT, parent_source=MODE_PARENT, source=CURRENT,
        parent_functions=2440, mode_parent_functions=2452, functions=2454,
        changed_original_functions=["backward_command", "command"],
        unchanged_original_functions=2438, unchanged_mode_parent_functions=2451,
        added_functions=mode_proof["added_functions"] + list(NEW_FUNCTIONS),
        complete_factory_mode_source_admission=mode_proof,
        complete_mode_parent_constructor=MODE_PIN, complete_wire_bodies=CHANGES,
        complete_reservation=reserved, complete_renamed_dispatcher_inverse=rename_inverse,
        wire_source_edits=wire_edits, whole_source_edits=whole_edits,
        complete_wire_source_inverse=wire_inverse, complete_whole_source_inverse=whole_inverse,
        complete_unchanged_mode_parent_identities=unchanged,
        complete_unchanged_original2440_identities=original_unchanged,
        complete_actual_SSA=ssa, complete_current_link_graph=linked,
        complete_handler_dependencies={name: identity(bodies[name]) for name in dependencies},
        wire_record=dict(words=8, bytes=64, opcode=60012, version=1, action=1,
            fields=["opcode", "version", "action", "public_handle", "optional_seed_handle",
                    "retain_graph", "deterministic_algorithms", "fill_uninitialized_memory"],
            boolean_words=[5, 6, 7], actual_response_opcode=60012),
        unchanged_original_entry_frame_Owner_transaction_and_post_command_sync=True,
        unchanged_original221_handlers=True, original_Owner_layout_unchanged=True,
        no_new_Owner_mode_state=True, no_new_allocator_or_Version_writes=True,
        default_flags=mode_proof["default_flags"],
        defaults_for_unchanged_legacy_backward=mode_proof["default_flags"],
        runtime_qualified=False, original720_failure_preserved=True,
        public_qualification="HOLD", source_only=True, native_built=False,
        native_executed=False, actual_Torch_executed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    return current.encode("ascii"), proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "rng", "owners", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    paths = {name: getattr(args, name).resolve(strict=True) for name in ("parent", "rng", "owners")}
    output = args.output.resolve()
    need(not output.exists(), "fresh complete source output")
    self_raw = Path(__file__).read_bytes()
    inputs = {name: path.read_bytes() for name, path in paths.items()}
    current, proof = compose(inputs["parent"], inputs["rng"], inputs["owners"])
    need(all(path.read_bytes() == inputs[name] for name, path in paths.items())
         and Path(__file__).read_bytes() == self_raw, "every complete original input unchanged")
    proof["constructor"] = identity(self_raw)
    proof["input_paths"] = {name: str(path) for name, path in paths.items()}
    output.mkdir(parents=True, exist_ok=False)
    (output / "aggregate.hepta").write_bytes(current)
    report_raw = (json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("ascii")
    (output / "source-admission.json").write_bytes(report_raw)
    need((output / "aggregate.hepta").read_bytes() == current
         and (output / "source-admission.json").read_bytes() == report_raw,
         "both entire written artifacts read back exactly")
    print(json.dumps({key: proof[key] for key in
        ("status", "parent_functions", "mode_parent_functions", "functions",
         "changed_original_functions", "public_qualification", "runtime_qualified")},
         sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
