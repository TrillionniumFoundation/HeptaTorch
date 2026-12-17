"""Preserve the whole original3150 admission and all seven paired-build layers."""
import json
from pathlib import Path
import derive
ROOT_BEFORE=Path(__file__).resolve().parents[2]
PRIOR=ROOT_BEFORE/"tests/current3150_native_v1/paired_readback.py"
raw=PRIOR.read_bytes()
derive.need(derive.pin(raw)=={'bytes': 3486, 'sha256': '18c845efe7df1fbef1aa21de61e3681b9678983b4ce7f09ccf8dd49c096507b3'},"entire frozen previous wrapper")
prior=dict(__name__="parameter_nan_complete_previous_paired_readback",__file__=str(Path(__file__).resolve()))
exec(compile(raw,str(PRIOR),"exec",dont_inherit=True,optimize=0),prior)
previous=prior['source'].encode()
derive.need(derive.pin(previous)=={'bytes': 16205, 'sha256': '326f92487ca7e67b395dd329bedccaad5bbcc19a4977f3ee477d55b7a2ebc5ff'},"entire previous effective source")
edits=json.loads('[["\\"tools/current_runtime/current_f64_retained_optimizer_v1/","\\"tools/current_runtime/current_f64_sgd_parameter_nan_v1/",3],["c10a6fbb04ea49ed4ad0d7cb3357786ac6fd35b2bba4f55ae0d255d104d7e2b3","23586dda1812e468f875b2cff0e9face38bb750874d0ea7726cd7db248249063",2],["3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0","c10a6fbb04ea49ed4ad0d7cb3357786ac6fd35b2bba4f55ae0d255d104d7e2b3",2],["\\"parent3146\\", \\"parent3143\\"","\\"parent3147\\", \\"parent3146\\", \\"parent3143\\"",1],["args.seed_parent, args.parent3146, args.parent3143","args.seed_parent, args.parent3147, args.parent3146, args.parent3143",1],["    nan = json.loads(binding.read(folder / \\"basis3147-inverse.json\\"))\\n    proof = json.loads(binding.read(folder / \\"paired-build-inverse.json\\"))","    nan = json.loads(binding.read(folder / \\"basis3147-inverse.json\\"))\\n    retained = json.loads(binding.read(folder / \\"basis3150-inverse.json\\"))\\n    proof = json.loads(binding.read(folder / \\"paired-build-inverse.json\\"))",1],["        (proof, \\"basis-paired3147.py\\", \\"paired-build-derived.py\\")):","        (retained, \\"basis-paired3147.py\\", \\"basis-paired3150.py\\"),\\n        (proof, \\"basis-paired3150.py\\", \\"paired-build-derived.py\\")):",1],["entire2806-to3125-to3131-to3143-to3146-to3147-to3150 paired builder bytes","entire2806-to3125-to3131-to3143-to3146-to3147-to3150-to-parameter-NaN paired builder bytes",1],["complete3147_to3150=proof)","complete3147_to3150=retained, complete3150_to_parameter_nan=proof)",1],["heptatorch.current-f64-retained-optimizer3150.paired-build.v1","heptatorch.current-f64-sgd-parameter-nan3151.paired-build.v1",1],["PASS_CURRENT_F64_RETAINED_OPTIMIZER3150_PAIRED_COLD_BUILD_ONLY","PASS_CURRENT_F64_SGD_PARAMETER_NAN3151_PAIRED_COLD_BUILD_ONLY",1],["report[\\"functions\\"] == 3150","report[\\"functions\\"] == 3151",1],["heptatorch.current3150.complete-native.complete-paired-cold-readback.v1","heptatorch.current-sgd-parameter-nan.complete-native.complete-paired-cold-readback.v1",1]]')
source,proof=derive.apply(previous,edits,"whole3150-to-parameter-NaN shared paired_readback")
derive.need(derive.pin(source.encode())=={'bytes': 16443, 'sha256': 'a3b141f15060ba5588a98a6a91600f33019009c6fa2473eb5f67c100fa7cdc44'} and PRIOR.read_bytes()==raw,"complete inverse and unchanged previous source")
DERIVATION=dict(complete_previous_wrapper=derive.pin(raw),complete_previous_reader_inverse=prior["DERIVATION"],complete_current_reader_inverse=proof)
scope=dict(__name__="parameter_nan_whole_paired_reader",__file__=str(Path(__file__).resolve()))
exec(compile(source,str(Path(__file__).resolve())+":effective","exec",dont_inherit=True,optimize=0),scope)
source_paths=scope["source_paths"]
paired_readback=scope["paired_readback"]
