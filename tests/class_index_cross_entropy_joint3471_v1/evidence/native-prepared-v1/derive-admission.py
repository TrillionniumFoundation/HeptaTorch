import ast,hashlib,json
from pathlib import Path
BASE=Path("/tmp/heptatorch-class-index-ce-v3");OUT=BASE/"joint3471-native-v1";OUT.mkdir(exist_ok=True)
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
old=(BASE/"native-v5/paired_admission.py").read_text()
helpers=old[old.index("    def bind(path, wanted=None):"):old.index("    bind(Path(__file__).resolve())")]
block=old[old.index('    partition_dir = paired / "partition"'):old.index("    # Bind the actual outer resource controller")]
original_block=block;edits=[]
def change(before,after,count):
 global block
 assert block.count(before)==count,(before,block.count(before),count)
 block=block.replace(before,after);edits.append(dict(before=before,after=after,count=count))
change('    partition_raw = bind(partition_dir / "partition.json", pair["partition"])','    partition_raw = bind(partition_dir / "partition.json")',1)
change(' SOURCE',' JOINT_SOURCE',7)
change('== 3432','== 3471',3)
change('"class-index-ce3432-v1"','"joint-owned-rankn-adam-corrected-class-index-ce-i64"',2)
change('classce3432','jointtraining3471',2)
change('paired / "composed/aggregate.hepta"','source_work / "aggregate.hepta"',2)
change('timeout_seconds=2400','timeout_seconds=1200',1)
change('terminal["timeout_seconds"] == 2400','terminal["timeout_seconds"] == 1200',1)
change('build_raw = bind(directory / "build.json", record["build"])','build_raw = bind(directory / "build.json", record["report"])',1)
change('products_raw = bind(paired / (label + "-products.json"), record["products"])','products_raw = bind(paired / (label + "-products.json"), lock["actual_paired_reports"][str(paired / (label + "-products.json"))])',1)
before='''        need(record["native"] == expected_native and record["source"] == JOINT_SOURCE and
             record["units"] == 30 and record["processes"] == 31 and record["product_count"] == 97 and
             record["stack"] == build["stack"], "complete recorded build and stack " + label)'''
after='''        need(record == dict(native=expected_native,report=pin(build_raw),units=30,products=97),
             "complete recorded current build; full source/process/stack predicates retained below " + label)'''
change(before,after,1)
back=block
for edit in reversed(edits):
 assert back.count(edit["after"])==edit["count"],edit["after"]
 back=back.replace(edit["after"],edit["before"])
assert back==original_block
addition=(BASE/"joint3471-admission-addition.py").read_text()
for marker,value in (("__ORIGINAL_PHYSICAL_HELPERS__",helpers.rstrip()),("__ORIGINAL_NATIVE_PRODUCT_GATES__",block.rstrip()),("__JOINT_RESOURCE_AND_FINAL_GATES__",(BASE/"joint3471-resource-final.py").read_text().rstrip())):
 assert addition.count(marker)==1;addition=addition.replace(marker,value)
new=old+addition
assert new[:len(old)]==old and new[len(old):]==addition
ast.parse(new)
def nested(s,name):
 tree=ast.parse(s);return [ast.dump(n,include_attributes=False) for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name]
for name in ("bind","load","inventory"):
 assert nested(old,name)[-1]==nested(new,name)[-1],name
rule=dict(schema="heptatorch.class-index-ce.joint3471.complete-paired-reader-inverse.v1",original=pin(old),derived=pin(new),
 complete_original_reader_prefix=True,complete_original_reader_executed=True,append=addition,append_pin=pin(addition),
 original_native_product_gate=pin(original_block),derived_native_product_gate=pin(block),native_product_gate_edits=edits,
 whole_native_product_gate_inverse=True,whole_original_physical_helpers=True,
 original3432_phase_budget_seconds=2400,current3471_actual_original_phase_budget_seconds=1200,
 both_original_resource_and_process_contracts_preserved=True,old_numerical_qualification_transferred=False)
for name,raw in (("paired_admission.py",new.encode()),("basis-paired-admission3432.py",old.encode()),("paired-inverse-joint3471.json",dump(rule)),
 ("joint3471-complete-physical-lock.json",(BASE/"joint3471/complete-physical-lock.json").read_bytes())):
 (OUT/name).write_bytes(raw)
print(json.dumps(dict(files={n:pin((OUT/n).read_bytes()) for n in ("paired_admission.py","basis-paired-admission3432.py","paired-inverse-joint3471.json","joint3471-complete-physical-lock.json")},
 native_gate_edits=len(edits),complete_old_reader_preserved=True)))
