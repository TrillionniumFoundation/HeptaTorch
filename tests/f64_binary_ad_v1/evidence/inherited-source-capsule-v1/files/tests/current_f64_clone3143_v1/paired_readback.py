"""Whole original paired reader and all three complete builder derivations."""
from pathlib import Path
import json
import derive
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/'tests/unified3131_sgd_saved_v1/paired_readback.py'
raw=ORIGINAL.read_bytes()
derive.need(derive.pin(raw)=={'bytes': 6827, 'sha256': '841578c2d9737ce4074a82cf849b1ac33e973577ee78693dd453a836c507507d'},"fixed entire3131 pair-reader wrapper")
prior=dict(__name__="current3143_complete_prior_pair_wrapper",__file__=str(Path(__file__).resolve()))
exec(compile(raw,str(ORIGINAL),"exec",dont_inherit=True,optimize=0),prior)
original_effective=prior["source"].encode()
derive.need(derive.pin(original_effective)=={'bytes': 15344, 'sha256': 'ac0a06382385a74ab1d50024f315a074e50961419c34ab5aafbdfb7ff346cde7'},"complete actual3131 effective reader")
edits=json.loads('[["\\"tools/current_runtime/unified3131_saved_sgd_v1/","\\"tools/current_runtime/current_f64_clone_chain_v1/",3],["bb9456e4961112ca321fed5d5219b247c34116b58f87bdfcf44dac93eab82b9d","7c14a4703005a6500274744403f32a5b0a1ce976d3c7f9c92f2324477d842e6c",2],["16456ce6bc379aca3f721c98f5e2fd059d9549bf3faa7d0d5641967ea38f14d5","bb9456e4961112ca321fed5d5219b247c34116b58f87bdfcf44dac93eab82b9d",2],["\\"chain-parent\\", \\"saved-donor\\"","\\"parent3125\\", \\"chain-parent\\", \\"saved-donor\\"",1],["args.seed_parent, args.chain_parent, args.base3112","args.seed_parent, args.parent3125, args.chain_parent, args.base3112",1],["    proof = json.loads(binding.read(folder / \\"paired-build-inverse.json\\"))\\n    recovered = original_raw","    middle = json.loads(binding.read(folder / \\"basis3131-inverse.json\\"))\\n    proof = json.loads(binding.read(folder / \\"paired-build-inverse.json\\"))\\n    recovered = original_raw",1],["        (proof, \\"basis-paired3125.py\\", \\"paired-build-derived.py\\")):","        (middle, \\"basis-paired3125.py\\", \\"basis-paired3131.py\\"),\\n        (proof, \\"basis-paired3131.py\\", \\"paired-build-derived.py\\")):",1],["entire2806-to3125-to3131 paired builder bytes","entire2806-to3125-to3131-to3143 paired builder bytes",1],["complete_pair_derivations = dict(original2806_to3125=prior, complete3125_to3131=proof)","complete_pair_derivations = dict(original2806_to3125=prior, complete3125_to3131=middle, complete3131_to3143=proof)",1],["heptatorch.unified3131.saved-sgd.paired-build.v1","heptatorch.current-f64-clone3143.paired-build.v1",1],["PASS_UNIFIED3131_SAVED_SGD_PAIRED_COLD_BUILD_ONLY","PASS_CURRENT_F64_CLONE3143_PAIRED_COLD_BUILD_ONLY",1],["report[\\"functions\\"] == 3131","report[\\"functions\\"] == 3143",1],["heptatorch.current3125.ad48.complete-paired-cold-readback.v1","heptatorch.current3143.clone.complete-paired-cold-readback.v1",1]]')
source,proof=derive.apply(original_effective,edits,"whole3131-to3143 paired reader and complete three-builder inverse")
derive.need(derive.pin(source.encode())=={'bytes': 15554, 'sha256': '1515d44f4de3e6195f9ca7709fb07d0b6351918865453947b5901dcd078610bd'} and ORIGINAL.read_bytes()==raw,"whole effective source and unchanged original")
DERIVATION=dict(complete_prior_wrapper=derive.pin(raw),complete_prior_reader_inverse=prior["DERIVATION"],complete_current_reader_inverse=proof)
scope=dict(__name__="current3143_whole_pair_reader",__file__=str(Path(__file__).resolve()))
exec(compile(source,str(HERE/"effective-pair-reader.py"),"exec",dont_inherit=True,optimize=0),scope)
source_paths=scope["source_paths"]
paired_readback=scope["paired_readback"]
