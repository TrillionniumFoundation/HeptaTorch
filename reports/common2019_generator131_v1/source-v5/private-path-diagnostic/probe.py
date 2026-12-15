import hashlib,json,pathlib,sys,types
root=pathlib.Path('/home/qian-qi/heptatorch-1b03-generator131-current2019-src-v4')
prefix=pathlib.Path('/data/heptatorch-1b03-original35/private-v2')
before=list(sys.path)
def load(path,name,pin):
 raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==pin
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__)
 return m
a=load(root/'qualifier2019-v1/admission.py','generator131_diagnostic_admission',json.loads((root/'qualifier2019-v1/package-manifest.json').read_bytes())['files']['admission.py']['sha256'])
b=load(root/'repository/tests/common2019_generator131_v1/binding.py','generator131_diagnostic_binding','21ce8bd3d6e199b5cccea496cf2795bef54928c6ab433db02dd1f9bc5ba63a9c')
args=types.SimpleNamespace(repository=root/'repository',stack_build=pathlib.Path('/data/heptatorch-1b03-generator131-toolchain-v1/abi32-cold-a-v1'),tool_build=root/'abi32-pair',expected_tool_build_sha256='265f528c6d3aee910817565097887aaedd036ac5a44f5add84581e47cd170d80')
inputs=a.Inputs();b.bind_tools(args,inputs);after_tools=list(sys.path)
import torch
after_torch=list(sys.path)
import numpy
after_numpy=list(sys.path)
assert all(inputs.unchanged().values())
print(json.dumps(dict(schema='heptatorch.generator131.private-import-path-diagnostic.v1',before=before,after_tools=after_tools,after_torch=after_torch,after_numpy=after_numpy,all_paths_private={n:all(pathlib.Path(p).resolve().is_relative_to(prefix) for p in rows) for n,rows in [('before',before),('after_tools',after_tools),('after_torch',after_torch),('after_numpy',after_numpy)]},torch_file=torch.__file__,numpy_file=numpy.__file__,native_executed=False,numeric_cases_executed=False),sort_keys=True))
