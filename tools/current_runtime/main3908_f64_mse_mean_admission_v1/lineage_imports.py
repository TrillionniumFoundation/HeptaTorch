#!/usr/bin/env python3
"""Exact P0+MSE inverse to the immutable3963 SOURCE gate.

No HIA compiler, native image or Torch is executed here. Current-image pins must
come from the separately frozen whole64 composition. The original3963 and3960
checkers are neither patched nor supplied with a fabricated source overlay.
"""
import hashlib
import json
import os
from pathlib import PurePosixPath
import re
import stat
import traceback
import types

COMPONENT = {"path":"tools/current_runtime/main3908_f64_mse_mean_component_v1/combined-function-component.json","blob_sha":"696d73cd1398c92728e091cd3ca9a0da2ef2175b","bytes":398547,"sha256":"d506948261851dc2a42da14720c21f6ff93ac35f17f7cd4baac1cff7fd9d7a61"}
CANDIDATE = {"path":"tools/current_runtime/main3908_f64_mse_mean_component_v1/combined_candidate.hepta","blob_sha":"e1636a57e654e569fa41f9e38eadc43c1d3d4f26","bytes":173111,"sha256":"49b1eaff8a84dfc16ca1af0f43ffc0a686974cce99d27e226a26705e576375d1"}
PARENT_CONTRACT = {"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/contract.json","blob_sha":"1a6b794b83dade3706e2347d14556f1f0a1c573a","bytes":80462,"sha256":"39ffaf1d03785f8d323964b63b7367257a0724739d223c7eb45a9e6d91e56406"}
PARENT_CHECKER = {"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/check_source.py","blob_sha":"b21bc445097feffc1229e9611b2c2b59f60070df","bytes":51658,"sha256":"4fed6dd588e749d607bf36045537a3374f0918a8d7672739c6685b9128ac0d41"}
PARENT_INTERFACE = {"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/source-interface.json","blob_sha":"5a62d9bab5d17877df55856d06c216752b14e7bb","bytes":77537,"sha256":"a75082f3e5ba35c6467e768f4dfc99482c2bb5d00a22ec254ef6bf93b87d1229"}
PARENT_SOURCE = {"blob_sha":"ee383a01ad5f69d47df090f5bc39b551de6aefba","bytes":13100707,"sha256":"7729af053de2f949baa366ad06850ef50208f27b7327e7d95d3f674c2413a008"}
REPLACEMENTS = ["f64ad_node_valid","f64ad_chain_check","f64ad_backward","f64clonejoin_previous_backward","typedclone2711_previous_tensor_row_release","mse"]
ADDITIONS = ["mse_f64_v1_square_word","mse_f64_v1_contribution","mse_f64_v1_cascade_lane","mse_f64_v1_group_lane","mse_f64_v1_mean_word","mse_f64_v1_operand_valid","mse_f64_v1_node_valid","mse_f64_v1_record","mse_f64_v1_check","mse_f64_v1_make","mse_f64_v1_edges","mse_f64_v1_mark","mse_f64_v1_deposit_pair","mse_f64_v1_apply_mse","mse_f64_v1_apply_bias","mse_f64_v1_apply_matrix","mse_f64_v1_apply_unary","mse_f64_v1_apply","mse_f64_v1_work","mse_f64_v1_forward_graph","mse_f64_v1_preflight","mse_f64_v1_run","mse_f64_v1_backward","mse_f64_v1_sum_profile_lanes","mse_f64_v1_private_gradient","mse_f64_v1_accumulate_fill","mse_f64_v1_partial_sum","mse_f64_v1_deposit"]
MOVE_NAME = "cumsumad_f64_v1_pullback"
EXPECTED_FUNCTIONS = [{"name":"f64ad_node_valid","before":{"blob_sha":"ccab54c5771637a565821c6650aab0d5d0349dab","bytes":20569,"sha256":"4ffe97ef04633544a3073971c92572977ef822b43871665b37536f12233b77b6"},"after":{"blob_sha":"cf3ccf532e2789dd5861e87aae84a15a8e09454e","bytes":20905,"sha256":"af7aa71816dc99367fcd4da1e9542d2d09c86b80690378b9ad5ee2f794c56088"},"ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":0,"before":{"blob_sha":"7f96e8eaa27c823272a6813e9e19576735dc8b3c","bytes":141,"sha256":"24ed9c4378d2e74cdd78f696342af0d46b3621f4266ee49f99df1cf2014bb07c"},"after":{"blob_sha":"87ce26f3c021d4a48bfb2f8051898bf1f122ed6d","bytes":477,"sha256":"3809a8bd2f48014ebe02e41e357d905464a5610b571e9ba22d9b6833417235cd"},"complete_before":{"blob_sha":"ccab54c5771637a565821c6650aab0d5d0349dab","bytes":20569,"sha256":"4ffe97ef04633544a3073971c92572977ef822b43871665b37536f12233b77b6"},"complete_after":{"blob_sha":"cf3ccf532e2789dd5861e87aae84a15a8e09454e","bytes":20905,"sha256":"af7aa71816dc99367fcd4da1e9542d2d09c86b80690378b9ad5ee2f794c56088"}}],"exact_edits":1,"whole_forward":True,"whole_inverse":True},{"name":"f64ad_chain_check","before":{"blob_sha":"f3812481984bd6d25a732e53e90c5631f4be51fa","bytes":5167,"sha256":"dfbe4402e8353f29a3b9fbdb06e566a8dbeca5fc469520d957b8a74601d4c3df"},"after":{"blob_sha":"4a637e7f3ef3e74631b9e5d7fd3ce19a439f2c2f","bytes":5489,"sha256":"e576a5d5336dfdacd8e347bdd17cbfea41a3c1f2b8525f2ddeda40b5069e2533"},"ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":670,"before":{"blob_sha":"ec8ef8539c58c48511582128ab61f8da5dc36401","bytes":75,"sha256":"6c0c72d30a80e3f35812ba5dc808bfc434d2e1de5413bae0ea76be555248edb0"},"after":{"blob_sha":"f4aeffb2cdb2b0413a6c810dcba93428b08255c9","bytes":397,"sha256":"d88736fa176a3457687e70db70092f2e422cbb9173070b610fe20b1b9c42a6a1"},"complete_before":{"blob_sha":"f3812481984bd6d25a732e53e90c5631f4be51fa","bytes":5167,"sha256":"dfbe4402e8353f29a3b9fbdb06e566a8dbeca5fc469520d957b8a74601d4c3df"},"complete_after":{"blob_sha":"4a637e7f3ef3e74631b9e5d7fd3ce19a439f2c2f","bytes":5489,"sha256":"e576a5d5336dfdacd8e347bdd17cbfea41a3c1f2b8525f2ddeda40b5069e2533"}}],"exact_edits":1,"whole_forward":True,"whole_inverse":True},{"name":"f64ad_backward","before":{"blob_sha":"6c614d4265e2df27ab99623406da3d58d41d863c","bytes":12418,"sha256":"e3552e706c5f0bf6370fe8b33c516297acbd3415496bfea84f068b3ae87cefd4"},"after":{"blob_sha":"70c10eb8988598b1b99829527b94f370b1500721","bytes":12789,"sha256":"3ad7d6613cff1d49bed2d1b9d13bc112dcc9cf506f85819c3e1eef9b22adcf2e"},"ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":1574,"before":{"blob_sha":"5606c0a6557dfc53add6b9312b47e5dc9f14afea","bytes":123,"sha256":"d25a075cc6f790969b49d50e295f6ba92183535de2c26113efa895d312ad3f9b"},"after":{"blob_sha":"438c1d3ce2c22c8ff89084c234ac7d64046ee912","bytes":494,"sha256":"e6dc51f96dbdd60a4a4bce2ba16543e04167f2452fecf8cd7a61d09674517dd9"},"complete_before":{"blob_sha":"6c614d4265e2df27ab99623406da3d58d41d863c","bytes":12418,"sha256":"e3552e706c5f0bf6370fe8b33c516297acbd3415496bfea84f068b3ae87cefd4"},"complete_after":{"blob_sha":"70c10eb8988598b1b99829527b94f370b1500721","bytes":12789,"sha256":"3ad7d6613cff1d49bed2d1b9d13bc112dcc9cf506f85819c3e1eef9b22adcf2e"}}],"exact_edits":1,"whole_forward":True,"whole_inverse":True},{"name":"f64clonejoin_previous_backward","before":{"blob_sha":"3908bde8c4df587cfb8717a325d0a5bfb7432e0a","bytes":10422,"sha256":"7613ab92648521c9de020210bf74ac8c7394e1ea3a9bd8c26af756bb74748473"},"after":{"blob_sha":"d2a2e63f15364dc0e2adfc9768e31603c17f001a","bytes":15724,"sha256":"0e9c8cbd169ba66de88bec56eaeacc307da1a74121149474cfaab096c1132586"},"ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":5789,"before":{"blob_sha":"3fca7511524d2c019f9b31f6004a84254fac4395","bytes":73,"sha256":"ddb8478565ef0585df37db3da131196dea225f9dbb19b6883472f538f0388e24"},"after":{"blob_sha":"ee36a456d2785b783678466d04ae4ee497415100","bytes":83,"sha256":"338eedfdfb715143ae546529f604961d7f3f38d50b68f3a6b426b77da6862568"},"complete_before":{"blob_sha":"3908bde8c4df587cfb8717a325d0a5bfb7432e0a","bytes":10422,"sha256":"7613ab92648521c9de020210bf74ac8c7394e1ea3a9bd8c26af756bb74748473"},"complete_after":{"blob_sha":"e0eafc9e21262cf8312d26fe8238f8a53e003731","bytes":10432,"sha256":"5b56d5aaa820dcd5f2e3541d37b4d1399b4e2e0c759d4f21f05c063d2fe0dcde"}},{"ordinal":1,"offset":5872,"before":{"blob_sha":"aa9ffab902f6d0cc59e8a1a86224d6068359090a","bytes":54,"sha256":"266ef73f5f880111c625dcb06361d02715ad61e2b31c9dc4ab6a3fbd430121ca"},"after":{"blob_sha":"5d15aea6dca8f8fee1dc66370e07b4a7d771c4ec","bytes":4957,"sha256":"7339de01162df83e4d0978bbfc86ee0550c663108fedb634769fd5b7811a5a8f"},"complete_before":{"blob_sha":"e0eafc9e21262cf8312d26fe8238f8a53e003731","bytes":10432,"sha256":"5b56d5aaa820dcd5f2e3541d37b4d1399b4e2e0c759d4f21f05c063d2fe0dcde"},"complete_after":{"blob_sha":"10a58165fd9e1d71c483eef67d4b86bcc70a04b4","bytes":15335,"sha256":"1ec3c4651a2e9d7e3098ecdb014834fceea93b1bb880044c27cea6c0ca3a16cf"}},{"ordinal":2,"offset":5789,"before":{"blob_sha":"0256810243101c5c727cd52b802365b8a9367150","bytes":106,"sha256":"e701aff5b529369176f332dd25fdb3daf2161adc10e1c1caf9ceeae75c9f9ef2"},"after":{"blob_sha":"9e6d4c3eef8db12ad2eb43cc4ca6edb2ddd3a0b1","bytes":495,"sha256":"426fa31285132354b1c1fe55d26549aae3195733c860767fea81b081d3ff4a2b"},"complete_before":{"blob_sha":"10a58165fd9e1d71c483eef67d4b86bcc70a04b4","bytes":15335,"sha256":"1ec3c4651a2e9d7e3098ecdb014834fceea93b1bb880044c27cea6c0ca3a16cf"},"complete_after":{"blob_sha":"d2a2e63f15364dc0e2adfc9768e31603c17f001a","bytes":15724,"sha256":"0e9c8cbd169ba66de88bec56eaeacc307da1a74121149474cfaab096c1132586"}}],"exact_edits":3,"whole_forward":True,"whole_inverse":True},{"name":"typedclone2711_previous_tensor_row_release","before":{"blob_sha":"ac2ef29db3acb43288ec3c2a63c1703624a96516","bytes":5713,"sha256":"c0b742c3835473659336c02f96b6835e6f3572a62730c8e67ed40058169be005"},"after":{"blob_sha":"a0d13d7460114768a9a5016da07d4b87e9f58c8c","bytes":5882,"sha256":"e4304af9c159fd1c262fa7800cb04a1f38b5d86cf716fb58c29cdf3911d17fd4"},"ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":3704,"before":{"blob_sha":"5769133ce65757549287abee62cdbf41c30f947c","bytes":68,"sha256":"5bb1649bce20412b3dc3fa327f74e1b55293243610ec79a5128957a94913a724"},"after":{"blob_sha":"24348ace45768ea9aadb03cfd28f9d6e5614182c","bytes":237,"sha256":"9caeef4d458fd53d11c670d2f180cfbd52bc605296fa6b8fcac51668d6a3b46e"},"complete_before":{"blob_sha":"ac2ef29db3acb43288ec3c2a63c1703624a96516","bytes":5713,"sha256":"c0b742c3835473659336c02f96b6835e6f3572a62730c8e67ed40058169be005"},"complete_after":{"blob_sha":"a0d13d7460114768a9a5016da07d4b87e9f58c8c","bytes":5882,"sha256":"e4304af9c159fd1c262fa7800cb04a1f38b5d86cf716fb58c29cdf3911d17fd4"}}],"exact_edits":1,"whole_forward":True,"whole_inverse":True},{"name":"mse","before":{"blob_sha":"a55caa4d8ea848a58420fe4f04f67b6dc9bff948","bytes":367,"sha256":"ba5689e8d1ede04f6d234e57d0445dce37b24704e47b528bdc008e78be26b222"},"after":{"blob_sha":"152e5f03fe9ce9c2560a7b2a421e3ecbdbc7274a","bytes":1393,"sha256":"8c5e0cc678e903bc6ed0934562e01ae73ae67791f05716b04e61a578390fcf22"},"ABI":{"parameters":["mutbuf","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":0,"before":{"blob_sha":"08366505baa97d9732cd9ab306528676b0e1681d","bytes":110,"sha256":"29f1354c67ded9d9276dfdacd9dfa409dc61236409a918dde96a37cd6e5c84c8"},"after":{"blob_sha":"d9e5a60b217d001b415e601719c90058f21c2986","bytes":1136,"sha256":"6f08492e98187a9c280201bdce267ee356c530d288e89cc963290e6b6231263e"},"complete_before":{"blob_sha":"a55caa4d8ea848a58420fe4f04f67b6dc9bff948","bytes":367,"sha256":"ba5689e8d1ede04f6d234e57d0445dce37b24704e47b528bdc008e78be26b222"},"complete_after":{"blob_sha":"152e5f03fe9ce9c2560a7b2a421e3ecbdbc7274a","bytes":1393,"sha256":"8c5e0cc678e903bc6ed0934562e01ae73ae67791f05716b04e61a578390fcf22"}}],"exact_edits":1,"whole_forward":True,"whole_inverse":True},{"name":"mse_f64_v1_square_word","before":None,"after":{"blob_sha":"c94f8974dbf8a900481417e8602e2df8b6d21161","bytes":476,"sha256":"4396dde29941ef35079d636fa0f13c8a1a46ee9bb080bfda892bf661473f2ca8"},"ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_19","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_contribution","before":None,"after":{"blob_sha":"de915d78770cb95ee59e82bfd3dd5ab3e3863495","bytes":2764,"sha256":"3d3100b521481b2bd115aac24cc2137c045f2eb1f4b4d3842d1bb12616d72986"},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_cascade_lane","before":None,"after":{"blob_sha":"daafecce81cf7be12a7c901ae301bbaf7ed1e4c1","bytes":5391,"sha256":"bc3749a60da81740e7087e856dbbf9cf65a3b72b113ecaaa069b4a1c2caa4dac"},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_19","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_group_lane","before":None,"after":{"blob_sha":"5e9cd9233518f222dc8d2c9d2021dda0ecd10db2","bytes":2515,"sha256":"e4086d0595c64d005332796edea40494dd992b905cd6d193dc6f09d861039e0d"},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_19","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_mean_word","before":None,"after":{"blob_sha":"6ad2a11ae2c72114b66dda02666d794d66026eb0","bytes":3406,"sha256":"773b0f84ce2537056339b77403968c9117faf66e18c1d4f4d07595cbc3dc0c3b"},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_19","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_operand_valid","before":None,"after":{"blob_sha":"16c55f564dadb311a604f2aeba9b125e774b29dc","bytes":2538,"sha256":"51f8c47429c65557d4e31a4b040be9cf88183b6c7a7dddb7608ee3d2b505d738"},"ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_node_valid","before":None,"after":{"blob_sha":"00f50f32918058b4d1af996a4859e77ed0d3ff4b","bytes":16188,"sha256":"565dbd2d23f4b488e636813b093cf1ea018703ecf6f8cc04493f21cd6b06784e"},"ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_record","before":None,"after":{"blob_sha":"05201f19389d735c47a1652cbd2b56a71ef23829","bytes":2707,"sha256":"74bf51db7b14206e6d2b9954eb1eb5886a0d895bdbfd8a0f4703fe63f88491f6"},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_53","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_check","before":None,"after":{"blob_sha":"76c43cc0fba454bc9227b10825c12538c4d6723a","bytes":5548,"sha256":"67f16d5576fc3378b0f647a1b2bb384fce700e9b2b4c849f9abe2a4c95d596ff"},"ABI":{"parameters":["mutbuf","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_make","before":None,"after":{"blob_sha":"17d477aa396606f7294b66d92c7a8dd8a75aead8","bytes":4873,"sha256":"607d7f977a4288cfee40c97cb9d181a129675e2e8346c15465946d9e08e8ba11"},"ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_53","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_edges","before":None,"after":{"blob_sha":"a0e6eaa2f337628cbdc7af592b1887281b342e1d","bytes":3793,"sha256":"c2a6317c8a10964a21c749c13e85d21f6c3183eafeb07b45765635a8eff01857"},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_mark","before":None,"after":{"blob_sha":"ac44a4c8c0397035b9b09177d2e580274a99c69b","bytes":2363,"sha256":"2785f3d332654b3a1fd8c50e6b04d7dd6ab5b8d389a872cdf9900177337b98d2"},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_deposit_pair","before":None,"after":{"blob_sha":"d3f78e7cf88cbec47a2278e008f71fb9f6799f68","bytes":790,"sha256":"801cf06e08bcbb0279a65a68b61a663e852a40938b039d3e5ec4e6ea4986f931"},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_apply_mse","before":None,"after":{"blob_sha":"99f0072d5b5750a5c5f17bc27c9f073ec0046fe1","bytes":3137,"sha256":"ec7ccd0f24c0aec4e2bf1197ca0e60f4dfb4db0943464c71f33e9e3d98c5e22b"},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_apply_bias","before":None,"after":{"blob_sha":"2b28cff35762bb8530c0ed8f13bcfc1af395d7d4","bytes":4347,"sha256":"8f9c8f9bd13ec1830fb9f134a910151a098a7c70f5f5f6d155afb5965ba29160"},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_apply_matrix","before":None,"after":{"blob_sha":"9a28ad6e68d6555cb080a6bf5511cc91504b39a0","bytes":3809,"sha256":"7e1a294ad754a5619b6e79d9acfd7774b602fc7c89f9a91234d403d077a47909"},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_apply_unary","before":None,"after":{"blob_sha":"89c5160b6ecef21b173dde6db43908cf443f0609","bytes":950,"sha256":"7e1ff2eda1e455be5d4b2905613125fa3ecf249e1d011ee03eec36b5980bb9ff"},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_apply","before":None,"after":{"blob_sha":"24ba3d30baceda483c8eaf851862d951543a201e","bytes":4883,"sha256":"f868276988c538fad81f8e58aba996228a2d9e0d1214ed8e58363757a9839373"},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_work","before":None,"after":{"blob_sha":"9d20b0e8e623e0c38395ce08b2e81d151ccebd93","bytes":2058,"sha256":"ff24b9826f3e781f2b0fa39a5de823e7f54d1ca5c3447b2d66ed6560fa1e89b7"},"ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_forward_graph","before":None,"after":{"blob_sha":"9beaab6f6df8133eeae31feb67ca53a371519b62","bytes":1595,"sha256":"fefec46e0d185da2fbc32095cda02397428fdb61188c16fabb0ea2f885a8e0b4"},"ABI":{"parameters":["mutbuf","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_preflight","before":None,"after":{"blob_sha":"3e3c8bd4c07a4add439d6f952ae117778ae41e7a","bytes":1439,"sha256":"c84ca456c1818a2fbb10687db68064c41983f4b41f4578d75b092221c8a49d82"},"ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_run","before":None,"after":{"blob_sha":"784fe5ee4382e3ebf9ab37813c6fe3b46794821e","bytes":6513,"sha256":"ec6f5efd67502abbf259c04f9095542b2b24651443feafb13457046a47a3529e"},"ABI":{"parameters":["mutbuf","mutbuf","u64","u64","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","mutbuf","u64","u64","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_backward","before":None,"after":{"blob_sha":"7c910ea14947fd646c6063157cf3a03614e1bea4","bytes":6050,"sha256":"178d263153093452bfb7d9db813321f760531de2000c3364d5ec4129de323fce"},"ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_sum_profile_lanes","before":None,"after":{"blob_sha":"e5a366e9a00eed041f7d9445dd5ca08560ff762a","bytes":146,"sha256":"bd42bee1d586b57ef07c05991829c0d038acd1465b299871e6c76b7f13fd764f"},"ABI":{"parameters":[],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":[],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_19","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_private_gradient","before":None,"after":{"blob_sha":"a713e353c04f3953a33b6aa1608d359f337c436c","bytes":10527,"sha256":"0da3f4f8b188cf0ef84d4ecd7850ee324a8736462ad5bda12740ac67e6810245"},"ABI":{"parameters":["mutbuf","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_accumulate_fill","before":None,"after":{"blob_sha":"ac329c6c78018b0bb55085760641d534129eba6b","bytes":1944,"sha256":"bca0711f482f68ca96da239258335774b215ac3092afd54d119ab003d5225fa8"},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_partial_sum","before":None,"after":{"blob_sha":"0bc474e0d5d83f2cb230a93e0b7703545a0b2386","bytes":2806,"sha256":"15de13fbb428086b32423c16dd27e8053e7eb09e47de4cee91ce70f46fae6041"},"ABI":{"parameters":["mutbuf","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}},{"name":"mse_f64_v1_deposit","before":None,"after":{"blob_sha":"9058df408a28119c5d0fc2406cb919416f6e4f4c","bytes":7302,"sha256":"f02d856801a833c1af3fba0609291299971cd2305d23240d62266302c5555497"},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","write","trap"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"exact_edits":0,"complete_edits":[],"whole_forward":True,"whole_inverse":True,"placement":{"unit":"main_callforward_3908_v1_49","unit_ordinal_order_required":"original fixed module plan order, not numeric suffix","within_unit":"dependency-first deterministic DFS before every local caller; do not move old functions"}}]
PARENT_UNITS = [{"name":"rng03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/rng03.hepta","blob_sha":"bd552c2a9b063d5b4f77b20571647cb2273adeb8","bytes":23515,"sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},{"name":"main_callforward_3908_v1_00","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_00.hepta","blob_sha":"d70ed7c051e3b1e8cd594af82779cfb5c22a2ffb","bytes":10059,"sha256":"c1e985157997bf755b3f062b54eece84de9ff4a77ccbbb899aa16de4f2b91994"},{"name":"main_callforward_3908_v1_01","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_01.hepta","blob_sha":"dd05d4ba414449c2587827ac4593943e9e1ae7c0","bytes":1060,"sha256":"6cba889d9e4f891da17de2bf221934fface6ff41b85cf24bea1edc0842a07654"},{"name":"main_callforward_3908_v1_02","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_02.hepta","blob_sha":"c3041a7745551c39704061611afcbfc3541af085","bytes":425250,"sha256":"6909d77fe96c77a75e7b3bee8a6d9857d293929b7688d702a968cdb08aca4f88"},{"name":"main_callforward_3908_v1_03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_03.hepta","blob_sha":"2612b2350eb63045fd5f3ef116f41a09c58e88b9","bytes":374590,"sha256":"c31e01a30395baedd556bce291b1a0c4e657ef0434f1f4d8ba1768f0428a6173"},{"name":"main_callforward_3908_v1_04","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_04.hepta","blob_sha":"f1e555bceea5cbd7fab63f843b3817e5074f18d0","bytes":852,"sha256":"fa44a3ba9c3e5c4d0bd8e6773d5976dd387b9b96460abb231ea697db715aef46"},{"name":"main_callforward_3908_v1_05","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_05.hepta","blob_sha":"8ecf04e3f405f7714b2f254c913571cb25309260","bytes":2222,"sha256":"c6408ca9a66d0bf4bd7fb61b23094cc5528c8a310e5f49d791056718888f3608"},{"name":"main_callforward_3908_v1_06","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_06.hepta","blob_sha":"1eafb3e7a9ab0c5cf45e3687ca983e3735a94b43","bytes":551647,"sha256":"b13da00cf04e55d41e3fcd0ab4273f7b1aca1bfc7d53e4c7287974a01db1390d"},{"name":"main_callforward_3908_v1_07","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_07.hepta","blob_sha":"d9b73cbee3f1b1c4e9b6fa50ae8c1eaeb559381a","bytes":2366,"sha256":"207f5642ee6dfdb29177ec633e832a48d93b3b5a86b3fb594b940993affe3900"},{"name":"main_callforward_3908_v1_08","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_08.hepta","blob_sha":"f9788b96840b0bf71fa069f4d2d140491243b030","bytes":421144,"sha256":"b1066f2529e0679ced829279c47072c2d998fa77c07611d258b3f294a55edabe"},{"name":"main_callforward_3908_v1_09","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_09.hepta","blob_sha":"b2cb5abff7701f9bb1103b1c168b717314ed97a1","bytes":11163,"sha256":"2b36a8c16f710e6aed57b4acc85021515ff3ff41af3c239b1bda7fd66165359d"},{"name":"main_callforward_3908_v1_10","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_10.hepta","blob_sha":"59df31327010c42dcf638f7310db508c8306bc86","bytes":272187,"sha256":"9addd823261770dc6e5b8d187d184d255d3e38b5a123f1fe09f634f7df9ea769"},{"name":"main_callforward_3908_v1_11","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_11.hepta","blob_sha":"1147efa2f451ddd8a18592e9654b39aa9add69e4","bytes":1176,"sha256":"5191c2a3d23697486d59f2185ef9dc127c0928f09dee379e56940726dfe0eede"},{"name":"main_callforward_3908_v1_12","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_12.hepta","blob_sha":"f61dbfd2e01541181dec4dc9e1ab542b11fea119","bytes":509580,"sha256":"06435c9339428cc9c1fb0444992fedfef78982afe6a6d953b11bf32b4f797114"},{"name":"main_callforward_3908_v1_13","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_13.hepta","blob_sha":"cce8fa20497ba7c25c60a90a70f04d82239b0721","bytes":7936,"sha256":"6418c90107114dccff82fcd811c5f379d484b21f6914d92c244df63350d978b2"},{"name":"main_callforward_3908_v1_14","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_14.hepta","blob_sha":"3200c4c8cec342e2e622210d3f55b56547113e04","bytes":704,"sha256":"98ea6a90c32a809f46c6f4566040f215b96cba41d26bd7fded3125847bdd0af7"},{"name":"main_callforward_3908_v1_15","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_15.hepta","blob_sha":"cc02ad908cda8121f513fe779e840df3e46906e6","bytes":521654,"sha256":"b64e025b3e46dcc82e841138db6384282a23915cb9e1d0397d820459b9e493bc"},{"name":"main_callforward_3908_v1_16","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_16.hepta","blob_sha":"8fef6800362871fb42c5090bd2e49c144d7c6174","bytes":90901,"sha256":"d8b82bd90ae52dbf4c6ad28fce20e3c651ddcf698373d7a2b54cf8df58e36c92"},{"name":"main_callforward_3908_v1_17","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_17.hepta","blob_sha":"4c5e1017f14cb3bb789e4626342cc21a1e7b3b0a","bytes":145104,"sha256":"c315ac4016737bb52838c625b6dc580fe423492085e7c49983d44714ea31a02e"},{"name":"main_callforward_3908_v1_18","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_18.hepta","blob_sha":"5e1b8dea6d85e4e68865b9521e6d4b5d70eca2b5","bytes":35056,"sha256":"b6df66f1334314de74b89646574ce61260107f9810465e8478ea8a029a74e902"},{"name":"main_callforward_3908_v1_61","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_61.hepta","blob_sha":"d738d0185cb374933f5d701906fea32172ed4d98","bytes":298129,"sha256":"6696e05d74a2fe453566ebf841e229e5fb10a8057d7be289909734d3e71372c0"},{"name":"main_callforward_3908_v1_19","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_19.hepta","blob_sha":"9a60fa7441930e8e2bce5ac691eca149311ffb45","bytes":402217,"sha256":"86c97d3c887c98387b4748d64e04f8119c41d5d0d915bd869f1203da49d9e55d"},{"name":"main_callforward_3908_v1_20","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_20.hepta","blob_sha":"0661c457b36120e4fddfc354d3b23360f120b69b","bytes":90161,"sha256":"d6ed892e28e7334ed8284e79fa0d5d286bcdf8f543ad983e4d0ba74b917681bc"},{"name":"main_callforward_3908_v1_21","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_21.hepta","blob_sha":"87920d9d4204a03bd0d2ac313aaa0a9e2ae8cac2","bytes":349491,"sha256":"6ffddc7070635883dc66b598c374233b864905768c2c487957cdf24d67b881e5"},{"name":"main_callforward_3908_v1_22","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_22.hepta","blob_sha":"07e054bca011bd9ab26ff60536833fb46938c49f","bytes":134840,"sha256":"ccf8b9fa9583d68c2784baf666bfc7441f69892c64e35389d2ed72497663a2ca"},{"name":"main_callforward_3908_v1_23","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_23.hepta","blob_sha":"6e32f2f7f182d0ccd69c90e0f3807e47a8d1f0e3","bytes":294122,"sha256":"ff1d921a14bef65dbf91b2a026d4564dd5b3bac2a78fede1fb2443c1de88aee7"},{"name":"main_callforward_3908_v1_24","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_24.hepta","blob_sha":"2b58736c8d37068931cbf72d6c5b4b1cc41a4dec","bytes":198453,"sha256":"19e1af141c8b7fea62a79fb61d5b7bc0cad5b333a5d09938b72839079af6b37e"},{"name":"main_callforward_3908_v1_25","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_25.hepta","blob_sha":"8e18e3986a39171c3a2d1f13fcdc11c8dfd7a0a2","bytes":231151,"sha256":"8c3b7adb9d42a650b82d021e58fdd08b2af717a0e624dd7c6f22e3127835808e"},{"name":"main_callforward_3908_v1_26","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_26.hepta","blob_sha":"d6ba8ab81c03452aebaf473acdc3e5e90922de2f","bytes":211286,"sha256":"16f27e20c3b25bcf0e936a563db46cff8fbca4c276b82f0ff113bba70660362d"},{"name":"main_callforward_3908_v1_27","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_27.hepta","blob_sha":"fa485b9f31f83d6729682d423bcebf9449d2ec52","bytes":334383,"sha256":"f374fbf141f793353aa93af2157846988574f205629b48755caf3b47357ff11a"},{"name":"main_callforward_3908_v1_28","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_28.hepta","blob_sha":"0bf5fa446f4fb49fe902416bd4c2366d1d95cc6d","bytes":257102,"sha256":"29d3b2da9d30abcf999970418e167a1d27de4e0f801c90a74e128f62e046bb44"},{"name":"main_callforward_3908_v1_29","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_29.hepta","blob_sha":"162a0e26252980eff7217aab7be6bc4b342746a0","bytes":76249,"sha256":"66b5904b679ea4bb91ac86352888e06376c58bd0992e946eaecc28f4f8524298"},{"name":"main_callforward_3908_v1_30","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_30.hepta","blob_sha":"abdedd376b3167836239f3f2435a774bf6a789e6","bytes":235875,"sha256":"5cd5afc30e4eb390187c262ab093173976a6d26f4796e1071bc774610d91070c"},{"name":"main_callforward_3908_v1_31","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_31.hepta","blob_sha":"c6097f088decadac9e73593e30ae71bef9fa059a","bytes":8511,"sha256":"1d07a0cb451773ab189352ff6820ee6ff4e68a97ba956c82e183dccf5ae9872e"},{"name":"main_callforward_3908_v1_32","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_32.hepta","blob_sha":"aac6eb99ef50954717b7e41c39fbfeca433797dd","bytes":360340,"sha256":"c9a9bc515de4b97628585f0ad5183764af8f79af3793324321cda26523627c58"},{"name":"main_callforward_3908_v1_33","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_33.hepta","blob_sha":"f3d7bc8e98abbedc5440feb188b006ad353c0de4","bytes":386548,"sha256":"b9aff83377f78282eaa4c21c27a4c9cdd85e05ce7dd279e2f72c540c0fd832b9"},{"name":"main_callforward_3908_v1_34","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_34.hepta","blob_sha":"6919fa7dc557093da4dac649c4b99d2249a72bb9","bytes":195545,"sha256":"2e7b63a2d1625c07e5b2fddba2e27100d714db70a0ef97e84e31892a02f746b0"},{"name":"main_callforward_3908_v1_35","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_35.hepta","blob_sha":"0c034a98c18fe9eade6d3912c892104a3835f526","bytes":197037,"sha256":"db892380de9b0bd54661aa16b6dde51149a4fd3e8b7ad6d43ea41f5308ddd466"},{"name":"main_callforward_3908_v1_36","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_36.hepta","blob_sha":"b2792a72686d644bef801d6936a9552bf813f283","bytes":373632,"sha256":"a2d13bfd191dc200210b355e5c182ce071ac7536a99abe852cc48a1358ab3261"},{"name":"main_callforward_3908_v1_37","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_37.hepta","blob_sha":"e39a62d5e0f14021466e2e266e01b0cb73675f5e","bytes":24404,"sha256":"a420016965d229e000ff046086c3304b8b1982778304f953db7998732cde5a7a"},{"name":"main_callforward_3908_v1_38","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_38.hepta","blob_sha":"698fef1bb39ca4d6013cf4dd1e9f23290dab58a0","bytes":191404,"sha256":"39ebc5bb6865669f437bfc61b6be6b118caa1b592b2249570f653f5215275a6e"},{"name":"main_callforward_3908_v1_39","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_39.hepta","blob_sha":"ee7ab810e7b1d6399dda26572863caa78ade3b8e","bytes":259675,"sha256":"ee00d7d08486d515e279a3f664a7d49a6222c85e852f605d0fba56caf3fba51e"},{"name":"main_callforward_3908_v1_40","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_40.hepta","blob_sha":"79075c682dfc3af8969df0976a0ad5d017cd57c9","bytes":169471,"sha256":"ad83a77e41b580d326613f31a898b1a9b97b9a154fcbad4648fb12a7eb861bf7"},{"name":"main_callforward_3908_v1_41","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_41.hepta","blob_sha":"b01b8eeabe6d5320d4594c9ac118fe2e5be9ded3","bytes":371085,"sha256":"a1ff912fba42ffdbd78d9ee2a5039722a2c5954f5aef5edaaa88983ab8191ec6"},{"name":"main_callforward_3908_v1_42","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_42.hepta","blob_sha":"4f3ff6bd4674fd2bc6e0f1d6d9e7c56070f36344","bytes":219148,"sha256":"90774de102b1e8665af1f618c70a6435a10b7adbb0c2845af4f58c10a94a106e"},{"name":"main_callforward_3908_v1_43","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_43.hepta","blob_sha":"71535b79b073ceb4fd5b59a108ed9c9d62e26ffa","bytes":214865,"sha256":"0c9ae43bdd4901f76641c335dd22cfbbce75e94c7baf8dc55ce414072ee5faff"},{"name":"main_callforward_3908_v1_44","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_44.hepta","blob_sha":"e64c83dbc99306003bb71733b1459e3fedafd522","bytes":307660,"sha256":"f209486e5543685511deb6d0c9ba9982983df6bda41551ccfbd46bdf8167d4ba"},{"name":"main_callforward_3908_v1_45","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_45.hepta","blob_sha":"79faf215a4756db0261e8fced1a5b8ba53f9e77d","bytes":87870,"sha256":"8e6f4e6d9eefe69b33b7add69b29f5717eb1b4918c5d69a4bb50026853d3bc0b"},{"name":"main_callforward_3908_v1_46","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_46.hepta","blob_sha":"22221eb016eea41c44e7f4d242b256f4456c92d6","bytes":360484,"sha256":"26eec74072567dc83de7a388e5bbf0da0910346bf72dee88585e4080c84d405b"},{"name":"main_callforward_3908_v1_47","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_47.hepta","blob_sha":"57316c1364b98983425cb35b935842d64b68adf8","bytes":300079,"sha256":"f41688add8f14dc8dafbc69241b6d71dfacb9e6a192c991a21aa751990b5d2b3"},{"name":"main_callforward_3908_v1_48","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_48.hepta","blob_sha":"6e99bf212deba83f8d582c0072607160d86d6b4a","bytes":241387,"sha256":"963d976660b3f5d80cb360928f3927cf4d69f427173dcb4ef6edf1d09457c8fd"},{"name":"main_callforward_3908_v1_49","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_49.hepta","blob_sha":"55aa4947df367760a9eff114d31e74b7d4922859","bytes":260933,"sha256":"33aeda2680d0cd1f39ff97209e0ce50fd1de20a09b307bf03952cecf524cfb1b"},{"name":"main_callforward_3908_v1_50","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_50.hepta","blob_sha":"0c0bcadd49d0f30da38a1368afe1bea59370aac0","bytes":281448,"sha256":"574035491e8d3de502d3b8a867ecc74200dd7dd15be8c070bbb917afc2a60ede"},{"name":"main_callforward_3908_v1_51","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_51.hepta","blob_sha":"6c6c933b55a5c421337ba73655fec4804dd117b4","bytes":251855,"sha256":"2f5a7abe6ac8677b52df4bfe43c7afcd0f4d81dc5b6bee7dcf06754d6eea6a3d"},{"name":"main_callforward_3908_v1_52","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_52.hepta","blob_sha":"7445f83dfa07a84cfe75e5ae38877451d9135546","bytes":283933,"sha256":"68448f15652e810347c7577162da6bcc81c3ab9469b3d1155bbf0668cae6e4e8"},{"name":"main_callforward_3908_v1_53","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_53.hepta","blob_sha":"e84a3070eb4140c000b279e3526d5173f5a99ac6","bytes":161478,"sha256":"4ef031cbc2f38cdd663e7ed5638f5e6ecc7202b86c65e974626d95ffd13c4482"},{"name":"main_callforward_3908_v1_54","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_54.hepta","blob_sha":"526db91e2ba635ee75dc002f9fbc116a658ef959","bytes":269659,"sha256":"22903513f545fba4efa8183f29a2e03a5910b8b21f204d8669514572ba539782"},{"name":"main_callforward_3908_v1_55","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_55.hepta","blob_sha":"e715ef5447cf7ea3e738bc9cbb4038831f715ed6","bytes":298832,"sha256":"fba717a8503192e03229a459211c0942a52ce420bec201ad8d41d8dd40067f5c"},{"name":"main_callforward_3908_v1_56","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_56.hepta","blob_sha":"dd3e9dfa7bfd9593c8abbaa22295ee9627c4a68d","bytes":342163,"sha256":"867a51cfa993ee24c273061dd64ec12690ed0315cb9f1b6af89033741db81bc7"},{"name":"main_callforward_3908_v1_57","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_57.hepta","blob_sha":"346b67f038779e8fcf9b7c0b1550558b12b0ccde","bytes":310949,"sha256":"49963634f323b65e30f50438b30e9d3c7607c5f75f7f9bb9af613fa2d47138dc"},{"name":"main_callforward_3908_v1_58","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_58.hepta","blob_sha":"9675fa879f4797749830fd27be28f6e8e5d37a38","bytes":224618,"sha256":"397a38850f32b057221488aa0fdaf13a578194324ffdb71deaa990e339b32e4e"},{"name":"main_callforward_3908_v1_59","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_59.hepta","blob_sha":"ad7caf09f8aebc1795cc247b554145f0b810f644","bytes":82796,"sha256":"da2c28072574e3fcd06358674463d91f0db5bc1ce9ea57e66acfe1918b3acd2d"},{"name":"main_callforward_3908_v1_60","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_60.hepta","blob_sha":"c19015d3b68ca064c52ba74ca0ff892be05fd3ee","bytes":231199,"sha256":"76ababc45639fe4fbae3b19509f418ee8b68c9dca6b3466aab93b4a32eb208dc"},{"name":"owners","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/owners.hepta","blob_sha":"e13e41741953fbf0e00f2c330bebcf660b8c57ed","bytes":26483,"sha256":"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}]
EXPECTED_MOVE = {"name":"cumsumad_f64_v1_pullback","from_unit":"main_callforward_3908_v1_53","to_unit":"main_callforward_3908_v1_49","identity":{"blob_sha":"cf27ee82b122afdc1c9f172fd22887ffe1adf9e7","bytes":6207,"sha256":"2a951e8eb60f37328efb433bf1f30dd2ab7c146896367e63e98a3350ef7f60da"},"ABI":{"parameters":["mutbuf","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"from_source":{"name":"main_callforward_3908_v1_53","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_53.hepta","blob_sha":"e84a3070eb4140c000b279e3526d5173f5a99ac6","bytes":161478,"sha256":"4ef031cbc2f38cdd663e7ed5638f5e6ecc7202b86c65e974626d95ffd13c4482","before":None,"mode":"100644"},"to_source":{"name":"main_callforward_3908_v1_49","blob_sha":"ad16c617afa755b2bc76b5558a5608906fff7ec5","bytes":272497,"sha256":"b439f5d262fa2453a274f827cb2c4300f6ebbfb300508bd7f712caee2188c11a"},"original_offset":155271,"original_end":161478,"canonical_offset":266290,"canonical_end":272497}
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
BINDING_SCHEMA = "heptatorch.f64-mse.parent3963.binding.v1"
PROOF_SCHEMA = "heptatorch.f64-mse.complete-parent3963-inverse.v1"

def need(value, message):
    if not value:
        raise ValueError(message)

def identity(raw):
    need(type(raw) is bytes, "whole immutable byte string")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def full_identity(raw):
    result = identity(raw)
    return dict(blob_sha=hashlib.sha1(
        b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(), **result)

def unique(items):
    value = {}
    for key, item in items:
        need(key not in value, "duplicate JSON key: " + key)
        value[key] = item
    return value

def decode(raw):
    need(type(raw) is bytes, "complete JSON bytes")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(
                          ValueError("nonfinite JSON literal: " + value)))

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True,
                       allow_nan=False) + "\n").encode("ascii")

def pin_identity(pin):
    need(type(pin) is dict
         and type(pin.get("bytes")) is int and pin["bytes"] >= 0
         and type(pin.get("blob_sha")) is str
         and re.fullmatch("[0-9a-f]{40}", pin["blob_sha"]) is not None
         and type(pin.get("sha256")) is str
         and re.fullmatch("[0-9a-f]{64}", pin["sha256"]) is not None,
         "complete content-addressed identity")
    return {key:pin[key] for key in ("blob_sha","bytes","sha256")}

def path_pin(pin):
    selected = pin_identity(pin)
    name = pin.get("path")
    need(type(name) is str and name != "" and "\\" not in name
         and not name.startswith("/") and PurePosixPath(name).as_posix() == name
         and all(part not in ("", ".", "..") for part in name.split("/")),
         "canonical repository-relative immutable source path")
    return dict(path=name, **selected)

def whole(raw, pin, label):
    need(full_identity(raw) == pin_identity(pin), "whole identity: " + label)
    return raw

def ascii_body(value, label):
    need(type(value) is str, "complete literal body: " + label)
    return value.encode("ascii")

def abi(signature):
    return dict(parameters=[item.decode("ascii") for item in signature[0]],
                results=[item.decode("ascii") for item in signature[1]],
                effects=[item.decode("ascii") for item in signature[2]])

def declared_abi(value):
    need(type(value) is dict and set(value) == {"parameters","results","effects"}
         and all(type(value[k]) is list and all(type(t) is str for t in value[k])
                 for k in ("parameters","results","effects"))
         and len(value["parameters"]) <= 16 and len(value["results"]) <= 3
         and len(value["effects"]) == len(set(value["effects"])),
         "full typed ABI with unique effects")
    return dict(parameters=value["parameters"], results=value["results"],
                effects=sorted(value["effects"]))

def exact_edits(before, after, edits, label):
    need(type(before) is bytes and type(after) is bytes
         and type(edits) is list and len(edits) > 0, "whole ordered edit sequence")
    value = before
    rows = []
    for ordinal, edit in enumerate(edits):
        need(type(edit) is dict and {"before","after","offset"} <= set(edit)
             and set(edit) <= {"before","after","offset","label"},
             "exact complete edit fields: " + label)
        old = ascii_body(edit["before"], label + "/old")
        new = ascii_body(edit["after"], label + "/new")
        at = edit["offset"]
        need(type(at) is int and 0 <= at <= len(value)
             and value[at:at+len(old)] == old,
             "exact forward coordinate: " + label)
        old_identity = full_identity(value)
        value = value[:at] + new + value[at+len(old):]
        rows.append(dict(ordinal=ordinal, offset=at, before=full_identity(old),
                         after=full_identity(new), complete_before=old_identity,
                         complete_after=full_identity(value)))
    need(value == after, "whole literal forward result: " + label)
    for edit in reversed(edits):
        old = ascii_body(edit["before"], label + "/inverse-old")
        new = ascii_body(edit["after"], label + "/inverse-new")
        at = edit["offset"]
        need(0 <= at <= len(value) and value[at:at+len(new)] == new,
             "exact reverse coordinate: " + label)
        value = value[:at] + old + value[at+len(new):]
    need(value == before, "complete literal inverse result: " + label)
    return rows

def describe_component(component, candidate_raw, builder):
    need(component["schema"] == "heptatorch.f64-mse.combined-function-component.v1"
         and component["source_only"] is True and component["kind"] == 63292
         and component["parent_source"] == PARENT_SOURCE
         and component["parent_source_interface"] == PARENT_INTERFACE
         and [row["name"] for row in component["replacements"]] == REPLACEMENTS
         and [row["name"] for row in component["additions"]] == ADDITIONS
         and len(component["moves"]) == 1,
         "exact six replacements,28 additions and one immutable-parent component")
    profile = component["profile"]
    need(profile["profile_id"] == "x86-avx2-f64-sum-ilp4-serial-v1"
         and profile["effective_sum_lanes"] == 4
         and profile["reference_threads"] == 1
         and profile["immutable_compiled_lane_helper"] is True
         and profile["public_wire_lane_argument"] is False
         and profile["actual_wheel_kernel_and_thread_admission"] is False,
         "frozen four-lane SOURCE profile is not an actual wheel/ISA admission")
    need(all(component["qualification"][key] is False for key in (
             "actual_CPython","actual_native","actual_Torch","whole64_recomputed",
             "public_Runtime_F64_MSE","fixed_wheel_ISA_threads_admitted")),
         "function component cannot import execution or image qualification")
    whole(candidate_raw, CANDIDATE, "complete34-body physical component")
    parsed = builder.parse_source(candidate_raw)
    need(list(parsed["definitions"]) == ADDITIONS[:23] + REPLACEMENTS + ADDITIONS[23:],
         "complete physical34-body ordering including five appended bridge bodies")
    before_by_name, after_by_name, rows = {}, {}, []
    edit_count = 0
    for row in component["replacements"]:
        name = row["name"]
        old = ascii_body(row["complete_before"], name)
        new = ascii_body(row["complete_after"], name)
        whole(old, row["before_identity"], name + "/before")
        whole(new, row["after_identity"], name + "/after")
        stages = exact_edits(old, new, row["edits"], name)
        old_parsed = builder.parse_source(HEADER + old)
        need(list(old_parsed["definitions"]) == [name]
             and parsed["definitions"][name] == new
             and abi(old_parsed["signatures"][name])
                 == abi(parsed["signatures"][name]) == declared_abi(row["ABI"]),
             "whole replacement preserves typed ABI: " + name)
        before_by_name[name], after_by_name[name] = old, new
        edit_count += len(stages)
        rows.append(dict(name=name, before=full_identity(old), after=full_identity(new),
                         ABI=row["ABI"],normalized_ABI=abi(parsed["signatures"][name]),
                         complete_edits=stages, exact_edits=len(stages),
                         whole_forward=True, whole_inverse=True))
    for row in component["additions"]:
        name = row["name"]
        new = ascii_body(row["complete_body"], name)
        whole(new, row["identity"], name)
        need(parsed["definitions"][name] == new
             and abi(parsed["signatures"][name]) == declared_abi(row["ABI"])
             and row["placement"]["unit"] in (
                 "main_callforward_3908_v1_19",
                 "main_callforward_3908_v1_49",
                 "main_callforward_3908_v1_53"),
             "entire new typed body and explicit home: " + name)
        after_by_name[name] = new
        rows.append(dict(name=name, before=None, after=full_identity(new),
                         ABI=row["ABI"],normalized_ABI=abi(parsed["signatures"][name]),
                         exact_edits=0, complete_edits=[], whole_forward=True,
                         whole_inverse=True, placement=row["placement"]))
    need(edit_count == 8 and rows == EXPECTED_FUNCTIONS,
         "all34 full expected identities, ABIs and eight exact replacement edits")
    move = component["moves"][0]
    need(move["name"] == MOVE_NAME
         and move["from_unit"] == "main_callforward_3908_v1_53"
         and move["to_unit"] == "main_callforward_3908_v1_49",
         "the one whole unchanged pullback movement is explicit")
    moved_raw = ascii_body(move["complete_body"], MOVE_NAME)
    whole(moved_raw, move["identity"], MOVE_NAME)
    moved = builder.parse_source(HEADER + moved_raw)
    need(list(moved["definitions"]) == [MOVE_NAME]
         and abi(moved["signatures"][MOVE_NAME]) == declared_abi(move["ABI"]),
         "complete moved body and original ABI")
    return dict(component=COMPONENT, candidate=CANDIDATE,
                before=before_by_name, after=after_by_name,
                moved_body=moved_raw, complete_functions=rows,
                exact_edits=edit_count, profile=profile)

def validate_binding(binding):
    required = {"schema","component","candidate","parent_contract","parent_checker",
                "parent_interface","parent_source","current_source",
                "current_interface","current_plan","current_units"}
    need(type(binding) is dict and set(binding) == required
         and binding["schema"] == BINDING_SCHEMA
         and binding["component"] == COMPONENT and binding["candidate"] == CANDIDATE
         and binding["parent_contract"] == PARENT_CONTRACT
         and binding["parent_checker"] == PARENT_CHECKER
         and binding["parent_interface"] == PARENT_INTERFACE
         and binding["parent_source"] == PARENT_SOURCE,
         "one exact immutable3963 ancestry binding")
    current = pin_identity(binding["current_source"])
    need(current != PARENT_SOURCE, "new source identity is independently fixed")
    path_pin(binding["current_interface"])
    pin_identity(binding["current_plan"])
    units = binding["current_units"]
    need(type(units) is list and len(units) == 64,
         "complete current physical64-unit binding")
    names, paths = [], []
    for row in units:
        path_pin(row)
        need(type(row.get("name")) is str, "physical unit name")
        names.append(row["name"]); paths.append(row["path"])
    need(names == [row["name"] for row in PARENT_UNITS]
         and len(set(names)) == len(names) and len(set(paths)) == len(paths),
         "unique complete64 physical unit names and paths")
    return binding

def load_parent(binding, bind, source_module):
    validate_binding(binding)
    contract_raw = whole(bind(PARENT_CONTRACT), PARENT_CONTRACT, "original3963 contract")
    parent = decode(contract_raw)
    whole(bind(PARENT_INTERFACE), PARENT_INTERFACE, "original3963 interface")
    whole(bind(PARENT_CHECKER), PARENT_CHECKER, "original3963 checker")
    original = source_module(PARENT_CHECKER, "mse_unchanged_parent3963_checker")
    original.validate_contract(parent)
    need(parent["complete_source_identity"] == PARENT_SOURCE
         and parent["source"] == {k:PARENT_SOURCE[k] for k in ("bytes","sha256")},
         "unchanged parent contract source")
    storage = original.decode(bind(parent["complete_plan_manifest"]))
    plan_raw = original.read_saved_parts(storage, parent["complete_plan_identity"], 7,
        "tools/current_runtime/main3908_unified_f64_cumsum_v1/complete-plan.json", bind)
    plan = original.decode(plan_raw)
    builder = source_module(parent["original_builder"], "mse_original_builder")
    unit_pins = {pin["path"]:pin for pin in parent["complete_units"]}
    unit_raws = {}
    def parent_bind(pin):
        raw = bind(pin)
        if pin.get("path") in unit_pins:
            expected = unit_pins[pin["path"]]
            need(path_pin(pin) == path_pin(expected), "exact parent physical unit binding")
            unit_raws[expected["name"]] = raw
        return raw
    parent_raw, representation = original.reconstruct_current_aggregate(
        parent, plan, builder, parent_bind)
    whole(parent_raw, PARENT_SOURCE, "entire original3963 source reconstructed from units")
    need(len(unit_raws) == 64, "all original64 physical units were read")
    units = []
    for pin in parent["complete_units"]:
        raw = whole(unit_raws[pin["name"]], pin, "parent-unit/" + pin["name"])
        units.append((pin, raw, builder.parse_source(raw, unit=True)))
    return dict(contract=parent, checker=original, builder=builder, plan=plan,
                plan_raw=plan_raw, plan_storage=storage, raw=parent_raw,
                parsed=builder.parse_source(parent_raw), units=units,
                reconstruction=representation)

def unit_table(pins, units, builder, label):
    need(type(units) is list and len(units) == len(pins) == 64,
         "complete unit input sequence: " + label)
    result, homes, bodies = {}, {}, {}
    for pin, item in zip(pins, units):
        entry, raw, _ = item
        name = pin["name"]
        need(entry["name"] == name, "exact physical unit order: " + label)
        whole(raw, pin, label + "/" + name)
        parsed = builder.parse_source(raw, unit=True)
        need(name not in result, "duplicate unit: " + label)
        if name in builder.SUPPORT:
            need(hashlib.sha256(raw).hexdigest() == builder.SUPPORT[name],
                 "original complete support body: " + name)
        else:
            need(set(parsed["exports"]) == set(parsed["definitions"]),
                 "every core function remains exported: " + name)
            for function, body in parsed["definitions"].items():
                need(function not in homes, "one complete core definition: " + function)
                homes[function], bodies[function] = name, body
        suffix = b"".join(parsed["definitions"].values())
        need(suffix and raw.endswith(suffix), "complete unit envelope followed by all bodies")
        prefix = raw[:-len(suffix)]
        result[name] = dict(pin=pin, raw=raw, parsed=parsed, prefix=prefix)
    return result, homes, bodies

def complete_inverse(binding, parent_context, component_raw, candidate_raw,
                     current_raw, current_plan_raw, current_units):
    validate_binding(binding)
    whole(component_raw, COMPONENT, "complete immutable function component")
    component = decode(component_raw)
    builder = parent_context["builder"]
    details = describe_component(component, candidate_raw, builder)
    whole(current_raw, binding["current_source"], "whole current source")
    whole(current_plan_raw, binding["current_plan"], "whole current plan")
    current_plan = decode(current_plan_raw)
    current = builder.parse_source(current_raw)
    prior = parent_context["parsed"]
    parent = parent_context["contract"]
    parent_raw = whole(parent_context["raw"], PARENT_SOURCE, "whole parent source")
    old_pins = parent["complete_units"]
    new_pins = binding["current_units"]
    need([p["name"] for p in new_pins] == [p["name"] for p in old_pins],
         "all64 original module names and unit order are retained")
    old_units, old_homes, old_bodies = unit_table(
        old_pins, parent_context["units"], builder, "parent")
    new_units, new_homes, new_bodies = unit_table(
        new_pins, current_units, builder, "current")
    before, after = details["before"], details["after"]
    old_order = list(prior["definitions"])
    current_order = list(current["definitions"])
    need(len(old_order) == 3963 and len(current_order) == 3991
         and len(set(old_order)) == 3963 and len(set(current_order)) == 3991
         and set(current_order) == set(old_order) | set(ADDITIONS)
         and set(old_order).isdisjoint(ADDITIONS)
         and old_bodies == prior["definitions"] and new_bodies == current["definitions"]
         and parent_context["plan"]["whole_current_aggregate_definition_order"] == old_order
         and current_plan["whole_current_aggregate_definition_order"] == current_order,
         "complete actual aggregate/unit/plan function populations and exact order")
    need(parent_context["plan"]["placements"] == old_homes
         and current_plan["placements"] == new_homes,
         "whole plan placements match actual parsed providers")
    changed, moved = [], []
    for name in old_order:
        expected = after[name] if name in before else prior["definitions"][name]
        need(current["definitions"][name] == expected,
             "entire original function or literal replacement: " + name)
        need(current["signatures"][name] == prior["signatures"][name],
             "every original typed ABI remains unchanged: " + name)
        if current["definitions"][name] != prior["definitions"][name]:
            changed.append(name)
        if new_homes[name] != old_homes[name]:
            moved.append(name)
    need(set(changed) == set(REPLACEMENTS) and moved == [MOVE_NAME],
         "exactly six body changes and one original function move")
    for row in component["replacements"]:
        name = row["name"]
        unit = row["source_unit"]["name"]
        need(prior["definitions"][name] == before[name]
             and old_homes[name] == unit == new_homes[name],
             "complete replacement stays in its original unit: " + name)
        old_pin = old_units[unit]["pin"]
        need(pin_identity(row["source_unit"]) == pin_identity(old_pin),
             "complete original provider pin: " + name)
        at, end = row["offset"], row["end"]
        need(type(at) is int and type(end) is int and 0 <= at < end
             and old_units[unit]["raw"][at:end] == before[name],
             "complete original body byte range: " + name)
    for row in component["additions"]:
        name = row["name"]
        need(current["definitions"][name] == after[name]
             and new_homes[name] == row["placement"]["unit"]
             and abi(current["signatures"][name]) == declared_abi(row["ABI"]),
             "entire new body, ABI and actual prescribed provider: " + name)
    move = component["moves"][0]
    need(old_homes[MOVE_NAME] == move["from_unit"]
         and new_homes[MOVE_NAME] == move["to_unit"]
         and prior["definitions"][MOVE_NAME] == current["definitions"][MOVE_NAME]
             == details["moved_body"]
         and pin_identity(move["from_source"])
             == pin_identity(old_units[move["from_unit"]]["pin"])
         and abi(current["signatures"][MOVE_NAME]) == declared_abi(move["ABI"]),
         "the original pullback body and ABI move without any byte change")
    at, end = move["original_offset"], move["original_end"]
    need(type(at) is int and type(end) is int and 0 <= at < end
         and old_units[move["from_unit"]]["raw"][at:end] == details["moved_body"],
         "whole original movement source range")
    restored_bodies = {name:before.get(name, current["definitions"][name])
                       for name in old_order}
    restored_raw = HEADER + b"".join(restored_bodies[name] for name in old_order)
    need(restored_raw == parent_raw and full_identity(restored_raw) == PARENT_SOURCE,
         "complete inverse returns every byte of the entire3963 source")
    forward_bodies = dict(restored_bodies)
    forward_bodies.update(after)
    need(HEADER + b"".join(forward_bodies[name] for name in current_order) == current_raw,
         "complete whole aggregate forward transformation")
    unit_rows = []
    for pin in old_pins:
        name = pin["name"]
        old_unit, new_unit = old_units[name], new_units[name]
        if name in builder.SUPPORT:
            need(old_unit["raw"] == new_unit["raw"],
                 "all support/private definitions and complete support envelope unchanged")
            restored = old_unit["raw"]
            reproduced = new_unit["raw"]
        else:
            old_names = list(old_unit["parsed"]["definitions"])
            new_names = list(new_unit["parsed"]["definitions"])
            restored = old_unit["prefix"] + b"".join(restored_bodies[n] for n in old_names)
            reproduced = new_unit["prefix"] + b"".join(forward_bodies[n] for n in new_names)
        need(restored == old_unit["raw"] and reproduced == new_unit["raw"],
             "complete bidirectional unit envelope and definition-order inverse: " + name)
        unit_rows.append(dict(name=name, before=full_identity(old_unit["raw"]),
            after=full_identity(new_unit["raw"]),
            before_envelope=full_identity(old_unit["prefix"]),
            after_envelope=full_identity(new_unit["prefix"]),
            before_definition_order=list(old_unit["parsed"]["definitions"]),
            after_definition_order=list(new_unit["parsed"]["definitions"]),
            whole_forward=True, whole_inverse=True))
    return dict(schema=PROOF_SCHEMA, component=COMPONENT, candidate=CANDIDATE,
        parent_contract=PARENT_CONTRACT, parent_checker=PARENT_CHECKER,
        parent_interface=PARENT_INTERFACE, parent_source=PARENT_SOURCE,
        current_source=full_identity(current_raw), current_plan=full_identity(current_plan_raw),
        complete_functions=details["complete_functions"], complete_unit_inverses=unit_rows,
        exact_edits=8, unchanged_original_functions=3957, replaced_original_functions=6,
        new_functions=28, old_function_moves=1,
        complete_moves=[dict(name=MOVE_NAME, from_unit=move["from_unit"],
            to_unit=move["to_unit"], identity=move["identity"], ABI=move["ABI"],
            before_provider=old_units[move["from_unit"]]["pin"],
            after_provider=new_units[move["to_unit"]]["pin"],
            historical_P0_destination=move["to_source"],
            historical_P0_destination_is_not_current_unit_pin=True,
            whole_body_unchanged=True)],
        whole_parent_inverse=True, whole_forward=True, original_parent_executed=False,
        current_native_qualification="HOLD", actual_native=False, actual_Torch=False)

def validate_inverse_proof(value, binding):
    validate_binding(binding)
    need(value["schema"] == PROOF_SCHEMA and value["component"] == COMPONENT
         and value["candidate"] == CANDIDATE
         and value["parent_contract"] == PARENT_CONTRACT
         and value["parent_checker"] == PARENT_CHECKER
         and value["parent_interface"] == PARENT_INTERFACE
         and value["parent_source"] == PARENT_SOURCE
         and value["current_source"] == pin_identity(binding["current_source"])
         and value["current_plan"] == pin_identity(binding["current_plan"])
         and value["complete_functions"] == EXPECTED_FUNCTIONS
         and sum(r["exact_edits"] for r in value["complete_functions"]) == 8
         and all(r["whole_forward"] is True and r["whole_inverse"] is True
                 for r in value["complete_functions"])
         and value["exact_edits"] == 8 and value["unchanged_original_functions"] == 3957
         and value["replaced_original_functions"] == 6 and value["new_functions"] == 28
         and value["old_function_moves"] == 1
         and [r["name"] for r in value["complete_unit_inverses"]]
             == [r["name"] for r in binding["current_units"]]
         and all(r["whole_forward"] is True and r["whole_inverse"] is True
                 for r in value["complete_unit_inverses"])
         and value["whole_parent_inverse"] is True and value["whole_forward"] is True
         and value["current_native_qualification"] == "HOLD"
         and value["actual_native"] is False and value["actual_Torch"] is False,
         "complete one-layer whole inverse without execution qualification")
    move = value["complete_moves"]
    need(len(move) == 1 and move[0]["name"] == MOVE_NAME
         and move[0]["from_unit"] == "main_callforward_3908_v1_53"
         and move[0]["to_unit"] == "main_callforward_3908_v1_49"
         and move[0]["whole_body_unchanged"] is True
         and move[0]["historical_P0_destination_is_not_current_unit_pin"] is True,
         "complete unchanged pullback movement, not a zero-move claim")

    for row, old, new in zip(value["complete_unit_inverses"],
                             PARENT_UNITS, binding["current_units"]):
        need(row["before"] == pin_identity(old) and row["after"] == pin_identity(new)
             and len(row["before_definition_order"])
                 == len(set(row["before_definition_order"]))
             and len(row["after_definition_order"])
                 == len(set(row["after_definition_order"])),
             "every whole before/after unit identity and definition order is bound")
        pin_identity(row["before_envelope"])
        pin_identity(row["after_envelope"])
    old_provider = next(r for r in PARENT_UNITS if r["name"] == EXPECTED_MOVE["from_unit"])
    new_provider = next(r for r in binding["current_units"]
                        if r["name"] == EXPECTED_MOVE["to_unit"])
    need(move[0]["identity"] == EXPECTED_MOVE["identity"]
         and move[0]["ABI"] == EXPECTED_MOVE["ABI"]
         and move[0]["before_provider"] == old_provider
         and move[0]["after_provider"] == new_provider
         and move[0]["historical_P0_destination"] == EXPECTED_MOVE["to_source"],
         "the exact moved body is bound to both actual providers and historical P0")


REPORTING_PARENT_CHECKER = {"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/check_source_imports.py","blob_sha":"aad9f3f988244bc24aadc420cad8a45b15a4ba33","bytes":54313,"sha256":"a6de6925299aaae5c2d11b73de6f15c9b5eae662f66613f669af6233150245fa"}
REPORTING_PARENT_INVERSE = {"path":"tools/current_runtime/main3908_f64_mse_mean_admission_v1/reporting-parent-inverse.json","blob_sha":"7e515c0db8ce8eb59e3ff3cd09d4dced638b2382","bytes":118080,"sha256":"7f91150a42537f0b0143abff1f866e2b14741179d6e1196b642e4dad68ee9a6c"}
REPORTING_PARENT_PROOF = {"schema":"heptatorch.f64-mse.explicit-parent-reporting-successor.v1","historical_checker":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/check_source.py","blob_sha":"b21bc445097feffc1229e9611b2c2b59f60070df","bytes":51658,"sha256":"4fed6dd588e749d607bf36045537a3374f0918a8d7672739c6685b9128ac0d41"},"executed_checker":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/check_source_imports.py","blob_sha":"aad9f3f988244bc24aadc420cad8a45b15a4ba33","bytes":54313,"sha256":"a6de6925299aaae5c2d11b73de6f15c9b5eae662f66613f669af6233150245fa"},"complete_reporting_inverse":{"path":"tools/current_runtime/main3908_f64_mse_mean_admission_v1/reporting-parent-inverse.json","blob_sha":"7e515c0db8ce8eb59e3ff3cd09d4dced638b2382","bytes":118080,"sha256":"7f91150a42537f0b0143abff1f866e2b14741179d6e1196b642e4dad68ee9a6c"},"exact_complete_body_edits":7,"historical_paths_preserved":True,"original_reports_rewritten":False,"parent_reporting_successor":{"schema":"heptatorch.unified-source.explicit-imports-counter-successor.v1","historical_checker":{"path":"tools/current_runtime/main3908_unified_f64_headroom_v1/check_source.py","blob_sha":"373da9d6ade9ea0d2fc603fa941a056e04b5422f","bytes":28029,"sha256":"78e616ca0c9b04d90286ae9a1abf21bdb48e53d5925f5c6fed078563b7e5e5d8"},"executed_checker":{"path":"tools/current_runtime/main3908_unified_f64_headroom_v1/check_source_imports.py","blob_sha":"2c35bd043b9f19a6d884058a74c51c362f2a4f73","bytes":28047,"sha256":"08f0701f6972172913bebb99e46d45a4390a8df4c8e9505a1bfec2cb1b17b3ad"},"exact_total_counter_edits":3,"all_other_checker_bytes_unchanged":True,"historical_checker_path_preserved":True,"old_actual_report_rewritten":False}}

def load_reporting_parent(bind, relative, parent):
    historical_raw = whole(bind(PARENT_CHECKER), PARENT_CHECKER,
                           "whole preserved3963 historical checker")
    reporting_raw = whole(bind(REPORTING_PARENT_CHECKER), REPORTING_PARENT_CHECKER,
                          "whole explicit3963 reporting successor")
    inverse_raw = whole(bind(REPORTING_PARENT_INVERSE), REPORTING_PARENT_INVERSE,
                        "complete explicit seven-edit reporting inverse")
    proof = decode(inverse_raw)
    need(proof["schema"] == "heptatorch.unified3963.two-layer-imports-report-correction.v1"
         and proof["scope"] == "SOURCE_ONLY"
         and proof["whole_forward"] is True and proof["whole_inverse"] is True
         and proof["old_paths_preserved"] is True
         and proof["strict_current_and_parent_reports_unchanged"] is True
         and proof["actual_CPython"] is False and proof["actual_native"] is False
         and {k:proof["before"][k] for k in ("path","blob_sha","bytes","sha256")} == PARENT_CHECKER
         and {k:proof["after"][k] for k in ("path","blob_sha","bytes","sha256")} == REPORTING_PARENT_CHECKER
         and proof["before"]["complete_utf8"].encode("ascii") == historical_raw
         and proof["after"]["complete_utf8"].encode("ascii") == reporting_raw
         and proof["parent_reporting_proof"] == REPORTING_PARENT_PROOF["parent_reporting_successor"]
         and len(proof["edits"]) == 7,
         "complete fixed historical/current producers and all seven literal edits")
    current = historical_raw
    for ordinal, edit in enumerate(proof["edits"]):
        offset = edit["offset"]
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        need(edit["ordinal"] == ordinal and type(offset) is int
             and 0 <= offset <= len(current) and current[offset:offset+len(before)] == before,
             "one actual ordered reporting edit at its exact full-body coordinate")
        current = current[:offset] + after + current[offset+len(before):]
    need(current == reporting_raw, "complete forward reporting body, not a selected predicate")
    for edit in reversed(proof["edits"]):
        offset = edit["offset"]
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        need(current[offset:offset+len(after)] == after, "exact reporting reverse coordinate")
        current = current[:offset] + before + current[offset+len(after):]
    need(current == historical_raw, "complete original reporting body recovered")
    module = types.ModuleType("mse_explicit3963_reporting_successor")
    module.__file__ = str(relative(REPORTING_PARENT_CHECKER["path"]))
    exec(compile(reporting_raw,module.__file__,"exec",dont_inherit=True,optimize=0),
         module.__dict__)
    module.validate_contract(parent)
    need(module.REPORTING_PARENT_PROOF == REPORTING_PARENT_PROOF["parent_reporting_successor"]
         and bind(REPORTING_PARENT_CHECKER) == reporting_raw,
         "fixed parent3960 reporting successor and complete module after import")
    return module

def stable_report(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),
         "whole original parent regular report")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(before,k) == getattr(opened,k) for k in FIELDS),
             "original parent report open identity")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size
         and all(getattr(before,k) == getattr(after,k) == getattr(final,k) for k in FIELDS),
         "complete original parent report through EOF")
    return raw

def execute_parent(binding, parent_context, inverse, output, bind, relative, attempt):
    validate_inverse_proof(inverse, binding)
    need(type(attempt) is dict and not attempt,
         "one fresh complete parent execution capture")
    parent = parent_context["contract"]
    original = load_reporting_parent(bind, relative, parent)
    whole(parent_context["raw"], PARENT_SOURCE, "full inverse parent before original gate")
    whole(bind(PARENT_CHECKER), PARENT_CHECKER, "original checker immediately before call")
    directory = output / "complete-parent3963-source"
    directory.mkdir(parents=True, exist_ok=False)
    attempt.update(status="ENTERED_ONCE", original_checker=PARENT_CHECKER,
                   executed_checker=REPORTING_PARENT_CHECKER,
                   reporting_counter_successor=REPORTING_PARENT_PROOF,
                   exact_parent_inverse_completed=True, actual_native=False,
                   actual_Torch=False)
    try:
        returned = original.run(directory)
    except BaseException as primary:
        attempt["status"] = "ORIGINAL_PARENT_RAISED"
        attempt["original_exception"] = dict(
            module=type(primary).__module__, name=type(primary).__qualname__,
            representation=repr(primary), complete_traceback=traceback.format_exc())
        try:
            raw = stable_report(directory / "source-report.json")
            attempt["complete_original_failure_report_utf8"] = raw.decode("utf-8")
            attempt["complete_original_failure_report_identity"] = full_identity(raw)
        except BaseException as secondary:
            attempt["report_capture_secondary"] = dict(
                module=type(secondary).__module__, name=type(secondary).__qualname__,
                representation=repr(secondary), complete_traceback=traceback.format_exc())
        raise
    attempt["complete_original_return"] = returned
    raw = stable_report(directory / "source-report.json")
    attempt["complete_report_identity"] = identity(raw)
    attempt["complete_report_git_identity"] = full_identity(raw)
    try:
        report = original.decode(raw)
    except BaseException:
        attempt["complete_unparsed_original_report_hex"] = raw.hex()
        raise
    attempt["complete_report"] = report
    canonical = original.encode(report) == raw
    if not canonical:
        attempt["complete_noncanonical_original_report_utf8"] = raw.decode("utf-8")
    need(returned is None and canonical,
         "the original run returns None; complete saved report captured before equality")
    original.validate_two_layer_source_report(report, parent)
    for name, row in report["complete_inputs"].items():
        actual = bind(dict(path=name, **row["identity"]))
        need(identity(actual) == row["identity"],
             "whole original3963/3960/3940 input propagated into current custody")
        info = relative(name).lstat()
        need({k:getattr(info,k) for k in FIELDS} == row["physical"],
             "original complete seven-field input identity remains unchanged")
    attempt.update(status="PASS_EXPLICIT3963_REPORTING_SUCCESSOR_TWO_LAYER_SOURCE",
        parent_contract=PARENT_CONTRACT, parent_source=PARENT_SOURCE,
        relative_output="complete-parent3963-source/source-report.json",
        exact_parent_inverse_completed_before_original_call=True,
        original_two_layer_checker_executed=False,
        explicit_reporting_successor_executed=True,
        original_checker_bytes_unchanged=True,
        actual_current_compiler=False, actual_current_linker=False,
        actual_current_native=False, actual_current_Torch=False,
        current_native_image=None, old_image_qualification_transferred=False)
    return attempt

def validate_three_layer_source_report(value, binding, original, parent):
    validate_inverse_proof(value["complete_immediate_component_inverse"], binding)
    current_source = {k:binding["current_source"][k] for k in ("bytes","sha256")}
    need(value["schema"] == "heptatorch.f64-mse.actual-python-source.v1"
         and value["status"] == "PASS_COMPLETE_F64_MSE_SOURCE_ONLY"
         and value["source"] == current_source
         and value["source_interface"] == binding["current_interface"],
         "one exact new-image SOURCE report")
    prior = value["complete_parent3963_source"]
    original.validate_two_layer_source_report(prior["complete_report"], parent)
    raw = original.encode(prior["complete_report"])
    need(identity(raw) == prior["complete_report_identity"]
         and full_identity(raw) == prior["complete_report_git_identity"]
         and prior["original_checker"] == PARENT_CHECKER
         and prior["executed_checker"] == REPORTING_PARENT_CHECKER
         and prior["reporting_counter_successor"] == REPORTING_PARENT_PROOF
         and original.REPORTING_PARENT_PROOF == REPORTING_PARENT_PROOF["parent_reporting_successor"]
         and prior["parent_contract"] == PARENT_CONTRACT
         and prior["parent_source"] == PARENT_SOURCE
         and prior["relative_output"] == "complete-parent3963-source/source-report.json"
         and prior["exact_parent_inverse_completed_before_original_call"] is True
         and prior["original_two_layer_checker_executed"] is False
         and prior["explicit_reporting_successor_executed"] is True
         and prior["original_checker_bytes_unchanged"] is True
         and prior["status"] == "PASS_EXPLICIT3963_REPORTING_SUCCESSOR_TWO_LAYER_SOURCE"
         and prior["complete_original_return"] is None
         and prior["exact_parent_inverse_completed"] is True
         and all(prior[k] is False for k in (
             "actual_current_compiler","actual_current_linker","actual_current_native",
             "actual_current_Torch","old_image_qualification_transferred"))
         and prior["current_native_image"] is None,
         "complete unchanged original3963 ->3960 ->3940 validation is retained")
    need(value["actual_CPython_SOURCE"] is True
         and all(value[k] is False for k in (
             "actual_compiler","actual_linker","actual_native","actual_Torch",
             "actual_qualification_inherited"))
         and value["native_image"] is None and value["actual_native_qualification"] == "HOLD"
         and value["complete_inputs_after"] == value["complete_inputs"],
         "only own SOURCE execution, never inherited actual image or numerical qualification")

def compare_input_maps(left, right, label):
    need(type(left) is dict and type(right) is dict and set(left) == set(right),
         "same complete input population across SOURCE executions: " + label)
    for name in left:
        a, b = left[name], right[name]
        need(type(a) is dict and type(b) is dict
             and set(a) == set(b) == {"identity","physical"}
             and a["identity"] == b["identity"]
             and set(a["identity"]) == {"bytes","sha256"}
             and type(a["identity"]["bytes"]) is int and a["identity"]["bytes"] >= 0
             and type(a["identity"]["sha256"]) is str
             and re.fullmatch("[0-9a-f]{64}", a["identity"]["sha256"]) is not None
             and set(a["physical"]) == set(b["physical"]) == set(FIELDS)
             and all(type(row[k]) is int for row in (a["physical"],b["physical"]) for k in FIELDS),
             "whole input bytes and complete seven-field custody preserved: " + name)

def compare_fields(left, right, ignored, label):
    need(type(left) is dict and type(right) is dict and set(left) == set(right)
         and set(ignored) <= set(left), "whole report fields retained: " + label)
    for name in left:
        if name not in ignored:
            need(left[name] == right[name], "whole report association: " + label + "/" + name)

def compare_report_inputs(left, right, label):
    need(left["complete_inputs_after"] == left["complete_inputs"]
         and right["complete_inputs_after"] == right["complete_inputs"],
         "each complete input remains physically stable within its own run")
    for key in ("complete_inputs","complete_inputs_after"):
        compare_input_maps(left[key], right[key], label + "/" + key)

def compare_complete_source_reports(left, right, binding, original, parent):
    validate_three_layer_source_report(left, binding, original, parent)
    validate_three_layer_source_report(right, binding, original, parent)
    compare_fields(left, right,
        ("complete_inputs","complete_inputs_after","complete_parent3963_source"), "new-image")
    compare_report_inputs(left, right, "new-image")
    a, b = left["complete_parent3963_source"], right["complete_parent3963_source"]
    compare_fields(a, b,
        ("complete_report","complete_report_identity","complete_report_git_identity"),
        "parent3963-wrapper")
    a, b = a["complete_report"], b["complete_report"]
    compare_fields(a, b,
        ("complete_inputs","complete_inputs_after","complete_parent3960_source"),
        "original3963-report")
    compare_report_inputs(a, b, "original3963-report")
    a, b = a["complete_parent3960_source"], b["complete_parent3960_source"]
    compare_fields(a, b, ("complete_report","complete_report_identity"),
                   "original3960-wrapper")
    a, b = a["complete_report"], b["complete_report"]
    compare_fields(a, b, ("complete_inputs","complete_inputs_after"), "original3960-report")
    compare_report_inputs(a, b, "original3960-report")
    return dict(whole_current_SOURCE_reports_compared=True,
                whole_parent3963_SOURCE_reports_compared=True,
                whole_parent3960_and3940_SOURCE_reports_compared=True,
                excluded_only_per_run_physical_fields_and_derived_report_identities=True,
                all_source_identities_and_predicates_preserved=True,
                current_native_qualification="HOLD",
                old_image_qualification_transferred=False)
