"""Both entire cold trees through all five unchanged paired-build inverses."""
import json
from pathlib import Path
import derive
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PRIOR=ROOT/"tests/current_f64_zero3146_sgd_saved_v1/paired_readback.py"
raw=PRIOR.read_bytes()
derive.need(derive.pin(raw)=={"bytes":3415,"sha256":"54a0916c0bb3b7e198709a30f7a8de2d9d22273198b3e35974a669a922137041"},"entire frozen3146 paired wrapper")
prior=dict(__name__="current3147_complete_previous_pair",__file__=str(Path(__file__).resolve()))
exec(compile(raw,str(PRIOR),"exec",dont_inherit=True,optimize=0),prior)
previous=prior["source"].encode()
derive.need(derive.pin(previous)=={"bytes":15753,"sha256":"30872518c7cf2b3c7fe67aeb2bd6f5f580e0f94a9b4bfb0ec1d4eeee900ddf7f"},"whole previous3146 effective paired reader")
edits=json.loads("[[\"\\\"tools/current_runtime/current_f64_zero_grad_v1/\",\"\\\"tools/current_runtime/current_f64_sgd_nan_v1/\",3],[\"f0b408a350fcf899dcc474a2efed52e7d9ea14a8da0a68d79b59b05d2ecb7824\",\"3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0\",2],[\"7c14a4703005a6500274744403f32a5b0a1ce976d3c7f9c92f2324477d842e6c\",\"f0b408a350fcf899dcc474a2efed52e7d9ea14a8da0a68d79b59b05d2ecb7824\",2],[\"\\\"parent3131\\\", \\\"parent3125\\\", \\\"chain-parent\\\"\",\"\\\"parent3143\\\", \\\"parent3131\\\", \\\"parent3125\\\", \\\"chain-parent\\\"\",1],[\"args.seed_parent, args.parent3131, args.parent3125\",\"args.seed_parent, args.parent3143, args.parent3131, args.parent3125\",1],[\"    latest = json.loads(binding.read(folder / \\\"basis3143-inverse.json\\\"))\\n    proof = json.loads(binding.read(folder / \\\"paired-build-inverse.json\\\"))\",\"    latest = json.loads(binding.read(folder / \\\"basis3143-inverse.json\\\"))\\n    zero = json.loads(binding.read(folder / \\\"basis3146-inverse.json\\\"))\\n    proof = json.loads(binding.read(folder / \\\"paired-build-inverse.json\\\"))\",1],[\"        (proof, \\\"basis-paired3143.py\\\", \\\"paired-build-derived.py\\\")):\",\"        (zero, \\\"basis-paired3143.py\\\", \\\"basis-paired3146.py\\\"),\\n        (proof, \\\"basis-paired3146.py\\\", \\\"paired-build-derived.py\\\")):\",1],[\"entire2806-to3125-to3131-to3143-to3146 paired builder bytes\",\"entire2806-to3125-to3131-to3143-to3146-to3147 paired builder bytes\",1],[\"complete3143_to3146=proof)\",\"complete3143_to3146=zero, complete3146_to3147=proof)\",1],[\"heptatorch.current-f64-zero3146.paired-build.v1\",\"heptatorch.current-f64-sgd-nan3147.paired-build.v1\",1],[\"PASS_CURRENT_F64_ZERO3146_PAIRED_COLD_BUILD_ONLY\",\"PASS_CURRENT_F64_SGD_NAN3147_PAIRED_COLD_BUILD_ONLY\",1],[\"report[\\\"functions\\\"] == 3146\",\"report[\\\"functions\\\"] == 3147\",1],[\"heptatorch.current3146.sgd-saved.complete-paired-cold-readback.v1\",\"heptatorch.current3147.sgd-saved.complete-paired-cold-readback.v1\",1]]")
source,proof=derive.apply(previous,edits,"whole3146-to3147 pair readback")
derive.need(derive.pin(source.encode())=={"bytes":15950,"sha256":"efd7ab3fd76f24a3c175936d696b07d9e268edd2acc147b2c67f241c9de0ef18"} and PRIOR.read_bytes()==raw,"complete current inverse and unchanged original")
DERIVATION=dict(complete_previous_wrapper=derive.pin(raw),complete_previous_reader_inverse=prior["DERIVATION"],complete_current_reader_inverse=proof)
scope=dict(__name__="current3147_whole_paired_reader",__file__=str(Path(__file__).resolve()))
exec(compile(source,str(HERE/"effective-paired-readback.py"),"exec",dont_inherit=True,optimize=0),scope)
source_paths=scope["source_paths"]
paired_readback=scope["paired_readback"]
