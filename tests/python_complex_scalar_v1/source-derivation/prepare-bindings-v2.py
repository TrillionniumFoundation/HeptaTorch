"""Prepare a complex-scalar client in an isolated candidate directory."""
import ast,difflib,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
B=Path('/tmp/HeptaTorch-functional-selection-publication-v1/proposed/bindings/python/heptatorch')
O=R/'candidate-bindings-v2/bindings/python/heptatorch';O.mkdir(parents=True)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
original={p.name:p.read_bytes() for p in sorted(B.glob('*.py'))};assert len(original)==10
assert pin(original['_tensor.py'])['sha256']=='bcbff095d57f87cc77f77c0a0dbdc85046ac5b2396b80176b1eef4e2e796feef'
assert pin(original['_rankn.py'])['sha256']=='93c851595ce83f030e87833e3d8a300c8e26935599a8b960403c570860b9fdd5'
assert pin(original['__init__.py'])['sha256']=='97c13fa8e0ed6e55cedb0141e947264d0fe5adce26c0757e0752ad183692afab'
out={k:v.decode() for k,v in original.items()};changes=[]
def replace(name,before,after):
 assert out[name].count(before)==1,(name,before)
 out[name]=out[name].replace(before,after,1);changes.append(dict(path=name,before=before,after=after))
replace('_tensor.py','    float64 = 4\n','    float64 = 4\n    complex64 = 7\n    complex128 = 8\n')
replace('_tensor.py','return {0: "f", 1: "?", 2: "q", 4: "d"}[self.value]','return {0: "f", 1: "?", 2: "q", 4: "d", 7: "ff", 8: "dd"}[self.value]')
replace('_tensor.py','    DType.float32, DType.float64, DType.int64, DType.bool\n)\n','    DType.float32, DType.float64, DType.int64, DType.bool\n)\ncomplex64, complex128 = DType.complex64, DType.complex128\n')
replace('_tensor.py','def _pack(values, dtype):\n    if dtype is int64:','''def _pack(values, dtype):
    if dtype in (complex64, complex128):
        # Wire encoding only; the HIA runtime performs Tensor arithmetic.
        pairs = [complex(value) for value in values]
        components = [part for value in pairs for part in (value.real, value.imag)]
        return struct.pack("<" + str(len(components)) + dtype.format[0], *components)
    if dtype is int64:''')
replace('_tensor.py','        values = iter(struct.unpack("<" + str(meta.numel) + meta.dtype.format, raw))\n','''        if meta.dtype in (complex64, complex128):
            values = (complex(*pair) for pair in struct.iter_unpack("<" + meta.dtype.format, raw))
        else:
            values = iter(struct.unpack("<" + str(meta.numel) + meta.dtype.format, raw))
''')
replace('_tensor.py','            return struct.unpack("<" + meta.dtype.format, raw)[0]\n','''            values = struct.unpack("<" + meta.dtype.format, raw)
            return complex(*values) if meta.dtype in (complex64, complex128) else values[0]
''')
replace('_tensor.py','''            if not isinstance(other, numbers.Real):
                return NotImplemented
            dtype = self.dtype
            if dtype not in (float32, float64) and not isinstance(other, numbers.Integral):
                raise TypeError("floating scalar promotion for integral tensors is not exposed")
''','''            if isinstance(other, numbers.Complex) and not isinstance(other, numbers.Real):
                meta = self.metadata()
                if meta.dtype not in (float32, float64) or meta.requires_grad or self._rankn:
                    raise NotImplementedError(
                        "complex scalar arithmetic requires an untracked rank-0..4 F32/F64 Tensor")
                dtype = complex64 if meta.dtype is float32 else complex128
            else:
                if not isinstance(other, numbers.Real):
                    return NotImplemented
                dtype = self.dtype
                if dtype in (complex64, complex128):
                    raise NotImplementedError("complex Tensor scalar arithmetic requires a native backend")
                if dtype not in (float32, float64) and not isinstance(other, numbers.Integral):
                    raise TypeError("floating scalar promotion for integral tensors is not exposed")
''')
replace('_rankn.py','''    if len(shape) <= 4:
        return [legacy(raw, shape, dtype, requires_grad)]
    count = math.prod(shape)
''','''    if len(shape) <= 4:
        return [legacy(raw, shape, dtype, requires_grad)]
    if dtype.value in (7, 8):
        raise NotImplementedError("complex literal tensors require native rank 0..4")
    count = math.prod(shape)
''')
replace('_functional_binary.py','isinstance(other, (Tensor, numbers.Real))','isinstance(other, (Tensor, numbers.Complex))')
replace('_functional_binary.py','other must be a Tensor or real scalar','other must be a Tensor or numeric scalar')
for verb in ('Add a Tensor and a Tensor','Subtract a Tensor','Multiply a Tensor and a Tensor','Divide a Tensor by a Tensor'):
 replace('_functional_binary.py',verb+' or real scalar',verb+' or numeric scalar')
replace('__init__.py','    float32, float64, int64, tensor,\n','    float32, float64, int64, complex64, complex128, tensor,\n')
replace('__init__.py','    "float32", "float64", "int64", "tensor",\n','    "float32", "float64", "int64", "complex64", "complex128", "tensor",\n')
replace('_tensor.py', '    if requires_grad and dtype not in (float32, float64):\n', '    if dtype in (complex64, complex128) and shape:\n        raise NotImplementedError("complex literal construction currently requires a scalar shape")\n    if requires_grad and dtype not in (float32, float64):\n')
replace('_rankn.py', 'complex literal tensors require native rank 0..4', 'complex literal construction currently requires a scalar shape')
rows=[];diffs=[]
for name,source in out.items():
 b=source.encode();ast.parse(b,filename=name);(O/name).write_bytes(b);inverse=source
 for change in reversed([x for x in changes if x['path']==name]):
  assert inverse.count(change['after'])==1;inverse=inverse.replace(change['after'],change['before'],1)
 assert inverse.encode()==original[name]
 rows.append(dict(path=name,before=pin(original[name]),after=pin(b),changed=b!=original[name],complete_inverse=True))
 if b!=original[name]:diffs.extend(difflib.unified_diff(original[name].decode().splitlines(True),source.splitlines(True),fromfile='before/'+name,tofile='after/'+name))
assert {r['path'] for r in rows if r['changed']}=={'_tensor.py','_rankn.py','_functional_binary.py','__init__.py'}
assert (O/'_native.py').read_bytes()==original['_native.py']
def exports(source):
 result=[]
 for node in ast.parse(source).body:
  if isinstance(node,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='__all__' for x in node.targets):result=list(ast.literal_eval(node.value))
  elif isinstance(node,ast.AugAssign) and isinstance(node.target,ast.Name) and node.target.id=='__all__':result.extend(ast.literal_eval(node.value))
 return result
old_exports=exports(original['__init__.py']);new_exports=exports(out['__init__.py'])
assert len(old_exports)==50 and len(new_exports)==52 and set(new_exports)-set(old_exports)=={'complex64','complex128'} and set(old_exports).issubset(new_exports)
report=dict(status='PREPARED_CANDIDATE_NOT_NATIVE_TESTED',basis_main='c1551155b386afc5aa87f97282b3efda35f5a1b8',files=rows,changes=changes,old_exports=old_exports,new_exports=new_exports,all_old_exports_preserved=True,transport_unchanged=True,dtype_codes={'complex64':7,'complex128':8},metadata_opcodes=[13,96],values_opcode=98,construction_opcode=97,public_complex_data_inference_enabled=False,complex_AD_enabled=False,complex_rankN_enabled=False,native_executed=False,live_sources_changed=False)
(R/'candidate-bindings-v2/source-changes.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
(R/'candidate-bindings-v2/bindings.diff').write_text(''.join(diffs))
print(json.dumps({k:v for k,v in report.items() if k not in ('changes','old_exports','new_exports')},sort_keys=True))
