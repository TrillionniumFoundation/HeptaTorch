"""Complete source verification for a separately held logical/tracked native composition."""
import ast
import hashlib
import json
import types
from pathlib import Path

NATIVE_FIXED = json.loads(r'''{"fixture":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-context-v1/fixture-input.json","blob_sha":"7a23da4b0a4d62062882f5245f27e58e250bb3b0","bytes":341745,"sha256":"f7f9bbdfa7482ff41cb43f7e3efd3e3944c6dfb5f8abe69d783bc28ee7b2058d"},"programs":{"prepare":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-context-v1/prepare.py","blob_sha":"8d5432def833ed9340cb96e0a917c5722aea2f3c","bytes":27615,"sha256":"cc0c5c5e771dc58a2d8cc6b509f82fd42277931e7b4bdf9186868b343e0c6677"},"build":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-context-v1/build.py","blob_sha":"a515f9a9db375daeea686235069ebb97df7e3ea7","bytes":25564,"sha256":"ee6baf67b6a89c43fa8678c665328da4d288884b5d4d04fd481da68baa1f7a08"},"gate":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-context-v1/gate.py","blob_sha":"2644e48fae710185ece0abd488969b06a852a655","bytes":37985,"sha256":"1f52870160cb03a5279a22ae8ebe7688efc634b6b1d307f23f236f8a00bfaf49"},"archive":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-context-v1/archive_outputs.py","blob_sha":"288a4b26cd65f8c0951370bd64893f2885b24876","bytes":15545,"sha256":"a7ca8b7928b3c0741f48d9582e1e2fed3a644100aebcddea00eb51be78f2dd6f"},"original_archive_helper":{"path":"tools/archive_evidence.py","blob_sha":"4419019b27ec187040e0252e89b864539e2b5a37","bytes":10190,"sha256":"5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796"},"original_archive_parent":{"path":"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native/archive_unified_outputs.py","blob_sha":"2cf7490e63430007f7cef79fcd9472088024bbb4","bytes":18269,"sha256":"3b938bffe0d7979c2d03a4151f0c196f802fa992e27d54d605c9d94571c438c6"}},"source_guard":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-context-v1/require_build_source.py","blob_sha":"7752baae4893aed328cb96dc071d033677674707","bytes":69559,"sha256":"8950e8e501909d16c944198ccb8a0e68947e972fbf2edf64a9e018dd50cd791e"},"admission_input":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-context-v1/admission-input.json","blob_sha":"b495c63408576a9e7d7b7da0da41f61214fafc94","bytes":295162,"sha256":"5521eb608db67e8c84d00a3b17df6af2bcbe12528ef4adbfccf6b8ded5621731"},"activation_guard":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/activation_guard.py","blob_sha":"8ec657af215da75672a1805443c61948326ecef5","bytes":36631,"sha256":"14ec3db3a797558085734ea6f47240fa29bf2b6d1a8e4f66afc24e5f7dcd534b"}}''')

FIXED = json.loads(r'''{"common_READY":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/descriptor-boundary-repair-v1/READY-source-descriptor-repair.json","blob_sha":"97309b3e540c092b8d2c5b380da97cec13d03ac5","bytes":64193,"sha256":"b1bbd8dedbea0fa26a9f775052df59c12b679713cc969c03988027baf6206159"},"common_root_review":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/root-source-publication-review.json","blob_sha":"3c1f7b0c33ff9469785f5114842be9d6b052c725","bytes":717690,"sha256":"6f0c6c233a761afdae2749567d4bdd3da270ce90d3e2ee8ed37a1106ead7d835"},"common_fixture":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/fixture-input.json","blob_sha":"64d06245b0631e65261186798d712f3e088920f3","bytes":288300,"sha256":"4c3beecbb3b404d9e6c2059e6e7a021d54e274aab9262c0938c5726192e1caf5"},"common_construction":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/construction.json","blob_sha":"78d59f2a9b9a03a6e95f284d905db50d6fd3e00c","bytes":21913,"sha256":"f9daf3fc7659d1c8c98eafd435e87896610b9e499ffca8bee37a9e44575d70ab"},"common_source_input":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/pipeline-source-input.json","blob_sha":"dce61d61d9f08ffe0536d790ff2de664d6666fdc","bytes":250432,"sha256":"88c8d1c98f201d1f81c52265ff2f202840df01a27bdbed1743d7a992dd5b0fa2"},"common_source_program":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/pipeline_source_controls.py","blob_sha":"20dab5907922de539b51557c206782a25bd2890c","bytes":74573,"sha256":"20ec1ecb0fb805b9a7643c3d3d8b87e17c3a93ca81e03def98f0c9a9c8776c69"},"common_programs":{"prepare":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/prepare.py","blob_sha":"256c664e3903231252457807566251bd245b326e","bytes":27389,"sha256":"694a460249ed47456d1811a05119d3d80f5874d48d013da4adc5c2e104e30c7d"},"build":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/build.py","blob_sha":"3f4c338cbf879942553c2e9e682feb94a66fd83c","bytes":21481,"sha256":"05688ad09aff6e37aa0b7fbbd86d6d208e62f4e951b22446e75fd6075cd4a1c3"},"gate":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/gate.py","blob_sha":"f8f87e021cc75fd50bf536f8f37465182b29de80","bytes":17927,"sha256":"cc56a4fd12cc12aca7474b327e5e8fb389a9a969f2617d45ebcf2b182d0d01be"},"source_admission":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/source_admission.py","blob_sha":"ade7a8e529233c0b48c4c8c2da988730a4647bcd","bytes":39768,"sha256":"253665b3c60212f825966bf7da146cd4a8e1d4a9c0e000c7de5e2fca40cda80a"},"source_admission_input":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/source-admission-input.json","blob_sha":"1b2f78c5d97d0d062f8e3b055d766a2b73452816","bytes":7860,"sha256":"9897c031c8b22f3690085dd69e9fde7c13ed67fa96dba78bbb5385216b4583d6"}},"logical_fixture":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/fixture-input.json","blob_sha":"10d117754c3c9583f2f5e95ee9b36ba9e80c5d44","bytes":219192,"sha256":"96b344ad817912df54e6f34726078694eddf6da81f9301e980086007a9953d57"},"logical_verifier":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/package_verifier.py","blob_sha":"13eb5ab15e9ee1e1cacc4b2d15a992836734f813","bytes":27144,"sha256":"6ae9ccd68fa7cf94a8fb2bcc0c40c5e4482ae788405180498804336f73447066"},"logical_runtime":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/candidate-tensors.py","blob_sha":"28a63e1dd434cd2c3fe7d3d0aa6e1e60e40996eb","bytes":165090,"sha256":"13297381cd433227a750f025d563fd84303526b0711a5c6933fbd33d980ca45f"},"logical_qualifier":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/candidate_admission.py","blob_sha":"f5f829b21a3574787acca464e5717535be013e3b","bytes":63902,"sha256":"d5de9fc5c691a99e1ab0aaa270b2191835a24bb51cf59270ba55550c75258f7a"},"logical_profile":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/source-profile.json","blob_sha":"78c37fca50b13530e1e03e9d2172334605de2a77","bytes":3679,"sha256":"d4d4c333db7935c423da51cee2d94156a99a5f78e6498816d7294fb35a96ae6f"},"logical_component":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/source-composition-component.json","blob_sha":"845f51e643ad1ebac81312829b4fad2245823dc3","bytes":579669,"sha256":"4f3d598dcc982e65a998018145d7f0aec61f61900cf2a1bd7df42474e01d7c5f"},"logical_frontend":{"path":"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/frontend-component.json","blob_sha":"a3aff9e4b3542231a82277f95423cde9fefc9918","bytes":506000,"sha256":"455c84bda7daf68beb6b13df366743b5ccd333c20f857cff40d04e74a8c1dd20"},"tracked_owner":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/owners.hepta","blob_sha":"8c60cbb880203af9ba579b31567e7e11d6b6cf5c","bytes":50575,"sha256":"232bab5da26d0868a603e5949cef32fd5aae0ad3cfc2d52c995fbdd18b5e46c7"},"tracked_component":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/owner-metadata-component.json","blob_sha":"0fff0a64173adfeb64a5fe7f42c738d2d4a2efc8","bytes":83478,"sha256":"cb53df7f677ba5c7f382ce80fc2618562503cc8e7a2131b11961f90617e53159"},"complete_units":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/complete-64-unit-inputs.json","blob_sha":"e84820628940751660b3177396da965985b38339","bytes":152908,"sha256":"e1b472cb6c6514bd6ebda7a176d177ca9848618854efcded5f0df9da891d2ac4"},"finite_READY":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/READY-source-first.json","blob_sha":"f58a6b0771f7ad73c1e26e34117666d42f4cdaf5","bytes":64002,"sha256":"de71e530a1a704029cec2795cd7d83b53056b356dc44c08ada75419091b4cc54"},"finite_text_inputs":[{"role":"case_contract","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/case_contract.py","blob_sha":"18d4773dd253ae8e5ea9fc93d3fd7eae6af133ca","bytes":12997,"sha256":"ffa02bf8a576839426ed07847c74c9c81fadbc2dac18bc082227b75cdda453ec"}},{"role":"binding_contract","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/binding_contract.py","blob_sha":"d95d64ea43e8a04eb3193202f43403d5cafb60e0","bytes":6107,"sha256":"885603fa5317977515d4c2d2370803b67af5c3f60e47c53061ad2f98116da49b"}},{"role":"actual_suite","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/actual_suite.py","blob_sha":"46ce4078365abd1097648074a510cbd2361a5036","bytes":34825,"sha256":"15230cfc3521df21ec8845fd3826d299e9044a135167062d6ce88a172f6ca6e8"}},{"role":"native_adapter","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/native_adapter.py","blob_sha":"4be1321344d69f81a5c0f9e6b02db1e9ce07bf4c","bytes":20239,"sha256":"e7f8a82ae328baa3b18e1232b99dcee8191903356229acd43e25db749cbb5eb0"}},{"role":"stopped_output_verifier","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/verify_stopped_outputs.py","blob_sha":"df49f12f69c789bc036ac5a0594d37a6077a4631","bytes":25446,"sha256":"be26973e0f17c5f583f4e851153e31b3b1d1952d435289ecb9497ea4a0c836da"}},{"role":"driver","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/driver.py","blob_sha":"fbf4d4b3625c09ed2d82b8c893d86d1896832ca1","bytes":56418,"sha256":"37f7addc15b2b5c73f4c09fdb92dff2e8b7b6f1a76df1bef605a97a062a27ab1"}},{"role":"emitter","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/emit_outputs.py","blob_sha":"f63de6f1a2ee26b9549e422891c8e41c2e18412d","bytes":5451,"sha256":"a26be21e4b37d38c89fdd336917bd5e6802e2d5ed03f5e496a68c61a7d087439"}},{"role":"plan:any/logical147","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/any/logical147/finite-plan.json","blob_sha":"7071512a3a23a576550d5aad9d46f137802b2adb","bytes":58027,"sha256":"4a7c9a7e0eeece080c98f1bd6f5ef2d50349e1887a9c2d70fa50e903dbbe7e92"}},{"role":"plan:any/public_f64_192","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/any/public_f64_192/finite-plan.json","blob_sha":"1643002331ebeeef21caa8ac29be935b9c42916c","bytes":63389,"sha256":"6f4056691e51758f74a59184587ebcc6162591fc7c84e3b9cb4d5b2b56f00b22"}},{"role":"plan:any/half264","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/any/half264/finite-plan.json","blob_sha":"af01736d1eb987f136eb93d2122456b7ffe59cb6","bytes":67454,"sha256":"a2d05a4f04be578172e9a9bc5915542d44bc64fc20e051e09c47ac8fce2a05e0"}},{"role":"plan:any/public_parser","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/any/public_parser/finite-plan.json","blob_sha":"f561d049c8a3a78f8d68e3697f461da3f535b5a3","bytes":54905,"sha256":"b27bb1b8eea3f09a38556e1b5ca95f074f743581487f842ed676358b4672de6f"}},{"role":"plan:all/logical147","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/all/logical147/finite-plan.json","blob_sha":"99e22b264e095341f513964fbc0e57daf1d540eb","bytes":58029,"sha256":"464bbbba4879ce5c38894ceb5b91d57b787b653138718778f5d5cf70c50e5115"}},{"role":"plan:all/public_f64_192","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/all/public_f64_192/finite-plan.json","blob_sha":"0f23e6f56745a936c596bfffc5b94ada7eeef498","bytes":63391,"sha256":"093cbf7bd740e1c34a7e5142d15c813a5150be9cc950e83eb9b14741fc210597"}},{"role":"plan:all/half264","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/all/half264/finite-plan.json","blob_sha":"a901338f726a8e824ff7ddc337976d9d0a0d4c6a","bytes":67456,"sha256":"2c414257e9197669b8bd173e698754a0b335e8b3eb4dc78e1889f0baa6532861"}},{"role":"plan:all/public_parser","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/all/public_parser/finite-plan.json","blob_sha":"050fdf1fe30100b552cd93eb8ddaaee727ad245a","bytes":54905,"sha256":"c797f10d567bec4e0bf23e90618c2a8f0958e3792f68feb59224ec48f0ff090b"}},{"role":"fixture:any/logical147","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/any/logical147/fixture-input.json","blob_sha":"4a0c0a2ca520b28b05ee6e4546ae87ebc7fb94ba","bytes":212818,"sha256":"676a211728f3856a68baee63c5a17b5c1383bbfdaba486a7091956b4dd2f7b74"}},{"role":"fixture:any/public_f64_192","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/any/public_f64_192/fixture-input.json","blob_sha":"d1d8dcc9c63a2af25f0db30454429b79c0e68891","bytes":212829,"sha256":"2da21e0f939968f8def40026aa56924c972a3099596693c93c54a51c9994ac4f"}},{"role":"fixture:any/half264","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/any/half264/fixture-input.json","blob_sha":"fbd1f0ae2e8d2df5d494301309408f7399492d08","bytes":212815,"sha256":"c174ee678803c21a80442158376fb9f93bdccd6a36e0409435f5eee9c1e4106d"}},{"role":"fixture:any/public_parser","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/any/public_parser/fixture-input.json","blob_sha":"0a9a681b1eddd3b191e09f136277e8dfb3719f72","bytes":212823,"sha256":"077485a02c0cc1c3cd034eddbe7b7c9ee4bb74fbbbddc6c9978b4b44e52331d7"}},{"role":"fixture:all/logical147","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/all/logical147/fixture-input.json","blob_sha":"14083aa1739734cb492c4d12e25aa1e14c9bc82d","bytes":212818,"sha256":"02cde8c22a8e14ec56f9af5f5f1d65ec01e20db9dd97a4dd310dd80bcb9697ff"}},{"role":"fixture:all/public_f64_192","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/all/public_f64_192/fixture-input.json","blob_sha":"d59d0935cd78c081bd11dc6c5b269a6a4a246988","bytes":212829,"sha256":"e72b4547affdd31eaa70c994292caf166c1c6aaa011ec7b4da5e04bbee4c52b4"}},{"role":"fixture:all/half264","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/all/half264/fixture-input.json","blob_sha":"a8fa647bb754d93f24433166ab26f7b6e2e17373","bytes":212815,"sha256":"11240bfd7ac18120d8160d2b37912d3b96aeeca1ee52cef9dfb43de8ffb777db"}},{"role":"fixture:all/public_parser","pin":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/all/public_parser/fixture-input.json","blob_sha":"c784da3eac8ecc79f1728e120d1253655cf9078b","bytes":212823,"sha256":"96d93d31eefff5497f367c0fb4da7703a01551668d753187a455fc885c625725"}}],"native_counts":{"objects_per_cold":64,"cold_builds":2,"build_processes":130,"probe_preparations":2,"main_relocations":31889,"all_calls":45478,"probe_relocations":31896,"strict_relocation_upper_bound":32768,"maximum_stack_path_bytes":8384512,"required_stack_upper_bound":8388608,"reserved_stack_bytes":4096},"finite_counts":{"collectors":8,"calls_per_cold":840,"retained_calls_per_cold":768,"parser_calls_per_cold":72,"reference_comparisons":1680,"cold_comparisons":840,"native_children":16,"reference_children":8,"child_seconds":600},"refusal_scope":{"dtypes":[0,1,2,4,5,6],"metadata_opcodes":[13,96],"requires_grad_and_history_present_not_omitted":true,"exact_pointer_length_live_and_bytes":true},"runtime_base":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/tensors.py","blob_sha":"62d744f943d07914be10c18de2b037db9da32a20","bytes":123475,"sha256":"40eb8aa86ff98d33844865965eb48d8f29743fb7724080ea9e1c70c6835cd6b2"},"common_SOURCE_attempt":{"run":51453006364,"job":158998921645,"head":"c161296827cdd66a452552b4f0469f70c38dc585","status":"FAILED_COMMON_PIPELINE_SOURCE","source":"root message; this agent did not fetch logs","logical_and_tracked_same_job_pass_reported_by_root":true,"common_failure":"verify_union -> export-closure validate_numerical_bundle -> read(N[key]) rejected by pipeline exact-bound source input closure","complete_common_SOURCE_gate":null,"repair_required":true,"hash_boundary_must_not_be_weakened":true},"historical123_manifest":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked-report-json-repair-source/3223a65c25a477a7e7369b398bdb614fba6d974b/original-reports-v1/complete-original-reports.json","blob_sha":"10d95ef391421337f87142cb47427e36b29866ac","bytes":7812,"sha256":"be247c80e2a9177ffc8a46f7cc8ad7ad52cc1ac5a51e8b8b190f4adae29a9ba0"},"historical123_reports":[{"role":"main","member":"controls/source-report.json","identity":{"blob_sha":"e313ab751742bd18afbef66bd0dd3100faa9a5ea","bytes":2598387,"sha256":"4537ec72c7140b7a659da9fd3f1618ce5202f4b41a74dc356f7bcb7e32e89c41"},"parts":7},{"role":"tracked","member":"controls/tracked-owner-source/source-report.json","identity":{"blob_sha":"34fbc182c1db988d048e06250a49d96c583b6c92","bytes":1563713,"sha256":"7c7ba5bfce48ee9a152796005adc5e993a35a04ccc3e206a4f9023b6fa9e70e6"},"parts":4}],"finite_empty_original":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/ancestry/half264/inputs/e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855.bin","blob_sha":"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391","bytes":0,"sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},"common_operational_repair_pins":[{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/source_admission.py","blob_sha":"ade7a8e529233c0b48c4c8c2da988730a4647bcd","bytes":39768,"sha256":"253665b3c60212f825966bf7da146cd4a8e1d4a9c0e000c7de5e2fca40cda80a"},{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/source-admission-input.json","blob_sha":"1b2f78c5d97d0d062f8e3b055d766a2b73452816","bytes":7860,"sha256":"9897c031c8b22f3690085dd69e9fde7c13ed67fa96dba78bbb5385216b4583d6"},{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/fixture-input.json","blob_sha":"64d06245b0631e65261186798d712f3e088920f3","bytes":288300,"sha256":"4c3beecbb3b404d9e6c2059e6e7a021d54e274aab9262c0938c5726192e1caf5"},{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/pipeline_source_controls.py","blob_sha":"20dab5907922de539b51557c206782a25bd2890c","bytes":74573,"sha256":"20ec1ecb0fb805b9a7643c3d3d8b87e17c3a93ca81e03def98f0c9a9c8776c69"},{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/pipeline-source-input.json","blob_sha":"dce61d61d9f08ffe0536d790ff2de664d6666fdc","bytes":250432,"sha256":"88c8d1c98f201d1f81c52265ff2f202840df01a27bdbed1743d7a992dd5b0fa2"},{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/source-admission-derivation.json","blob_sha":"56871e8365a3be810a88e84291e73c90a515bb73","bytes":51212,"sha256":"69a5c5e6cae49fe56bfbf5c64e3cae183af0b147426c16913bb1106909112e93"},{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/source-admission-input-derivation.json","blob_sha":"71ee8bfeeedb05ee8dc7267f556fa7acda8f5a60","bytes":14483,"sha256":"4d8ae4bb731aac3c44e5e62ecb7b0cf6b0af360b494f63fbd398acb2ff95cf1e"},{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/fixture-derivation.json","blob_sha":"e19fcd5278208d52bb1c5f8d6115452dbb141ab3","bytes":136795,"sha256":"6da019e56a5a35348db977eba30c2e94e59c9cf0cd30357076bf66774bede999"},{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/pipeline-source-derivation.json","blob_sha":"93b50693642fae1a0660b2664480db129dd9760e","bytes":162824,"sha256":"5683530933b7a22d6227615e905c4265a5cd33b1cde0b620117bc33cebbf25c0"},{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/pipeline-input-derivation.json","blob_sha":"708f2bde05d9927573731fe868204b86dd663e78","bytes":145900,"sha256":"c7e21a3825b1694408645a2243e206afc25143e45696c103981e8433fd52c8eb"},{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/workflow-derivation.json","blob_sha":"a9a2240d3df1e8f43ea899ad3cef59b6d7ea1ae4","bytes":269401,"sha256":"edf5562c93dab5ac07a3c34dbfd44898b99e728fedc2a679aa4e333800b3c99b"},{"path":".github/workflows/hia-public-logical-tracked-common-source.yml","blob_sha":"9ed4e36ee703aefcbb0102e2855393f7e2e32fea","bytes":203108,"sha256":"1a3316ccd9da8066bc64f808b3dd1d4237636202813b2a8e09810a198e9b3c35"}],"common_original_failed_READY":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/READY-source-first.json","blob_sha":"4af55031e272f82acb08454458154380ac6f96b4","bytes":50014,"sha256":"c449505590939c5bc0cce11e09663c36ed5b450b11ae791240760046ce5ebad6"}}''')
PREFIX = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/canonical/"
PROFILE = "public4019-logical-reductions-complete-owner-v1"
ADMISSION_SCHEMA = "heptatorch.public-logical.complete-public-native-admission.v1"
HELD_REASON = "HELD: current logical/tracked canonical SOURCE, whole reports, two-cold build and native admission are required"
ADMITTED_COMPOSITION = None


def need(value, message):
    if not value:
        raise ValueError("logical/tracked native composition: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest(),
                bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key:pin[key] for key in ("blob_sha","bytes","sha256")}


def decode(raw):
    def pairs(rows):
        result={}
        for key,value in rows:
            need(key not in result,"duplicate JSON key")
            result[key]=value
        return result
    return json.loads(raw,object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def replay(before, edits):
    raw=before
    for edit in edits:
        old,new=edit["old"].encode("utf-8"),edit["new"].encode("utf-8")
        need(old and raw.count(old)==edit["count"],"complete ordered literal replacement count")
        raw=raw.replace(old,new)
    return raw


def definitions(raw):
    tree=ast.parse(raw)
    text=raw.decode("utf-8","strict")
    lines=raw.splitlines(keepends=True)
    result={}
    occurrences={}
    for item in tree.body:
        nodes=[(item.name,item)] if isinstance(item,(ast.FunctionDef,ast.AsyncFunctionDef)) else []
        if isinstance(item,ast.ClassDef):
            nodes.extend((item.name+"."+node.name,node) for node in item.body
                         if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)))
        for name,node in nodes:
            occurrence=occurrences.get(name,0)
            occurrences[name]=occurrence+1
            decorators=tuple(ast.get_source_segment(text,d) for d in node.decorator_list)
            need(all(type(value) is str and value for value in decorators),
                 "complete exact decorator source for every declaration")
            key=(name,occurrence,decorators)
            start=min([node.lineno]+[d.lineno for d in node.decorator_list])
            need(key not in result,"unique complete qualified occurrence and accessor identity")
            result[key]=b"".join(lines[start-1:node.end_lineno])
    return result


def declaration_record(key):
    return dict(name=key[0],occurrence=key[1],decorators=list(key[2]))


def verify_historical123(fixed):
    manifest=decode(fixed(FIXED["historical123_manifest"]))
    need(manifest["schema"]=="heptatorch.actual123.complete-original-report-parts-root-read.v1"
         and manifest["source_run"]==51446512745 and manifest["source_job"]==158976921256
         and manifest["source_head"]=="3223a65c25a477a7e7369b398bdb614fba6d974b"
         and manifest["complete_original_bytes"]==4162100
         and manifest["original_reports_not_JSON_reserialized"] is True
         and manifest["native_qualification_granted"] is False
         and len(manifest["reports"])==2,"one exact historical123 original report contract")
    reports={}
    identities={}
    for expected,row in zip(FIXED["historical123_reports"],manifest["reports"],strict=True):
        need(row["role"]==expected["role"] and row["member"]==expected["member"]
             and row["identity"]==expected["identity"] and len(row["parts"])==expected["parts"],
             "two fixed complete original report members and identities")
        chunks=[];offset=0
        for ordinal,part in enumerate(row["parts"]):
            need(part["ordinal"]==ordinal and part["offset"]==offset
                 and part["complete_root_GET"] is True,"complete contiguous original report part")
            body=fixed(part["pin"])
            need(0<len(body)<=400000,"original UTF8 part exact bounded length")
            body.decode("utf-8","strict")
            chunks.append(body);offset+=len(body)
        original=b"".join(chunks)
        need(identity(original)==expected["identity"] and offset==len(original),
             "whole original report three identities; no JSON reserialization")
        reports[row["role"]]=decode(original)
        identities[row["role"]]=identity(original)
    main,tracked=reports["main"],reports["tracked"]
    need(main["schema"]=="heptatorch.public-logical-reductions.tracked-owner-source-report.v1"
         and main["status"]=="PASS_ACTUAL_CPYTHON_LOGICAL_TRACKED_OWNER_SOURCE_ONLY"
         and main["complete_input_identity"]==wanted(FIXED["logical_fixture"])
         and main["complete_source_input_count"]==679 and main["complete_Python_source_count"]==270
         and main["method_control_count"]==len(main["method_controls"])==322
         and main["composition_control_count"]==len(main["composition_controls"])==18
         and main["report_json_boundary_control_count"]==len(main["report_json_boundary_controls"])==7
         and main["method_report_tuple_field_count"]==684
         and all(row["status"]=="PASS" for group in ("method_controls","composition_controls",
             "report_json_boundary_controls") for row in main[group])
         and main["complete_fixed_inputs_before"]==main["complete_fixed_inputs_after"]
         and len(main["complete_fixed_inputs_before"])==679
         and main["primary_present"] is False and main["complete_cleanup_errors"]==[]
         and main["current_constructor_and_qualifier_are_HELD"] is True
         and main["actual_Runtime_instance_constructed"] is False
         and main["actual_native_Owner_constructed"] is False
         and main["fresh_tracked_owner_source"]["complete_report"]["identity"]==identities["tracked"],
         "complete original322+18+7 source report and exact same-job tracked report")
    original_I=decode(fixed(FIXED["logical_fixture"]))
    pins={row["pin"]["path"]:row["pin"] for row in main["complete_fixed_inputs_before"].values()}
    need(pins=={pin["path"]:pin for pin in original_I["files"]},
         "all679 original SOURCE input pins from complete report")
    need(tracked["schema"]=="heptatorch.tracked-metadata-owner-preservation.actual-source-admission.v1"
         and tracked["status"]=="PASS_ACTUAL_TRACKED_METADATA_OWNER_CPYTHON_SOURCE_ONLY"
         and tracked["candidate_owner"]==FIXED["tracked_owner"]
         and tracked["component"]==FIXED["tracked_component"]
         and tracked["complete_source_input_count"]==len(tracked["complete_source_inputs"])==144
         and tracked["compiled_python_input_count"]==23
         and tracked["source_classifier_control_count"]==len(tracked["complete_classifier_source_controls"])==277
         and tracked["source_classifier_positive_count"]==97
         and tracked["source_classifier_fallback_count"]==180
         and all(row["status"]=="PASS" for row in tracked["complete_classifier_source_controls"])
         and tracked["tracked_metadata_dtypes"]==[0,1,2,4,5,6]
         and tracked["primary_present"] is False and tracked["complete_retention_errors"]==[]
         and tracked["public_whole_call_refusal_qualification"] is False,
         "complete exact tracked Owner SOURCE277 controls and whole144 input census")
    for report in (main,tracked):
        need(report["actual_CPython"] is True
             and report["actual_HIA_source_control_flow_interpreted"] is True
             and all(report[key] is False for key in ("actual_native","actual_Torch",
                 "actual_HIA_compiler","native_qualification_granted","full_PyTorch_qualification")),
             "historical actual SOURCE results grant no native or full PyTorch qualification")
    return dict(manifest=FIXED["historical123_manifest"],source_run=51446512745,
        source_job=158976921256,source_head=manifest["source_head"],
        complete_original_identities=identities,complete_parts=11,complete_bytes=4162100,
        original_raw_not_JSON_reserialized=True,CPython_arbitrary_precision_JSON_integers=True,
        original_main_controls=dict(methods=322,composition=18,report_boundary=7,tuple_fields=684),
        original_main_inputs=679,original_main_Python=270,
        original_tracked_classifier=dict(total=277,positive=97,fallback=180),
        original_tracked_inputs=144,original_tracked_Python=23,
        current_common_SOURCE_gate_granted=False,current_native_qualification_granted=False)


def require_current_activation(value=None, root=None, I=None, read=None):
    if root is None or I is None or read is None:
        raise RuntimeError(HELD_REASON)
    need(I["current_native_activation"]==NATIVE_FIXED["activation_guard"],
         "fixed complete actual activation program")
    raw=read(NATIVE_FIXED["activation_guard"])
    need(identity(raw)==wanted(NATIVE_FIXED["activation_guard"]),
         "all three actual current activation program identities")
    module=types.ModuleType("current_logical_tracked_native_activation")
    module.__file__=str(Path(root)/NATIVE_FIXED["activation_guard"]["path"])
    exec(compile(raw,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
    result=module.require_current_native_context(value)
    need(result["canonical_fixture"]["path"]==str(Path(NATIVE_FIXED["activation_guard"]["path"]).parent/"fixture-input.json")
         and result["current_final_programs"]==I["programs"]
         and result["composition"]["common_build_fixture"]==NATIVE_FIXED["fixture"]
         and result["reference_child_only"] is False
         and result["actual_Runtime_constructed"] is result["actual_native_Owner_constructed"] is
             result["actual_native_application"] is result["actual_Torch"] is
             result["numerical_qualification"] is result["old_image_qualification_transferred"] is
             result["full_PyTorch_qualification"] is False,
         "whole same-job canonical SOURCE and common build, pending original full native admission")
    return result


def verify(I, read):
    def fixed(pin):
        need(type(pin) is dict and set(pin)=={"path","blob_sha","bytes","sha256"}
             and type(pin["path"]) is str and type(pin["bytes"]) is int
             and (pin["bytes"]>0 or pin==FIXED["finite_empty_original"]),
             "complete immutable source pin")
        raw=read(pin)
        need(type(raw) is bytes and identity(raw)==wanted(pin),"complete source three identities")
        return raw
    need(I["schema"]=="heptatorch.public-logical.complete-native-canonical-fixture.v1"
         and I["status"]=="PENDING_ACTUAL_SOURCE_AND_NATIVE"
         and I["profile_contract"]["runtime_profile"]==PROFILE
         and I["profile_contract"]["admission_schema"]==ADMISSION_SCHEMA
         and I["common_build_fixture"]==I["build_fixture"]==NATIVE_FIXED["fixture"]
         and I["common_source_fixture"]==FIXED["common_fixture"]
         and I["native_build_programs"]==NATIVE_FIXED["programs"]
         and I["current_native_activation"]==NATIVE_FIXED["activation_guard"]
         and I["source_construction"]==FIXED["common_construction"]
         and I["owner_source"]==I["tracked_metadata_source"]==FIXED["tracked_owner"]
         and I["owner_component"]==FIXED["tracked_component"]
         and I["complete_core_unit_inputs"]==FIXED["complete_units"]
         and I["logical_frontend_component"]==FIXED["logical_frontend"]
         and I["whole_public_refusal_owner_scope"]==FIXED["refusal_scope"]
         and I["admitted_composition"] is None and I["native_execution_enabled"] is False,
         "one explicit complete held current canonical/common/profile composition")
    registry={}
    for pin in I["files"]:
        need(pin["path"] not in registry,"unique complete source registry")
        registry[pin["path"]]=pin
        fixed(pin)
    required=[FIXED[k] for k in ("common_READY","common_root_review","common_fixture",
        "common_construction","common_source_input","common_source_program","logical_fixture",
        "logical_verifier","logical_runtime","logical_qualifier","logical_profile","logical_component",
        "logical_frontend","tracked_owner","tracked_component","complete_units","finite_READY","runtime_base","historical123_manifest")]
    required+=list(FIXED["common_programs"].values())
    required+=[NATIVE_FIXED[key] for key in ("fixture","source_guard","admission_input","activation_guard")]
    required+=list(NATIVE_FIXED["programs"].values())
    required+=FIXED["common_operational_repair_pins"]
    required+=[row["pin"] for row in FIXED["finite_text_inputs"]]
    for pin in required+list(I["programs"].values()):
        need(registry.get(pin["path"])==pin,"all original and current source dependencies registered")
    common=decode(fixed(FIXED["common_fixture"]))
    construction=decode(fixed(FIXED["common_construction"]))
    need(common["programs"]=={k:FIXED["common_programs"][k] for k in ("prepare","build","gate")}
         and common["actual_current_native_suite_binding"] is None
         and common["actual_native_admission"] is None
         and common["native_execution_enabled"] is False
         and construction["main"]["external_calls"]==FIXED["native_counts"]["main_relocations"]
         and construction["main"]["all_calls"]==FIXED["native_counts"]["all_calls"]
         and construction["probe"]["external_calls"]==FIXED["native_counts"]["probe_relocations"],
         "reviewed common programs and exact source predictions without native admission")
    current_build=decode(fixed(NATIVE_FIXED["fixture"]))
    need(current_build["programs"]==NATIVE_FIXED["programs"]
         and current_build["dependencies"]["current_build_source_gate"]==NATIVE_FIXED["source_guard"]
         and current_build["current_build_activation"]["input"]==NATIVE_FIXED["admission_input"]
         and current_build["current_build_activation"]["fresh_same_job_SOURCE_required"] is True
         and current_build["current_build_activation"]["only_baseline_three_field_activation_permitted"] is True
         and current_build["current_build_activation"]["Runtime_admission_enabled"] is False
         and current_build["current_build_activation"]["numerical_qualification_enabled"] is False
         and current_build["native_execution_enabled"] is True
         and current_build["source_only"] is False and current_build["numerical_bundle"] is None
         and current_build["actual_tracked_common_build"] is None
         and current_build["actual_native_admission"] is None
         and current_build["actual_current_native_suite_binding"] is None,
         "exact current common build-only programs require their actual complete SOURCE gate")
    for key in ("base_source","base_native","source_construction","union_source_inputs","candidate_component",
                "complete_unit_inputs","owner_component","owner_source_input","complete_owner_probe_file",
                "runtime_base","source_spec","public_contract","native_tools"):
        need(current_build[key]==common[key], "unchanged original common source/build role "+key)
    for pin in current_build["files"]:
        need(registry.get(pin["path"])==pin, "complete current common build source closure")
        fixed(pin)
    current_common_input=decode(fixed(FIXED["common_source_input"]))
    need(current_common_input["schema"]=="heptatorch.public-logical-reductions.tracked-common.pipeline-source-input.v1"
         and current_common_input["program"]==FIXED["common_source_program"]
         and current_common_input["fixed"]["fixture"]==FIXED["common_fixture"]
         and current_common_input["scope"]["complete_code_fixture_literal_routes"]==63
         and current_common_input["scope"]["complete_code_fixture_routes"]==9
         and current_common_input["scope"]["current_native_entrypoints_HELD"] is True
         and current_common_input["complete_fixed_file_count"]==len(current_common_input["files"])==767
         and current_common_input["complete_fixed_Python_file_count"]==300,
         "current common descriptor repair input and exact63 literal scope")
    for pin in current_common_input["files"]:
        need(registry.get(pin["path"])==pin,"complete current common pipeline source input closure")
        fixed(pin)
    original_I=decode(fixed(FIXED["logical_fixture"]))
    verifier_raw=fixed(FIXED["logical_verifier"])
    prior=types.ModuleType("complete_original_logical_tracked_source_verifier")
    prior.__file__=FIXED["logical_verifier"]["path"]
    exec(compile(verifier_raw,prior.__file__,"exec",dont_inherit=True,optimize=0),prior.__dict__)
    original_proof=prior.verify(original_I,fixed)
    need(original_proof["status"]=="PASS_COMPLETE_SOURCE_RELATIONS_NATIVE_HELD"
         and original_proof["composition"]==FIXED["logical_component"]
         and original_proof["runtime"]==FIXED["logical_runtime"]
         and original_proof["original_trial_and_byte_equality_unchanged"] is True,
         "complete original logical/tracked source verifier executed")
    component=decode(fixed(I["runtime_loading_component"]))
    need(component["schema"]=="heptatorch.public-logical.complete-held-native-source-component.v1"
         and component["status"]=="SOURCE_COMPOSED_NATIVE_HELD"
         and component["runtime"]==I["programs"]["runtime_candidate"]
         and component["qualifier"]==I["programs"]["qualifier"]
         and component["common_fixture"]==NATIVE_FIXED["fixture"]
         and component["reviewed_common_source_fixture"]==FIXED["common_fixture"]
         and component["native_build_programs"]==NATIVE_FIXED["programs"]
         and component["current_native_activation"]==NATIVE_FIXED["activation_guard"]
         and component["original_logical_source_component"]==FIXED["logical_component"]
         and component["native_counts"]==FIXED["native_counts"]
         and component["finite_counts"]==FIXED["finite_counts"]
         and component["whole_public_refusal_owner_scope"]==FIXED["refusal_scope"]
         and component["full_parent_routes"] is True
         and component["current_native_admission"] is None,
         "complete explicit component matches canonical bindings")
    for route in component["complete_code_routes"]:
        before=fixed(route["before"]);after=fixed(route["after"])
        need(replay(before,route["edits"])==after,"whole candidate forward byte replay")
        inverse=after
        for edit in reversed(route["edits"]):
            old,new=edit["old"].encode("utf-8"),edit["new"].encode("utf-8")
            need(new and inverse.count(new)==edit["count"],"whole inverse exact anchor")
            inverse=inverse.replace(new,old)
        need(inverse==before,"whole candidate inverse byte replay")
        if route["after"]["path"].endswith(".py"):
            compile(after,route["after"]["path"],"exec",dont_inherit=True,optimize=0)
    original_raw=fixed(FIXED["logical_runtime"])
    runtime_raw=fixed(I["programs"]["runtime_candidate"])
    before,after=definitions(original_raw),definitions(runtime_raw)
    need(set(before)==set(after) and len(before)==len(after)==216
         and len({key[0] for key in before})==215,
         "all216 complete declaration occurrences and215 qualified names preserved")
    changed={key for key in before if before[key]!=after[key]}
    need(changed=={("Runtime.__init__",0,()),("Runtime._load",0,())},
         "only the complete constructor and load declarations change")
    grad=[key for key in before if key[0]=="Tensor.grad"]
    need(grad==[("Tensor.grad",0,("property",)),("Tensor.grad",1,("grad.setter",))]
         and all(before[key]==after[key] for key in grad),
         "both original grad getter and setter occurrences retain complete decorator and body bytes")
    accessor_proof=[dict(declaration=declaration_record(key),
        complete_before=identity(before[key]),complete_after=identity(after[key]),
        complete_source_before=before[key].decode("utf-8","strict"),
        complete_source_after=after[key].decode("utf-8","strict"),
        whole_original_accessor_unchanged=True) for key in grad]
    finite_ready=decode(fixed(FIXED["finite_READY"]))
    need(len(finite_ready["payloads"])==57,"all57 original finite source and binary payloads")
    binary=[row["after"] for row in finite_ready["payloads"] if row["after"]["path"].endswith(".bin")]
    need(len(binary)==23 and sum(pin["bytes"] for pin in binary)==131192
         and [pin for pin in binary if pin["bytes"]==0]==[FIXED["finite_empty_original"]],
         "all23 exact original binary roles and one fixed empty file")
    for payload in finite_ready["payloads"]:
        pin=payload["after"]
        need(registry.get(pin["path"])==pin,"complete original finite payload registry")
        fixed(pin)
    program_rows=[row for row in FIXED["finite_text_inputs"] if not row["role"].startswith(("plan:","fixture:"))]
    plan_rows=[row for row in FIXED["finite_text_inputs"] if row["role"].startswith("plan:")]
    fixture_rows={row["role"][8:]:row for row in FIXED["finite_text_inputs"] if row["role"].startswith("fixture:")}
    need(len(program_rows)==7 and len(plan_rows)==len(fixture_rows)==8,
         "all original seven helpers and eight plan/fixture pairs")
    sums=dict(calls=0,reference=0,cold=0,native=0,torch=0)
    plan_proofs=[]
    for row in plan_rows:
        key=row["role"][5:]
        plan=decode(fixed(row["pin"]));fixture=decode(fixed(fixture_rows[key]["pin"]))
        need(plan["child_timeout_seconds"]==fixture["child_timeout_seconds"]==600
             and plan["native_children"]==fixture["native_children"]==2
             and plan["reference_children"]==fixture["reference_children"]==1
             and plan["whole_public_refusal_owner_equality_required"] is True
             and plan["tracked_refusal_rows_may_not_be_omitted"] is True
             and fixture["composition"] is None and plan["activation_profile"] is None
             and fixture["paired_cases_per_child"]==plan["paired_case_count"]
             and fixture["native_reference_comparisons"]==plan["native_reference_comparisons"]
             and fixture["native_cold_consistency_checks"]==plan["native_cold_consistency_checks"],
             "whole original finite and strict tracked refusal contract remains held")
        for pin in fixture["files"]:
            need(registry.get(pin["path"])==pin,"complete original finite fixture input closure")
            fixed(pin)
        sums["calls"]+=plan["paired_case_count"];sums["reference"]+=plan["native_reference_comparisons"]
        sums["cold"]+=plan["native_cold_consistency_checks"];sums["native"]+=plan["native_children"]
        sums["torch"]+=plan["reference_children"]
        plan_proofs.append(dict(key=key,plan=row["pin"],fixture=fixture_rows[key]["pin"],
            paired=plan["paired_case_count"],reference=plan["native_reference_comparisons"],
            cold=plan["native_cold_consistency_checks"],child_seconds=600))
    need(sums==dict(calls=840,reference=1680,cold=840,native=16,torch=8),
         "full original1680 reference and840 cold comparisons preserved")
    historical=verify_historical123(fixed)
    evidence={key:None for key in (
         "historical123_complete_original_reports","current_common_SOURCE_complete_report",
         "current_logical_SOURCE_complete_report","current_tracked_SOURCE_complete_report",
         "new_canonical_SOURCE_complete_report","two_cold_build_complete_report",
         "current_native_admission","current_finite_numeric_qualification")}
    evidence["historical123_complete_original_reports"]=FIXED["historical123_manifest"]
    need(I["required_actual_evidence"]==evidence,
         "only whole historical123 reports are present; current activation evidence stays absent")
    proof=dict(component,source_verifier_status="PASS_COMPLETE_HELD_NATIVE_COMPOSITION_SOURCE",
        original_complete_logical_source_verification=original_proof,
        complete_historical123_original_report_verification=historical,
        complete_runtime_declarations=len(before),unchanged_runtime_declarations=len(before)-len(changed),
        complete_runtime_qualified_names=len({key[0] for key in before}),
        preserved_duplicate_accessor_declarations=accessor_proof,
        changed_runtime_declarations=[declaration_record(key) for key in sorted(changed)],
        complete_original_finite_plans=plan_proofs,
        complete_original_finite_programs=[row["pin"] for row in program_rows],
        actual_native=False,actual_Torch=False,actual_HIA_compiler=False,
        native_admission_granted=False,old_qualification_transferred=False)
    original_loading_base=fixed(FIXED["runtime_base"])
    need(I["runtime_base"]==FIXED["runtime_base"],"entire original installed Tensor loading predecessor")
    return proof,original_loading_base,runtime_raw
