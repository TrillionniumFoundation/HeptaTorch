from pathlib import Path
import json,resource,signal,subprocess,sys,time,hashlib
base=Path('/home/qq/HeptaTorch-work/r47-complex-cast-joint-39d4e389')
source=base/'source-v1/candidate/source82'
toolchain=Path('/home/qq/HeptaTorch-work/r47-complex32-native-integration-39d4e389/cold-v2/toolchain')
resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));resource.setrlimit(resource.RLIMIT_CPU,(600,600));signal.alarm(600)
args=[sys.executable,'-B',str(source/'tools/current_runtime/build.py'),'--manifest',str(source/'tools/current_runtime/source/manifest.json'),'--source-root',str(source/'tools/current_runtime/source'),'--compiler',str(toolchain/'stack-module-compiler'),'--linker',str(toolchain/'stack-linker-session'),'--output',str(base/'cold-v1')]
started=time.monotonic()
print(json.dumps({'argv':args,'rlimit_as':resource.getrlimit(resource.RLIMIT_AS),'rlimit_cpu':resource.getrlimit(resource.RLIMIT_CPU)}),flush=True)
r=subprocess.run(args)
b=base/'cold-v1/build.json';x=json.loads(b.read_bytes())
print(json.dumps({'exit_code':r.returncode,'status':x['status'],'elapsed_seconds':time.monotonic()-started,'native_sha256':x.get('native_sha256'),'native_bytes':x.get('native_bytes'),'build_record':{'path':str(b),'bytes':b.stat().st_size,'sha256':hashlib.sha256(b.read_bytes()).hexdigest()},'error':x.get('error')}),flush=True)
sys.exit(r.returncode)
