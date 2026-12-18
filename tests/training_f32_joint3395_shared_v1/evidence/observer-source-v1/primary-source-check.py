import ast,hashlib,importlib.util,json,sys
from pathlib import Path
p=Path("/run/HeptaTorch-training-f32-joint3395-shared-source-v1/repository/tests/training_f32_joint3395_shared_v1")
sys.path.insert(0,str(p))
import observe,admission
before=observe.sources("2d3e7ac8e71f3286894ebba51f6349841d603ae32bbd3437c117dab13cad8c8a")
for f in p.glob('*.py'):compile(f.read_bytes(),str(f),'exec',dont_inherit=True,optimize=0)
a=admission.validate_inverse()
r=dict(status='PASS_COMPLETE_OBSERVER_SOURCE_AND_EVERY_ORIGINAL_INVERSE',files=len(before),inputs=before,admission_inverse_files=a,new_physical_cold_admission_executed=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
with (p/'primary-source-check.json').open('x') as f:f.write(json.dumps(r,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=r['status'],files=len(before),admission_inverse_files=len(a))))

