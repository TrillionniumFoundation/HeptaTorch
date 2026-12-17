"""Whole3150 admission extended to3152 with all seven paired layers."""
import json
from pathlib import Path
import derive
ROOT_BEFORE=Path(__file__).resolve().parents[2]
PRIOR=ROOT_BEFORE/"tests/current3150_native_v1/binding.py"
raw=PRIOR.read_bytes()
derive.need(derive.pin(raw)=={'bytes': 3334, 'sha256': 'b1c07edffc218ca83ca92a8db1a7e3298e776a093b592e49092584c390a52e14'},"entire original3150 wrapper")
prior=dict(__name__="complete3152_previous_binding",__file__=str(Path(__file__).resolve()))
exec(compile(raw,str(PRIOR),"exec",dont_inherit=True,optimize=0),prior)
previous=prior["_effective"].encode()
derive.need(derive.pin(previous)=={'bytes': 7840, 'sha256': 'b73e49c753c041715eca11c761ea361b835a5fb33e43911980d2e215c6e45198'},"whole original3150 effective source")
edits=json.loads('[["Explicit whole3150 nine-source composition","Explicit whole3152 ten-source composition",1],["SOURCE=\\"c10a6fbb04ea49ed4ad0d7cb3357786ac6fd35b2bba4f55ae0d255d104d7e2b3\\"","SOURCE=\\"281c6a06c73978cab0b4c4bd7c2aebb9495ba66ac76fdeb0337b6ead815152e3\\"",1],["PARENT=\\"3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0\\"","PARENT=\\"c10a6fbb04ea49ed4ad0d7cb3357786ac6fd35b2bba4f55ae0d255d104d7e2b3\\"",1],["tools/current_runtime/current_f64_retained_optimizer_v1/compose.py","tools/current_runtime/current_f64_sgd_empty_v1/compose.py",1],["\\"parent-source\\",\\"parent3146\\"","\\"parent-source\\",\\"parent3147\\",\\"parent3146\\"",1],["heptatorch.current3150.complete-native.source-lock.v1","heptatorch.current3152.complete-native.source-lock.v1",1],["bytes=10302012","bytes=10305105",2],["report[\\"functions\\"]==3150","report[\\"functions\\"]==3152",1],["functions=3150","functions=3152",1],["retained_current_whole3150_composition","empty_current_whole3152_composition",1],["composer.compose(parent_source,PARENT3146,","composer.compose(parent_source,PARENT3147,PARENT3146,",1],["ACTUAL_AGGREGATE=args.aggregate,PARENT3146=args.parent3146","ACTUAL_AGGREGATE=args.aggregate,PARENT3147=args.parent3147,PARENT3146=args.parent3146",1],["explicit-nine-complete-sources","explicit-ten-complete-sources",1],["heptatorch.current3150.complete-native.observed-paired-cold.v1","heptatorch.current3152.complete-native.observed-paired-cold.v1",1],["first[\\"functions\\"]==3150","first[\\"functions\\"]==3152",1],["complete_current3150_paired_cold_admission","complete_current3152_paired_cold_admission",1],["Actual3150 full nine-input composition","Actual3152 full ten-input composition",1]]')
_effective,proof=derive.apply(previous,edits,"whole3150-to3152 complete binding")
derive.need(derive.pin(_effective.encode())=={'bytes': 7876, 'sha256': 'f269153b5e1c783e3160a5af918f3412f7a826d4bcfbbd7622a5382ed7c078c7'} and PRIOR.read_bytes()==raw,"entire previous inverse and unchanged source")
BINDING_DERIVATION=dict(complete_previous_wrapper=derive.pin(raw),complete_previous_binding_inverse=prior["BINDING_DERIVATION"],complete_current_inverse=proof,reference_producer_physical_path_unchanged=True,all_original_numeric_Owner_and_resource_predicates_unchanged=True)
exec(compile(_effective,str(PRIOR)+":complete3152-admission","exec",dont_inherit=True,optimize=0),globals())
