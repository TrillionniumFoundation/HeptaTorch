#!/usr/bin/env python3
"""Execute the entire fixed3424-to3434 legacy F32 leaf202 composition and original-budget partition."""
import argparse
import base64
import hashlib
import json
import os
import re
from pathlib import Path
import stat
import subprocess
import sys
import traceback
import types
import zlib

CONFIG = json.loads(r'''{"namespace":"tools/current_runtime/legacy_f32_leaf202_partition3434_v1","component":"tools/current_runtime/legacy_f32_leaf202_partition3434_v1","parent":{"bytes":11231517,"sha256":"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"},"candidate":{"bytes":11274792,"sha256":"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"},"parent_parts":[{"path":"reports/rankn_f32_dag3424_v1/source-single-owner-v1/aggregate.part-0.hepta","bytes":3000000,"sha256":"a3f875c4878f186a847450032bc06dbd7bbcecdd160b8fc3de4f33f2176528c7"},{"path":"reports/rankn_f32_dag3424_v1/source-single-owner-v1/aggregate.part-1.hepta","bytes":3000000,"sha256":"7060fa941d4cd2891ada77579bd4ebbce8cb225179509e1e03ad4aa2d521a1c9"},{"path":"reports/rankn_f32_dag3424_v1/source-single-owner-v1/aggregate.part-2.hepta","bytes":3000000,"sha256":"d087437100b32d5cd203eac8a42ce13d171a847188395e2bb787bb8b886666e6"},{"path":"reports/rankn_f32_dag3424_v1/source-single-owner-v1/aggregate.part-3.hepta","bytes":2231517,"sha256":"871a15fc9b2f2cbae7c5b49fbc164c87e6026e2cd7dfe2e9f4843560189f4938"}],"candidate_parts":[{"path":"reports/legacy_f32_leaf202_3434_v1/source-v1/aggregate.part-0.hepta","bytes":3000000,"sha256":"a3f875c4878f186a847450032bc06dbd7bbcecdd160b8fc3de4f33f2176528c7"},{"path":"reports/legacy_f32_leaf202_3434_v1/source-v1/aggregate.part-1.hepta","bytes":3000000,"sha256":"7060fa941d4cd2891ada77579bd4ebbce8cb225179509e1e03ad4aa2d521a1c9"},{"path":"reports/legacy_f32_leaf202_3434_v1/source-v1/aggregate.part-2.hepta","bytes":3000000,"sha256":"d087437100b32d5cd203eac8a42ce13d171a847188395e2bb787bb8b886666e6"},{"path":"reports/legacy_f32_leaf202_3434_v1/source-v1/aggregate.part-3.hepta","bytes":2274792,"sha256":"cb6e5e96c708fafb29a523d51792e4931f89729e4f577af31d2361fd911668ea"}],"new_component_files":[{"path":"tools/current_runtime/legacy_f32_leaf202_partition3434_v1/partition_portable.py","bytes":7662,"sha256":"5851138f41553803746ce156beed2d7bc8eb5e521d8845ceedf66f16d8f884d2"},{"path":"tools/current_runtime/legacy_f32_leaf202_partition3434_v1/build_portable.py","bytes":18770,"sha256":"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"},{"path":"tools/current_runtime/legacy_f32_leaf202_partition3434_v1/original_partition_portable.py","bytes":6372,"sha256":"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"},{"path":"tools/current_runtime/legacy_f32_leaf202_partition3434_v1/partition-derivation.json","bytes":19989,"sha256":"89e1d906e482874aabbb6d722c258a1c37128aa2de767f167725278b96c88d26"},{"path":"tools/current_runtime/legacy_f32_leaf202_partition3434_v1/complete-plan.json","bytes":1844810,"sha256":"04900acd87cf7b953c00a2727d218d800cfa3f7151c883e6a375557fdf345345"},{"path":"tools/current_runtime/legacy_f32_leaf202_partition3434_v1/plan.js","bytes":9505,"sha256":"9d4d726c9290bee95bcb3370b9d0fdb6dde0c72d3da605b5a0006a6e13157073"},{"path":"tools/current_runtime/legacy_f32_leaf202_partition3434_v1/compose.py","bytes":10737,"sha256":"bf0b5f9c3f625250f1589b4db1b9187b7b470b8e8f575d820f9123606eedac20"},{"path":"tools/current_runtime/legacy_f32_leaf202_partition3434_v1/source-graft.json","bytes":48980,"sha256":"a801499dff9eb840094f5f64eff6001f48e17644f46d0c54cd8d79be8bf9823a"}],"existing_inputs":[{"path":"tools/current_runtime/source/units/rng03.hepta","bytes":23515,"sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},{"path":"tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta","bytes":19708,"sha256":"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/basis-source-checker.py","bytes":9493,"sha256":"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/basis-call-checker.py","bytes":12760,"sha256":"2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/basis-ssa-slot-checker.py","bytes":3762,"sha256":"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"},{"path":"reports/legacy_f32_leaf202_3434_v1/source-v1/source-parts.json","bytes":2415,"sha256":"b92803004e2f6c652584a658de80af3df4871b6dec8ef78c6579a121cd8b440f"},{"path":"reports/legacy_f32_leaf202_3434_v1/source-v1/complete-composition.json","bytes":116710,"sha256":"dede7a63392367d8cac3d6a4a0d416566e29964e9e4a11b197f80f6d9b424fd4"},{"path":"reports/legacy_f32_leaf202_3434_v1/source-v1/candidate-package.json","bytes":2519202,"sha256":"c1a1ea449ff972419420ee5c0bdbef21c2c47b925593f3e80aad9a9e4ee87510"}],"original_limits":{"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,"blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,"link_bytes":8388608,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096},"original_old_units":65,"expected_new_units":62,"prefix":"legacy202_3434_v1","profile":"legacy-f32-leaf202-3434-v1","changed_functions":["ranknmmad3128_query_lookup"],"added_functions":["ranknlegacy202_storage_rows","ranknlegacy202_private_span","ranknlegacy202_page_disjoint","ranknlegacy202_layout","ranknlegacy202_work_zero","ranknlegacy202_table_count","ranknlegacy202_parent_refs","ranknlegacy202_leaf_lifecycle","ranknlegacy202_leaf_state_valid","ranknlegacy202_query_lookup"],"strict_affected":{"ranknlegacy202_storage_rows":{"bytes":3234,"sha256":"867def29234b1b30aeedeff4938f8d6bd1a2927d65c23207f4a552740d86e97a","blocks":11,"edges":15,"assignments":46,"terminators":11,"instructions":57,"calls":9,"maximum_block_arguments":7,"effects":["read","write","trap"]},"ranknlegacy202_private_span":{"bytes":3324,"sha256":"5bbc8f3802ddca4ade128692916852da3cb71fc827623690f5a041251bbe0c4b","blocks":8,"edges":12,"assignments":58,"terminators":8,"instructions":66,"calls":12,"maximum_block_arguments":6,"effects":["read","write","trap"]},"ranknlegacy202_page_disjoint":{"bytes":1349,"sha256":"7b219b133219ecec13a57071a7423bcb0d4881b9db176fe46b562ce26fdc9218","blocks":6,"edges":6,"assignments":18,"terminators":6,"instructions":24,"calls":1,"maximum_block_arguments":4,"effects":["read","write","trap"]},"ranknlegacy202_layout":{"bytes":4360,"sha256":"1102a4441d366e5c97321e8f6a97320059c44564c98e1fff7db40f0f1d3cb6da","blocks":15,"edges":23,"assignments":72,"terminators":15,"instructions":87,"calls":12,"maximum_block_arguments":4,"effects":["read","write","trap"]},"ranknlegacy202_work_zero":{"bytes":3974,"sha256":"58d6fcba146cbf7f49e4200350dc99788abf92e95c39b22557625a21411034f1","blocks":11,"edges":14,"assignments":70,"terminators":11,"instructions":81,"calls":16,"maximum_block_arguments":4,"effects":["read","write","trap"]},"ranknlegacy202_table_count":{"bytes":2895,"sha256":"38ec3d0c7c9c85c3457be3d9d61cef3265975653f631ca07c087bf5121bc508a","blocks":9,"edges":14,"assignments":46,"terminators":9,"instructions":55,"calls":10,"maximum_block_arguments":5,"effects":["read","write","trap"]},"ranknlegacy202_parent_refs":{"bytes":4732,"sha256":"4b844b43cfcbe59dee7fe602d4be509267cc8925117780e01ec0c06c575f1b03","blocks":17,"edges":24,"assignments":51,"terminators":17,"instructions":68,"calls":7,"maximum_block_arguments":6,"effects":["read","write","trap"]},"ranknlegacy202_leaf_lifecycle":{"bytes":3459,"sha256":"8e1cc6441ecec132b76e3b0e6a551771b6a7cb95f0b1ed6628a1de0630a138aa","blocks":8,"edges":10,"assignments":66,"terminators":8,"instructions":74,"calls":11,"maximum_block_arguments":6,"effects":["read","write","trap"]},"ranknlegacy202_leaf_state_valid":{"bytes":12722,"sha256":"93937cb3eb77560e33b829b300724a3d52304589e9cf768bdf96ee1fc264c4cb","blocks":8,"edges":12,"assignments":287,"terminators":8,"instructions":295,"calls":69,"maximum_block_arguments":3,"effects":["read","write","trap"]},"ranknlegacy202_query_lookup":{"bytes":3222,"sha256":"669868f827a935354888fb38f27572f07c22ab5a9aae020ac1ee9f54b08658b8","blocks":13,"edges":20,"assignments":34,"terminators":13,"instructions":47,"calls":12,"maximum_block_arguments":2,"effects":["read","write","trap"]},"ranknmmad3128_query_lookup":{"bytes":878,"sha256":"1450d30c56227bc617d1435aa998631acafbea7c5f8392da487e22c7dced9c8d","blocks":5,"edges":4,"assignments":8,"terminators":5,"instructions":13,"calls":3,"maximum_block_arguments":3,"effects":["read","write","trap"]}},"protected_functions":{"rng_command":{"bytes":25166,"sha256":"803cfad98a90d3b20e00896006bf14db8ce7065588a00d138fea448fb9c1fcc1"},"owner69_f32_strided_view":{"bytes":2792,"sha256":"198ae5254cd0991e52eed3467bf05c711893c47b777e3fa2b92f5073b34f3bfb"},"rankn_command":{"bytes":14127,"sha256":"6224a9a8247ca470b5fd053b4add20663bdcc4dc4ac526f5fe2258682386a25d"},"rankngraph147_query_lookup":{"bytes":3177,"sha256":"476505b8e53f4653cf91267ba66a4df37aa21646eaedf210d5498b550c3c7e3e"},"ranknshared147_query_lookup":{"bytes":2272,"sha256":"f1ab963fa9eeb11d67e5be61a4dd06b75ad096503e4c2aed0b57f4c333c4ca94"},"u1524_rankn_fill_lookup":{"bytes":907,"sha256":"d46e703e06e589c3b0096758b863ce7256429551f569e3396405dc187572c526"},"u1524_rankn_fill_admit":{"bytes":620,"sha256":"c333bb6858cbd9e2fd53a33ba7adb350ac104a4896ac11def464133b6af5f850"},"f64ranknfill3219_candidate":{"bytes":1021,"sha256":"c765f5bd88884ee5155df618b28f8a6fce3c3af288a3d6c5f07f0b5b647b985d"},"u1524_rankn_fill_tensor":{"bytes":4052,"sha256":"e563c669b667910251ebabd89900ac6dc6e2208063d400a4a29af03161950e60"},"u1524_rankn_fill_address":{"bytes":2841,"sha256":"3199d9da83fa69b2ab178c475540884e0950fca2660fa10cd6b4f87310e4b76e"},"version_can_bump":{"bytes":1012,"sha256":"70e9b684e4d35b1b49577fafbc0e2db28b81ad7022fd7a553e902513e8aa6159"},"bump_version":{"bytes":835,"sha256":"9c6ae5bae12f55349f523a25d6de8b9cd925826c008bc0e0a6e4de9b57ffc02e"},"typed_store":{"bytes":835,"sha256":"cf31a6d2a1026a2681271dc9ca4af5dc387f71e0b6ecb2ef7687de41671ea0eb"}},"fixed_input_count":24,"expected_whole_body_transactions":[{"ordinal":0,"kind":"replace","name":"ranknmmad3128_query_lookup","offset":10346960,"complete_before":{"bytes":874,"sha256":"3e9fdbe56e7633086a72fc8e093899297df520466572b5a67d5abfa5de5251e1"},"complete_after":{"bytes":878,"sha256":"1450d30c56227bc617d1435aa998631acafbea7c5f8392da487e22c7dced9c8d"},"original":{"bytes":11231517,"sha256":"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"},"derived":{"bytes":11231521,"sha256":"4551c599529d2ebfce43e622d3e8086f1b7c76853938f526b54c54b9efeb500f"},"whole_global_forward":true,"whole_coordinate_forward":true,"whole_global_inverse":true,"whole_coordinate_inverse":true},{"ordinal":1,"kind":"append","name":null,"offset":11231521,"complete_before":{"bytes":0,"sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},"complete_after":{"bytes":43271,"sha256":"65b9cf34425cacda9066724a2348547ca94a7e20a9391483223e4022cc751ed0"},"original":{"bytes":11231521,"sha256":"4551c599529d2ebfce43e622d3e8086f1b7c76853938f526b54c54b9efeb500f"},"derived":{"bytes":11274792,"sha256":"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"},"whole_global_forward":true,"whole_coordinate_forward":true,"whole_global_inverse":true,"whole_coordinate_inverse":true}],"candidate_index_path":"reports/legacy_f32_leaf202_3434_v1/source-v1/source-parts.json","candidate_composition_path":"reports/legacy_f32_leaf202_3434_v1/source-v1/complete-composition.json","candidate_package_path":"reports/legacy_f32_leaf202_3434_v1/source-v1/candidate-package.json","inherited_strict_affected":{"ranknf32dag_allocate_admit":{"bytes":2087,"sha256":"5730fb0bec90b6934216747660330f03498a3596bf1911ffbb73114a73b41fc1","blocks":7,"edges":8,"assignments":35,"terminators":7,"instructions":42,"calls":9,"maximum_block_arguments":2,"effects":["read","write","trap"]},"ranknf32dag_allocate":{"bytes":5508,"sha256":"a0818bafeaab75d839abb1a3c90765c8ead01b79826348337ac70ca656fb6fa3","blocks":15,"edges":22,"assignments":61,"terminators":15,"instructions":76,"calls":21,"maximum_block_arguments":9,"effects":["read","write","trap"]},"ranknf32dag_sum":{"bytes":1183,"sha256":"89861c80580dac5db54872905d80e5b2c0ee77aac2c22792faecffcc2cbeb958","blocks":6,"edges":6,"assignments":15,"terminators":6,"instructions":21,"calls":4,"maximum_block_arguments":4,"effects":["read","write","trap"]},"ranknf32dag_copy_leaf":{"bytes":2464,"sha256":"7286a207a827b30251d9869e2156c976559a58a0aae9e47c62b6bf96113db007","blocks":9,"edges":12,"assignments":30,"terminators":9,"instructions":39,"calls":11,"maximum_block_arguments":4,"effects":["read","write","trap"]},"ranknf32dag_leaf":{"bytes":1317,"sha256":"8ee52a6806248ab9c4ee332db2685c5a9f58ad9405c67cc7ce40a90f235f15a1","blocks":5,"edges":6,"assignments":14,"terminators":5,"instructions":19,"calls":5,"maximum_block_arguments":3,"effects":["read","write","trap"]},"ranknf32dag_deposit":{"bytes":7292,"sha256":"22296f35346ab807ff68cdabecf80fd9e99ce6474de1cb7fa5ecc73d0e9e9d8c","blocks":16,"edges":23,"assignments":107,"terminators":16,"instructions":123,"calls":25,"maximum_block_arguments":8,"effects":["read","write","trap"]},"ranknf32dag_copy_seed":{"bytes":3588,"sha256":"bd8028349d4af03ced466a254d1af588c1260fb14b81174175996fd95e4ac116","blocks":11,"edges":13,"assignments":37,"terminators":11,"instructions":48,"calls":11,"maximum_block_arguments":8,"effects":["read","write","trap"]},"ranknf32dag_selected":{"bytes":1899,"sha256":"6501bbe72c917923fe1b71360b06da1e96ba1c181eb0355553db8666acdb9438","blocks":5,"edges":6,"assignments":39,"terminators":5,"instructions":44,"calls":7,"maximum_block_arguments":3,"effects":["read","write","trap"]},"ranknf32dag_node_local":{"bytes":5439,"sha256":"afa3243bebb5001797440785398d8b0d2854de8e2d78cf33ebcb2d224ad9b97d","blocks":7,"edges":10,"assignments":113,"terminators":7,"instructions":120,"calls":30,"maximum_block_arguments":6,"effects":["read","write","trap"]},"ranknf32dag_parent":{"bytes":495,"sha256":"61b61bf989878d5e5a276e886261f4da97a7834f5f7e5ad3a99894b96953b242","blocks":3,"edges":2,"assignments":5,"terminators":3,"instructions":8,"calls":2,"maximum_block_arguments":2,"effects":["read","write","trap"]},"ranknf32dag_mark_parent":{"bytes":736,"sha256":"b72dde3f9193d7c25847dc5b733613128a5b8688bfcc07e120d2d9c82cab813f","blocks":3,"edges":2,"assignments":10,"terminators":3,"instructions":13,"calls":4,"maximum_block_arguments":2,"effects":["read","write","trap"]},"ranknf32dag_graph":{"bytes":7061,"sha256":"8941ae686d1a9a604b0ec826d6e2d23372e70bd54d903b72af77fe82c461295e","blocks":17,"edges":27,"assignments":77,"terminators":17,"instructions":94,"calls":21,"maximum_block_arguments":5,"effects":["read","write","trap"]},"ranknf32dag_words":{"bytes":3280,"sha256":"5d1c5c1e1b7f305c0bf4f92ba14c1628cec5f46fd8a6283e4e2d434d1719e991","blocks":9,"edges":10,"assignments":43,"terminators":9,"instructions":52,"calls":12,"maximum_block_arguments":8,"effects":["read","write","trap"]},"ranknf32dag_input":{"bytes":1294,"sha256":"c151240c0c25abc74ad97c58e3cf5951393afa1a1a3bad529c99011a2c386306","blocks":5,"edges":4,"assignments":15,"terminators":5,"instructions":20,"calls":5,"maximum_block_arguments":2,"effects":["read","write","trap"]},"ranknf32dag_admit":{"bytes":730,"sha256":"3a2620e546e72847a6e4c974404827d12b2f9c0a891b38a9f5eafb71586b0cba","blocks":4,"edges":4,"assignments":8,"terminators":4,"instructions":12,"calls":3,"maximum_block_arguments":3,"effects":["read","write","trap"]},"ranknf32dag_tensor":{"bytes":16011,"sha256":"13d6813532e1952264beb2a8d5b3308a12644abe0a02ecd5567e29c29f962e06","blocks":25,"edges":38,"assignments":196,"terminators":25,"instructions":221,"calls":37,"maximum_block_arguments":14,"effects":["read","write","trap"]},"ranknf32dag_make":{"bytes":3114,"sha256":"ecf54a9efa2879080bd928b85f36a051b2458ae7285d3477cb3d095b9fd37ed3","blocks":9,"edges":10,"assignments":53,"terminators":9,"instructions":62,"calls":17,"maximum_block_arguments":4,"effects":["read","write","trap"]},"ranknf32dag_previous_node":{"bytes":1604,"sha256":"ac78e356ca770e84f02033844dd976c68ce03d4fd6b4b30fe7d91f3eeef5afed","blocks":5,"edges":4,"assignments":30,"terminators":5,"instructions":35,"calls":6,"maximum_block_arguments":2,"effects":["read","write","trap"]},"ranknf32dag_previous_selected":{"bytes":2369,"sha256":"69654398b360451b04bd731827db2c7584965e90840f699c3f0edb08f2f4e70d","blocks":5,"edges":6,"assignments":50,"terminators":5,"instructions":55,"calls":12,"maximum_block_arguments":3,"effects":["read","write","trap"]},"ranknf32dag_previous_command_argument":{"bytes":1516,"sha256":"7048d93dd19593f4a20243c6839af1d186034288a3fcfa55f3edba4421c93559","blocks":6,"edges":6,"assignments":13,"terminators":6,"instructions":19,"calls":3,"maximum_block_arguments":5,"effects":["read","write","trap"]},"ranknf32dag_needs_pair":{"bytes":2611,"sha256":"3750b927427b93fef34c1d789850fbe034e4e08b6e173ade2904306dacd66914","blocks":6,"edges":9,"assignments":41,"terminators":6,"instructions":47,"calls":12,"maximum_block_arguments":4,"effects":["read","write","trap"]},"ranknf32dag_public_matmul":{"bytes":572,"sha256":"e6cc43bb24301cdfa6867c6eb935d0df72f3faf84c4d3876ba1819bb4faaf05e","blocks":3,"edges":2,"assignments":5,"terminators":3,"instructions":8,"calls":3,"maximum_block_arguments":3,"effects":["read","write","trap"]},"ranknf32dag_contribution":{"bytes":6397,"sha256":"03a4483b51765c24d9d5bb5672909175b19772b1191d84973e9fe2e5bec3afd9","blocks":5,"edges":6,"assignments":125,"terminators":5,"instructions":130,"calls":35,"maximum_block_arguments":8,"effects":["read","write","trap"]},"ranknf32dag_matmul_backward":{"bytes":3726,"sha256":"d50823794d22733e230967193e5b6a9e53eec201d3a4dfe6052850730ce5c60e","blocks":7,"edges":10,"assignments":37,"terminators":7,"instructions":44,"calls":12,"maximum_block_arguments":8,"effects":["read","write","trap"]},"ranknf32dag_apply":{"bytes":2448,"sha256":"e7857fb22ffc461b77173bf2c4673dbc163e0e2f999499f93387aac3802b66e7","blocks":8,"edges":8,"assignments":19,"terminators":8,"instructions":27,"calls":7,"maximum_block_arguments":6,"effects":["read","write","trap"]},"ranknf32dag_run":{"bytes":6181,"sha256":"d930be86d34a04e10ab6caedbd3a600b4c0a2adbb8ac7fe54dcf9036c518d884","blocks":12,"edges":17,"assignments":75,"terminators":12,"instructions":87,"calls":18,"maximum_block_arguments":11,"effects":["read","write","trap"]},"ranknf32dag_check":{"bytes":1841,"sha256":"210a6255dc5141998e3e0738b3363a791420884e65c4314fa3a3ed5a223a2f58","blocks":9,"edges":8,"assignments":29,"terminators":9,"instructions":38,"calls":9,"maximum_block_arguments":3,"effects":["read","write","trap"]},"ranknf32dag_execute":{"bytes":8678,"sha256":"31fa581a931c1681cecd7f7bd73419fdfe26a015f0428cb8c6e868b8f8318470","blocks":22,"edges":33,"assignments":91,"terminators":22,"instructions":113,"calls":23,"maximum_block_arguments":12,"effects":["read","write","trap"]},"ranknf32dag_extended":{"bytes":999,"sha256":"c5a8c7318d6aedca599addcf30da154c646dbb8a45d6d632734a339af7a26340","blocks":4,"edges":5,"assignments":12,"terminators":4,"instructions":16,"calls":5,"maximum_block_arguments":3,"effects":["read","write","trap"]},"ranknf32dag_previous_backward_command":{"bytes":2334,"sha256":"1fa251d1bd39b1e8e77101b46bec8352da3a9568016b63844d063395f80f1490","blocks":9,"edges":10,"assignments":19,"terminators":9,"instructions":28,"calls":6,"maximum_block_arguments":5,"effects":["read","write","trap"]},"command_argument":{"bytes":2115,"sha256":"b0bd9e991ed03e824f740363a0741f747601cbb6dba627281f89aa66299b4193","blocks":6,"edges":7,"assignments":23,"terminators":6,"instructions":29,"calls":6,"maximum_block_arguments":6,"effects":["read","write","trap"]},"backward_command":{"bytes":2659,"sha256":"d8f48ab68e56ceb45b1c466c2fe0450d64c8ac56aa90bfd9b68f02bc7e049edf","blocks":9,"edges":11,"assignments":22,"terminators":9,"instructions":31,"calls":7,"maximum_block_arguments":6,"effects":["read","write","trap"]},"softmin_protocol_previous_command":{"bytes":39840,"sha256":"f99bcb7668179a79054ba493deb6cc655d4ef0c7bc77c5e0898d79b6b394386e","blocks":99,"edges":146,"assignments":390,"terminators":99,"instructions":489,"calls":113,"maximum_block_arguments":16,"effects":["read","write","trap"]},"ranknmmad3128_selected":{"bytes":464,"sha256":"08ca71d17809106609f396c7792a5145d35ebc6018b737a84d8d852cf08dae05","blocks":3,"edges":2,"assignments":5,"terminators":3,"instructions":8,"calls":2,"maximum_block_arguments":2,"effects":["read","write","trap"]},"ranknmmad3128_node":{"bytes":456,"sha256":"6983d7f8863d99815e8264ebeb493e052763d90133a124fe14a2910784bf7e87","blocks":3,"edges":2,"assignments":5,"terminators":3,"instructions":8,"calls":2,"maximum_block_arguments":2,"effects":["read","write","trap"]}},"inherited_strict_functions":["ranknf32dag_allocate_admit","ranknf32dag_allocate","ranknf32dag_sum","ranknf32dag_copy_leaf","ranknf32dag_leaf","ranknf32dag_deposit","ranknf32dag_copy_seed","ranknf32dag_selected","ranknf32dag_node_local","ranknf32dag_parent","ranknf32dag_mark_parent","ranknf32dag_graph","ranknf32dag_words","ranknf32dag_input","ranknf32dag_admit","ranknf32dag_tensor","ranknf32dag_make","ranknf32dag_previous_node","ranknf32dag_previous_selected","ranknf32dag_previous_command_argument","ranknf32dag_needs_pair","ranknf32dag_public_matmul","ranknf32dag_contribution","ranknf32dag_matmul_backward","ranknf32dag_apply","ranknf32dag_run","ranknf32dag_check","ranknf32dag_execute","ranknf32dag_extended","ranknf32dag_previous_backward_command","command_argument","backward_command","softmin_protocol_previous_command","ranknmmad3128_selected","ranknmmad3128_node"],"required_original_offsets":{"absf":32843,"alloc":60719,"binary_saved_audit":1670584,"binary_saved_base":1657984,"cloneoverlap_leaf_valid":8752723,"cloneoverlap_previous_rankn_descriptor_valid":8770395,"cloneretain2611_core_structure":8125940,"descriptor_page":422739,"dptr":60244,"dtype_audit":1484523,"dtype_original_gradient_audit":1371772,"dtype_width":1473984,"f64_dtype_audit":2324010,"f64ad_audit_node":8044971,"f64ad_binding_valid":8046327,"f64ad_geometry":8056727,"f64ad_node_valid":8068789,"f64ad_previous_scalar_previous_dtype_audit":8081830,"f64ad_saved_valid":8100191,"f64binaryad_node_valid":11055814,"f64binaryad_previous_f64ad_node_valid":11078150,"f64elementary3112_local_node_valid":10128004,"f64elementary3112_parent_geometry_valid":10143541,"f64elementarymm3131_previous_f64mmad2806_leaf_base":10386446,"f64inplacead_constant_valid":10014836,"f64inplacead_leaf_valid":10027125,"f64inplacead_node_valid":10032332,"f64inplacead_previous_f64ad_node_valid":10043586,"f64mixed3118_chain_valid":10166820,"f64mixed3118_step_valid":10170774,"f64mmad2806_clone_saved_empty":9552027,"f64mmad2806_clone_valid":9552387,"f64mmad2806_leaf_base":9482086,"f64mmad2806_leaf_valid":9484076,"f64mmad2806_node_valid":9500184,"f64mmad2806_previous_f64ad_node_valid":9567056,"f64mmad2806_save_valid":9487660,"f64mmad2806_shape_valid":9490844,"fold_view":501825,"get4":56998,"getw":55393,"gradient_audit":937001,"gradient_parent_count":673768,"gradient_shape_matches":901395,"graph_audit":888818,"graph_edge_enabled":884485,"graph_parent_at":883381,"half_dtype_audit":2378180,"halfad2774_geometry":9291982,"halfad2774_leaf_valid":9293943,"halfclone2806_audit_node":9330929,"halfclone2806_binding_valid":9314897,"halfclone2806_clone_structure":9317119,"halfclone2806_global_dtype_audit":9331484,"halfclone2806_gradient_value_valid":9314082,"halfclone2806_node_valid":9329315,"halfclone2806_previous_halfad2774_leaf_valid":9303152,"halfgraph2914_saved_state":9930987,"halfgraph2914_unary_structure":9918430,"halfmmad2962_leaf_valid":9766170,"halfmmad2962_node_valid":9778931,"halfmmad2962_previous_halfclone2806_audit_node":9837104,"halfmmad2962_previous_u1542_rankn_adview_admit":9837628,"halfmmad2962_save_valid":9766405,"halfmmad2962_shape_valid":9769590,"halfscalar2975_constant_valid":9956073,"halfscalar2975_multiply_structure":9960216,"halfscalar2975_saved_state":9972603,"history_audit":1556392,"history_order":1519079,"leaflayout2849_dense":9207914,"leaflayout2849_geometry":9206410,"leaflayout2849_gradient_valid":9256873,"leaflayout2849_nonoverlap":9242797,"leaflayout2849_previous_gradient_valid":9272417,"matmul_copy_side":504197,"native_f32_empty_byte_offset_live":2846845,"native_float_empty_byte_offset_live":2873348,"native_half_empty_byte_offset_live":2867627,"native_softmin_protocol_public_audit":3998570,"native_softmin_protocol_public_count":3996483,"object_address":428122,"optimizer_audit":872216,"optimizer_audit_entry":859222,"optimizer_audit_record":871668,"optimizer_audit_reference":870709,"optimizer_entry_at":785663,"owned_adam_audit_config":1157353,"owned_adam_audit_entry":1151106,"owned_adam_audit_group":1158947,"owned_adam_audit_record":1161688,"owned_adam_audit_state":1143143,"owned_adam_entry_at":1053332,"private_hold":472695,"private_tensor":772709,"putw":56202,"rankn_adview_common_private_base":6075484,"rankn_as_strided_vjp_nonoverlap":5943821,"rankn_clone_ad_copy_structure":7682285,"rankn_clone_ad_copy_valid":7702265,"rankn_clone_ad_leaf_census":7694638,"rankn_clone_ad_leaf_structure_without_view_bound":7683860,"rankn_clone_ad_previous_private_tensor":7677377,"rankn_clone_ad_previous_rankn_descriptor_valid":7678425,"rankn_clone_ad_previous_strided60015_leaf_structure":7666596,"rankn_clone_ad_previous_u1542_rankn_adview_or_original_descriptor_valid":7679006,"rankn_clone_ad_source_valid":7701716,"rankn_descriptor_valid":4270974,"rankn_geometry_count":4251368,"rankn_geometry_hold_valid":4337374,"rankn_i64_default_dense":4429715,"rankn_previous_private_tensor":4347758,"rankn_previous_public_node":4342957,"rankn_previous_so_audit":4355161,"rankn_previous_valid":4350241,"rankn_readonly_version_at_least":7530622,"rankn_shape_base":4269076,"rankn_stride_base":4269969,"rankn_views_base_private":4670407,"rankn_views_geometry_valid":4647363,"rankn_views_metadata_valid":4671899,"ranknf32dag_graph":11158751,"ranknf32dag_mark_parent":11158015,"ranknf32dag_node_local":11152081,"ranknf32dag_parent":11157520,"ranknf32dag_previous_node":11190241,"ranknf32dag_previous_selected":11191845,"ranknf32dag_selected":11150182,"ranknf64double_inner":10788621,"ranknf64double_inner_direct":10776302,"ranknf64double_inner_held":10781638,"ranknf64double_inner_node":10787038,"ranknf64double_previous_ranknmmad3128_input":10789660,"ranknf64prefix_chain":10735217,"ranknf64prefix_leaf":10734314,"ranknf64prefix_previous_ranknf64suffix_chain":10737794,"ranknf64prefix_previous_ranknmmad3128_input":10736347,"ranknf64suffix_basic":10665955,"ranknf64suffix_chain":10693641,"ranknf64suffix_geometry":10642914,"ranknf64suffix_local":10687367,"ranknf64suffix_matmul_held_body":10676706,"ranknf64suffix_previous_ranknmmad3128_any":10694708,"ranknf64suffix_previous_ranknmmad3128_node":10682064,"ranknmmad3128_any":10224935,"ranknmmad3128_audit_descriptor":10376400,"ranknmmad3128_audit_dtype":10382998,"ranknmmad3128_audit_f64":10383526,"ranknmmad3128_audit_private":10384044,"ranknmmad3128_audit_shape":10384987,"ranknmmad3128_basic":10192386,"ranknmmad3128_batch_dim":10214016,"ranknmmad3128_binding":10261538,"ranknmmad3128_dtype":10191999,"ranknmmad3128_geometry":10238498,"ranknmmad3128_gradient":10206122,"ranknmmad3128_input":10211806,"ranknmmad3128_leaf":10209251,"ranknmmad3128_node":10224479,"ranknmmad3128_output_shape":10215059,"ranknmmad3128_plain":10203276,"ranknmmad3128_private_gradient":10325628,"ranknmmad3128_query_lookup":10346960,"ranknmmad3128_saved_side":10221330,"ranknmmad3128_selected":10213552,"ranknmmad3128_shape_equal":10207107,"ranknretain_v1_binding":11087907,"ranknretain_v1_target":11089355,"ranknshared3230_audit_load":10638452,"ranknshared3230_binding_count":10632876,"resolve_handle":438199,"retained_row":1317070,"retainedlayout_binding_valid":8675243,"retainedlayout_gradient_valid":8682587,"retainedlayout_leaf_valid":8689316,"retainedlayout_previous_strided60015_node_valid":8706063,"rng_state_canonical":740001,"scalar_previous_dtype_audit":2012441,"scalar_previous_typed_descriptor":1986348,"sgd_optimizer_audit_record":1034251,"so_align16":524857,"so_audit":612651,"so_audit_count":573185,"so_audit_extent":604409,"so_audit_extents":609946,"so_audit_free":600358,"so_audit_records":574483,"so_audit_references":591270,"so_data_base":525093,"so_f64_empty_offset_live":2744165,"so_fill_range":614874,"so_handle":530053,"so_saved_live":562804,"so_slot_at":530359,"so_slot_lookup":530858,"so_state_header":527300,"so_state_size":525320,"so_storage_live":554401,"so_tensor_live":556261,"so_uget":523194,"so_uput":524021,"so_version_live":555658,"softmin_protocol_previous_history_audit":4009957,"strided60015_binding_valid":7286709,"strided60015_contiguous":7312030,"strided60015_gradient_structure":7256630,"strided60015_gradient_valid":7279679,"strided60015_header":7253806,"strided60015_leaf_structure":7255745,"strided60015_leaf_valid":7312671,"strided60015_node_valid":7313866,"strided60015_previous_private_tensor":7394315,"strided60015_previous_rankn_adview_common_private_base":7395612,"strided60015_previous_rankn_descriptor_valid":7395137,"strided60015_shape_equal":7284508,"strided60015_view_valid":7288956,"stridedchain2409_chain_depth":7422320,"stridedchain2409_previous_node_valid":7449001,"stridedchain2409_root_view_valid":7409752,"stridedchain2409_view_valid":7426997,"stridedchain2414_incoming_valid":7451311,"stridedchain2414_previous_descriptor_valid":7461266,"stridedlayout60021_chain_depth":7606894,"stridedlayout60021_previous_descriptor_valid":7664651,"stridedlayout60021_previous_node_valid":7660120,"stridedretain60025_previous_descriptor_valid":7978652,"stridedretain60025_previous_node_valid":7992101,"stridedretain60025_readonly_chain_depth":8035058,"stridedretain60025_readonly_root_structure":8020887,"stridedretain60025_readonly_root_valid":8033462,"stridedretain60025_readonly_row":8019189,"stridedretain60025_readonly_view_valid":8039698,"tad218_add_leaf":6476879,"tad218_chain_leaf":6474145,"tad218_common":6450309,"tad218_leaf_valid":6452072,"tad218_node_valid":6496901,"tad218_previous_u1542_rankn_adview_descriptor_valid":6552240,"tad218_previous_u1542_rankn_adview_public_state_valid":6553164,"tad218_shape_budget":6497485,"tad218_view_local":6452890,"tad218_word":6449752,"tb220_bound_base_layout":6246969,"tb220_bound_base_valid":6200526,"tb220_grad_layout":6223928,"tb220_grad_valid":6197989,"tb220_previous_base_valid":6256824,"tb220_previous_descriptor_valid":6267596,"tb220_private_gradient":6198526,"tb220_shape_matches":6199355,"tb221_chain_leaf":6281066,"tb221_contains":6278423,"tb221_contiguous":6273292,"tb221_descriptor_valid":6296166,"tb221_leaf_valid":6275130,"tb221_metadata":6270259,"tb221_previous_descriptor_valid":6345407,"tb221_view_layout":6307279,"tb221_view_meta":6276883,"te_contiguous":6784054,"te_empty_contiguous":6782143,"tensor_dtype":1473715,"terror":59133,"tmv_previous_views_base_private":6981567,"to_view_audit":1802232,"to_view_base_node":1794315,"tosgd_audit_entry":6880991,"tosgd_audit_record":6894535,"tosgd_audit_reference":6893574,"tosgd_base_extension":6816323,"tosgd_bound_layout":6925683,"tosgd_descriptor_extension":6817289,"tosgd_family":6797657,"tosgd_momentum_layout":6936682,"tosgd_momentum_valid":6959727,"tosgd_owned_gate":6815366,"tosgd_pair_valid":6817892,"tosgd_parameter_valid":6798054,"tosgd_previous_base_valid":6969248,"tosgd_previous_bound_layout":6970028,"tosgd_previous_descriptor_valid":6980802,"tosgd_previous_optimizer_audit_record":6968406,"tosgd_private_tensor":6798648,"tosgd_typed_node":6797128,"tosgd_unbound_layout":6914682,"tosgd_word_valid":6821137,"tversion":68217,"typed_autograd217_base_structure":6380312,"typed_autograd217_binding_valid":6392275,"typed_autograd217_gradient_structure":6357252,"typed_autograd217_gradient_valid":6391700,"typed_autograd217_previous_descriptor_valid":6394537,"typed_autograd217_previous_private_tensor":6395406,"typed_autograd217_previous_shape_matches":6396082,"typed_autograd217_shape_equal":6391086,"typedclone2711_child_view_unsupported":8772038,"typedclone2711_clone_selected":8771496,"typedclone2711_copy_structure":8798197,"typedclone2711_copy_valid":8820788,"typedclone2711_core_structure":8782651,"typedclone2711_header":8770978,"typedclone2711_leaf_census":8810688,"typedclone2711_leaf_structure":8799927,"typedclone2711_leaf_structure_census":8818986,"typedclone2711_leaf_valid":8817772,"typedclone2711_owner_census":8772245,"typedclone2711_previous_private_tensor":8863253,"typedclone2711_previous_rankn_clone_ad_copy_valid":8841319,"typedclone2711_previous_rankn_clone_ad_source_valid":8840233,"typedclone2711_previous_rankn_descriptor_valid":8864301,"typedclone2711_previous_u1542_rankn_adview_base_valid":8857482,"typedclone2711_previous_u1542_rankn_adview_or_original_descriptor_valid":8864882,"typedclone2711_source_valid":8819529,"typedinline2757_clone_selected":8896280,"typedinline2757_gradient_valid":8903269,"typedinline2757_header":8892204,"typedinline2757_previous_clone_selected":8894146,"typedinline2757_previous_gradient_valid":8898404,"typedinline2757_previous_header":8890253,"typedinline2757_previous_shape_equal":8908125,"typedinline2757_shape_equal":8910338,"typedview2765_previous_private_tensor":8946260,"typedview2765_previous_rankn_descriptor_valid":8944972,"typedview2765_previous_u1542_rankn_adview_or_original_descriptor_valid":8945591,"typedview2765_previous_u1542_rankn_adview_view_valid":8932328,"typedview2765_view_structure":8914495,"typedview2765_view_valid":8912541,"typedviewinline2776_bound_gradient":8965183,"typedviewinline2776_header":8951763,"typedviewinline2776_owned_node":8959296,"typedviewinline2776_previous_bound_gradient":8960610,"typedviewinline2776_previous_header":8949808,"typedviewinline2776_previous_owned_node":8957973,"u1524_rankn_leaf_descriptor_valid":5708808,"u1524_rankn_leaf_geometry_valid":5673359,"u1524_rankn_leaf_or_original_descriptor_valid":5710450,"u1524_rankn_leaf_state_valid":5696408,"u1542_rankn_adview_admit":6054635,"u1542_rankn_adview_base_valid":6051893,"u1542_rankn_adview_descriptor_valid":6053011,"u1542_rankn_adview_geometry_valid":6036604,"u1542_rankn_adview_header_valid":6051357,"u1542_rankn_adview_or_original_descriptor_valid":6055190,"u1542_rankn_adview_private_base":6055793,"u1542_rankn_adview_public_state_valid":6053819,"u1542_rankn_adview_view_valid":6052444,"u1555_rankn_geometry_count":6109576,"u1555_rankn_typed_view_vjp_base_contiguous":6079013,"u1555_rankn_typed_view_vjp_nonoverlap":6085965,"u1555_rankn_typed_view_vjp_same_shape":6080772,"ua2019_dtype_original_gradient_audit":6623529,"ua2019_gradient_shape_matches":6616583,"ua2019_private_tensor":6606451,"ua2019_rankn_descriptor_valid":6672369,"ua2019_scalar_previous_dtype_audit":6652437,"ua2019_u1542_rankn_adview_base_valid":6673776,"ua2019_u1542_rankn_adview_descriptor_valid":6685545,"ua2019_u1542_rankn_adview_or_original_descriptor_valid":6689633,"ua2019_u1542_rankn_adview_public_state_valid":6686984,"ua2071_dtype_original_gradient_audit":6641002,"ua2071_u1542_rankn_adview_base_valid":6684559,"ua2071_u1542_rankn_adview_or_original_descriptor_valid":6690175,"ua2077_gradient_shape_matches":6618360,"ua2077_private_tensor":6607107,"ua2077_rankn_descriptor_valid":6673224,"ua2077_scalar_previous_dtype_audit":6662211,"ua2077_u1542_rankn_adview_base_valid":6685064,"ua2077_u1542_rankn_adview_descriptor_valid":6686460,"ua2077_u1542_rankn_adview_public_state_valid":6689105,"ua_family":6690704,"unifiedhalf2876_previous_u1542_rankn_adview_admit":9392965},"expected_global_exports":3445,"expected_total_native_definitions":3462}''')

FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    need(type(raw) is bytes, "whole byte input")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def physical(st):
    return {name: getattr(st, name) for name in FIELDS}


def whole(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary single-link whole file: " + str(path))
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(physical(opened) == physical(before), "opened input identity")
        raw = stream.read()
        closed = os.fstat(stream.fileno())
    after = path.lstat()
    need(physical(before) == physical(opened) == physical(closed) == physical(after)
         and len(raw) == before.st_size, "whole input stable during read")
    if expected is not None:
        need(pin(raw) == expected, "whole fixed input pin: " + str(path))
    return raw, physical(after)


def unique(pairs):
    out = {}
    for key, value in pairs:
        need(key not in out, "duplicate JSON key: " + key)
        out[key] = value
    return out


def document(raw):
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON: " + value)))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def write(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    need(whole(path)[0] == raw, "whole newly written file readback")
    return pin(raw)



def invoke(argv, evidence):
    evidence.mkdir(parents=True, exist_ok=False)
    argv = [sys.executable, "-I", "-S", "-B", *map(str, argv)]
    timed_out = False
    try:
        result = subprocess.run(argv, cwd=evidence, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=600,
            env={"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "TZ": "UTC"}, check=False)
        code, stdout, stderr = result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired as exc:
        code, stdout, stderr = None, exc.stdout or b"", exc.stderr or b""
        timed_out = True
    record = dict(argv=argv, cwd=str(evidence), started=True, exit_code=code,
        timed_out=timed_out, stdout_EOF=not timed_out, stderr_EOF=not timed_out,
        timeout_seconds=600, complete_stdout=write(evidence / "stdout.bin", stdout),
        complete_stderr=write(evidence / "stderr.bin", stderr))
    write(evidence / "process.json", encode(record))
    return record, stdout, stderr


def original_module(root, relative, inputs):
    value = types.ModuleType("current3393_" + relative.replace("/", "_").replace(".", "_").replace("-", "_"))
    value.__file__ = str(root / relative)
    exec(compile(inputs[relative], value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def check_inverse(inputs, ns, derivation):
    old = inputs[ns + "/original_partition_portable.py"]
    new = inputs[ns + "/partition_portable.py"]
    need(pin(old) == derivation["original"] and pin(new) == derivation["current"]
         and old.decode("ascii") == derivation["complete_original_source"]
         and new.decode("ascii") == derivation["complete_derived_source"], "entire partitioner sources")
    e = derivation["edit"]
    before, after, at = e["before"].encode("ascii"), e["after"].encode("ascii"), e["at"]
    need(old.count(before) == new.count(after) == 1 and old[at:at + len(before)] == before
         and new[at:at + len(after)] == after, "unique whole partitioning block")
    need(old.replace(before, after, 1) == new == old[:at] + after + old[at + len(before):],
         "whole global and coordinate forward")
    need(new.replace(after, before, 1) == old == new[:at] + before + new[at + len(after):],
         "whole global and coordinate inverse")
    return dict(original=pin(old), current=pin(new), one_grouping_block_changed=True,
                whole_global_and_coordinate_forwards=True, whole_global_and_coordinate_inverses=True)


identity = pin
ADDED = "ranknf32fill3394_candidate"
HEADER = re.compile(r"^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)\n")


def parameters(text):
    result = []
    if text:
        for item in text.split(","):
            match = re.fullmatch(r"([A-Za-z_]\w*):([A-Za-z_]\w*)", item)
            need(match is not None, "whole typed parameter")
            result.append((match[1], match[2]))
    return result


def typed_affected(all_functions, selected):
    signatures = {}
    for name, raw in all_functions.items():
        match = HEADER.match(raw.decode("ascii"))
        need(match is not None and match[1] == name, "whole actual HIA header")
        signatures[name] = (parameters(match[2]), match[3].split(",") if match[3] else [],
                            match[4].split(",") if match[4] else [], match[5])
    report = {}
    for name in selected:
        raw = all_functions[name]
        args, returns, effects, entry = signatures[name]
        blocks, defined, current = {}, set(), None
        instructions, assignments, calls, edges = 0, 0, 0, 0
        for line in raw.decode("ascii").splitlines()[1:]:
            if line == "end":
                continue
            match = re.fullmatch(r"block (\w+)\(([^)]*)\)", line)
            if match:
                need(match[1] not in blocks, "unique block")
                block_args = parameters(match[2])
                need(len(block_args) <= 16, "original complete block argument bound")
                for variable, _ in block_args:
                    need(variable not in defined, "unique complete SSA parameter")
                    defined.add(variable)
                current = {"args": block_args, "lines": [], "targets": []}
                blocks[match[1]] = current
            else:
                need(current is not None and line.startswith("  "), "whole instruction line")
                current["lines"].append(line)
        need(entry in blocks and [t for _, t in blocks[entry]["args"]] == [t for _, t in args],
             "complete entry argument types")
        for label, block in blocks.items():
            env = dict(block["args"])
            def value_type(variable):
                need(variable in env, "defined local value: " + name + "." + label + "." + variable)
                return env[variable]
            def target(target_name, encoded):
                nonlocal edges
                need(target_name in blocks, "existing target")
                values = encoded.split(",") if encoded else []
                need([value_type(v) for v in values] == [t for _, t in blocks[target_name]["args"]],
                     "exact branch/jump argument types")
                block["targets"].append(target_name)
                edges += 1
            ended = False
            for line in block["lines"]:
                need(not ended, "no instruction after terminator")
                instructions += 1
                m = re.fullmatch(r"  (\w+):(\w+) = ([a-z.]+)\(([^)]*)\)(?: (\{.*\}))?", line)
                if m:
                    variable, out, op, encoded, attrs = m.groups()
                    values = encoded.split(",") if encoded else []
                    operand_types = [value_type(v) for v in values]
                    need(variable not in defined, "unique complete SSA assignment")
                    defined.add(variable)
                    assignments += 1
                    if op == "const":
                        c = re.fullmatch(r'\{"value":([0-9]+)\}', attrs or "")
                        need(not values and re.fullmatch(r"u(?:8|16|32|64)", out) and c,
                             "exact unsigned constant")
                        need(int(c[1]) < 1 << int(out[1:]), "constant inside exact type")
                    elif op == "call":
                        c = re.fullmatch(r'\{"function":"(\w+)"\}', attrs or "")
                        need(c and c[1] in signatures, "complete local callee")
                        callee_args, callee_returns, callee_effects, _ = signatures[c[1]]
                        need(operand_types == [t for _, t in callee_args] and [out] == callee_returns,
                             "exact callee argument/result types")
                        need(set(callee_effects) <= set(effects), "complete effect subset")
                        calls += 1
                    else:
                        need(attrs is None, "no unrecognized attributes")
                        if op in ("compare.eq", "compare.ne", "compare.lt", "compare.le", "compare.gt", "compare.ge"):
                            need(len(operand_types) == 2 and operand_types[0] == operand_types[1]
                                 and re.fullmatch(r"u(?:8|16|32|64)", operand_types[0]) and out == "bool",
                                 "exact comparison types")
                        elif op in ("bool.and", "bool.or"):
                            need(operand_types == ["bool", "bool"] and out == "bool", "exact Boolean types")
                        elif op == "select":
                            need(operand_types == ["bool", "u64", "u64"] and out == "u64",
                                 "exact u64 select types")
                        elif op in ("int.add.wrap", "int.sub.wrap", "int.mul.wrap"):
                            need(operand_types == [out, out] and re.fullmatch(r"u(?:8|16|32|64)", out),
                                 "exact integer types")
                        else:
                            raise ValueError("unrecognized affected opcode " + op)
                    env[variable] = out
                    continue
                m = re.fullmatch(r"  jump (\w+)\(([^)]*)\)", line)
                if m:
                    target(m[1], m[2])
                    ended = True
                    continue
                m = re.fullmatch(r"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)", line)
                if m:
                    need(value_type(m[1]) == "bool", "exact branch condition")
                    target(m[2], m[3])
                    target(m[4], m[5])
                    ended = True
                    continue
                m = re.fullmatch(r"  ret\(([^)]*)\)", line)
                if m:
                    actual_returns = [value_type(v) for v in m[1].split(",")] if m[1] else []
                    need(actual_returns == returns, "exact return types")
                    ended = True
                    continue
                raise ValueError("unrecognized whole instruction: " + line)
            need(ended, "all blocks terminated")
        seen, pending = set(), [entry]
        while pending:
            label = pending.pop()
            if label not in seen:
                seen.add(label)
                pending.extend(blocks[label]["targets"])
        need(seen == set(blocks), "all affected blocks reachable")
        report[name] = {**identity(raw), "blocks": len(blocks), "edges": edges, "assignments": assignments,
                        "terminators": len(blocks), "instructions": instructions, "calls": calls,
                        "maximum_block_arguments": max(len(b["args"]) for b in blocks.values()),
                        "effects": effects}
    return report


def typed_affected3424(all_functions, selected):
    signatures = {}
    for name, raw in all_functions.items():
        match = HEADER.match(raw.decode("ascii"))
        need(match is not None and match[1] == name, "whole actual HIA header")
        signatures[name] = (parameters(match[2]), match[3].split(",") if match[3] else [],
                            match[4].split(",") if match[4] else [], match[5])
    report = {}
    for name in selected:
        raw = all_functions[name]
        args, returns, effects, entry = signatures[name]
        blocks, defined, current = {}, set(), None
        instructions, assignments, calls, edges = 0, 0, 0, 0
        for line in raw.decode("ascii").splitlines()[1:]:
            if line == "end":
                continue
            match = re.fullmatch(r"block (\w+)\(([^)]*)\)", line)
            if match:
                need(match[1] not in blocks, "unique block")
                block_args = parameters(match[2])
                need(len(block_args) <= 16, "original complete block argument bound")
                for variable, _ in block_args:
                    need(variable not in defined, "unique complete SSA parameter")
                    defined.add(variable)
                current = {"args": block_args, "lines": [], "targets": []}
                blocks[match[1]] = current
            else:
                need(current is not None and line.startswith("  "), "whole instruction line")
                current["lines"].append(line)
        need(entry in blocks and blocks[entry]["args"] == args,
             "complete entry argument types")
        for label, block in blocks.items():
            env = dict(block["args"])
            def value_type(variable):
                need(variable in env, "defined local value: " + name + "." + label + "." + variable)
                return env[variable]
            def target(target_name, encoded):
                nonlocal edges
                need(target_name in blocks, "existing target")
                values = encoded.split(",") if encoded else []
                need([value_type(v) for v in values] == [t for _, t in blocks[target_name]["args"]],
                     "exact branch/jump argument types")
                block["targets"].append(target_name)
                edges += 1
            ended = False
            for line in block["lines"]:
                need(not ended, "no instruction after terminator")
                instructions += 1
                m = re.fullmatch(r"  (\w+):(\w+) = ([a-z.]+)\(([^)]*)\)(?: (\{.*\}))?", line)
                if m:
                    variable, out, op, encoded, attrs = m.groups()
                    values = encoded.split(",") if encoded else []
                    operand_types = [value_type(v) for v in values]
                    need(variable not in defined, "unique complete SSA assignment")
                    defined.add(variable)
                    assignments += 1
                    if op == "const":
                        c = re.fullmatch(r'\{"value":(0|[1-9][0-9]*)\}', attrs or "")
                        need(not values and re.fullmatch(r"u(?:8|16|32|64|size)", out) and c,
                             "exact unsigned constant")
                        need(int(c[1]) < 1 << (64 if out == "usize" else int(out[1:])), "constant inside exact type")
                    elif op == "call":
                        c = re.fullmatch(r'\{"function":"(\w+)"\}', attrs or "")
                        need(c and c[1] in signatures, "complete local callee")
                        callee_args, callee_returns, callee_effects, _ = signatures[c[1]]
                        need(operand_types == [t for _, t in callee_args] and [out] == callee_returns,
                             "exact callee argument/result types")
                        need(set(callee_effects) <= set(effects), "complete effect subset")
                        calls += 1
                    elif op == "int.cast":
                        need(attrs == '{"mode":"wrap"}' and operand_types == ["usize"] and out == "u64",
                             "exact preserved usize-to-u64 wrap cast")
                    else:
                        need(attrs is None, "no unrecognized attributes")
                        if op in ("compare.eq", "compare.ne", "compare.lt", "compare.le", "compare.gt", "compare.ge"):
                            need(len(operand_types) == 2 and operand_types[0] == operand_types[1]
                                 and re.fullmatch(r"u(?:8|16|32|64|size)", operand_types[0]) and out == "bool",
                                 "exact comparison types")
                        elif op in ("bool.and", "bool.or"):
                            need(operand_types == ["bool", "bool"] and out == "bool", "exact Boolean types")
                        elif op == "select":
                            need(operand_types == ["bool", "u64", "u64"] and out == "u64",
                                 "exact u64 select types")
                        elif op in ("int.add.wrap", "int.sub.wrap", "int.mul.wrap"):
                            need(operand_types == [out, out] and re.fullmatch(r"u(?:8|16|32|64|size)", out),
                                 "exact integer types")
                        elif op in ("bit.or", "bit.and"):
                            need(operand_types == ["u64", "u64"] and out == "u64", "exact preserved u64 bitwise types")
                        elif op in ("int.div.checked", "int.rem.checked", "int.shl.checked"):
                            need(operand_types == ["u64", "u64"] and out == "u64" and "trap" in effects,
                                 "exact preserved checked-u64 operation and trap effect")
                        elif op == "buffer.len":
                            need(operand_types == ["readbuf"] and out == "usize" and "read" in effects,
                                 "exact preserved readbuf length and read effect")
                        else:
                            raise ValueError("unrecognized affected opcode " + op)
                    env[variable] = out
                    continue
                m = re.fullmatch(r"  jump (\w+)\(([^)]*)\)", line)
                if m:
                    target(m[1], m[2])
                    ended = True
                    continue
                m = re.fullmatch(r"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)", line)
                if m:
                    need(value_type(m[1]) == "bool", "exact branch condition")
                    target(m[2], m[3])
                    target(m[4], m[5])
                    ended = True
                    continue
                m = re.fullmatch(r"  ret\(([^)]*)\)", line)
                if m:
                    actual_returns = [value_type(v) for v in m[1].split(",")] if m[1] else []
                    need(actual_returns == returns, "exact return types")
                    ended = True
                    continue
                raise ValueError("unrecognized whole instruction: " + line)
            need(ended, "all blocks terminated")
        seen, pending = set(), [entry]
        while pending:
            label = pending.pop()
            if label not in seen:
                seen.add(label)
                pending.extend(blocks[label]["targets"])
        need(seen == set(blocks), "all affected blocks reachable")
        report[name] = {**identity(raw), "blocks": len(blocks), "edges": edges, "assignments": assignments,
                        "terminators": len(blocks), "instructions": instructions, "calls": calls,
                        "maximum_block_arguments": max(len(b["args"]) for b in blocks.values()),
                        "effects": effects}
    return report


def typed_affected3434(all_functions, selected):
    signatures = {}
    for name, raw in all_functions.items():
        match = HEADER.match(raw.decode("ascii"))
        need(match is not None and match[1] == name, "whole actual HIA header")
        signatures[name] = (parameters(match[2]), match[3].split(",") if match[3] else [],
                            match[4].split(",") if match[4] else [], match[5])
    report = {}
    for name in selected:
        raw = all_functions[name]
        args, returns, effects, entry = signatures[name]
        blocks, defined, current = {}, set(), None
        instructions, assignments, calls, edges = 0, 0, 0, 0
        for line in raw.decode("ascii").splitlines()[1:]:
            if line == "end":
                continue
            match = re.fullmatch(r"block (\w+)\(([^)]*)\)", line)
            if match:
                need(match[1] not in blocks, "unique block")
                block_args = parameters(match[2])
                need(len(block_args) <= 16, "original complete block argument bound")
                for variable, _ in block_args:
                    need(variable not in defined, "unique complete SSA parameter")
                    defined.add(variable)
                current = {"args": block_args, "lines": [], "targets": []}
                blocks[match[1]] = current
            else:
                need(current is not None and line.startswith("  "), "whole instruction line")
                current["lines"].append(line)
        need(entry in blocks and blocks[entry]["args"] == args,
             "complete entry argument types")
        for label, block in blocks.items():
            env = dict(block["args"])
            def value_type(variable):
                need(variable in env, "defined local value: " + name + "." + label + "." + variable)
                return env[variable]
            def target(target_name, encoded):
                nonlocal edges
                need(target_name in blocks, "existing target")
                values = encoded.split(",") if encoded else []
                need([value_type(v) for v in values] == [t for _, t in blocks[target_name]["args"]],
                     "exact branch/jump argument types")
                block["targets"].append(target_name)
                edges += 1
            ended = False
            for line in block["lines"]:
                need(not ended, "no instruction after terminator")
                instructions += 1
                m = re.fullmatch(r"  (\w+):(\w+) = ([a-z.]+)\(([^)]*)\)(?: (\{.*\}))?", line)
                if m:
                    variable, out, op, encoded, attrs = m.groups()
                    values = encoded.split(",") if encoded else []
                    operand_types = [value_type(v) for v in values]
                    need(variable not in defined, "unique complete SSA assignment")
                    defined.add(variable)
                    assignments += 1
                    if op == "const":
                        c = re.fullmatch(r'\{"value":(0|[1-9][0-9]*)\}', attrs or "")
                        need(not values and re.fullmatch(r"u(?:8|16|32|64|size)", out) and c,
                             "exact unsigned constant")
                        need(int(c[1]) < 1 << (64 if out == "usize" else int(out[1:])), "constant inside exact type")
                    elif op == "call":
                        c = re.fullmatch(r'\{"function":"(\w+)"\}', attrs or "")
                        need(c and c[1] in signatures, "complete local callee")
                        callee_args, callee_returns, callee_effects, _ = signatures[c[1]]
                        need(operand_types == [t for _, t in callee_args] and [out] == callee_returns,
                             "exact callee argument/result types")
                        need(set(callee_effects) <= set(effects), "complete effect subset")
                        mutable = [value for value, kind in zip(values, operand_types) if kind == "mutbuf"]
                        need(len(mutable) == len(set(mutable)), "original native distinct mutable call operands")
                        calls += 1
                    elif op == "int.cast":
                        need(attrs == '{"mode":"wrap"}' and operand_types == ["usize"] and out == "u64",
                             "exact preserved usize-to-u64 wrap cast")
                    else:
                        need(attrs is None, "no unrecognized attributes")
                        if op in ("compare.eq", "compare.ne", "compare.lt", "compare.le", "compare.gt", "compare.ge"):
                            need(len(operand_types) == 2 and operand_types[0] == operand_types[1]
                                 and re.fullmatch(r"u(?:8|16|32|64|size)", operand_types[0]) and out == "bool",
                                 "exact comparison types")
                        elif op in ("bool.and", "bool.or"):
                            need(operand_types == ["bool", "bool"] and out == "bool", "exact Boolean types")
                        elif op == "select":
                            need(operand_types == ["bool", "u64", "u64"] and out == "u64",
                                 "exact u64 select types")
                        elif op in ("int.add.wrap", "int.sub.wrap", "int.mul.wrap"):
                            need(operand_types == [out, out] and re.fullmatch(r"u(?:8|16|32|64|size)", out),
                                 "exact integer types")
                        elif op in ("bit.or", "bit.and"):
                            need(operand_types == ["u64", "u64"] and out == "u64", "exact preserved u64 bitwise types")
                        elif op in ("int.div.checked", "int.rem.checked", "int.shl.checked", "int.shr.checked"):
                            need(operand_types == ["u64", "u64"] and out == "u64" and "trap" in effects,
                                 "exact preserved checked-u64 operation and trap effect")
                        elif op == "buffer.len":
                            need(operand_types == ["mutbuf"] and out == "usize" and "read" in effects,
                                 "exact preserved mutbuf length and read effect")
                        else:
                            raise ValueError("unrecognized affected opcode " + op)
                    env[variable] = out
                    continue
                m = re.fullmatch(r"  jump (\w+)\(([^)]*)\)", line)
                if m:
                    target(m[1], m[2])
                    ended = True
                    continue
                m = re.fullmatch(r"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)", line)
                if m:
                    need(value_type(m[1]) == "bool", "exact branch condition")
                    target(m[2], m[3])
                    target(m[4], m[5])
                    ended = True
                    continue
                m = re.fullmatch(r"  ret\(([^)]*)\)", line)
                if m:
                    actual_returns = [value_type(v) for v in m[1].split(",")] if m[1] else []
                    need(actual_returns == returns, "exact return types")
                    ended = True
                    continue
                raise ValueError("unrecognized whole instruction: " + line)
            need(ended, "all blocks terminated")
        seen, pending = set(), [entry]
        while pending:
            label = pending.pop()
            if label not in seen:
                seen.add(label)
                pending.extend(blocks[label]["targets"])
        need(seen == set(blocks), "all affected blocks reachable")
        report[name] = {**identity(raw), "blocks": len(blocks), "edges": edges, "assignments": assignments,
                        "terminators": len(blocks), "instructions": instructions, "calls": calls,
                        "maximum_block_arguments": max(len(b["args"]) for b in blocks.values()),
                        "effects": effects}
    return report


def legacy_source_custody(parent, current, graft, inputs):
    package = document(inputs[CONFIG["candidate_package_path"]])
    index = document(inputs[CONFIG["candidate_index_path"]])
    composition = document(inputs[CONFIG["candidate_composition_path"]])
    need(package["schema"] == "heptatorch.legacy202.defensive-compatibility.hia-source-candidate.v1"
         and package["source"] == CONFIG["parent"]
         and index["source"] == CONFIG["candidate"] and index["parent"] == CONFIG["parent"]
         and index["function_count"] == 3434
         and index["changed_original_functions"] == CONFIG["changed_functions"]
         and index["unchanged_original_functions"] == 3423
         and index["new_functions"] == CONFIG["added_functions"],
         "whole published candidate and source index contract")
    need(composition["schema"] == "heptatorch.legacy202.compatibility.complete-composition.v1"
         and composition["parent"] == CONFIG["parent"] and composition["candidate"] == CONFIG["candidate"]
         and composition["original_functions"] == 3424 and composition["candidate_functions"] == 3434
         and composition["unchanged_original_functions"] == 3423
         and composition["changed_original_functions"] == CONFIG["changed_functions"]
         and composition["global_inverse_complete"] is True
         and composition["coordinate_inverse_complete"] is True,
         "complete original composition result remains bound")
    builder = types.ModuleType("legacy3434_source_custody_builder")
    builder.__file__ = CONFIG["namespace"] + "/build_portable.py"
    exec(compile(inputs[builder.__file__], builder.__file__, "exec", dont_inherit=True, optimize=0), builder.__dict__)
    old = builder.parse_source(parent)["definitions"]
    new = builder.parse_source(current)["definitions"]
    need(composition["complete_unchanged_names"] == [name for name in old if name not in CONFIG["changed_functions"]],
         "all3423 exact original unchanged name order")
    original_rows = package["required_original_functions"]
    need(len(original_rows) == 371, "all371 complete original compatibility dependencies")
    receipts = []
    for name, record in original_rows.items():
        text = record.get("body", record.get("complete_source"))
        need(type(text) is str and name in old, "complete named original dependency")
        raw = text.encode("ascii")
        expected = record.get("identity", dict(bytes=record.get("bytes"), sha256=record.get("sha256")))
        offset = CONFIG["required_original_offsets"][name]
        declared_offset = record.get("offset", record.get("source_offset"))
        need(type(offset) is int and offset >= 0 and old[name] == raw and pin(raw) == expected
             and parent.count(raw) == 1 and parent.index(raw) == offset
             and (declared_offset is None or declared_offset == offset),
             "whole original body, identity and exact complete-parent offset")
        receipts.append(dict(name=name, offset=offset, supplier_declared_offset=declared_offset, identity=pin(raw)))
    added = package["new_function_order"]
    need(added == CONFIG["added_functions"] and len(added) == 10
         and set(package["complete_new_functions"]) == set(added), "every new guard and lookup function")
    for name in added:
        need(new[name] == package["complete_new_functions"][name].encode("ascii"),
             "whole published candidate definition")
    lookup = package["complete_lookup_derivation"]
    need(old["ranknmmad3128_query_lookup"] == lookup["original_gateway"].encode("ascii")
         and new["ranknmmad3128_query_lookup"] == lookup["gateway"].encode("ascii"),
         "complete original and candidate outer gateway")
    need(composition["new_functions"] == [dict(name=name, **pin(new[name])) for name in added],
         "all ten original composition body pins and order")
    tx = composition["source_transactions"]
    need(len(tx) == 2 and tx[0] == dict(kind="replace-unique-whole-function",
         name="ranknmmad3128_query_lookup", at=graft["complete_edits"][0]["offset"],
         before=pin(old["ranknmmad3128_query_lookup"]), after=pin(new["ranknmmad3128_query_lookup"]))
         and tx[1] == dict(kind="append-complete-functions", at=graft["complete_edits"][1]["offset"],
         identity=pin(graft["complete_edits"][1]["after"].encode("ascii")), functions=10),
         "original producer and actual Python complete transactions agree")
    calls = {name: [callee.decode("ascii") for callee in builder.CALL.findall(raw)] for name, raw in new.items()}
    readonly = []
    for start in added[:-1]:
        seen, pending = set(), [start]
        while pending:
            name = pending.pop()
            if name in seen:
                continue
            need(name in new, "whole original guard call provider")
            seen.add(name)
            raw = new[name]
            need(re.search(rb"buffer\.(?:store|fill_range|copy)\(", raw) is None,
                 "all complete guard callees contain no buffer writes")
            pending.extend(calls[name])
        readonly.append(dict(name=start, complete_callee_names=sorted(seen),
                             complete_callee_identities={name: pin(new[name]) for name in sorted(seen)}))
    return dict(schema="heptatorch.legacy3434.actual-python-candidate-custody.v1",
        source=pin(current), parent=pin(parent), original_dependency_count=len(receipts),
        complete_original_dependencies=receipts, exact_original_offsets=True,
        complete_new_function_order=added, complete_changed_original_gateway=pin(new["ranknmmad3128_query_lookup"]),
        original_composition_transactions=tx, complete_readonly_guard_closures=readonly,
        query_wrapper_contains_original_audit_writes=True,
        whole_wrapper_claimed_readonly=False, HIA_executed=False, native_executed=False,
        public_qualification="HOLD")


def exact_call_bridge(old, current, ledger):
    rows = ledger["replacements"]
    names = ["ranknf64prefix_previous_u1524_rankn_fill_lookup",
             "ranknf64prefix_previous_u1524_rankn_fill_admit"]
    need([row["name"] for row in rows] == names, "exact two original fill wrappers")
    before = b'{"function":"f64ranknfill3219_candidate"}'
    after = b'{"function":"ranknf32fill3394_candidate"}'
    records = []
    for name in names:
        need(old[name].count(before) == current[name].count(after) == 1
             and old[name].replace(before, after, 1) == current[name]
             and current[name].replace(after, before, 1) == old[name],
             "entire original wrapper changed only at its existing candidate call")
        records.append(dict(caller=name, original_caller=identity(old[name]),
                            derived_caller=identity(current[name]),
                            whole_original_call_arguments_and_context_unchanged=True))
    original = HEADER.match(old["f64ranknfill3219_candidate"].decode("ascii"))
    derived = HEADER.match(current[ADDED].decode("ascii"))
    def abi(match):
        need(match is not None, "complete exact callee header")
        return {"arguments": [t for _, t in parameters(match[2])],
                "returns": match[3].split(",") if match[3] else [],
                "effects": match[4].split(",") if match[4] else []}
    expected = {"arguments": ["mutbuf", "u64"], "returns": ["u64"],
                "effects": ["read", "write", "trap"]}
    need(abi(original) == abi(derived) == expected
         and current["f64ranknfill3219_candidate"] == old["f64ranknfill3219_candidate"],
         "same complete call ABI and unchanged original F64 candidate")
    return dict(replacements=records, original_callee="f64ranknfill3219_candidate",
                derived_callee=ADDED, complete_call_ABI=expected,
                unchanged_original_candidate=identity(old["f64ranknfill3219_candidate"]),
                whole_original_F64_candidate_unchanged=True,
                both_whole_original_wrappers_around_calls_unchanged=True)


def run(args):
    need(sys.version_info[:2] == (3, 12) and __debug__ and not sys.flags.optimize
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "CPython3.12 -I -S -B with assertions required")
    root = args.repository.resolve(strict=True)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    ns = CONFIG["namespace"]
    rows = CONFIG["parent_parts"] + CONFIG["candidate_parts"] + CONFIG["new_component_files"] + CONFIG["existing_inputs"]
    need(len(rows) == len({r["path"] for r in rows}) == CONFIG["fixed_input_count"],
         "exact fixed source inputs")
    inputs, before = {}, {}
    for row in rows:
        path = root / row["path"]
        need(path.resolve(strict=True) == path and path.is_relative_to(root), "canonical whole input")
        raw, facts = whole(path, dict(bytes=row["bytes"], sha256=row["sha256"]))
        inputs[row["path"]], before[row["path"]] = raw, facts
        if row["path"].endswith(".py"):
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    own_raw, own_before = whole(Path(__file__).resolve(strict=True))
    write(output / "complete-input-identities.json", encode({
        name: dict(identity=pin(raw), physical={k: str(v) for k, v in before[name].items()})
        for name, raw in inputs.items()}))
    parent = b"".join(inputs[r["path"]] for r in CONFIG["parent_parts"])
    expected = b"".join(inputs[r["path"]] for r in CONFIG["candidate_parts"])
    need(pin(parent) == CONFIG["parent"] and pin(expected) == CONFIG["candidate"], "both whole published sources")
    plan = document(inputs[ns + "/complete-plan.json"])
    inverse = check_inverse(inputs, ns, document(inputs[ns + "/partition-derivation.json"]))
    need(plan["source"] == CONFIG["candidate"] and plan["complete_function_count"] == 3434
         and plan["units_planned"] == 62 and plan["original_contiguous_grouping"]["units"] == 65, "exact source plan")
    runtime, composition_path = output / "composed.hepta", output / "literal-composition.json"
    parent_path = output / "parent3424.hepta"
    write(parent_path, parent)
    composed_process, _, stderr = invoke([root / CONFIG["component"] / "compose.py", "--parent", parent_path,
        "--output", runtime, "--report", composition_path], output / "process-compose")
    need(composed_process["exit_code"] == 0 and not composed_process["timed_out"] and not stderr,
         "actual production composer")
    composed = whole(runtime, CONFIG["candidate"])[0]
    need(composed == expected, "all actual output bytes equal published parts")
    composition = document(whole(composition_path)[0])
    need(composition["status"] == "PASS_EXACT_LITERAL_HIA_SOURCE_COMPOSITION_ONLY"
         and composition["parent"] == CONFIG["parent"] and composition["candidate"] == CONFIG["candidate"]
         and composition["functions"] == 3434 and composition["original_functions"] == 3424
         and composition["changed"] == CONFIG["changed_functions"] and composition["added"] == CONFIG["added_functions"]
         and composition["whole_global_and_coordinate_inverses"] is True and composition["all_inputs_unchanged"] is True,
         "actual composition proof")
    builder = original_module(root, ns + "/build_portable.py", inputs)
    basis = "tools/current_runtime/rankn_f32_retain3379_v1/"
    structure = original_module(root, basis + "basis-source-checker.py", inputs)
    calls = original_module(root, basis + "basis-call-checker.py", inputs)
    slots = original_module(root, basis + "basis-ssa-slot-checker.py", inputs)
    need(builder.LIMITS == CONFIG["original_limits"] and slots.LIMIT == 2047, "original full budgets")
    old_parse, current_parse = builder.parse_source(parent), builder.parse_source(composed)
    old, current = old_parse["definitions"], current_parse["definitions"]
    need(len(old) == 3424 and len(current) == 3434
         and {n for n in old if old[n] != current[n]} == set(CONFIG["changed_functions"])
         and set(current) - set(old) == set(CONFIG["added_functions"])
         and list(current) == list(old) + CONFIG["added_functions"], "all3423 unchanged original bodies and exact order")
    need(all(old_parse["signatures"][n] == current_parse["signatures"][n] for n in old), "all original ABIs")
    high = {}
    for name, raw in current.items():
        structure.check_function(name, raw)
        high[name] = slots.highest_slot(raw)
        need(high[name] <= 2047, "original per-function SSA slot bound")
    external = calls.check_calls({n: raw.decode("ascii") for n, raw in old.items()},
                                 {n: raw.decode("ascii") for n, raw in current.items()})
    inherited_strict = typed_affected3424(current, CONFIG["inherited_strict_functions"])
    need(inherited_strict == CONFIG["inherited_strict_affected"],
         "all35 inherited complete DAG typed CFG SSA and effect gates unchanged")
    strict = typed_affected3434(current, (*CONFIG["added_functions"], *CONFIG["changed_functions"]))
    need(strict == CONFIG["strict_affected"], "all11 complete new compatibility typed CFG SSA and effect gates")
    custody = legacy_source_custody(parent, composed, document(inputs[ns + "/source-graft.json"]), inputs)
    custody_raw = encode(custody)
    write(output / "candidate-custody.json", custody_raw)
    bridge = composition["complete_whole_body_transactions"]
    need(bridge == CONFIG["expected_whole_body_transactions"],
         "both whole source transformations match complete pinned body transaction identities")
    protected = {name: pin(current[name]) for name in CONFIG["protected_functions"]}
    need(protected == CONFIG["protected_functions"]
         and all(old[name] == current[name] for name in protected),
         "all original Owner69 and147 repairs, F64 admission and mutation writers unchanged")
    source_gate = dict(functions=3434, unchanged_original_bodies=3423, changed=CONFIG["changed_functions"],
        added=CONFIG["added_functions"], all_original_ABIs_unchanged=True, all_original_function_order_unchanged=True,
        all_original_block_and_SSA_checks=True, maximum_highest_ssa_slot=max(high.values()),
        ssa_slot_limit=2047, complete_internal_call_arity_and_DAG=True, unchanged_external_calls=external,
        strict_affected=strict, inherited_strict_affected=inherited_strict,
        complete_candidate_custody=pin(custody_raw), exact_whole_body_transactions=bridge,
        complete_protected_functions=protected)
    write(output / "original-source-gates.json", encode(source_gate))

    shared = ["--runtime", runtime, "--rng", root / "tools/current_runtime/source/units/rng03.hepta",
        "--owners", root / "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta",
        "--name", CONFIG["profile"], "--prefix", CONFIG["prefix"]]
    old_output = output / "original65"
    old_process, _, old_stderr = invoke([root / ns / "original_partition_portable.py", *shared,
        "--output", old_output], output / "process-original65")
    need(old_process["exit_code"] not in (None, 0) and not old_process["timed_out"]
         and old_stderr.endswith(b"ValueError: invalid unit count\n")
         and not (old_output / "partition.json").exists(), "original65 refused by unchanged64-object gate")
    old_manifest = document(whole(old_output / "manifest.json")[0])
    need(len(old_manifest["units"]) == 65 and old_manifest["runtime"] == plan["manifest"]["runtime"],
         "all65 original units emitted before original refusal")
    old_receipts = []
    for entry, wanted in zip(old_manifest["units"], plan["original_contiguous_grouping"]["complete_unit_identities"]):
        need(entry["name"] == wanted["name"] and entry["path"] == "units/" + wanted["name"] + ".hepta"
             and entry["sha256"] == wanted["sha256"], "all original unit manifest records")
        raw = whole(old_output / entry["path"], dict(bytes=wanted["bytes"], sha256=wanted["sha256"]))[0]
        old_receipts.append(dict(name=entry["name"], identity=pin(raw)))
    packed = output / "packed62"
    packed_process, _, packed_stderr = invoke([root / ns / "partition_portable.py", *shared,
        "--output", packed], output / "process-packed62")
    need(packed_process["exit_code"] == 0 and not packed_process["timed_out"] and not packed_stderr,
         "actual packed Python partition and complete source gates")
    manifest_raw = whole(packed / "manifest.json", plan["manifest_identity"])[0]
    need(manifest_raw == plan["manifest_raw"].encode("ascii") and document(manifest_raw) == plan["manifest"],
         "entire actual manifest equals independent complete plan")
    unit_receipts = []
    for wanted in plan["unit_roster"]:
        raw = whole(packed / wanted["path"], wanted["source"])[0]
        parsed = builder.parse_source(raw, unit=True)
        imports = {n: [[v.decode("ascii") for v in part] for part in signature]
                   for n, signature in parsed["imports"].items()}
        actual = dict(name=wanted["name"], path=wanted["path"], source=pin(raw),
            functions=parsed["functions"], signatures=len(parsed["signatures"]), blocks=parsed["blocks"],
            instructions=parsed["instructions"], exports=parsed["exports"], imports=imports,
            complete_defined_function_order=list(parsed["definitions"]))
        need(actual == wanted, "every whole unit, complete ABI and original function order")
        unit_receipts.append(dict(name=wanted["name"], source=pin(raw),
                                  functions=parsed["functions"], signatures=len(parsed["signatures"])))
    partition = document(whole(packed / "partition.json")[0])
    need(partition["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and partition["source_sha256"] == CONFIG["candidate"]["sha256"]
         and partition["functions"] == 3434 and partition["units_planned"] == 62
         and partition["complete_core_bodies_matched"] == 3434 and partition["global_exports"] == 3445
         and partition["module_dependencies"] == plan["module_dependencies"]
         and partition["compiler_executed"] is False and partition["runtime_executed"] is False,
         "actual whole-body/import/provider/module-DAG original source predicates")
    checked = output / "independent-source-check"
    check_process, _, check_stderr = invoke([root / ns / "build_portable.py",
        "--manifest", packed / "manifest.json", "--source-root", packed, "--check-only",
        "--output", checked], output / "process-independent-source-check")
    need(check_process["exit_code"] == 0 and not check_process["timed_out"] and not check_stderr,
         "independent unchanged builder check-only entrypoint")
    checked_report = document(whole(checked / "build.json")[0])
    need(checked_report["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and checked_report["functions"] == 3434 and checked_report["units_planned"] == 62
         and checked_report["complete_core_bodies_matched"] == 3434 and checked_report["global_exports"] == 3445
         and checked_report["module_dependencies"] == plan["module_dependencies"]
         and checked_report["limits"] == CONFIG["original_limits"]
         and checked_report["processes"] == [] and checked_report["units"] == []
         and checked_report["all_inputs_unchanged"] is True
         and checked_report["result_executable_executed"] is False and checked_report["torch_executed"] is False,
         "complete independent source check without native children")
    need(len(old_receipts) == 65 and len(unit_receipts) == 62
         and sum(r["functions"] for r in unit_receipts) == 3462, "all original and new units")
    for relative, raw in inputs.items():
        actual, facts = whole(root / relative, pin(raw))
        need(actual == raw and facts == before[relative], "every original input unchanged")
    own_after, own_facts = whole(Path(__file__).resolve(strict=True))
    need(own_after == own_raw and own_facts == own_before and whole(runtime)[0] == expected
         and whole(parent_path, CONFIG["parent"])[0] == parent,
         "complete check runner, explicit parent and composed runtime unchanged")
    result = dict(schema="heptatorch.legacy3434.original-python-composition-and-partition.v1",
        status="PASS_ACTUAL_PYTHON3434_COMPOSITION_AND62_UNIT_SOURCE_PARTITION",
        source=pin(composed), parent=pin(parent), source_functions=3434,
        original_whole_grouping_inverse=inverse, complete_actual_composition=composition,
        complete_original_source_gates=source_gate, production_composer_process=composed_process,
        original65_refusal=dict(process=old_process, expected_error="ValueError: invalid unit count",
                               complete_emitted_units=old_receipts, original_object_limit=64),
        actual62_partition=dict(process=packed_process, complete_original_report=partition,
                                manifest=pin(manifest_raw), complete_units=unit_receipts),
        independent_source_check=dict(process=check_process, complete_original_report=checked_report),
        complete_fixed_inputs=CONFIG["fixed_input_count"], all_complete_inputs_unchanged=True, original_Python_executed=True,
        all3434_original_block_SSA_and_call_gates_executed=True, original_object_limit=64,
        total_native_defined_functions=3462, global_exports=3445, compiler_executed=False,
        linker_executed=False, native_executed=False, Torch_executed=False,
        native_or_numerical_qualification=False, full_pytorch_rewrite_complete=False, public_qualification="HOLD")
    write(output / "result.json", encode(result))
    print(json.dumps(dict(status=result["status"], source=result["source"],
                          units=62, original65_refused=True, native_executed=False), sort_keys=True), flush=True)


def emit_complete_reports(output):
    names = ["result.json", "failure.json", "literal-composition.json", "original-source-gates.json",
             "complete-input-identities.json", "candidate-custody.json", "original65/manifest.json", "packed62/manifest.json",
             "packed62/partition.json", "independent-source-check/build.json"]
    for phase in ["compose", "original65", "packed62", "independent-source-check"]:
        names.extend("process-" + phase + "/" + name for name in ["process.json", "stdout.bin", "stderr.bin"])
    rows, total = [], 0
    for name in names:
        path = output / name
        if not path.exists():
            continue
        raw = whole(path)[0]
        need(len(raw) <= 1048576, "bounded whole source proof")
        compressed = zlib.compress(raw, 9)
        need(zlib.decompress(compressed) == raw, "whole compressed report roundtrip")
        encoded = base64.b64encode(compressed).decode("ascii")
        count = (len(encoded) + 16383) // 16384
        total += len(encoded)
        need(total <= 4194304, "complete inline proof bound")
        for index in range(count):
            chunk = encoded[index * 16384:(index + 1) * 16384]
            print(json.dumps(dict(status="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK",
                original_member="legacy3434-source/" + name, role="legacy3434-complete-source-proof",
                complete_identity=pin(raw), compressed_identity=pin(compressed), encoding="base64-zlib",
                chunk_index=index, chunk_count=count, text_offset=index * 16384,
                chunk_text_sha256=hashlib.sha256(chunk.encode("ascii")).hexdigest(),
                complete_zlib_EOF_and_byte_roundtrip=True, encoded=chunk), sort_keys=True), flush=True)
        rows.append(dict(path=name, identity=pin(raw), compressed_identity=pin(compressed),
                         chunks=count, encoded_characters=len(encoded)))
    print(json.dumps(dict(status="COMPLETE_LEGACY3434_SOURCE_PROOF_EXPORT", streams=rows,
        complete_encoded_characters=total, native_executed=False, Torch_executed=False,
        public_qualification="HOLD"), sort_keys=True), flush=True)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        run(args)
    except BaseException:
        if args.output.is_dir() and not (args.output / "failure.json").exists():
            write(args.output / "failure.json", encode(dict(status="FAIL", traceback=traceback.format_exc(),
                native_executed=False, Torch_executed=False, public_qualification="HOLD")))
        raise
    finally:
        if args.output.is_dir():
            emit_complete_reports(args.output)


if __name__ == "__main__":
    main()
