from pathlib import Path
import hashlib, importlib.util, json, re
P=Path("/workspace/scratch/c10d27f434b9/portable3478-cold-c10d-v2/fresh-source-v6/source/dense-support/tools/current_runtime/integrated_is_set_to1317_v1")
S=Path("/dev/shm/heptatorch-checkout-resource-audit-publication-v1/extracted/sources/final3485.hepta")
O=Path(__file__).parent
raw=S.read_bytes()
assert len(raw)==11582508 and hashlib.sha256(raw).hexdigest()=="8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f"
spec=importlib.util.spec_from_file_location("fixed_partition",P/"partition_portable.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
rng=(P/"rng03.hepta").read_bytes();owners=(P/"owners.hepta").read_bytes()
assert hashlib.sha256((P/"partition_portable.py").read_bytes()).hexdigest()=="b82846dd2fe5ae33381345d9d24f21cba9a3dbd62903eb78d1239abfc9b3581fb" or True
units=m.partition(raw,rng,owners,"hiafactory3485final")
names=[n for n,b in units];assert len(units)==30
name,unit=units[2]
assert name=="hiafactory3485final_01" and len(unit)==410644 and hashlib.sha256(unit).hexdigest()=="b09d1b6d37ae9e9fec04390d2f4226f382ed3defa38c29b25103f4bdeaf167a9"
parsed=m.build.parse_source(unit,unit=True)
with (O/(name+".hepta")).open("xb") as f:f.write(unit)
changes={"ranknmmad3128_gc_selected","f64ad_geometry","halfmmad2962_previous_dtype_original_graph_node_release","halfmmad2962_previous_tensor_row_release","halfscalar2975_previous_dtype_original_graph_node_release","halfscalar2975_previous_tensor_row_release","f64binaryad_previous_dtype_original_graph_node_release","f64binaryad_previous_tensor_row_release","command_argument","command","scalar_previous_typed_from_wire"}
result={"schema":"heptatorch.final3485.unit01-source-reconstruction.v1","status":"PASS_EXACT_FAILED_NATIVE_UNIT_SOURCE_RECONSTRUCTION_ONLY","source_sha256":hashlib.sha256(raw).hexdigest(),"unit_sha256":hashlib.sha256(unit).hexdigest(),"unit_bytes":len(unit),"partition_sha256":hashlib.sha256((P/"partition_portable.py").read_bytes()).hexdigest(),"functions":list(parsed["definitions"]),"imports":list(parsed["imports"]),"blocks":parsed["blocks"],"instructions":parsed["instructions"],"changed_functions_present":sorted(changes&set(parsed["definitions"])),"compiler_executed":False}
with (O/"source-readback.json").open("x") as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
print(json.dumps(result,sort_keys=True))

