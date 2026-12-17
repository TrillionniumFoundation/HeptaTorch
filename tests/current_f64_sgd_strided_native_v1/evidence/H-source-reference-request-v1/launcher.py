import hashlib,pathlib,runpy,sys,urllib.request
p=pathlib.Path("/tmp/HeptaTorch-current3151-strided56-native-bootstrap-v1.py")
u="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/a366bd7e00f45c22f11f2529487e7a84ed16ac34/tests/current_f64_sgd_strided_native_v1/evidence/H-source-reference-request-v1/bootstrap.py"
with urllib.request.urlopen(u,timeout=45) as response:raw=response.read(64953)
assert len(raw)==64952 and hashlib.sha256(raw).hexdigest()=="934de808d8e221d32a9c80be78c80628f179d70e43596108023c7013c00f3637"
with p.open("xb") as stream:stream.write(raw)
assert p.read_bytes()==raw
runpy.run_path(str(p),run_name="__main__")
