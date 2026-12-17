"""Whole original3147 admission and all six paired-build layers."""
import json
from pathlib import Path
import derive
ROOT_BEFORE=Path(__file__).resolve().parents[2]
PRIOR=ROOT_BEFORE/"tests/current_f64_sgd3147_saved_v1/binding.py"
raw=PRIOR.read_bytes()
derive.need(derive.pin(raw)=={'bytes': 3420, 'sha256': '5b5ee0005ab6d3f08f4b67cdf2a2e37c22db9b218fcd05d12cdc903222265bca'},"entire frozen previous wrapper")
prior=dict(__name__="shared3150_complete_previous_binding",__file__=str(Path(__file__).resolve()))
exec(compile(raw,str(PRIOR),"exec",dont_inherit=True,optimize=0),prior)
previous=prior["_effective"].encode()
derive.need(derive.pin(previous)=={'bytes': 7782, 'sha256': '307eeba7213789c302dfd9d165921336b53821eab8d8ba47f83ca71fe513f451'},"entire previous effective source")
edits=json.loads('[["Explicit whole3147 eight-source composition","Explicit whole3150 nine-source composition",1],["SOURCE=\\"3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0\\"","SOURCE=\\"c10a6fbb04ea49ed4ad0d7cb3357786ac6fd35b2bba4f55ae0d255d104d7e2b3\\"",1],["PARENT=\\"f0b408a350fcf899dcc474a2efed52e7d9ea14a8da0a68d79b59b05d2ecb7824\\"","PARENT=\\"3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0\\"",1],["tools/current_runtime/current_f64_sgd_nan_v1/compose.py","tools/current_runtime/current_f64_retained_optimizer_v1/compose.py",1],["\\"parent-source\\",\\"parent3143\\"","\\"parent-source\\",\\"parent3146\\",\\"parent3143\\"",1],["heptatorch.current3147.complete-sgd-saved.source-lock.v1","heptatorch.current3150.complete-native.source-lock.v1",1],["bytes=10297811","bytes=10302012",2],["report[\\"functions\\"]==3147","report[\\"functions\\"]==3150",1],["functions=3147","functions=3150",1],["nan_current_whole3147_composition","retained_current_whole3150_composition",1],["composer.compose(parent_source,PARENT3143,PARENT3131,PARENT3125,CHAIN_PARENT,SAVED_DONOR,SEED_PARENT,BASE3112)","composer.compose(parent_source,PARENT3146,PARENT3143,PARENT3131,PARENT3125,CHAIN_PARENT,SAVED_DONOR,SEED_PARENT,BASE3112)",1],["ACTUAL_AGGREGATE=args.aggregate,PARENT3143=args.parent3143","ACTUAL_AGGREGATE=args.aggregate,PARENT3146=args.parent3146,PARENT3143=args.parent3143",1],["explicit-eight-complete-sources","explicit-nine-complete-sources",1],["heptatorch.current3147.complete-sgd-saved.observed-paired-cold.v1","heptatorch.current3150.complete-native.observed-paired-cold.v1",1],["first[\\"functions\\"]==3147","first[\\"functions\\"]==3150",1],["complete_current3147_paired_cold_admission","complete_current3150_paired_cold_admission",1],["Actual3147 full eight-input composition","Actual3150 full nine-input composition",1]]')
_effective,proof=derive.apply(previous,edits,"whole3147-to3150 shared binding")
derive.need(derive.pin(_effective.encode())=={'bytes': 7840, 'sha256': 'b73e49c753c041715eca11c761ea361b835a5fb33e43911980d2e215c6e45198'} and PRIOR.read_bytes()==raw,"complete inverse and unchanged previous source")
BINDING_DERIVATION=dict(complete_previous_wrapper=derive.pin(raw),complete_previous_binding_inverse=prior["BINDING_DERIVATION"],complete_current_inverse=proof,reference_producer_physical_path_unchanged=True,all_original_numeric_Owner_and_resource_predicates_unchanged=True)
exec(compile(_effective,str(PRIOR)+":complete3150-admission","exec",dont_inherit=True,optimize=0),globals())
