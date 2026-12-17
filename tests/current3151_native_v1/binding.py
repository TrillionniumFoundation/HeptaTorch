"""Whole original3150 admission and all seven paired-build layers."""
import json
from pathlib import Path
import derive
ROOT_BEFORE=Path(__file__).resolve().parents[2]
PRIOR=ROOT_BEFORE/"tests/current3150_native_v1/binding.py"
raw=PRIOR.read_bytes()
derive.need(derive.pin(raw)=={'bytes': 3334, 'sha256': 'b1c07edffc218ca83ca92a8db1a7e3298e776a093b592e49092584c390a52e14'},"entire frozen previous wrapper")
prior=dict(__name__="shared3151_complete_previous_binding",__file__=str(Path(__file__).resolve()))
exec(compile(raw,str(PRIOR),"exec",dont_inherit=True,optimize=0),prior)
previous=prior["_effective"].encode()
derive.need(derive.pin(previous)=={'bytes': 7840, 'sha256': 'b73e49c753c041715eca11c761ea361b835a5fb33e43911980d2e215c6e45198'},"entire previous effective source")
edits=json.loads('[["Explicit whole3150 nine-source composition","Explicit whole3151 ten-source composition",1],["SOURCE=\\"c10a6fbb04ea49ed4ad0d7cb3357786ac6fd35b2bba4f55ae0d255d104d7e2b3\\"","SOURCE=\\"3093c9717719a0eca3552d2f087e12e606030e7fad6613fd6b2140d2a3548b00\\"",1],["PARENT=\\"3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0\\"","PARENT=\\"c10a6fbb04ea49ed4ad0d7cb3357786ac6fd35b2bba4f55ae0d255d104d7e2b3\\"",1],["tools/current_runtime/current_f64_retained_optimizer_v1/compose.py","tools/current_runtime/current_f64_sgd_strided_v1/compose.py",1],["\\"parent-source\\",\\"parent3146\\"","\\"parent-source\\",\\"parent3147\\",\\"parent3146\\"",1],["heptatorch.current3150.complete-native.source-lock.v1","heptatorch.current3151.complete-native.source-lock.v1",1],["bytes=10302012","bytes=10302617",2],["report[\\"functions\\"]==3150","report[\\"functions\\"]==3151",1],["functions=3150","functions=3151",1],["retained_current_whole3150_composition","strided_current_whole3151_composition",1],["composer.compose(parent_source,PARENT3146,PARENT3143,PARENT3131,PARENT3125,CHAIN_PARENT,SAVED_DONOR,SEED_PARENT,BASE3112)","composer.compose(parent_source,PARENT3147,PARENT3146,PARENT3143,PARENT3131,PARENT3125,CHAIN_PARENT,SAVED_DONOR,SEED_PARENT,BASE3112)",1],["ACTUAL_AGGREGATE=args.aggregate,PARENT3146=args.parent3146","ACTUAL_AGGREGATE=args.aggregate,PARENT3147=args.parent3147,PARENT3146=args.parent3146",1],["explicit-nine-complete-sources","explicit-ten-complete-sources",1],["heptatorch.current3150.complete-native.observed-paired-cold.v1","heptatorch.current3151.complete-native.observed-paired-cold.v1",1],["first[\\"functions\\"]==3150","first[\\"functions\\"]==3151",1],["complete_current3150_paired_cold_admission","complete_current3151_paired_cold_admission",1],["Actual3150 full nine-input composition","Actual3151 full ten-input composition",1]]')
_effective,proof=derive.apply(previous,edits,"whole3150-to3151 shared binding")
derive.need(derive.pin(_effective.encode())=={'bytes': 7880, 'sha256': '19bdcb30b32653e990a026e63b416a8a5120df4f2ccc381cb4a2a93c72e301ab'} and PRIOR.read_bytes()==raw,"complete inverse and unchanged previous source")
BINDING_DERIVATION=dict(complete_previous_wrapper=derive.pin(raw),complete_previous_binding_inverse=prior["BINDING_DERIVATION"],complete_current_inverse=proof,reference_producer_physical_path_unchanged=True,all_original_numeric_Owner_and_resource_predicates_unchanged=True)
exec(compile(_effective,str(PRIOR)+":complete3151-admission","exec",dont_inherit=True,optimize=0),globals())
