"""Whole original3147 admission and all six paired-build layers."""
import json
from pathlib import Path
import derive
ROOT_BEFORE=Path(__file__).resolve().parents[2]
PRIOR=ROOT_BEFORE/"tests/current_f64_sgd3147_saved_v1/paired_readback.py"
raw=PRIOR.read_bytes()
derive.need(derive.pin(raw)=={'bytes': 3573, 'sha256': '5c0398a1f8bf9bda90bb8ce2446de2491f4373fde2de92600725c4124c8a5a9a'},"entire frozen previous wrapper")
prior=dict(__name__="shared3150_complete_previous_paired_readback",__file__=str(Path(__file__).resolve()))
exec(compile(raw,str(PRIOR),"exec",dont_inherit=True,optimize=0),prior)
previous=prior["source"].encode()
derive.need(derive.pin(previous)=={'bytes': 15950, 'sha256': 'efd7ab3fd76f24a3c175936d696b07d9e268edd2acc147b2c67f241c9de0ef18'},"entire previous effective source")
edits=json.loads('[["\\"tools/current_runtime/current_f64_sgd_nan_v1/","\\"tools/current_runtime/current_f64_retained_optimizer_v1/",3],["3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0","c10a6fbb04ea49ed4ad0d7cb3357786ac6fd35b2bba4f55ae0d255d104d7e2b3",2],["f0b408a350fcf899dcc474a2efed52e7d9ea14a8da0a68d79b59b05d2ecb7824","3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0",2],["\\"parent3143\\", \\"parent3131\\"","\\"parent3146\\", \\"parent3143\\", \\"parent3131\\"",1],["args.seed_parent, args.parent3143, args.parent3131","args.seed_parent, args.parent3146, args.parent3143, args.parent3131",1],["    zero = json.loads(binding.read(folder / \\"basis3146-inverse.json\\"))\\n    proof = json.loads(binding.read(folder / \\"paired-build-inverse.json\\"))","    zero = json.loads(binding.read(folder / \\"basis3146-inverse.json\\"))\\n    nan = json.loads(binding.read(folder / \\"basis3147-inverse.json\\"))\\n    proof = json.loads(binding.read(folder / \\"paired-build-inverse.json\\"))",1],["        (proof, \\"basis-paired3146.py\\", \\"paired-build-derived.py\\")):","        (nan, \\"basis-paired3146.py\\", \\"basis-paired3147.py\\"),\\n        (proof, \\"basis-paired3147.py\\", \\"paired-build-derived.py\\")):",1],["entire2806-to3125-to3131-to3143-to3146-to3147 paired builder bytes","entire2806-to3125-to3131-to3143-to3146-to3147-to3150 paired builder bytes",1],["complete3146_to3147=proof)","complete3146_to3147=nan, complete3147_to3150=proof)",1],["heptatorch.current-f64-sgd-nan3147.paired-build.v1","heptatorch.current-f64-retained-optimizer3150.paired-build.v1",1],["PASS_CURRENT_F64_SGD_NAN3147_PAIRED_COLD_BUILD_ONLY","PASS_CURRENT_F64_RETAINED_OPTIMIZER3150_PAIRED_COLD_BUILD_ONLY",1],["report[\\"functions\\"] == 3147","report[\\"functions\\"] == 3150",1],["heptatorch.current3147.sgd-saved.complete-paired-cold-readback.v1","heptatorch.current3150.complete-native.complete-paired-cold-readback.v1",1]]')
source,proof=derive.apply(previous,edits,"whole3147-to3150 shared paired_readback")
derive.need(derive.pin(source.encode())=={'bytes': 16205, 'sha256': '326f92487ca7e67b395dd329bedccaad5bbcc19a4977f3ee477d55b7a2ebc5ff'} and PRIOR.read_bytes()==raw,"complete inverse and unchanged previous source")
DERIVATION=dict(complete_previous_wrapper=derive.pin(raw),complete_previous_reader_inverse=prior["DERIVATION"],complete_current_reader_inverse=proof)
scope=dict(__name__="shared3150_whole_paired_reader",__file__=str(Path(__file__).resolve()))
exec(compile(source,str(Path(__file__).resolve())+":effective","exec",dont_inherit=True,optimize=0),scope)
source_paths=scope["source_paths"]
paired_readback=scope["paired_readback"]
