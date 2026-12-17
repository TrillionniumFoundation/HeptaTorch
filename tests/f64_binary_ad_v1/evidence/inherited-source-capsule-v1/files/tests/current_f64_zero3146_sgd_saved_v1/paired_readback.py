"""Both full cold trees and all paired predicates through four complete builder inverses."""
from pathlib import Path
import derive
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/"tests/current_f64_clone3143_v1/paired_readback.py"
raw=ORIGINAL.read_bytes()
derive.need(derive.pin(raw)=={'bytes': 3506, 'sha256': 'a8eb1df8264f7e87b838117055ba77074a53f2a92be7463615f80e99754fa1b4'},"complete frozen3143 paired reader wrapper")
prior=dict(__name__="current3146_whole_previous_pair",__file__=str(Path(__file__).resolve()))
exec(compile(raw,str(ORIGINAL),"exec",dont_inherit=True,optimize=0),prior)
original_effective=prior["source"].encode()
derive.need(derive.pin(original_effective)=={'bytes': 15554, 'sha256': '1515d44f4de3e6195f9ca7709fb07d0b6351918865453947b5901dcd078610bd'},"whole prior3143 effective reader")
edits=[('"tools/current_runtime/current_f64_clone_chain_v1/', '"tools/current_runtime/current_f64_zero_grad_v1/', 3), ('7c14a4703005a6500274744403f32a5b0a1ce976d3c7f9c92f2324477d842e6c', 'f0b408a350fcf899dcc474a2efed52e7d9ea14a8da0a68d79b59b05d2ecb7824', 2), ('bb9456e4961112ca321fed5d5219b247c34116b58f87bdfcf44dac93eab82b9d', '7c14a4703005a6500274744403f32a5b0a1ce976d3c7f9c92f2324477d842e6c', 2), ('"parent3125", "chain-parent"', '"parent3131", "parent3125", "chain-parent"', 1), ('args.seed_parent, args.parent3125, args.chain_parent', 'args.seed_parent, args.parent3131, args.parent3125, args.chain_parent', 1), ('    middle = json.loads(binding.read(folder / "basis3131-inverse.json"))\n    proof = json.loads(binding.read(folder / "paired-build-inverse.json"))', '    middle = json.loads(binding.read(folder / "basis3131-inverse.json"))\n    latest = json.loads(binding.read(folder / "basis3143-inverse.json"))\n    proof = json.loads(binding.read(folder / "paired-build-inverse.json"))', 1), ('        (proof, "basis-paired3131.py", "paired-build-derived.py")):', '        (latest, "basis-paired3131.py", "basis-paired3143.py"),\n        (proof, "basis-paired3143.py", "paired-build-derived.py")):', 1), ('entire2806-to3125-to3131-to3143 paired builder bytes', 'entire2806-to3125-to3131-to3143-to3146 paired builder bytes', 1), ('complete3131_to3143=proof)', 'complete3131_to3143=latest, complete3143_to3146=proof)', 1), ('heptatorch.current-f64-clone3143.paired-build.v1', 'heptatorch.current-f64-zero3146.paired-build.v1', 1), ('PASS_CURRENT_F64_CLONE3143_PAIRED_COLD_BUILD_ONLY', 'PASS_CURRENT_F64_ZERO3146_PAIRED_COLD_BUILD_ONLY', 1), ('report["functions"] == 3143', 'report["functions"] == 3146', 1), ('heptatorch.current3143.clone.complete-paired-cold-readback.v1', 'heptatorch.current3146.sgd-saved.complete-paired-cold-readback.v1', 1)]
source,proof=derive.apply(original_effective,edits,"whole3143-to3146 pair readback")
derive.need(derive.pin(source.encode())=={'bytes': 15753, 'sha256': '30872518c7cf2b3c7fe67aeb2bd6f5f580e0f94a9b4bfb0ec1d4eeee900ddf7f'} and ORIGINAL.read_bytes()==raw,"full current inverse and unchanged original")
DERIVATION=dict(complete_previous_wrapper=derive.pin(raw),complete_previous_reader_inverse=prior["DERIVATION"],complete_current_reader_inverse=proof)
scope=dict(__name__="current3146_whole_paired_reader",__file__=str(Path(__file__).resolve()))
exec(compile(source,str(HERE/"effective-paired-readback.py"),"exec",dont_inherit=True,optimize=0),scope)
source_paths=scope["source_paths"]
paired_readback=scope["paired_readback"]
