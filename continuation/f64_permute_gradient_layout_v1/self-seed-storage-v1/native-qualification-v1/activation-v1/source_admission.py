#!/usr/bin/env python3
"""Closed SOURCE admission for the isolated current4019 self-seed build.

The complete immutable actual scoped SOURCE report is bound below. Its source
checks and a fresh same-job SOURCE gate precede candidate compilation. No native
or Torch qualification, or historical4010 image qualification, is transferred.
"""
import copy
import hashlib
import json
import re

FIXED = json.loads(r'''{"source_program":{"path":"continuation/f64_permute_gradient_layout_v1/self-seed-storage-v1/source-support-scope-fix-v1/check_source.py","blob_sha":"68ee46595993f82b6e8f003bfa6f0f5ef8fcc9d4","bytes":65820,"sha256":"f84d1b33e8e2d441712fd848a7b1f16a27372c7d96137b5a2c5f040490c5459c"},"source_input":{"path":"continuation/f64_permute_gradient_layout_v1/self-seed-storage-v1/source-support-scope-fix-v1/complete-input.json","blob_sha":"d0ff4d4af4a60aaa3a5112d9edb3693c37c82a6e","bytes":43974,"sha256":"67d11e232b4c1fc3d1902fb63a3fa429a477cf0cf8efb3748920aa94ad585366"},"source_derivation":{"path":"continuation/f64_permute_gradient_layout_v1/self-seed-storage-v1/source-support-scope-fix-v1/derivation-source.json","blob_sha":"a7265fb14567d9e64272fc2fd8e15fe4a92aa853","bytes":241772,"sha256":"db5a9e7b826f13db41a92070eb830021a47a9edda198075e04e1c5bb11839e2a"},"source_ancestry":{"path":"continuation/f64_permute_gradient_layout_v1/self-seed-storage-v1/source-image-ancestry.json","blob_sha":"9474528c1bce5aeb6d7289bb32689a11da6976d1","bytes":19443,"sha256":"345f633d46a3701cafba1760a3c627542a7a21898251a116ff0d9e654cc856b9"},"candidate_manifest":{"path":"continuation/f64_permute_gradient_layout_v1/self-seed-storage-v1/complete-64-unit-inputs.json","blob_sha":"70a2c680109d2ae1dda200c28ae2e0f16221c2d1","bytes":47532,"sha256":"2f67c9e5019f5f7b443a381bff2d4ca117710d439ca1a56db8d96394d74e381e"},"candidate_unit":{"path":"continuation/f64_permute_gradient_layout_v1/self-seed-storage-v1/units/main_callforward_3908_v1_41.hepta","blob_sha":"0f9e83fbe7dd8c252bfe893d2475983389155d09","bytes":395667,"sha256":"09b408826d26850926a1c98469961c9fd35513875252525c23512857df0edf53"},"parent_current_fixture":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/fixture-input.json","blob_sha":"d54737006eef1475f8eb9ae21c19581d671411fc","bytes":129968,"sha256":"320c6a21cb96bd5225ff559684d7cc331adcf741e3ae82d6d637853792765d5c"},"parent_current_component":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/complete-component.json","blob_sha":"0b16e21ffcbddcf08bb391baf3e460676bf3abdd","bytes":476708,"sha256":"e07f420217f0c092853bccb4ec323dfdb3cf02bcca16873354a48194c372b844"},"parent_current_construction":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/construction.json","blob_sha":"089d9b1a8dab05379b73262a33ea444ebd80582a","bytes":338149,"sha256":"060a160e29bd5fd010c167bc9a330da114734af34333b0124681140e36fb5277"},"parent_source_admission":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/source-input.json","blob_sha":"c47b6aa20c755a6a06b95889ffe2bdc8ea86a3da","bytes":8526,"sha256":"f292a7886089f4a657f6374eebb40f0cdf3a4db04572b4cb7e910e99ce5f873b"},"candidate_component":{"path":"continuation/f64_permute_gradient_layout_v1/self-seed-storage-v1/native-qualification-v1/complete-component.json","blob_sha":"46661d1dc06412e5899a7586869e5117d0e81de0","bytes":480072,"sha256":"a2a114d5ceb2742d6ba5c95b64080a443893cfaf7ce505ff443db4bc450bfd30"},"source_construction":{"path":"continuation/f64_permute_gradient_layout_v1/self-seed-storage-v1/native-qualification-v1/construction.json","blob_sha":"3ed06514961b5f62a829a5e3602aaf0f1cde7551","bytes":68868,"sha256":"0f0014c0a74a42a3e648d3b519b489e81ca108622bb3fc84984ce2e1a93181ea"},"materialization_manifest":{"path":"continuation/f64_permute_gradient_layout_v1/self-seed-storage-v1/native-qualification-v1/manifest.json","blob_sha":"855bbea7c701aca3136a3c832deaf32956fcfb42","bytes":12907,"sha256":"ce86576c4173e532d65f5e5e52285b21bfb05c6790f6338a3da6f4eb342f3cd2"}}''')
ADMITTED_SOURCE_REPORT = json.loads(r'''{"path":"continuation/actual_collector_terminal_recovery_v1/self-seed-storage-source/eb5bed810a88357ba7877843e1e50f2ea311b398/decoded/source-report.json","blob_sha":"58827204e5e75cfe1f7b11d9e543ebecf78a764d","bytes":185468,"sha256":"21dbfbbf4f50ada3fc0d85ca551d7c6b699c5354a8ffe47d6b302583e4bf6393"}''')
COUNTS = json.loads(r'''{"physical_files":109,"physical_bytes":16350963,"compiled_python":13,"complete_units":64,"complete_defined_functions":4047,"complete_core_functions":4019,"route_controls":16,"rejection_controls":10,"complete_recorded_case_files":8,"original_partial_cross_pairs":4,"original_partial_cold_pairs":4,"aggregate_boundary_controls":4}''')
AGGREGATE_CONTROL_ROWS = json.loads(r'''[{"name":"original-parser-excludes-complete28-support-bodies","status":"PASS_SOURCE_SUPPORT_EXCLUSION_ONLY","core_functions":4019,"support_functions":28,"whole_native_definitions":4047,"old_core_aggregate":{"blob_sha":"a0b5ef15bbaed80295c037d7e163e7b096179991","bytes":13396461,"sha256":"a38d7163d0ba79d3a0e36c816703bc53a1a600aa3134724e66440a70007f5200"},"candidate_core_aggregate":{"blob_sha":"68b308abc8d4ca8ccf9c29b4122b589c0b5377db","bytes":13397974,"sha256":"87b1eb5261a1977e502ae1b8102bc156dedba9caef6ebde6bb9cdc8de050f425"},"original_support_units":[{"manifest_name":"rng03","header_name":"tensor_rng_frozen03","functions":18,"identity":{"blob_sha":"bd552c2a9b063d5b4f77b20571647cb2273adeb8","bytes":23515,"sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"}},{"manifest_name":"owners","header_name":"tensor_generator_owners01","functions":10,"identity":{"blob_sha":"e13e41741953fbf0e00f2c330bebcf660b8c57ed","bytes":26483,"sha256":"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}}],"complete_support_definition_membership":[{"unit":"rng03","name":"rng_error","identity":{"blob_sha":"1db3026955ed2810345533655e8a717a2c06e6c4","bytes":420,"sha256":"86597f2f076d53ce520e20c649d53edee86f00713500299458d7e03413c322d4"}},{"unit":"rng03","name":"rng_seed","identity":{"blob_sha":"42a5255cc46433a76f0f2d67df3fb817bd54b4ca","bytes":1833,"sha256":"4461832f50fca8f6e1907c5725540b52ee0c15265808739bd2c3c1bd1dfc1386"}},{"unit":"rng03","name":"rng_restore","identity":{"blob_sha":"9cfc58116db52caa825e8216d7da5a012fbb7c30","bytes":5375,"sha256":"1e260b3328a251b2f2b53d6f4be4cc87c969a9774df6d0b15babcf0ea65805b9"}},{"unit":"rng03","name":"rng_twist","identity":{"blob_sha":"b1817b469b812bfcedd44d8d7aaf63038f3942d5","bytes":523,"sha256":"0533dab3d3e5e2f11636b91cb554a62ef60a90a029fbfdf19b5de4380c38d49d"}},{"unit":"rng03","name":"rng_refresh","identity":{"blob_sha":"c261f4ce4a941c4052436e7eca6de7005a80573a","bytes":2589,"sha256":"e6d6d779e3f4d4cdd1879d168d7f6512c6a276e5fee27ef1b24be50d4cb3b3ae"}},{"unit":"rng03","name":"rng_next","identity":{"blob_sha":"a92816fa4f1762191e32183bc77a8680fe6f4d40","bytes":1383,"sha256":"ddcf79689cacc0cee7b08ff75b96361016756dc82cc2988e44ef008c2367842d"}},{"unit":"rng03","name":"rng_next64","identity":{"blob_sha":"0312742caffc07858e8ccf8a20ccc468b209fbdf","bytes":282,"sha256":"3593c854f3a11c9682e9b6dca3854928f0ee899799e0fa06b267d7e1180b4ecf"}},{"unit":"rng03","name":"rng_unit32","identity":{"blob_sha":"b6907423f737a782fc6457ae520852686e9df9ef","bytes":835,"sha256":"5969f34ddfa9ad1f9922b7650570d701a2e0034b136a66e9aa28fe10b98ced91"}},{"unit":"rng03","name":"rng_unit64","identity":{"blob_sha":"27791ab51486efd85c90b4764f1e479c1d1e953d","bytes":862,"sha256":"caa45a1ecb6707d72c67edc8c96091aba154476c5180f5796cb660889375dbe4"}},{"unit":"rng03","name":"getr","identity":{"blob_sha":"4a74c3ef7cd86e9fecfc4ab278d3a45ee188129c","bytes":758,"sha256":"7e4863c2e35534f8ab804488135ced2541b1798e3332ef3e10568cbf000b350a"}},{"unit":"rng03","name":"getw","identity":{"blob_sha":"eaccc5964c9cba093f598bc006526963546d28b0","bytes":753,"sha256":"dfbaea1540db3990f9cca711370058bbc948c483f1a3b7f80cc2f47d7dc1906e"}},{"unit":"rng03","name":"putw","identity":{"blob_sha":"f6f6596de9f686266db89123c9eb93420d8257d5","bytes":741,"sha256":"7e27b54931255bcda5fdce301fe39e8c1c4fa67dd43707518a5d307f3b7c9e04"}},{"unit":"rng03","name":"get4","identity":{"blob_sha":"78ead17854c2e5072246010858244958ea01a279","bytes":1051,"sha256":"bb08dc1fa3c93d625e4ad3976515b5ac23c56171a3e5bd9f74bfc8bf5bdf1a7b"}},{"unit":"rng03","name":"read4","identity":{"blob_sha":"b2be37d8a77bbe2cd7b0a30efeacc2d3f8c53277","bytes":759,"sha256":"b4c76c8ff38064bbd786c5c732737aa8036eb01dc1dd220b18023be3813fd226"}},{"unit":"rng03","name":"put4","identity":{"blob_sha":"ec7b07d427ee5c82dc092370aae2fb94bc802036","bytes":974,"sha256":"32658cb22f151530291eb362378770e8acd93f8355bb0d5342a7ab0609e15c26"}},{"unit":"rng03","name":"round_f16","identity":{"blob_sha":"8e68126549b09fbfb8fed46e92f9be02102e50e7","bytes":3238,"sha256":"bfbc7cdfe038b6c70e8fbdf93b7b121c072a571764069391b23964909eec7821"}},{"unit":"rng03","name":"round_bf16","identity":{"blob_sha":"4e238896901bcbf166046ea0f899521a1113ad4c","bytes":781,"sha256":"de58e57a97f386750e823a7f0e90064fb01536919acc10cc713b232a75648129"}},{"unit":"rng03","name":"cg_putw","identity":{"blob_sha":"5eb2f62c5fae5c8f0a789f75120ef9a747f7dc70","bytes":205,"sha256":"3763f0acdfefec6ce8216f8e24d766ff4b129bdf56c63e495dd447cae751f3fe"}},{"unit":"owners","name":"make_trial","identity":{"blob_sha":"b60acadbc228d3e25a0bfadbb5cf0ab9747b7836","bytes":1214,"sha256":"ef9304b5e6f8909aa9a9f38bb86db4a001bdac39630cc3c601b75fae501b0643"}},{"unit":"owners","name":"step_impl","identity":{"blob_sha":"dd458e91819429c5603b27848832ef479702315b","bytes":12515,"sha256":"daba0661b79843ecc552cc4898ca3722d5e6afda5ebfe06181fc2ab5adb38b86"}},{"unit":"owners","name":"close","identity":{"blob_sha":"004a9a243706ec999ac9c4827e7ca202bbd1b6d9","bytes":118,"sha256":"ee408cc7711a32c08a0588029cd520fb9638c8c4958afb25cce6ed01a64fef21"}},{"unit":"owners","name":"tensor_step","identity":{"blob_sha":"201eab2d4e11647792f7b948089394cb8e8492b6","bytes":1069,"sha256":"b49b1976bcef58e247e3c65673fcc224ff082c24a0e01336ab5680bb98a2dc4f"}},{"unit":"owners","name":"cg_error","identity":{"blob_sha":"62fec4356612d00ae34be8dd70aa1aaf5aeb8ae8","bytes":351,"sha256":"5a5280ade80c0fb920281bae0aa4d48453b6d67acf2c9e7d622e921431027aaf"}},{"unit":"owners","name":"generator_step","identity":{"blob_sha":"267597a73c9d4def471bc1d24d92f468df7ca35b","bytes":3427,"sha256":"0e4b14b1973168287faeb87769cdb4eacdd2ec30a1cee0dce2f62df7fed31641"}},{"unit":"owners","name":"mux_request_kind","identity":{"blob_sha":"81dd95424580e86dabd3be79d05c75fe173ae26e","bytes":632,"sha256":"3d2f94c141f04a67e7b34c31ef44aab015da28043fe578065005494705b452ff"}},{"unit":"owners","name":"mux_refuse_generator","identity":{"blob_sha":"01f311623e47e3b1f4fa3accf2489e0addf8194d","bytes":1106,"sha256":"db5dc4f4173ef9b49665ce14ca2020feb5b5bda2b6643965b7af3991df9b2be5"}},{"unit":"owners","name":"mux_refuse_tensor","identity":{"blob_sha":"44e8f005a9ff1b85389cf6ca0fdfbbd5a2819c54","bytes":940,"sha256":"7434b28ddcdd0033fd2b8a52eab1860d09cd15c69fe5388f068ac7d9a57b68bc"}},{"unit":"owners","name":"step","identity":{"blob_sha":"215aacc63b2567f098b0073430632372aca1fdf3","bytes":3193,"sha256":"92cd68a9251f39acc50886db9c13f8a2ee09facf8a0fa87f8c7b739a2a44f9b0"}}],"complete_legal_local_name_collisions":[{"name":"getr","support_unit":"rng03","core_unit":"main_callforward_3908_v1_02","support_body":{"blob_sha":"4a74c3ef7cd86e9fecfc4ab278d3a45ee188129c","bytes":758,"sha256":"7e4863c2e35534f8ab804488135ced2541b1798e3332ef3e10568cbf000b350a"},"core_body":{"blob_sha":"4a74c3ef7cd86e9fecfc4ab278d3a45ee188129c","bytes":758,"sha256":"7e4863c2e35534f8ab804488135ced2541b1798e3332ef3e10568cbf000b350a"},"whole_bodies_equal":true},{"name":"getw","support_unit":"rng03","core_unit":"main_callforward_3908_v1_03","support_body":{"blob_sha":"eaccc5964c9cba093f598bc006526963546d28b0","bytes":753,"sha256":"dfbaea1540db3990f9cca711370058bbc948c483f1a3b7f80cc2f47d7dc1906e"},"core_body":{"blob_sha":"a1f5cee0e5c940cc92fcaa77ca2f68b29742a835","bytes":809,"sha256":"ae8d61616fc02c7358714c3a2cb13e54fc36872f329ddd4fe59fe733799b6a3a"},"whole_bodies_equal":false},{"name":"putw","support_unit":"rng03","core_unit":"main_callforward_3908_v1_06","support_body":{"blob_sha":"f6f6596de9f686266db89123c9eb93420d8257d5","bytes":741,"sha256":"7e27b54931255bcda5fdce301fe39e8c1c4fa67dd43707518a5d307f3b7c9e04"},"core_body":{"blob_sha":"ddfa2ad8cf7a34bf1012ac84bdb52714f05e2c2a","bytes":796,"sha256":"ad1771458252263f6f203cbf0780f949bba9288de5f367b088b908d6b851ba19"},"whole_bodies_equal":false},{"name":"get4","support_unit":"rng03","core_unit":"main_callforward_3908_v1_03","support_body":{"blob_sha":"78ead17854c2e5072246010858244958ea01a279","bytes":1051,"sha256":"bb08dc1fa3c93d625e4ad3976515b5ac23c56171a3e5bd9f74bfc8bf5bdf1a7b"},"core_body":{"blob_sha":"9be961e96e933cd0af381f064663c162e55b98cc","bytes":1106,"sha256":"f1d7b7d4478a0484f3f5a3213ba337ee45240d272dc71c58a7bef710ffbce633"},"whole_bodies_equal":false},{"name":"read4","support_unit":"rng03","core_unit":"main_callforward_3908_v1_02","support_body":{"blob_sha":"b2be37d8a77bbe2cd7b0a30efeacc2d3f8c53277","bytes":759,"sha256":"b4c76c8ff38064bbd786c5c732737aa8036eb01dc1dd220b18023be3813fd226"},"core_body":{"blob_sha":"b2be37d8a77bbe2cd7b0a30efeacc2d3f8c53277","bytes":759,"sha256":"b4c76c8ff38064bbd786c5c732737aa8036eb01dc1dd220b18023be3813fd226"},"whole_bodies_equal":true},{"name":"put4","support_unit":"rng03","core_unit":"main_callforward_3908_v1_06","support_body":{"blob_sha":"ec7b07d427ee5c82dc092370aae2fb94bc802036","bytes":974,"sha256":"32658cb22f151530291eb362378770e8acd93f8355bb0d5342a7ab0609e15c26"},"core_body":{"blob_sha":"ba06bee490693b6fa726702491e0ebe9efe737ad","bytes":1029,"sha256":"d3ea1a25cd23b093c35c87d756d7653da79a598f4361565d020a2663f0fac0a6"},"whole_bodies_equal":false}],"module_qualified_definitions":4047,"flat_unique_names":4041},{"name":"original-aggregate-guard-rejects-support-inclusion-oldAggregate","status":"REJECTED","all_native_aggregate":{"blob_sha":"b249d08e9eea296e0e3a371a3ccf795ed93e3f33","bytes":13444388,"sha256":"18688122b05d558acd482434c0e56b099fb342d4bf336d1b6434b2365f1c0080"},"required_core_aggregate":{"blob_sha":"a0b5ef15bbaed80295c037d7e163e7b096179991","bytes":13396461,"sha256":"a38d7163d0ba79d3a0e36c816703bc53a1a600aa3134724e66440a70007f5200"},"complete_original_parser_rejection":{"module":"builtins","type":"ValueError","message":"duplicate function: getr"}},{"name":"original-aggregate-guard-rejects-support-inclusion-candidateAggregate","status":"REJECTED","all_native_aggregate":{"blob_sha":"45ef034a53adfbbde5354b5764cc815af432384a","bytes":13445901,"sha256":"0c4e52d23016874f9d4838519397e4825aca180f2772774138e51fe5a5ee1084"},"required_core_aggregate":{"blob_sha":"68b308abc8d4ca8ccf9c29b4122b589c0b5377db","bytes":13397974,"sha256":"87b1eb5261a1977e502ae1b8102bc156dedba9caef6ebde6bb9cdc8de050f425"},"complete_original_parser_rejection":{"module":"builtins","type":"ValueError","message":"duplicate function: getr"}},{"name":"original-scoped-support-membership-rejects-module-and-name-mutations","status":"REJECTED","complete_mutations":[{"field":"unit","before":{"unit":"rng03","name":"getr","identity":{"blob_sha":"4a74c3ef7cd86e9fecfc4ab278d3a45ee188129c","bytes":758,"sha256":"7e4863c2e35534f8ab804488135ced2541b1798e3332ef3e10568cbf000b350a"}},"after":{"unit":"main_callforward_3908_v1_02","name":"getr","identity":{"blob_sha":"4a74c3ef7cd86e9fecfc4ab278d3a45ee188129c","bytes":758,"sha256":"7e4863c2e35534f8ab804488135ced2541b1798e3332ef3e10568cbf000b350a"}},"status":"REJECTED","error_type":"ValueError","error_message":"exact original module/name support membership and complete body identity"},{"field":"name","before":{"unit":"rng03","name":"getr","identity":{"blob_sha":"4a74c3ef7cd86e9fecfc4ab278d3a45ee188129c","bytes":758,"sha256":"7e4863c2e35534f8ab804488135ced2541b1798e3332ef3e10568cbf000b350a"}},"after":{"unit":"rng03","name":"self_seed_missing_support_member","identity":{"blob_sha":"4a74c3ef7cd86e9fecfc4ab278d3a45ee188129c","bytes":758,"sha256":"7e4863c2e35534f8ab804488135ced2541b1798e3332ef3e10568cbf000b350a"}},"status":"REJECTED","error_type":"ValueError","error_message":"exact original module/name support membership and complete body identity"}]}]''')
REJECTION_NAMES = json.loads(r'''["whole-file-identity-mismatch","annotated-role-is-not-an-exact-physical-pin","original-structure-rejects-duplicate-SSA","original-structure-rejects-block-arity","original-typed-call-checker-rejects-call-ABI","original-parser-rejects-unresolved-provider","original-portable-checker-rejects-missing-export","old-seed-route-cannot-satisfy-required-owned-copy","different-handle-Storage-alias-must-keep-original-route","original-snapshot-projector-rejects-Storage-mirror-difference"]''')

def need(value, message):
    if not value:
        raise ValueError("self-seed current4019 admission: " + message)

def identity(raw):
    need(type(raw) is bytes, "complete physical bytes")
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def wanted(pin):
    return {key:pin[key] for key in ("blob_sha","bytes","sha256")}

def decode(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, "unique JSON field")
            result[key] = value
        return result
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def verify_recipe(I, bind):
    need(I["self_seed_source"] == FIXED, "closed complete self-seed source bindings")
    raw = {}
    for key, pin in FIXED.items():
        value = bind(pin)
        need(identity(value) == wanted(pin), "whole fixed source identity " + key)
        raw[key] = value
    need(I["candidate_component"] == FIXED["candidate_component"]
         and I["source_construction"] == FIXED["source_construction"]
         and I["union_source_inputs"] == FIXED["parent_source_admission"],
         "exact new source and unchanged complete current-parent admission")
    component = decode(raw["candidate_component"])
    parent = decode(raw["parent_current_component"])
    source = decode(raw["source_construction"])
    original = decode(raw["parent_current_construction"])
    proof = decode(raw["source_derivation"])
    units = decode(raw["candidate_manifest"])
    need(source["parent_current_component"] == FIXED["parent_current_component"]
         and source["parent_current_construction"] == FIXED["parent_current_construction"]
         and source["complete_unit_inputs"] == FIXED["candidate_manifest"]
         and source["complete_seed_derivation"] == FIXED["source_derivation"]
         and source["source_image_ancestry"] == FIXED["source_ancestry"]
         and source["candidate_component"] == FIXED["candidate_component"]
         and source["original_Owner_unchanged"] is True and source["Owner_c7_included"] is False,
         "new source has explicit current4019 and original Owner provenance")
    old = [row for row in parent["added_functions"] if row["name"] == "f64permute_seed_v1"]
    new = [row for row in component["added_functions"] if row["name"] == "f64permute_seed_v1"]
    need(len(old) == len(new) == 1 and old[0]["raw"] == proof["function"]["before"]
         and new[0]["raw"] == proof["function"]["after"], "one complete existing seed helper")
    changed = []
    for left, right in zip(parent["added_functions"], component["added_functions"]):
        need(left["name"] == right["name"], "whole original helper order")
        if left != right:
            changed.append(left["name"])
    need(len(parent["added_functions"]) == len(component["added_functions"]) == 14
         and changed == ["f64permute_seed_v1"]
         and parent["changed_functions"] == component["changed_functions"]
         and parent["moves"] == component["moves"] == [],
         "all thirteen original edits and thirteen other complete helpers unchanged")
    current = proof["function"]["before"].encode("ascii")
    for edit in proof["function"]["literal_edits"]:
        a, b = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        at = edit["offset_bytes"]
        need(type(at) is int and current.count(a) == 1 and current[at:at+len(a)] == a,
             "whole exact seed forward edit")
        current = current[:at] + b + current[at+len(a):]
    need(current == proof["function"]["after"].encode("ascii"), "whole seed forward endpoint")
    for edit in reversed(proof["function"]["literal_edits"]):
        a, b = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        at = edit["offset_bytes"]
        need(current.count(b) == 1 and current[at:at+len(b)] == b, "whole exact seed inverse edit")
        current = current[:at] + a + current[at+len(b):]
    need(current == proof["function"]["before"].encode("ascii"), "whole original seed restored")
    need(len(units["units"]) == 64
         and [row["name"] for row in units["units"] if row["changed"]] ==
             ["main_callforward_3908_v1_41"]
         and all(row["parent"] == row["candidate"] for row in units["units"] if not row["changed"])
         and proof["changed_unit"]["candidate"] == FIXED["candidate_unit"],
         "one specified complete unit and all63 unchanged current-parent units")
    need(source["main"]["core_functions"] == original["main"]["core_functions"] == 4019
         and source["main"]["native_definitions"] == 4047
         and source["main"]["all_calls"] == original["main"]["all_calls"] + 2 == 45458
         and source["main"]["external_calls"] == original["main"]["external_calls"] + 1 == 31868
         and source["probe"]["all_calls"] == original["probe"]["all_calls"] + 2 == 45466
         and source["probe"]["external_calls"] == original["probe"]["external_calls"] + 1 == 31875
         and source["probe"]["owner_probe"] == original["probe"]["owner_probe"]
         and source["manifest"] == decode(raw["materialization_manifest"]),
         "derived complete source counts and unchanged original separate Owner probe")
    return dict(fixed=FIXED, candidate_source=source["candidate_source"],
                main=source["main"], probe=source["probe"],
                original_Owner_unchanged=True, Owner_c7_included=False,
                old4010_image_qualification_transferred=False,
                current4019_numerical_qualification_transferred=False)

def validate_report(report, source_input):
    need(type(report) is dict and report["schema"] == "heptatorch.permute-self-seed-storage.source.v1"
         and report["status"] == "PASS_SELF_SEED_STORAGE_SOURCE_ONLY"
         and report["source_only"] is True and report["actual_CPython"] is True,
         "complete actual fixed SOURCE report")
    for key in ("actual_HIA_compiler","actual_native","actual_Torch",
                "actual_Owner_replay","actual_CAS_replay","native_activation_permitted",
                "native_qualification","old_failure_reclassified","complete_old_comparison_report_read"):
        need(report[key] is False, "original source-only report boundary " + key)
    need(report["error"] is None and report["complete_retention_errors"] == []
         and report["all_complete_inputs_unchanged"] is True
         and report["source_input"]["pin"] == FIXED["source_input"]
         and report["counts"] == COUNTS
         and all(type(value) is int for value in report["counts"].values()),
         "complete actual SOURCE counts, fixed input and failure retention")
    expected = source_input["files"]
    rows = report["complete_fixed_inputs"]
    need(len(rows) == len(expected) == 109
         and [row["pin"] for row in rows] == sorted(expected, key=lambda pin: pin["path"]),
         "all109 complete fixed SOURCE physical identities")
    for row in rows:
        need(set(row) == {"pin","physical"}
             and set(row["physical"]) == {"st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"}
             and all(type(value) is int for value in row["physical"].values())
             and row["physical"]["st_size"] == row["pin"]["bytes"],
             "actual SOURCE retains its own complete physical observations")
    need(len(report["source_route_controls"]) == 16
         and len({row["name"] for row in report["source_route_controls"]}) == 16
         and all(set(row) == {"name","status"} and row["status"] == "PASS_SOURCE_ROUTE_ONLY"
                 for row in report["source_route_controls"])
         and report["source_rejection_controls"] ==
             [dict(name=name,status="REJECTED") for name in REJECTION_NAMES],
         "complete original16 route and10 rejection controls")
    need(report["aggregate_boundary_controls"] == AGGREGATE_CONTROL_ROWS,
         "all four complete original-parser scoped support controls")
    facts = report["complete_source_checks"]
    need(facts["complete_defined_functions"] == 4047 and facts["complete_core_functions"] == 4019
         and facts["unchanged_units"] == 63 and facts["unchanged_other_unit41_functions"] == 101
         and facts["imports_exports_ABI_unchanged"] is True
         and facts["complete_literal_inverse"] is True
         and facts["aggregate_boundary_controls"] == 4
         and facts["source_call_prediction"] ==
             dict(all_calls=45458, external_calls=31868, strict_limit=32768,
                  actual_ELF_rows_received=False)
         and facts["maximum_highest_ssa_slot"] <= 2047
         and facts["actual_HIA_compiler"] is False and facts["actual_native"] is False
         and facts["actual_ELF"] is False and facts["native_activation_permitted"] is False,
         "whole original64/SSA/ABI/DAG/strict-call SOURCE gate")
    ancestry = report["source_image_ancestry"]
    need(ancestry["historical_core_functions"] == 4010
         and ancestry["selected_core_functions"] == 4019
         and ancestry["complete_images_equal"] is False
         and ancestry["old_image_qualification_transferred"] is False
         and ancestry["native_qualification"] is False,
         "no historical4010 image qualification transfer")
    return report

def admit(I, bind):
    need(type(ADMITTED_SOURCE_REPORT) is dict and
         set(ADMITTED_SOURCE_REPORT) == {"path","blob_sha","bytes","sha256"},
         "HELD: no immutable actual SOURCE report is admitted")
    recipe = verify_recipe(I, bind)
    raw = bind(ADMITTED_SOURCE_REPORT)
    need(identity(raw) == wanted(ADMITTED_SOURCE_REPORT), "whole immutable actual SOURCE report")
    source_input = decode(bind(FIXED["source_input"]))
    report = validate_report(decode(raw), source_input)
    route_plan = decode(bind(source_input["roles"]["route_cases"]))
    need([row["name"] for row in report["source_route_controls"]] ==
         [row["name"] for row in route_plan["cases"]], "the fixed complete route names and order")
    return dict(recipe=recipe, actual_SOURCE_report=ADMITTED_SOURCE_REPORT,
                source_report_identity=identity(raw), native_qualification_granted=False,
                old_image_qualification_transferred=False)
