python3 -I -S -B - <<'PY'
import importlib.util,json,hashlib
from pathlib import Path
p=Path('/workspace/scratch/26f138161a0c/HeptaTorch-native-branch24-cloud-v12-v1/source/native.py');spec=importlib.util.spec_from_file_location('branch24_cloud_v12_setup_actual',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
C,basis,wire,observer,recipes,inputs=m.setup('25b76f97f4836d6917480449d639e0e3dd1a57f76025956b455a83d47de7cc31')
elf,build=m.full_build(C,Path('/workspace/scratch/26f138161a0c/HeptaTorch-r42-clone-view/native2774-paired-v3'))
print(json.dumps(dict(status='PASS_COMPLETE_SOURCE_AND_OWNER_IMPORT_AND_FULL_PAIRED_BUILD_ADMISSION_ONLY',source_inputs=len(inputs),build_inputs=len(build['files']),effective_chain=dict(bytes=len(observer.chain.source.encode()),sha256=hashlib.sha256(observer.chain.source.encode()).hexdigest()),effective_typed=dict(bytes=len(observer.source.encode()),sha256=hashlib.sha256(observer.source.encode()).hexdigest()),native=str(elf),source_sha256=m.SOURCE,native_sha256=m.NATIVE,native_tensor_executed=False,torch_executed=False),sort_keys=True))
PY