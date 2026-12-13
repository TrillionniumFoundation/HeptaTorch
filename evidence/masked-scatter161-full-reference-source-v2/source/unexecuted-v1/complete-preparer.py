#!/usr/bin/env python3
"""Freeze independent three-input masked_scatter cases and full custody inverses; never import Torch."""
from pathlib import Path
import ast,collections,hashlib,importlib.util,itertools,json,math,os,stat,sys
CFG=json.loads("{\"B\":\"/home/qq/heptatorch-work/20261210-96be4b2d\",\"R\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch\",\"Q\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_scatter_reference_v1\",\"output\":\"/home/qq/heptatorch-work/20261210-96be4b2d/masked-scatter161-reference-source-v1\",\"local\":{\"before-160/cases.py\":{\"bytes\":6725,\"sha256\":\"1f397c0224e910c28084aba80ad5d486dabdf7a743232009e6b91661a856c36e\"},\"before-160/reference.py\":{\"bytes\":8801,\"sha256\":\"c936eb43b56f5031a00d7b3a8f91b9a241a3901f8585494be9610f91bc8f043e\"},\"before-160/cases-derivation.json\":{\"bytes\":8191,\"sha256\":\"6c09860a6454314fc2cd4987c523661bf7713f55887c8fac2ec79f1cc5d8cd9b\"},\"before-160/observer-derivation.json\":{\"bytes\":5516,\"sha256\":\"cccb1e9fdf7fe886db1071882f09ea7e4f3de62cba29d6a0e542d99480e8256d\"},\"before-160/before-158/cases.py\":{\"bytes\":5723,\"sha256\":\"f303b6ffb2a565e0c316358affa9b2f414ab40c3191727db1dbce298bbe48b85\"},\"before-160/before-158/reference.py\":{\"bytes\":7515,\"sha256\":\"312886d9443b8a1fb9b9661cef42c83182b50ebc10dbdf650d5c4bac7929af7e\"},\"before-160/before-158/reference-contract.json\":{\"bytes\":4282,\"sha256\":\"7a3cd3e93e1665088f359692b92a8aa5665558afd1113d0349468f48bd7c0543\"},\"before-160/before-158/observer-derivation.json\":{\"bytes\":8860,\"sha256\":\"92ade2e31c6a166c5d4dce391aa21fef1be195c4771f0c897956138326e4ff7b\"},\"before-160/before-158/clone-reference.py\":{\"bytes\":6603,\"sha256\":\"944d656be831888b8039d2a600a7c605af654f0890002f9a9781c8081e6a2050\"},\"before-160/README.md\":{\"bytes\":1707,\"sha256\":\"0d9bb9c690ce948b1d85f938fa4471def213f81369eac5318689582adea0b548\"},\"before-160/reference-contract.json\":{\"bytes\":5293,\"sha256\":\"384f3ce2b467bff846a2f5bd2c3fa57889009e5a41c9da61cdc6a6e8f9222962\"},\"before-158/cases.py\":{\"bytes\":5723,\"sha256\":\"f303b6ffb2a565e0c316358affa9b2f414ab40c3191727db1dbce298bbe48b85\"},\"before-158/reference.py\":{\"bytes\":7515,\"sha256\":\"312886d9443b8a1fb9b9661cef42c83182b50ebc10dbdf650d5c4bac7929af7e\"},\"before-158/reference-contract.json\":{\"bytes\":4282,\"sha256\":\"7a3cd3e93e1665088f359692b92a8aa5665558afd1113d0349468f48bd7c0543\"},\"before-158/observer-derivation.json\":{\"bytes\":8860,\"sha256\":\"92ade2e31c6a166c5d4dce391aa21fef1be195c4771f0c897956138326e4ff7b\"},\"before-158/clone-reference.py\":{\"bytes\":6603,\"sha256\":\"944d656be831888b8039d2a600a7c605af654f0890002f9a9781c8081e6a2050\"},\"cases.py\":{\"bytes\":18100,\"sha256\":\"cd1ac22597f5b6835de00df518f86eedaf1e82a4f2169ed2790eb6385514f1bd\"},\"cases-derivation.json\":{\"bytes\":11455,\"sha256\":\"d7db8dd7f5c1f353324cb2ce9ef4c1b8c805620157a80e451825e6ce7bb0186b\"},\"reference.py\":{\"bytes\":17427,\"sha256\":\"8844d7c341f49d2b31eea4aafd9c4837df18d2d06cced9c91b5f342bccd7d773\"},\"observer-derivation.json\":{\"bytes\":15981,\"sha256\":\"7a7e13636fefa5a1d86039b7d75644322aa2bd7aa8891e417f0bc3b0bba320a6\"},\"upstream/TensorAdvancedIndexing.cpp\":{\"bytes\":106748,\"sha256\":\"bce828b8fb478afd7c7328b597252eb3046ce3de0e750d48c65711257de6466a\"},\"upstream/native_functions.yaml\":{\"bytes\":632729,\"sha256\":\"dd78cc3d4095976ef4d2d25ae3507313a02e0b4fd073a49735b1380709896d73\"},\"upstream/derivatives.yaml\":{\"bytes\":188779,\"sha256\":\"4a4d1ae1ddea605f57594de991da2c92e89ae11d6aa6edf348107589b548082c\"},\"upstream/IndexKernel.cpp\":{\"bytes\":32018,\"sha256\":\"e41bf8bd9c66e7fe65b84886c54af82bea79295bc12fb9cfa6d381073b22b31a\"},\"README.md\":{\"bytes\":2716,\"sha256\":\"ca738e7d1d0a296ad2eb6c5cf239f18d6d6385e705add459ce47768b332636c1\"},\"source-semantics.json\":{\"bytes\":1593,\"sha256\":\"263c89e6e1348196d8baae0ebc7497c1084f0916685e6ce29520ff57d3c795d9\"},\"before-161/cases.py\":{\"bytes\":8159,\"sha256\":\"8c21a58252beecb253c4aaaf981d2518bddeaf6a38f5cbd8b0bdb5617fbf88c4\"},\"before-161/cases-derivation.json\":{\"bytes\":15472,\"sha256\":\"40f8dd03ca965e4fe4c0a43163dda101f384e497c458fc06a336b46d407d474c\"},\"before-161/reference.py\":{\"bytes\":12401,\"sha256\":\"8ad29c815a22bf4dac831a0de4f9b6a6a8318099a801edbbbeb4086611daec21\"},\"before-161/observer-derivation.json\":{\"bytes\":8636,\"sha256\":\"173314bd01b29a13c533b6de2f927b3d2b0e79cee06ee3b06ad4d58de6fe5810\"},\"before-161/README.md\":{\"bytes\":1531,\"sha256\":\"e9d004a7c6a412904b78dcf8e0f6b1fabc5bb1fd8aa59389783662b41a720ca8\"},\"before-161/source-semantics.json\":{\"bytes\":1897,\"sha256\":\"5bc01f28790fc1e16112d068a57db6face2f45821541a51b551b5e47c50c0f88\"},\"before-161/reference-contract.json\":{\"bytes\":11844,\"sha256\":\"82036704ec47d12d99b1d86f7feb50d9e1bc8e3df183f615ff7ac65538f81b04\"}},\"template\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/reference.py\",\"bytes\":12401,\"sha256\":\"8ad29c815a22bf4dac831a0de4f9b6a6a8318099a801edbbbeb4086611daec21\"},\"lock\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/compatibility/pytorch-oracle-lock.json\",\"bytes\":5018,\"sha256\":\"ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944\"},\"parents\":{\"before-160/cases.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/before-160/cases.py\",\"bytes\":6725,\"sha256\":\"1f397c0224e910c28084aba80ad5d486dabdf7a743232009e6b91661a856c36e\"},\"before-160/reference.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/before-160/reference.py\",\"bytes\":8801,\"sha256\":\"c936eb43b56f5031a00d7b3a8f91b9a241a3901f8585494be9610f91bc8f043e\"},\"before-160/cases-derivation.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/before-160/cases-derivation.json\",\"bytes\":8191,\"sha256\":\"6c09860a6454314fc2cd4987c523661bf7713f55887c8fac2ec79f1cc5d8cd9b\"},\"before-160/observer-derivation.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/before-160/observer-derivation.json\",\"bytes\":5516,\"sha256\":\"cccb1e9fdf7fe886db1071882f09ea7e4f3de62cba29d6a0e542d99480e8256d\"},\"before-160/before-158/cases.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/before-160/before-158/cases.py\",\"bytes\":5723,\"sha256\":\"f303b6ffb2a565e0c316358affa9b2f414ab40c3191727db1dbce298bbe48b85\"},\"before-160/before-158/reference.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/before-160/before-158/reference.py\",\"bytes\":7515,\"sha256\":\"312886d9443b8a1fb9b9661cef42c83182b50ebc10dbdf650d5c4bac7929af7e\"},\"before-160/before-158/reference-contract.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/before-160/before-158/reference-contract.json\",\"bytes\":4282,\"sha256\":\"7a3cd3e93e1665088f359692b92a8aa5665558afd1113d0349468f48bd7c0543\"},\"before-160/before-158/observer-derivation.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/before-160/before-158/observer-derivation.json\",\"bytes\":8860,\"sha256\":\"92ade2e31c6a166c5d4dce391aa21fef1be195c4771f0c897956138326e4ff7b\"},\"before-160/before-158/clone-reference.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/before-160/before-158/clone-reference.py\",\"bytes\":6603,\"sha256\":\"944d656be831888b8039d2a600a7c605af654f0890002f9a9781c8081e6a2050\"},\"before-160/README.md\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/before-160/README.md\",\"bytes\":1707,\"sha256\":\"0d9bb9c690ce948b1d85f938fa4471def213f81369eac5318689582adea0b548\"},\"before-160/reference-contract.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/before-160/reference-contract.json\",\"bytes\":5293,\"sha256\":\"384f3ce2b467bff846a2f5bd2c3fa57889009e5a41c9da61cdc6a6e8f9222962\"},\"before-158/cases.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/before-158/cases.py\",\"bytes\":5723,\"sha256\":\"f303b6ffb2a565e0c316358affa9b2f414ab40c3191727db1dbce298bbe48b85\"},\"before-158/reference.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/before-158/reference.py\",\"bytes\":7515,\"sha256\":\"312886d9443b8a1fb9b9661cef42c83182b50ebc10dbdf650d5c4bac7929af7e\"},\"before-158/reference-contract.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/before-158/reference-contract.json\",\"bytes\":4282,\"sha256\":\"7a3cd3e93e1665088f359692b92a8aa5665558afd1113d0349468f48bd7c0543\"},\"before-158/observer-derivation.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/before-158/observer-derivation.json\",\"bytes\":8860,\"sha256\":\"92ade2e31c6a166c5d4dce391aa21fef1be195c4771f0c897956138326e4ff7b\"},\"before-158/clone-reference.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/before-158/clone-reference.py\",\"bytes\":6603,\"sha256\":\"944d656be831888b8039d2a600a7c605af654f0890002f9a9781c8081e6a2050\"},\"cases.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/cases.py\",\"bytes\":8159,\"sha256\":\"8c21a58252beecb253c4aaaf981d2518bddeaf6a38f5cbd8b0bdb5617fbf88c4\"},\"cases-derivation.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/cases-derivation.json\",\"bytes\":15472,\"sha256\":\"40f8dd03ca965e4fe4c0a43163dda101f384e497c458fc06a336b46d407d474c\"},\"reference.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/reference.py\",\"bytes\":12401,\"sha256\":\"8ad29c815a22bf4dac831a0de4f9b6a6a8318099a801edbbbeb4086611daec21\"},\"observer-derivation.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/observer-derivation.json\",\"bytes\":8636,\"sha256\":\"173314bd01b29a13c533b6de2f927b3d2b0e79cee06ee3b06ad4d58de6fe5810\"},\"upstream/TensorAdvancedIndexing.cpp\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/upstream/TensorAdvancedIndexing.cpp\",\"bytes\":106748,\"sha256\":\"bce828b8fb478afd7c7328b597252eb3046ce3de0e750d48c65711257de6466a\"},\"upstream/native_functions.yaml\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/upstream/native_functions.yaml\",\"bytes\":632729,\"sha256\":\"dd78cc3d4095976ef4d2d25ae3507313a02e0b4fd073a49735b1380709896d73\"},\"upstream/derivatives.yaml\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/upstream/derivatives.yaml\",\"bytes\":188779,\"sha256\":\"4a4d1ae1ddea605f57594de991da2c92e89ae11d6aa6edf348107589b548082c\"},\"upstream/IndexKernel.cpp\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/upstream/IndexKernel.cpp\",\"bytes\":32018,\"sha256\":\"e41bf8bd9c66e7fe65b84886c54af82bea79295bc12fb9cfa6d381073b22b31a\"},\"README.md\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/README.md\",\"bytes\":1531,\"sha256\":\"e9d004a7c6a412904b78dcf8e0f6b1fabc5bb1fd8aa59389783662b41a720ca8\"},\"source-semantics.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/source-semantics.json\",\"bytes\":1897,\"sha256\":\"5bc01f28790fc1e16112d068a57db6face2f45821541a51b551b5e47c50c0f88\"},\"actual-reference-contract.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1/actual-reference-contract.json\",\"bytes\":11844,\"sha256\":\"82036704ec47d12d99b1d86f7feb50d9e1bc8e3df183f615ff7ac65538f81b04\"}},\"preparer_ancestor\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-scope-masked-select160-fixed-reference-v1.py\",\"bytes\":22601,\"sha256\":\"7120a983927285044843d91d7ac27d9b4542555f678867388e50629d41bd4192\"},\"parent_mapping\":{\"before-160/cases.py\":\"before-160/cases.py\",\"before-160/reference.py\":\"before-160/reference.py\",\"before-160/cases-derivation.json\":\"before-160/cases-derivation.json\",\"before-160/observer-derivation.json\":\"before-160/observer-derivation.json\",\"before-160/before-158/cases.py\":\"before-160/before-158/cases.py\",\"before-160/before-158/reference.py\":\"before-160/before-158/reference.py\",\"before-160/before-158/reference-contract.json\":\"before-160/before-158/reference-contract.json\",\"before-160/before-158/observer-derivation.json\":\"before-160/before-158/observer-derivation.json\",\"before-160/before-158/clone-reference.py\":\"before-160/before-158/clone-reference.py\",\"before-160/README.md\":\"before-160/README.md\",\"before-160/reference-contract.json\":\"before-160/reference-contract.json\",\"before-158/cases.py\":\"before-158/cases.py\",\"before-158/reference.py\":\"before-158/reference.py\",\"before-158/reference-contract.json\":\"before-158/reference-contract.json\",\"before-158/observer-derivation.json\":\"before-158/observer-derivation.json\",\"before-158/clone-reference.py\":\"before-158/clone-reference.py\",\"cases.py\":\"before-161/cases.py\",\"cases-derivation.json\":\"before-161/cases-derivation.json\",\"reference.py\":\"before-161/reference.py\",\"observer-derivation.json\":\"before-161/observer-derivation.json\",\"upstream/TensorAdvancedIndexing.cpp\":\"upstream/TensorAdvancedIndexing.cpp\",\"upstream/native_functions.yaml\":\"upstream/native_functions.yaml\",\"upstream/derivatives.yaml\":\"upstream/derivatives.yaml\",\"upstream/IndexKernel.cpp\":\"upstream/IndexKernel.cpp\",\"README.md\":\"before-161/README.md\",\"source-semantics.json\":\"before-161/source-semantics.json\",\"reference-contract.json\":\"before-161/reference-contract.json\"},\"ancestor_parents\":{\"cases.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/cases.py\",\"bytes\":6725,\"sha256\":\"1f397c0224e910c28084aba80ad5d486dabdf7a743232009e6b91661a856c36e\"},\"reference.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/reference.py\",\"bytes\":8801,\"sha256\":\"c936eb43b56f5031a00d7b3a8f91b9a241a3901f8585494be9610f91bc8f043e\"},\"cases-derivation.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/cases-derivation.json\",\"bytes\":8191,\"sha256\":\"6c09860a6454314fc2cd4987c523661bf7713f55887c8fac2ec79f1cc5d8cd9b\"},\"observer-derivation.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/observer-derivation.json\",\"bytes\":5516,\"sha256\":\"cccb1e9fdf7fe886db1071882f09ea7e4f3de62cba29d6a0e542d99480e8256d\"},\"before-158/cases.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/before-158/cases.py\",\"bytes\":5723,\"sha256\":\"f303b6ffb2a565e0c316358affa9b2f414ab40c3191727db1dbce298bbe48b85\"},\"before-158/reference.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/before-158/reference.py\",\"bytes\":7515,\"sha256\":\"312886d9443b8a1fb9b9661cef42c83182b50ebc10dbdf650d5c4bac7929af7e\"},\"before-158/reference-contract.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/before-158/reference-contract.json\",\"bytes\":4282,\"sha256\":\"7a3cd3e93e1665088f359692b92a8aa5665558afd1113d0349468f48bd7c0543\"},\"before-158/observer-derivation.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/before-158/observer-derivation.json\",\"bytes\":8860,\"sha256\":\"92ade2e31c6a166c5d4dce391aa21fef1be195c4771f0c897956138326e4ff7b\"},\"before-158/clone-reference.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/before-158/clone-reference.py\",\"bytes\":6603,\"sha256\":\"944d656be831888b8039d2a600a7c605af654f0890002f9a9781c8081e6a2050\"},\"README.md\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/README.md\",\"bytes\":1707,\"sha256\":\"0d9bb9c690ce948b1d85f938fa4471def213f81369eac5318689582adea0b548\"},\"reference-contract.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/reference-contract.json\",\"bytes\":5293,\"sha256\":\"384f3ce2b467bff846a2f5bd2c3fa57889009e5a41c9da61cdc6a6e8f9222962\"}},\"preparer_ancestor_inverse\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-scope-masked-select160-fixed-reference-v1-derivation.json\",\"bytes\":40961,\"sha256\":\"3a3cb1d47c72e7d02607c35be4efdbdc92d54430ce3187f34d06d2f4b95346fa\"},\"preparer_grandparent\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-scope-count-nonzero158-fixed-reference-v1.py\",\"bytes\":17498,\"sha256\":\"1db9ad0dede1ca3612fd9684cb1bce8c2f70965bbe8e86adf52a1fab512307bc\"},\"expected_cases_sha256\":\"27d2a9416ca75078719d6ef28aa54f067c96dc0a9ce19031cfb96a8720fd660b\"}")
Q=Path(CFG["Q"]);O=Path(CFG["output"])
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def read(p,pin):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"one regular immutable source "+str(p))
 b=p.read_bytes();z=p.lstat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable source "+str(p))
 need(len(b)==pin["bytes"] and sha(b)==pin["sha256"],"complete source pin "+str(p));return b
def write(p,x):
 b=(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with Path(p).open("xb") as f:f.write(b)
 return dict(path=str(p),bytes=len(b),sha256=sha(b))
def functions(b):
 tree=ast.parse(b);lines=b.splitlines(keepends=True)
 return {n.name:b"".join(lines[n.lineno-1:n.end_lineno]) for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
source={name:read(Q/name,pin) for name,pin in CFG["local"].items()}
for name,b in source.items():
 if name.endswith(".py"):compile(b,str(Q/name),"exec",dont_inherit=True,optimize=0)
old=read(CFG["template"]["path"],CFG["template"])
lock=json.loads(read(CFG["lock"]["path"],CFG["lock"]))
need(lock["inventory_commit"]=="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457","exact inventory release")
need(lock["oracle"]["git_commit"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and lock["oracle"]["version"]=="2.15.0+cpu","exact actual wheel identity")
need(lock["oracle"]["wheel"]["sha256"]=="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3","full wheel SHA")
need(lock["release_source_equivalence"]["changed_paths"]==["pyproject.toml"],"explicit fixed lint-only release equivalence")
def restore(current,proof,original,label):
 need(proof["original_sha256"]==sha(original) and proof["derived_sha256"]==sha(current),label+" complete pins")
 inverse=current
 for e in reversed(proof["edits"]):
  before=e["before"].encode();after=e["after"].encode()
  need(e["count"]==1 and inverse.count(after)==1,label+" full inverse occurrence")
  inverse=inverse.replace(after,before,1)
 need(inverse==original,label+" whole inverse")
 forward=original
 for e in proof["edits"]:
  before=e["before"].encode();after=e["after"].encode()
  need(e["count"]==1 and forward.count(before)==1,label+" full forward occurrence")
  forward=forward.replace(before,after,1)
 need(forward==current,label+" full forward")
for name,pin in CFG["parents"].items():need(source[CFG["parent_mapping"][name]]==read(pin["path"],pin),"all complete original masked_select reference files "+name)
for name,pin in CFG["ancestor_parents"].items():need(source["before-160/"+name]==read(pin["path"],pin),"all complete original count reference files "+name)
ancestor_preparer=read(CFG["preparer_ancestor"]["path"],CFG["preparer_ancestor"])
ancestor_preparer_inverse=json.loads(read(CFG["preparer_ancestor_inverse"]["path"],CFG["preparer_ancestor_inverse"]))
grandparent_preparer=read(CFG["preparer_grandparent"]["path"],CFG["preparer_grandparent"])
restore(ancestor_preparer,ancestor_preparer_inverse,grandparent_preparer,"whole masked_select source preparer to count ancestor")
d=json.loads(source["observer-derivation.json"]);current=source["reference.py"]
restore(current,d,old,"observer to masked_select")
masked_derivation=json.loads(source["before-161/observer-derivation.json"])
restore(old,masked_derivation,source["before-160/reference.py"],"masked_select to count observer")
case_derivation=json.loads(source["cases-derivation.json"])
restore(source["cases.py"],case_derivation,source["before-161/cases.py"],"complete case generator")
restore(source["before-161/cases.py"],json.loads(source["before-161/cases-derivation.json"]),source["before-160/cases.py"],"complete original masked_select case generator")
count_derivation=json.loads(source["before-160/observer-derivation.json"])
restore(source["before-160/reference.py"],count_derivation,source["before-158/reference.py"],"count to original dimensions")
parent_derivation=json.loads(source["before-158/observer-derivation.json"])
restore(source["before-158/reference.py"],parent_derivation,source["before-158/clone-reference.py"],"original dimensions to clone custody")
for name,b in source.items():
 if name.startswith("before-158/"):need(b==source["before-160/"+name],"whole older ancestor copy "+name)
old_functions=functions(old);new_functions=functions(current)
for name in ("sha","need","dump","load","snapshot","make_tensor","pair_snapshots","pair_relation"):need(old_functions[name]==new_functions[name],"original utility unchanged "+name)
for token in ("strict.start_oracle(state,a.output)","strict.finish_oracle(state,a.output)","fcntl.flock(lock,fcntl.LOCK_EX)","q.witness.source_inventory"):
 need(old.count(token.encode())==current.count(token.encode()),"original strict custody operation preserved "+token)
module=importlib.util.module_from_spec(importlib.util.spec_from_file_location("masked_scatter_fixed_cases",Q/"cases.py"))
exec(compile(source["cases.py"],str(Q/"cases.py"),"exec",dont_inherit=True,optimize=0),module.__dict__)
need("torch" not in sys.modules,"no Torch imported during fixed input freeze")
rows=module.rows();matrix=module.census(rows);digest=module.digest(rows)
need(len(rows)==matrix["cases"]==38472 and digest==CFG["expected_cases_sha256"],"whole fixed finite case denominator and exact input digest")
need([r["index"]for r in rows]==list(range(len(rows))),"complete deterministic order")
need(set(r["self"]["rank"]for r in rows)==set(range(65)) and set(r["mask"]["rank"]for r in rows)==set(range(65)),"all self and mask ranks0..64")
need(set(r["source"]["rank"]for r in rows)==set(module.KEY_RANKS),"fixed representative source rank domain")
need(set(r["self"]["dtype"]for r in rows)==set(r["source"]["dtype"]for r in rows)=={0,1,2,4,5,6},"all six public self and source dtypes")
def validate_geometry(g):
 base={'rank','dtype','dtype_name','element_width','shape','strides','offset','numel','storage_elements','physical_hex','layout','pattern','requires_grad'}
 need(set(g)in (base,base|{'word_phase'}),'exact geometry fields')
 if 'word_phase'in g:need(type(g['word_phase'])is int and 0<=g['word_phase']<16,'fixed fixture word phase')
 need(type(g['rank'])is int and 0<=g['rank']<=64,'rank0..64')
 need(type(g['dtype'])is int and g['dtype']in module.PUBLIC_DTYPES,'public dtype')
 name,width=module.DTYPES[g['dtype']]
 need(g['dtype_name']==name and type(g['element_width'])is int and g['element_width']==width,'dtype width and name')
 need(g['requires_grad'] is False,'fixed noAD inputs')
 need(type(g['shape'])is list and type(g['strides'])is list and len(g['shape'])==len(g['strides'])==g['rank'],'complete shape and stride arrays')
 need(all(type(x)is int and 0<=x<=262144 for x in g['shape']),'nonnegative bounded sizes')
 need(all(type(x)is int and 0<=x<(1<<63)for x in g['strides']),'nonnegative signed strides')
 need(type(g['offset'])is int and 0<=g['offset']<=(1<<30)//width,'nonnegative bounded offset')
 need(type(g['numel'])is int and g['numel']==math.prod(g['shape']) and 0<=g['numel']<=258,'fixed finite logical cardinality')
 need(type(g['storage_elements'])is int and 0<g['storage_elements']<=1080,'fixed physical backing extent')
 need(type(g['physical_hex'])is str,'actual raw storage text')
 raw=bytes.fromhex(g['physical_hex']);need(raw.hex()==g['physical_hex'] and len(raw)==g['storage_elements']*width,'complete canonical physical bytes')
 high=g['offset']+sum((n-1)*s for n,s in zip(g['shape'],g['strides']))if g['numel']else g['offset']
 need(g['offset']<=high<g['storage_elements'],'reachable physical storage bound')
 need(g['layout']in (*module.LAYOUTS,*module.RAW_LAYOUTS) and g['pattern']in ('data',*module.MASK_WORDS),'frozen layout and raw pattern labels')
def validate_spec(row):
 need(set(row)=={'index','operation','category','self','mask','source','bindings','construction','details'},'exact case fields')
 need(type(row['index'])is int and 0<=row['index']<38472 and row['operation']=='masked_scatter','case identity and operation')
 need(type(row['category'])is str and bool(row['category']),'case category')
 roles=('self','mask','source')
 need(type(row['bindings'])is dict and set(row['bindings'])==set(roles),'all three fixed bindings')
 need(type(row['construction'])is dict and set(row['construction'])==set(roles),'all three fixed construction kinds')
 for index,role in enumerate(roles):
  validate_geometry(row[role]);link=row['bindings'][role]
  need(type(link)is dict,'typed binding dictionary');kind=link.get('kind')
  need(kind in ('new','same','detached'),'exact Tensor binding kind')
  need(set(link)==({'kind'}if kind=='new'else {'kind','of'}),'exact binding fields')
  construction=row['construction'][role]
  need(construction in ('as_strided','expand'),'exact construction kind')
  if kind=='new':
   if construction=='expand':
    value=row[role]
    need(value['layout']=='expand' and value['rank']==2 and value['strides']==[0,0],'declared expand construction metadata')
  else:
   need(link['of'] in roles[:index],'only already constructed Tensor binding')
   need(construction=='as_strided','alias has no independent constructor')
   a=row[link['of']];b=row[role]
   need(a['dtype']==b['dtype'] and a['physical_hex']==b['physical_hex'] and a['storage_elements']==b['storage_elements'],'complete shared storage backing')
   if kind=='same':need(a==b,'same Tensor has identical full geometry')
 detail_keys={
  'complete_parent_pair_domain':{'parent160_index','parent160_category','source_policy'},
  'source_length_and_layout':{'source_policy','source_selected_fixture_count','source_layout'},
  'self_source_alias':{'alias_kind'},'self_mask_alias':{'alias_kind'},'mask_source_alias':{'alias_kind'},
  'triple_alias':{'alias_kind'},'empty_alias':{'alias_kind'},'triple_detached_different_geometry':set(),
  'rawBool_layout_tail_cross':{'inner_length','self_layout','source_layout'},
  'typed_special_words':set(),'typed_copy_length66':set(),'source_dtype_mismatch':set(),
  'huge_empty_stride_boundary':{'zero_axis'}}
 need(row['category']in detail_keys and type(row['details'])is dict and set(row['details'])==detail_keys[row['category']],'exact input-only category details')
 for name,value in row['details'].items():
  if name in ('parent160_index','source_selected_fixture_count','inner_length','zero_axis'):
   need(type(value)is int and value>=0,'fixed nonnegative input count or axis detail')
  else:need(type(value)is str and bool(value),'fixed input-only string detail')
 if row['category']=='complete_parent_pair_domain':need(row['details']['parent160_index']<20640 and row['details']['source_policy']=='broadcast_capacity_plus3','complete original fixture index and source policy')
 if row['category']=='rawBool_layout_tail_cross':need(row['details']['inner_length']in module.TAIL_LENGTHS and row['details']['self_layout']in module.RAW_LAYOUTS and row['details']['source_layout']in module.RAW_LAYOUTS,'fixed raw Bool layout and tail product')
def input_controls(rows):
 mutations=[
  ('extra_expected_result',lambda r:r.update(expected={})),
  ('wrong_operation',lambda r:r.update(operation='nonzero')),
  ('boolean_index',lambda r:r.update(index=True)),
  ('negative_index',lambda r:r.update(index=-1)),
  ('empty_category',lambda r:r.update(category='')),
  ('unknown_relationship',lambda r:r['bindings']['mask'].update(kind='view')),
  ('missing_mask',lambda r:r.pop('mask')),
  ('unknown_input_dtype',lambda r:r['self'].update(dtype=3)),
  ('boolean_input_dtype',lambda r:r['self'].update(dtype=True)),
  ('unknown_mask_dtype',lambda r:r['mask'].update(dtype=3)),
  ('wrong_width',lambda r:r['self'].update(element_width=2)),
  ('boolean_width',lambda r:r['self'].update(element_width=True)),
  ('wrong_dtype_name',lambda r:r['self'].update(dtype_name='int64')),
  ('requires_grad',lambda r:r['self'].update(requires_grad=True)),
  ('integer_requires_grad',lambda r:r['self'].update(requires_grad=0)),
  ('rank65',lambda r:r['self'].update(rank=65)),
  ('boolean_rank',lambda r:r['self'].update(rank=False)),
  ('rank_shape_mismatch',lambda r:r['self'].update(shape=[1])),
  ('rank_stride_mismatch',lambda r:r['self'].update(strides=[1])),
  ('negative_offset',lambda r:r['self'].update(offset=-1)),
  ('boolean_offset',lambda r:r['self'].update(offset=False)),
  ('negative_size',lambda r:r['self'].update(rank=1,shape=[-1],strides=[1])),
  ('negative_stride',lambda r:r['self'].update(rank=1,shape=[1],strides=[-1])),
  ('boolean_size',lambda r:r['self'].update(rank=1,shape=[True],strides=[1])),
  ('boolean_stride',lambda r:r['self'].update(rank=1,shape=[1],strides=[True])),
  ('size_beyond_domain',lambda r:r['self'].update(rank=1,shape=[262145],strides=[0],numel=262145)),
  ('wrong_logical_count',lambda r:r['self'].update(numel=2)),
  ('boolean_logical_count',lambda r:r['self'].update(numel=True)),
  ('empty_backing',lambda r:r['self'].update(storage_elements=0,physical_hex='')),
  ('truncated_backing',lambda r:r['self'].update(physical_hex='00')),
  ('invalid_raw_hex',lambda r:r['self'].update(physical_hex='gg')),
  ('noncanonical_hex_text',lambda r:r['self'].update(physical_hex=' '+r['self']['physical_hex'])),
  ('unbacked_offset',lambda r:r['self'].update(offset=r['self']['storage_elements'])),
  ('extra_geometry_result',lambda r:r['self'].update(result=1)),
  ('unknown_layout',lambda r:r['self'].update(layout='untrusted')),
  ('unknown_pattern',lambda r:r['mask'].update(pattern='untrusted')),
  ('same_tensor_wrong_dtype',lambda r:r['bindings'].update(mask=dict(kind='same',of='self'))),
  ('alias_different_backing',lambda r:r['bindings'].update(mask=dict(kind='detached',of='self'))),
  ('missing_source',lambda r:r.pop('source')),
  ('unknown_source_dtype',lambda r:r['source'].update(dtype=3)),
  ('source_wrong_width',lambda r:r['source'].update(element_width=2)),
  ('source_requires_grad',lambda r:r['source'].update(requires_grad=True)),
  ('source_boolean_phase',lambda r:r['source'].update(word_phase=True)),
  ('source_negative_phase',lambda r:r['source'].update(word_phase=-1)),
  ('unknown_source_layout',lambda r:r['source'].update(layout='unknown')),
  ('source_extra_expected',lambda r:r['source'].update(expected=0)),
  ('missing_bindings',lambda r:r.pop('bindings')),
  ('missing_source_binding',lambda r:r['bindings'].pop('source')),
  ('extra_binding_role',lambda r:r['bindings'].update(output=dict(kind='new'))),
  ('forward_mask_binding',lambda r:r['bindings'].update(mask=dict(kind='detached',of='source'))),
  ('source_self_cycle',lambda r:r['bindings'].update(source=dict(kind='same',of='source'))),
  ('self_alias_cycle',lambda r:r['bindings'].update(self=dict(kind='same',of='self'))),
  ('extra_new_binding_field',lambda r:r['bindings']['source'].update(of='self')),
  ('missing_construction',lambda r:r.pop('construction')),
  ('unknown_construction',lambda r:r['construction'].update(source='unknown')),
  ('unmatched_expand_metadata',lambda r:r['construction'].update(source='expand')),
  ('extra_expected_details',lambda r:r['details'].update(expected={})),
  ('unknown_category',lambda r:r.update(category='untrusted'))]
 results=[]
 for name,change in mutations:
  value=json.loads(json.dumps(rows[0]));change(value)
  try:validate_spec(value)
  except (AssertionError,ValueError,TypeError,KeyError)as error:results.append(dict(name=name,rejected=True,error_type=type(error).__name__,message=str(error)))
  else:raise AssertionError('source fixture was accepted: '+name)
 need(len(results)==58 and all(r['rejected']for r in results),'all58 actual source-shape refusals')
 positives=[]
 for name,predicate in (
  ('three_independent_inputs',lambda r:all(x['kind']=='new'for x in r['bindings'].values())),
  ('same_tensor',lambda r:any(x['kind']=='same'for x in r['bindings'].values())),
  ('detached_shared_storage',lambda r:any(x['kind']=='detached'for x in r['bindings'].values())),
  ('actual_wrong_mask_dtype_input',lambda r:r['category']=='complete_parent_pair_domain' and r['details']['parent160_category']=='non_bool_mask'),
  ('noncanonical_bool_actual_observation',lambda r:r['category']=='rawBool_layout_tail_cross'),
  ('outer_gap_inner65',lambda r:r['category']=='rawBool_layout_tail_cross' and r['details']['inner_length']==65 and r['details']['self_layout']=='outer_gap'),
  ('actual_expand_input',lambda r:'expand'in r['construction'].values()),
  ('source_dtype_operator_refusal_input',lambda r:r['category']=='source_dtype_mismatch'),
  ('huge_empty_constructor_or_operator_stage',lambda r:r['category']=='huge_empty_stride_boundary'),
  ('three_detached_different_geometry',lambda r:r['category']=='triple_detached_different_geometry')):
  row=next(r for r in rows if predicate(r));validate_spec(row);positives.append(dict(name=name,index=row['index'],accepted=True))
 return dict(refusals=results,positive=positives)

for row in rows:validate_spec(row)
control_results=input_controls(rows)
original_pairs=module.original_masked_select_rows()
need(len(original_pairs)==20640 and module.digest(original_pairs)=="0a6a378c58660a3cbe6b53d99bfa9aa076463156e4034d9aa2c1be87369aff12","complete original 20640 pair fixture digest")
for previous,current_row in zip(original_pairs,rows[:20640]):
 need(current_row["category"]=="complete_parent_pair_domain" and current_row["self"]==previous["input"] and current_row["mask"]==previous["mask"] and current_row["details"]["parent160_index"]==previous["index"],"every complete original self/mask pair retained")
small=[r for r in original_pairs if r["category"]=="complete_small_shapes"]
need(len(small)==441*6*3,"complete low-rank shape pair/dtype/pattern product")
need({(tuple(r["input"]["shape"]),tuple(r["mask"]["shape"]),r["input"]["dtype"],r["mask"]["pattern"])for r in small}==
 {(a,b,t,p)for a in [tuple(x)for rank in range(3)for x in itertools.product(range(4),repeat=rank)]for b in [tuple(x)for rank in range(3)for x in itertools.product(range(4),repeat=rank)]for t in module.PUBLIC_DTYPES for p in("false","true","alternating")},"all original small shape-pair tuples exact")
need("torch" not in sys.modules,"source-only preparer never imports Torch")
O.mkdir(parents=True,exist_ok=False)
inputpin=write(O/"premeasurement-inputs.json",dict(schema="heptatorch.masked-scatter161.fixed-inputs.v1",rows=rows,order="frozen deterministic cases.rows order",expanded_cases_sha256=digest,expanded_cases=len(rows)))
matrixpin=write(O/"matrix.json",matrix)
contract=dict(schema="heptatorch.masked-scatter161.fixed-reference-inputs.v1",cases=len(rows),cases_sha256=digest,matrix=matrix,
 local_inputs={name:CFG["local"][name]["sha256"]for name in CFG["local"]},observer_derivation_sha256=CFG["local"]["observer-derivation.json"]["sha256"],template=CFG["template"],
 target_upstream_commit=lock["inventory_commit"],oracle_lock_sha256=CFG["lock"]["sha256"],actual_wheel_version=lock["oracle"]["version"],actual_wheel_build_commit=lock["oracle"]["git_commit"],actual_wheel_sha256=lock["oracle"]["wheel"]["sha256"],
 target_schema=["masked_scatter(Tensor self, Tensor mask, Tensor source) -> Tensor"],
 oracle_inputs_fixed_before_observation=True,source_models_may_generate_expected=False,native_expected_values_used=False,new_HIA_executed=False,
 reference_records_actual_exceptions=True,full_upstream_API_qualified=False,finite_matrix_manifest=inputpin,
 frozen_parent_files=len(CFG["parents"]),self_mask_source_full17=True,output_full17=True,
 constructor_refusals_separate_from_operator=True,all_expected_results_from_actual_wheel_only=True,success_snapshot_count=35,operator_refusal_snapshot_count=6,result_release_orders=["output_then_alias","alias_then_output"],
 actual_initial_versions_and_storage_relationships=True,raw_Bool_encoding_characterization_not_automatic_qualification=True,
 HIA_scope=dict(rank_max=64,public_input_dtypes=[0,1,2,4,5,6],mask_dtype=1,requires_grad=False,dimension_size_max=262144,broadcast_numel_max=16777216,output_numel_max=262144),
 finite_reference_has_resource_allocation_point_proof=False,autograd_qualified=False,source_custody_counts_unchanged=[11,12567])
contractpin=write(Q/"reference-contract.json",contract)
filelist={str(Q/name):pin for name,pin in CFG["local"].items()}
for pin in CFG["parents"].values():filelist[pin["path"]]=pin
filelist[CFG["lock"]["path"]]=CFG["lock"];filelist[CFG["preparer_ancestor"]["path"]]=CFG["preparer_ancestor"]
for pin in CFG["ancestor_parents"].values():filelist[pin["path"]]=pin
filelist[CFG["preparer_ancestor_inverse"]["path"]]=CFG["preparer_ancestor_inverse"];filelist[CFG["preparer_grandparent"]["path"]]=CFG["preparer_grandparent"]
report=dict(schema="heptatorch.masked-scatter161.reference-source-preparation.v1",status="PASS_FIXED_INPUTS_AND_WHOLE_OBSERVER_INVERSE_ONLY",matrix=matrix,cases_sha256=digest,
 contract=contractpin,inputs=inputpin,matrix_file=matrixpin,whole_files=filelist,observer_edits=len(d["edits"]),cases_edits=len(case_derivation["edits"]),
 complete_masked_select_parent_files=len(CFG["parents"]),complete_count_ancestor_files=len(CFG["ancestor_parents"]),whole_masked_select_and_count_and_dims_and_clone_custody_inverses=True,snapshot17_unchanged=True,
 source_control_refusals=len(control_results["refusals"]),source_control_positive=len(control_results["positive"]),
 original_strict_custody_and_exclusive_lock_preserved=True,torch_imported=False,candidate_executed=False,native_executed=False,
 full_schema_qualification=False,expanded_inputs_json_bytes=len(json.dumps(rows,sort_keys=True,separators=(",",":"),allow_nan=False).encode()))
write(O/"source-controls.json",control_results)
reportpin=write(O/"report.json",report)
print(json.dumps(dict(status=report["status"],cases=len(rows),cases_sha256=digest,contract=contractpin,report=reportpin,source_control_refusals=report["source_control_refusals"],source_control_positive=report["source_control_positive"],expanded_inputs_json_bytes=report["expanded_inputs_json_bytes"]),sort_keys=True),flush=True)
