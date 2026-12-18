import gzip,hashlib,json,subprocess,sys,time,importlib.util
from pathlib import Path
PACKAGE=Path("/tmp/HeptaTorch-public-float-cumsum3604-source-v1/repository/tools/current_runtime/public_float_cumsum_v1")
PARENT=Path("/run/heptatorch-adagrad3595-v2/basis/aggregate.hepta")
ROOT=Path("/tmp/HeptaTorch-public-float-cumsum3604-Primary-source-v1")
ROOT.mkdir(parents=True,exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
before=PARENT.read_bytes();assert pin(before)==dict(bytes=11610531,sha256="44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15")
argv=[sys.executable,"-I","-S","-B",str(PACKAGE/"compose.py"),"--parent",str(PARENT),"--output",str(ROOT/"source")]
start=time.monotonic();p=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1200)
(ROOT/"stdout.bin").write_bytes(p.stdout);(ROOT/"stderr.bin").write_bytes(p.stderr)
report=dict(argv=argv,exit_code=p.returncode,elapsed_seconds=time.monotonic()-start,stdout=pin(p.stdout),stderr=pin(p.stderr),original_parent=pin(before),parent_unchanged=PARENT.read_bytes()==before,native_executed=False,Torch_executed=False)
(ROOT/"process.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True));print(p.stdout.decode(),end="");print(p.stderr.decode(),file=sys.stderr,end="")
if p.returncode==0:
 spec=importlib.util.spec_from_file_location("cumsum_compose",PACKAGE/"compose.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 C=m.module("basis-call-checker.py");f=C.functions(before.decode())
 names=["rankn_command","rankn_write_query","rankn_create_from_wire","rankn_arg_reduce_read","rankn_lookup","rankn_created_result","u1524_rankn_i64_cumsum_command"]
 assert all(n in f for n in names)
 (ROOT/"original-public-protocol-functions.json").write_text(json.dumps(dict(parent=pin(before),functions={n:dict(pin(f[n].encode()),body=f[n]) for n in names}),sort_keys=True,indent=2)+"\n")
 raw=(ROOT/"source/source-admission.json").read_bytes()
 (ROOT/"source-admission.json.gz").write_bytes(gzip.compress(raw,mtime=0))
raise SystemExit(p.returncode)
