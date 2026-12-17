from pathlib import Path
import hashlib, importlib.util, json, resource
resource.setrlimit(resource.RLIMIT_AS, (256*1024*1024, 256*1024*1024))
resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
base=Path("/tmp/HeptaTorch-unified3061-build-adapter-v1")
root=base/"repository"
package=root/"tools/current_runtime/typed_training_f64_saved_fix_v1"
spec=importlib.util.spec_from_file_location("unified3061_fixed_builder_metadata", package/"build.py")
builder=importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)
effective,proof=builder.derive(root,base/"parent-package3056")
compile(effective, "actual-derived-image16-driver", "exec", dont_inherit=True, optimize=0)
assert proof["complete_parent_effective_file_inverse"] and proof["complete_original_file_inverse"]
derivation=json.dumps(proof,sort_keys=True,indent=2)+chr(10)
(package/"build-derivation.json").write_text(derivation)
def pin(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
lock=dict(schema="heptatorch.f64-saved-unified3061.source-lock.v1",
 parent=dict(bytes=9998305,sha256="7103ec39d86ad66a9ec271491e272d0b25b9dfdbdd4cfee385a4a546aaeb5397"),
 donor=dict(bytes=9219023,sha256="768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b"),
 source=dict(bytes=10020515,sha256="c141ca5a04e48b3e8cafdaefbb32b7dca699d319b05fa136c5f4ba4161f53393"),
 functions=3061,
 files={name:pin((package/name).read_bytes()) for name in
 ("graft.py","inputs-lock.json","compose.py","build.py","build-derivation.json")},
 native_execution_or_numerical_qualification_claimed=False,
 original_parent_source_gate=dict(bytes=821718,sha256="3215526a8d48f3319c63f011ac769b790bd01e10a6bcbee61fb7c05cd88490a1",
 observed_by="original source producer; new complete wrapper is not claimed executed by this lock"))
(package/"source-lock.json").write_text(json.dumps(lock,sort_keys=True,indent=2)+chr(10))
print(json.dumps(dict(status="PASS_COMPLETE_DRIVER_DERIVATION_ONLY",derivation=pin(derivation.encode()),
 effective=pin(effective),files={name:pin((package/name).read_bytes()) for name in
 ("build.py","compose.py","build-derivation.json","source-lock.json")}),sort_keys=True))
