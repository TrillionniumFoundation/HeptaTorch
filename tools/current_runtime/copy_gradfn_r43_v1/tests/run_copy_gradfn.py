"""Compare native CopyBackwards names and identities with the locked real Torch installation."""
import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
p=argparse.ArgumentParser();p.add_argument("--suite",choices=("copy",),required=True);p.add_argument("--binary",type=Path,required=True);p.add_argument("--bindings",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--inputs-sha256",required=True);a=p.parse_args()
S=Path(__file__).resolve().parent;raw=(S/"INPUTS.json").read_bytes();assert pin(raw)["sha256"]==a.inputs_sha256
I=json.loads(raw);before={}
for n,want in I["files"].items():
 assert not Path(n).is_absolute()and ".."not in Path(n).parts
 f=S/n;b=f.read_bytes();assert pin(b)==want;before[str(f)]=b
expected=(S.parent/"EXPECTED.json").read_bytes();assert pin(expected)==I["expected_json"];E=json.loads(expected)
for name,want in E["client13"].items():assert pin((a.bindings/"heptatorch"/name).read_bytes())==want
binary=a.binary.resolve(strict=True);assert pin(binary.read_bytes())==E["native"]
observer=S/"owner_client.py";lock=S/"compatibility/pytorch-oracle-lock.json";spec=I["suites"][a.suite];worker=S/spec["worker"]
q={"root":str(a.output.absolute()),"binary":str(binary),"client":str(a.bindings.resolve()),"client_pins":E["client13"],"observer":str(observer),"oracle_lock":str(lock),"pins":{str(binary):E["native"],str(observer):I["files"]["owner_client.py"],str(lock):I["files"]["compatibility/pytorch-oracle-lock.json"]},"controller":before[str(worker)].decode()}
env=dict(os.environ);env.update(ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1")
r=subprocess.run([sys.executable,"-I","-B",str(worker)],input=json.dumps(q).encode(),capture_output=True,timeout=900,env=env)
for name,b in before.items():assert Path(name).read_bytes()==b
sys.stdout.buffer.write(r.stdout);sys.stderr.buffer.write(r.stderr);assert r.returncode==0 and not r.stderr
out=json.loads(r.stdout);assert out["status"]=="PASS"and out["passed"]==spec["cases"] and out["failed"]==0
