#!/usr/bin/env python3
"""Execute the entire fixed3394-to3424 F32 DAG composition and original-budget partition."""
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

CONFIG = json.loads(r'''{"namespace":"tools/current_runtime/rankn_f32_dag_partition3424_single_owner_v1","component":"tools/current_runtime/rankn_f32_dag_partition3424_single_owner_v1","parent":{"bytes":11128797,"sha256":"01890199ff35fad722a10f2a169d237a528557966e244493c21b39d7d9d2c103"},"candidate":{"bytes":11231517,"sha256":"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"},"parent_parts":[{"path":"reports/rankn_f32_leaf_fill3394_v1/source-v1/aggregate.part-0.hepta","bytes":3000000,"sha256":"e88471aa405e93bf8694a3d9e5ab086864efcad367832ba9670fe58afa298340"},{"path":"reports/rankn_f32_leaf_fill3394_v1/source-v1/aggregate.part-1.hepta","bytes":3000000,"sha256":"aa54cf1dc9dc1b4566e1644fcacf4435e3ec0d251a2c01a87e52587e6fb27d37"},{"path":"reports/rankn_f32_leaf_fill3394_v1/source-v1/aggregate.part-2.hepta","bytes":3000000,"sha256":"ae4f9b75d43b291d6e17ce2ab8a0344f3ddbb1d6c1bbd7ec844cc510855c7564"},{"path":"reports/rankn_f32_leaf_fill3394_v1/source-v1/aggregate.part-3.hepta","bytes":2128797,"sha256":"742cab782ecefde7e8dac355f2c59426a3668b8f1062f4f615115380f84e926b"}],"candidate_parts":[{"path":"reports/rankn_f32_dag3424_v1/source-single-owner-v1/aggregate.part-0.hepta","bytes":3000000,"sha256":"a3f875c4878f186a847450032bc06dbd7bbcecdd160b8fc3de4f33f2176528c7"},{"path":"reports/rankn_f32_dag3424_v1/source-single-owner-v1/aggregate.part-1.hepta","bytes":3000000,"sha256":"7060fa941d4cd2891ada77579bd4ebbce8cb225179509e1e03ad4aa2d521a1c9"},{"path":"reports/rankn_f32_dag3424_v1/source-single-owner-v1/aggregate.part-2.hepta","bytes":3000000,"sha256":"d087437100b32d5cd203eac8a42ce13d171a847188395e2bb787bb8b886666e6"},{"path":"reports/rankn_f32_dag3424_v1/source-single-owner-v1/aggregate.part-3.hepta","bytes":2231517,"sha256":"871a15fc9b2f2cbae7c5b49fbc164c87e6026e2cd7dfe2e9f4843560189f4938"}],"new_component_files":[{"path":"tools/current_runtime/rankn_f32_dag_partition3424_single_owner_v1/partition_portable.py","bytes":7662,"sha256":"5851138f41553803746ce156beed2d7bc8eb5e521d8845ceedf66f16d8f884d2"},{"path":"tools/current_runtime/rankn_f32_dag_partition3424_single_owner_v1/build_portable.py","bytes":18770,"sha256":"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"},{"path":"tools/current_runtime/rankn_f32_dag_partition3424_single_owner_v1/original_partition_portable.py","bytes":6372,"sha256":"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"},{"path":"tools/current_runtime/rankn_f32_dag_partition3424_single_owner_v1/partition-derivation.json","bytes":19989,"sha256":"89e1d906e482874aabbb6d722c258a1c37128aa2de767f167725278b96c88d26"},{"path":"tools/current_runtime/rankn_f32_dag_partition3424_single_owner_v1/complete-plan.json","bytes":1834719,"sha256":"fe87ba29f19a48565b2261883e34afd8df3061d61813b477827b39a0d629c1d9"},{"path":"tools/current_runtime/rankn_f32_dag_partition3424_single_owner_v1/plan.js","bytes":9513,"sha256":"03a51739ae420e162a52929fa1db7607306dd46129fa99357ae4dd93b4794692"},{"path":"tools/current_runtime/rankn_f32_dag_partition3424_single_owner_v1/compose.py","bytes":10755,"sha256":"0951b109b634d087608aba354d1825f390899ffaa250885aa29eda84856399b6"},{"path":"tools/current_runtime/rankn_f32_dag_partition3424_single_owner_v1/source-graft.json","bytes":209777,"sha256":"fb02f174b91ee8450ac46ccd4f701e57956bdce3d7103ef5e9a83ec9f92e0e84"}],"existing_inputs":[{"path":"tools/current_runtime/source/units/rng03.hepta","bytes":23515,"sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},{"path":"tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta","bytes":19708,"sha256":"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/basis-source-checker.py","bytes":9493,"sha256":"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/basis-call-checker.py","bytes":12760,"sha256":"2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"},{"path":"tools/current_runtime/rankn_f32_retain3379_v1/basis-ssa-slot-checker.py","bytes":3762,"sha256":"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"}],"original_limits":{"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,"blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,"link_bytes":8388608,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096},"original_old_units":65,"expected_new_units":62,"prefix":"f32dag_3424_v1","profile":"current3424-f32-dag-complete-public-v1","changed_functions":["command_argument","backward_command","softmin_protocol_previous_command","ranknmmad3128_selected","ranknmmad3128_node"],"added_functions":["ranknf32dag_allocate_admit","ranknf32dag_allocate","ranknf32dag_sum","ranknf32dag_copy_leaf","ranknf32dag_leaf","ranknf32dag_deposit","ranknf32dag_copy_seed","ranknf32dag_selected","ranknf32dag_node_local","ranknf32dag_parent","ranknf32dag_mark_parent","ranknf32dag_graph","ranknf32dag_words","ranknf32dag_input","ranknf32dag_admit","ranknf32dag_tensor","ranknf32dag_make","ranknf32dag_previous_node","ranknf32dag_previous_selected","ranknf32dag_previous_command_argument","ranknf32dag_needs_pair","ranknf32dag_public_matmul","ranknf32dag_contribution","ranknf32dag_matmul_backward","ranknf32dag_apply","ranknf32dag_run","ranknf32dag_check","ranknf32dag_execute","ranknf32dag_extended","ranknf32dag_previous_backward_command"],"strict_affected":{"ranknf32dag_allocate_admit":{"bytes":2087,"sha256":"5730fb0bec90b6934216747660330f03498a3596bf1911ffbb73114a73b41fc1","blocks":7,"edges":8,"assignments":35,"terminators":7,"instructions":42,"calls":9,"maximum_block_arguments":2,"effects":["read","write","trap"]},"ranknf32dag_allocate":{"bytes":5508,"sha256":"a0818bafeaab75d839abb1a3c90765c8ead01b79826348337ac70ca656fb6fa3","blocks":15,"edges":22,"assignments":61,"terminators":15,"instructions":76,"calls":21,"maximum_block_arguments":9,"effects":["read","write","trap"]},"ranknf32dag_sum":{"bytes":1183,"sha256":"89861c80580dac5db54872905d80e5b2c0ee77aac2c22792faecffcc2cbeb958","blocks":6,"edges":6,"assignments":15,"terminators":6,"instructions":21,"calls":4,"maximum_block_arguments":4,"effects":["read","write","trap"]},"ranknf32dag_copy_leaf":{"bytes":2464,"sha256":"7286a207a827b30251d9869e2156c976559a58a0aae9e47c62b6bf96113db007","blocks":9,"edges":12,"assignments":30,"terminators":9,"instructions":39,"calls":11,"maximum_block_arguments":4,"effects":["read","write","trap"]},"ranknf32dag_leaf":{"bytes":1317,"sha256":"8ee52a6806248ab9c4ee332db2685c5a9f58ad9405c67cc7ce40a90f235f15a1","blocks":5,"edges":6,"assignments":14,"terminators":5,"instructions":19,"calls":5,"maximum_block_arguments":3,"effects":["read","write","trap"]},"ranknf32dag_deposit":{"bytes":7292,"sha256":"22296f35346ab807ff68cdabecf80fd9e99ce6474de1cb7fa5ecc73d0e9e9d8c","blocks":16,"edges":23,"assignments":107,"terminators":16,"instructions":123,"calls":25,"maximum_block_arguments":8,"effects":["read","write","trap"]},"ranknf32dag_copy_seed":{"bytes":3588,"sha256":"bd8028349d4af03ced466a254d1af588c1260fb14b81174175996fd95e4ac116","blocks":11,"edges":13,"assignments":37,"terminators":11,"instructions":48,"calls":11,"maximum_block_arguments":8,"effects":["read","write","trap"]},"ranknf32dag_selected":{"bytes":1899,"sha256":"6501bbe72c917923fe1b71360b06da1e96ba1c181eb0355553db8666acdb9438","blocks":5,"edges":6,"assignments":39,"terminators":5,"instructions":44,"calls":7,"maximum_block_arguments":3,"effects":["read","write","trap"]},"ranknf32dag_node_local":{"bytes":5439,"sha256":"afa3243bebb5001797440785398d8b0d2854de8e2d78cf33ebcb2d224ad9b97d","blocks":7,"edges":10,"assignments":113,"terminators":7,"instructions":120,"calls":30,"maximum_block_arguments":6,"effects":["read","write","trap"]},"ranknf32dag_parent":{"bytes":495,"sha256":"61b61bf989878d5e5a276e886261f4da97a7834f5f7e5ad3a99894b96953b242","blocks":3,"edges":2,"assignments":5,"terminators":3,"instructions":8,"calls":2,"maximum_block_arguments":2,"effects":["read","write","trap"]},"ranknf32dag_mark_parent":{"bytes":736,"sha256":"b72dde3f9193d7c25847dc5b733613128a5b8688bfcc07e120d2d9c82cab813f","blocks":3,"edges":2,"assignments":10,"terminators":3,"instructions":13,"calls":4,"maximum_block_arguments":2,"effects":["read","write","trap"]},"ranknf32dag_graph":{"bytes":7061,"sha256":"8941ae686d1a9a604b0ec826d6e2d23372e70bd54d903b72af77fe82c461295e","blocks":17,"edges":27,"assignments":77,"terminators":17,"instructions":94,"calls":21,"maximum_block_arguments":5,"effects":["read","write","trap"]},"ranknf32dag_words":{"bytes":3280,"sha256":"5d1c5c1e1b7f305c0bf4f92ba14c1628cec5f46fd8a6283e4e2d434d1719e991","blocks":9,"edges":10,"assignments":43,"terminators":9,"instructions":52,"calls":12,"maximum_block_arguments":8,"effects":["read","write","trap"]},"ranknf32dag_input":{"bytes":1294,"sha256":"c151240c0c25abc74ad97c58e3cf5951393afa1a1a3bad529c99011a2c386306","blocks":5,"edges":4,"assignments":15,"terminators":5,"instructions":20,"calls":5,"maximum_block_arguments":2,"effects":["read","write","trap"]},"ranknf32dag_admit":{"bytes":730,"sha256":"3a2620e546e72847a6e4c974404827d12b2f9c0a891b38a9f5eafb71586b0cba","blocks":4,"edges":4,"assignments":8,"terminators":4,"instructions":12,"calls":3,"maximum_block_arguments":3,"effects":["read","write","trap"]},"ranknf32dag_tensor":{"bytes":16011,"sha256":"13d6813532e1952264beb2a8d5b3308a12644abe0a02ecd5567e29c29f962e06","blocks":25,"edges":38,"assignments":196,"terminators":25,"instructions":221,"calls":37,"maximum_block_arguments":14,"effects":["read","write","trap"]},"ranknf32dag_make":{"bytes":3114,"sha256":"ecf54a9efa2879080bd928b85f36a051b2458ae7285d3477cb3d095b9fd37ed3","blocks":9,"edges":10,"assignments":53,"terminators":9,"instructions":62,"calls":17,"maximum_block_arguments":4,"effects":["read","write","trap"]},"ranknf32dag_previous_node":{"bytes":1604,"sha256":"ac78e356ca770e84f02033844dd976c68ce03d4fd6b4b30fe7d91f3eeef5afed","blocks":5,"edges":4,"assignments":30,"terminators":5,"instructions":35,"calls":6,"maximum_block_arguments":2,"effects":["read","write","trap"]},"ranknf32dag_previous_selected":{"bytes":2369,"sha256":"69654398b360451b04bd731827db2c7584965e90840f699c3f0edb08f2f4e70d","blocks":5,"edges":6,"assignments":50,"terminators":5,"instructions":55,"calls":12,"maximum_block_arguments":3,"effects":["read","write","trap"]},"ranknf32dag_previous_command_argument":{"bytes":1516,"sha256":"7048d93dd19593f4a20243c6839af1d186034288a3fcfa55f3edba4421c93559","blocks":6,"edges":6,"assignments":13,"terminators":6,"instructions":19,"calls":3,"maximum_block_arguments":5,"effects":["read","write","trap"]},"ranknf32dag_needs_pair":{"bytes":2611,"sha256":"3750b927427b93fef34c1d789850fbe034e4e08b6e173ade2904306dacd66914","blocks":6,"edges":9,"assignments":41,"terminators":6,"instructions":47,"calls":12,"maximum_block_arguments":4,"effects":["read","write","trap"]},"ranknf32dag_public_matmul":{"bytes":572,"sha256":"e6cc43bb24301cdfa6867c6eb935d0df72f3faf84c4d3876ba1819bb4faaf05e","blocks":3,"edges":2,"assignments":5,"terminators":3,"instructions":8,"calls":3,"maximum_block_arguments":3,"effects":["read","write","trap"]},"ranknf32dag_contribution":{"bytes":6397,"sha256":"03a4483b51765c24d9d5bb5672909175b19772b1191d84973e9fe2e5bec3afd9","blocks":5,"edges":6,"assignments":125,"terminators":5,"instructions":130,"calls":35,"maximum_block_arguments":8,"effects":["read","write","trap"]},"ranknf32dag_matmul_backward":{"bytes":3726,"sha256":"d50823794d22733e230967193e5b6a9e53eec201d3a4dfe6052850730ce5c60e","blocks":7,"edges":10,"assignments":37,"terminators":7,"instructions":44,"calls":12,"maximum_block_arguments":8,"effects":["read","write","trap"]},"ranknf32dag_apply":{"bytes":2448,"sha256":"e7857fb22ffc461b77173bf2c4673dbc163e0e2f999499f93387aac3802b66e7","blocks":8,"edges":8,"assignments":19,"terminators":8,"instructions":27,"calls":7,"maximum_block_arguments":6,"effects":["read","write","trap"]},"ranknf32dag_run":{"bytes":6181,"sha256":"d930be86d34a04e10ab6caedbd3a600b4c0a2adbb8ac7fe54dcf9036c518d884","blocks":12,"edges":17,"assignments":75,"terminators":12,"instructions":87,"calls":18,"maximum_block_arguments":11,"effects":["read","write","trap"]},"ranknf32dag_check":{"bytes":1841,"sha256":"210a6255dc5141998e3e0738b3363a791420884e65c4314fa3a3ed5a223a2f58","blocks":9,"edges":8,"assignments":29,"terminators":9,"instructions":38,"calls":9,"maximum_block_arguments":3,"effects":["read","write","trap"]},"ranknf32dag_execute":{"bytes":8678,"sha256":"31fa581a931c1681cecd7f7bd73419fdfe26a015f0428cb8c6e868b8f8318470","blocks":22,"edges":33,"assignments":91,"terminators":22,"instructions":113,"calls":23,"maximum_block_arguments":12,"effects":["read","write","trap"]},"ranknf32dag_extended":{"bytes":999,"sha256":"c5a8c7318d6aedca599addcf30da154c646dbb8a45d6d632734a339af7a26340","blocks":4,"edges":5,"assignments":12,"terminators":4,"instructions":16,"calls":5,"maximum_block_arguments":3,"effects":["read","write","trap"]},"ranknf32dag_previous_backward_command":{"bytes":2334,"sha256":"1fa251d1bd39b1e8e77101b46bec8352da3a9568016b63844d063395f80f1490","blocks":9,"edges":10,"assignments":19,"terminators":9,"instructions":28,"calls":6,"maximum_block_arguments":5,"effects":["read","write","trap"]},"command_argument":{"bytes":2115,"sha256":"b0bd9e991ed03e824f740363a0741f747601cbb6dba627281f89aa66299b4193","blocks":6,"edges":7,"assignments":23,"terminators":6,"instructions":29,"calls":6,"maximum_block_arguments":6,"effects":["read","write","trap"]},"backward_command":{"bytes":2659,"sha256":"d8f48ab68e56ceb45b1c466c2fe0450d64c8ac56aa90bfd9b68f02bc7e049edf","blocks":9,"edges":11,"assignments":22,"terminators":9,"instructions":31,"calls":7,"maximum_block_arguments":6,"effects":["read","write","trap"]},"softmin_protocol_previous_command":{"bytes":39840,"sha256":"f99bcb7668179a79054ba493deb6cc655d4ef0c7bc77c5e0898d79b6b394386e","blocks":99,"edges":146,"assignments":390,"terminators":99,"instructions":489,"calls":113,"maximum_block_arguments":16,"effects":["read","write","trap"]},"ranknmmad3128_selected":{"bytes":464,"sha256":"08ca71d17809106609f396c7792a5145d35ebc6018b737a84d8d852cf08dae05","blocks":3,"edges":2,"assignments":5,"terminators":3,"instructions":8,"calls":2,"maximum_block_arguments":2,"effects":["read","write","trap"]},"ranknmmad3128_node":{"bytes":456,"sha256":"6983d7f8863d99815e8264ebeb493e052763d90133a124fe14a2910784bf7e87","blocks":3,"edges":2,"assignments":5,"terminators":3,"instructions":8,"calls":2,"maximum_block_arguments":2,"effects":["read","write","trap"]}},"protected_functions":{"rng_command":{"bytes":25166,"sha256":"803cfad98a90d3b20e00896006bf14db8ce7065588a00d138fea448fb9c1fcc1"},"owner69_f32_strided_view":{"bytes":2792,"sha256":"198ae5254cd0991e52eed3467bf05c711893c47b777e3fa2b92f5073b34f3bfb"},"rankn_command":{"bytes":14127,"sha256":"6224a9a8247ca470b5fd053b4add20663bdcc4dc4ac526f5fe2258682386a25d"},"rankngraph147_query_lookup":{"bytes":3177,"sha256":"476505b8e53f4653cf91267ba66a4df37aa21646eaedf210d5498b550c3c7e3e"},"ranknshared147_query_lookup":{"bytes":2272,"sha256":"f1ab963fa9eeb11d67e5be61a4dd06b75ad096503e4c2aed0b57f4c333c4ca94"},"u1524_rankn_fill_lookup":{"bytes":907,"sha256":"d46e703e06e589c3b0096758b863ce7256429551f569e3396405dc187572c526"},"u1524_rankn_fill_admit":{"bytes":620,"sha256":"c333bb6858cbd9e2fd53a33ba7adb350ac104a4896ac11def464133b6af5f850"},"f64ranknfill3219_candidate":{"bytes":1021,"sha256":"c765f5bd88884ee5155df618b28f8a6fce3c3af288a3d6c5f07f0b5b647b985d"},"u1524_rankn_fill_tensor":{"bytes":4052,"sha256":"e563c669b667910251ebabd89900ac6dc6e2208063d400a4a29af03161950e60"},"u1524_rankn_fill_address":{"bytes":2841,"sha256":"3199d9da83fa69b2ab178c475540884e0950fca2660fa10cd6b4f87310e4b76e"},"version_can_bump":{"bytes":1012,"sha256":"70e9b684e4d35b1b49577fafbc0e2db28b81ad7022fd7a553e902513e8aa6159"},"bump_version":{"bytes":835,"sha256":"9c6ae5bae12f55349f523a25d6de8b9cd925826c008bc0e0a6e4de9b57ffc02e"},"typed_store":{"bytes":835,"sha256":"cf31a6d2a1026a2681271dc9ca4af5dc387f71e0b6ecb2ef7687de41671ea0eb"}},"fixed_input_count":21,"expected_whole_body_transactions":[{"ordinal":0,"kind":"replace","name":"command_argument","offset":493359,"complete_before":{"bytes":1495,"sha256":"b7d998a990ecce0eb21ca9ad5404cfb1f6ea9a65539f23b737084fc132557816"},"complete_after":{"bytes":2115,"sha256":"b0bd9e991ed03e824f740363a0741f747601cbb6dba627281f89aa66299b4193"},"original":{"bytes":11128797,"sha256":"01890199ff35fad722a10f2a169d237a528557966e244493c21b39d7d9d2c103"},"derived":{"bytes":11129417,"sha256":"a6322acadbbdbfaae0e9e957e092d3423864901556600e08864245aa4859deb6"},"whole_global_forward":true,"whole_coordinate_forward":true,"whole_global_inverse":true,"whole_coordinate_inverse":true},{"ordinal":1,"kind":"replace","name":"backward_command","offset":616764,"complete_before":{"bytes":2313,"sha256":"6d843330bb633007de93122ee37878baf53ebac7daee0982c2100a4c1e06db05"},"complete_after":{"bytes":2659,"sha256":"d8f48ab68e56ceb45b1c466c2fe0450d64c8ac56aa90bfd9b68f02bc7e049edf"},"original":{"bytes":11129417,"sha256":"a6322acadbbdbfaae0e9e957e092d3423864901556600e08864245aa4859deb6"},"derived":{"bytes":11129763,"sha256":"9838e0e80da6ac839269260778e79487e8a757b796eb0a17dd5cf2a7899d8dfb"},"whole_global_forward":true,"whole_coordinate_forward":true,"whole_global_inverse":true,"whole_coordinate_inverse":true},{"ordinal":2,"kind":"replace","name":"softmin_protocol_previous_command","offset":4028478,"complete_before":{"bytes":39821,"sha256":"e3c55f505491986f13e8bdaa90986a43e4b4cba378c2fa8a93e937e99b598f3d"},"complete_after":{"bytes":39840,"sha256":"f99bcb7668179a79054ba493deb6cc655d4ef0c7bc77c5e0898d79b6b394386e"},"original":{"bytes":11129763,"sha256":"9838e0e80da6ac839269260778e79487e8a757b796eb0a17dd5cf2a7899d8dfb"},"derived":{"bytes":11129782,"sha256":"535987484bbf861185a1deb970c0a327e5a8a76282112756661e8d42f1f46ada"},"whole_global_forward":true,"whole_coordinate_forward":true,"whole_global_inverse":true,"whole_coordinate_inverse":true},{"ordinal":3,"kind":"replace","name":"ranknmmad3128_selected","offset":10213552,"complete_before":{"bytes":2362,"sha256":"93e62309c2dba303bd10a3d8a95901d74721cc773054fbd29a050172af6e35c9"},"complete_after":{"bytes":464,"sha256":"08ca71d17809106609f396c7792a5145d35ebc6018b737a84d8d852cf08dae05"},"original":{"bytes":11129782,"sha256":"535987484bbf861185a1deb970c0a327e5a8a76282112756661e8d42f1f46ada"},"derived":{"bytes":11127884,"sha256":"ab3b5dfc8a768a88d97672de0e04663f56cb8c9db991b3b1c19736c8c7389d69"},"whole_global_forward":true,"whole_coordinate_forward":true,"whole_global_inverse":true,"whole_coordinate_inverse":true},{"ordinal":4,"kind":"replace","name":"ranknmmad3128_node","offset":10224479,"complete_before":{"bytes":1597,"sha256":"3693d017dc09b872442b4e638005d3e497fcda72b2f6b404134c73cce6b5c31a"},"complete_after":{"bytes":456,"sha256":"6983d7f8863d99815e8264ebeb493e052763d90133a124fe14a2910784bf7e87"},"original":{"bytes":11127884,"sha256":"ab3b5dfc8a768a88d97672de0e04663f56cb8c9db991b3b1c19736c8c7389d69"},"derived":{"bytes":11126743,"sha256":"beab607e74d485e6d636ed5b8626d079ce07c0afb86f1aa720551eaafefd964e"},"whole_global_forward":true,"whole_coordinate_forward":true,"whole_global_inverse":true,"whole_coordinate_inverse":true},{"ordinal":5,"kind":"append","name":null,"offset":11126743,"complete_before":{"bytes":0,"sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},"complete_after":{"bytes":104774,"sha256":"11286b318914f36112f74a112151bdbf289110634e949e39dd6741ac5bd972fe"},"original":{"bytes":11126743,"sha256":"beab607e74d485e6d636ed5b8626d079ce07c0afb86f1aa720551eaafefd964e"},"derived":{"bytes":11231517,"sha256":"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"},"whole_global_forward":true,"whole_coordinate_forward":true,"whole_global_inverse":true,"whole_coordinate_inverse":true}]}''')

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
    need(plan["source"] == CONFIG["candidate"] and plan["complete_function_count"] == 3424
         and plan["units_planned"] == 62 and plan["original_contiguous_grouping"]["units"] == 65, "exact source plan")
    runtime, composition_path = output / "composed.hepta", output / "literal-composition.json"
    parent_path = output / "parent3394.hepta"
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
         and composition["functions"] == 3424 and composition["original_functions"] == 3394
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
    need(len(old) == 3394 and len(current) == 3424
         and {n for n in old if old[n] != current[n]} == set(CONFIG["changed_functions"])
         and set(current) - set(old) == set(CONFIG["added_functions"])
         and list(current) == list(old) + CONFIG["added_functions"], "all3389 unchanged original bodies and exact order")
    need(all(old_parse["signatures"][n] == current_parse["signatures"][n] for n in old), "all original ABIs")
    high = {}
    for name, raw in current.items():
        structure.check_function(name, raw)
        high[name] = slots.highest_slot(raw)
        need(high[name] <= 2047, "original per-function SSA slot bound")
    external = calls.check_calls({n: raw.decode("ascii") for n, raw in old.items()},
                                 {n: raw.decode("ascii") for n, raw in current.items()})
    strict = typed_affected3424(current, (*CONFIG["added_functions"], *CONFIG["changed_functions"]))
    need(strict == CONFIG["strict_affected"], "all35 complete actual DAG typed CFG SSA and effect gates")
    bridge = composition["complete_whole_body_transactions"]
    need(bridge == CONFIG["expected_whole_body_transactions"],
         "all six whole source transformations match complete pinned body transaction identities")
    protected = {name: pin(current[name]) for name in CONFIG["protected_functions"]}
    need(protected == CONFIG["protected_functions"]
         and all(old[name] == current[name] for name in protected),
         "all original Owner69 and147 repairs, F64 admission and mutation writers unchanged")
    source_gate = dict(functions=3424, unchanged_original_bodies=3389, changed=CONFIG["changed_functions"],
        added=CONFIG["added_functions"], all_original_ABIs_unchanged=True, all_original_function_order_unchanged=True,
        all_original_block_and_SSA_checks=True, maximum_highest_ssa_slot=max(high.values()),
        ssa_slot_limit=2047, complete_internal_call_arity_and_DAG=True, unchanged_external_calls=external,
        strict_affected=strict, exact_whole_body_transactions=bridge, complete_protected_functions=protected)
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
         and partition["functions"] == 3424 and partition["units_planned"] == 62
         and partition["complete_core_bodies_matched"] == 3424 and partition["global_exports"] == 3435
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
         and checked_report["functions"] == 3424 and checked_report["units_planned"] == 62
         and checked_report["complete_core_bodies_matched"] == 3424 and checked_report["global_exports"] == 3435
         and checked_report["module_dependencies"] == plan["module_dependencies"]
         and checked_report["limits"] == CONFIG["original_limits"]
         and checked_report["processes"] == [] and checked_report["units"] == []
         and checked_report["all_inputs_unchanged"] is True
         and checked_report["result_executable_executed"] is False and checked_report["torch_executed"] is False,
         "complete independent source check without native children")
    need(len(old_receipts) == 65 and len(unit_receipts) == 62
         and sum(r["functions"] for r in unit_receipts) == 3452, "all original and new units")
    for relative, raw in inputs.items():
        actual, facts = whole(root / relative, pin(raw))
        need(actual == raw and facts == before[relative], "every original input unchanged")
    own_after, own_facts = whole(Path(__file__).resolve(strict=True))
    need(own_after == own_raw and own_facts == own_before and whole(runtime)[0] == expected
         and whole(parent_path, CONFIG["parent"])[0] == parent,
         "complete check runner, explicit parent and composed runtime unchanged")
    result = dict(schema="heptatorch.current3424.original-python-composition-and-partition.v1",
        status="PASS_ACTUAL_PYTHON3424_COMPOSITION_AND62_UNIT_SOURCE_PARTITION",
        source=pin(composed), parent=pin(parent), source_functions=3424,
        original_whole_grouping_inverse=inverse, complete_actual_composition=composition,
        complete_original_source_gates=source_gate, production_composer_process=composed_process,
        original65_refusal=dict(process=old_process, expected_error="ValueError: invalid unit count",
                               complete_emitted_units=old_receipts, original_object_limit=64),
        actual62_partition=dict(process=packed_process, complete_original_report=partition,
                                manifest=pin(manifest_raw), complete_units=unit_receipts),
        independent_source_check=dict(process=check_process, complete_original_report=checked_report),
        complete_fixed_inputs=CONFIG["fixed_input_count"], all_complete_inputs_unchanged=True, original_Python_executed=True,
        all3424_original_block_SSA_and_call_gates_executed=True, original_object_limit=64,
        total_native_defined_functions=3452, global_exports=3435, compiler_executed=False,
        linker_executed=False, native_executed=False, Torch_executed=False,
        native_or_numerical_qualification=False, full_pytorch_rewrite_complete=False, public_qualification="HOLD")
    write(output / "result.json", encode(result))
    print(json.dumps(dict(status=result["status"], source=result["source"],
                          units=62, original65_refused=True, native_executed=False), sort_keys=True), flush=True)


def emit_complete_reports(output):
    names = ["result.json", "failure.json", "literal-composition.json", "original-source-gates.json",
             "complete-input-identities.json", "original65/manifest.json", "packed62/manifest.json",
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
                original_member="current3424-source/" + name, role="current3424-complete-source-proof",
                complete_identity=pin(raw), compressed_identity=pin(compressed), encoding="base64-zlib",
                chunk_index=index, chunk_count=count, text_offset=index * 16384,
                chunk_text_sha256=hashlib.sha256(chunk.encode("ascii")).hexdigest(),
                complete_zlib_EOF_and_byte_roundtrip=True, encoded=chunk), sort_keys=True), flush=True)
        rows.append(dict(path=name, identity=pin(raw), compressed_identity=pin(compressed),
                         chunks=count, encoded_characters=len(encoded)))
    print(json.dumps(dict(status="COMPLETE_CURRENT3424_SOURCE_PROOF_EXPORT", streams=rows,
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
