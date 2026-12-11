"""Freeze the final qualifier only after the actual native component is known."""
import argparse,ast,base64,hashlib,importlib.util,json,lzma,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def data(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def module(name):
 p=HERE/(name+'.py');spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);exec(compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def run(args):
 assert not(HERE/'input-contract.json').exists(),'frozen qualifier input contract already exists'
 reference=json.loads((HERE/'reference-input-contract.json').read_bytes())
 for name,digest in reference['local_inputs'].items():assert sha((HERE/name).read_bytes())==digest,name
 basis=json.loads(args.component_basis.read_bytes())
 assert set(basis)=={'directory','project_sha256','contract_sha256','source_sha256'}
 relative=Path(basis['directory']);assert not relative.is_absolute()and relative.parts[:2]==('tools','current_runtime')and'..'not in relative.parts
 assert all(re.fullmatch('[0-9a-f]{64}',basis[k])and basis[k]!='0'*64 for k in('project_sha256','contract_sha256','source_sha256'))
 cases=module('cases');controls=module('reference_controls');rows=module('source_rows');frozen=module('frozen_reference')
 rows.verify_rows(cases.cases(),cases.rejection_cases(),controls.specifications(),cases,reference)
 tree=ast.parse((HERE/'seal_candidate.py').read_bytes());required=ast.literal_eval(next(n.value for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='REQUIRED'for t in n.targets)))
 required.discard('input-contract.json');assert required and all((HERE/n).is_file()and not(HERE/n).is_symlink()for n in required)
 for name in required:
  if name.endswith('.py'):compile((HERE/name).read_bytes(),str(HERE/name),'exec',dont_inherit=True,optimize=0)
 inputs={name:sha((HERE/name).read_bytes())for name in sorted(required)}
 contract=dict(schema='heptatorch.rrelu-f32.premeasurement-inputs.v1',local_inputs=inputs,shared_sources=reference['shared_sources'],cases_sha256=reference['cases_sha256'],rejections_sha256=reference['rejections_sha256'],lifecycle_specifications_sha256=reference['lifecycle_specifications_sha256'],matrix=reference['matrix'],native_component_basis=basis,frozen_reference=dict(original_files=frozen.ORIGINAL_FILES,complete_files=frozen.COMPLETE_FILES),original_reference_input_contract_sha256=sha((HERE/'reference-input-contract.json').read_bytes()),native_executed=False,native_qualification=False,source_matrix_measured_on_native=False)
 payload=data(contract)
 with(HERE/'input-contract.json').open('xb')as stream:stream.write(payload)
 names=sorted(required|{'input-contract.json'})
 files=[dict(path=name,sha256=sha((HERE/name).read_bytes()),bytes=(HERE/name).stat().st_size,base64=base64.b64encode((HERE/name).read_bytes()).decode())for name in names]
 archive=lzma.compress(data(dict(schema='heptatorch.rrelu-qualification-upload.v1',files=files)),preset=6)
 (HERE/'qualification-upload-v1.json.xz').write_bytes(archive)
 result=dict(files=len(files),archive_bytes=len(archive),archive_sha256=sha(archive),input_contract_sha256=sha(payload),native_component_basis=basis,paths=names,source_only=True,native_execution=False)
 (HERE/'qualification-upload-metadata-v1.json').write_bytes(data(result));print(json.dumps(result,sort_keys=True))
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--component-basis',type=Path,required=True);run(parser.parse_args())
