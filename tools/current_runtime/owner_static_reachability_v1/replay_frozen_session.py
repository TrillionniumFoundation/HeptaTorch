#!/usr/bin/env python3
"""Replay every frozen public request against the projected native executable."""
import argparse,hashlib,json,struct,subprocess,time
from pathlib import Path
R=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def frames(raw,magic):
 at=0;n=0
 while at<len(raw):
  need(at+16<=len(raw),'whole outer frame');tag,size=struct.unpack_from('<8sQ',raw,at)
  need(tag==magic and 32<=size<=1048576 and at+16+size<=len(raw),'whole bounded outer payload');at+=16+size;n+=1
 need(at==len(raw),'all outer frame bytes');return n
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('binary','source','session','output'):ap.add_argument('--'+name,type=Path,required=True)
 a=ap.parse_args();binary=a.binary.resolve();source=a.source.resolve();previous=a.session.resolve();out=a.output.resolve();out.mkdir(exist_ok=False)
 q=previous/'requests.frames.bin';p=previous/'responses.frames.bin';inputs={x:pin(x.read_bytes()) for x in (binary,source,q,p,Path(__file__))}
 need(inputs[binary]==dict(bytes=12619776,sha256='5b22d26842b7b4b2565684b9f27f68748f7782d09b0fbb441a1540ec2dad49a5'),'whole newly linked native image')
 need(inputs[source]==dict(bytes=10880809,sha256='8b93991ab1ed5ba12f48eaa0d362b7390b8296f7698fe8a42847620865c6c65c'),'whole reachable source')
 requests=q.read_bytes();expected=p.read_bytes()
 need(pin(requests)==dict(bytes=1309144,sha256='47904f0bbef29d887ba01bd7fc2d814c1ade86e5bd815789d6689adfe990b7cf'),'whole immutable original public requests')
 need(pin(expected)==dict(bytes=1277184,sha256='645795351662945fccf0df669ec9d45f69424fdc1c88f9f76655e27f5001e5d9'),'whole immutable original public responses')
 need(frames(requests,b'HTOWNR01')==frames(expected,b'HTOWNS01')==9748,'all original public frames')
 start=time.monotonic();run=subprocess.run([str(binary)],input=requests,capture_output=True,env={'PATH':''},timeout=1200)
 (out/'stdout.bin').write_bytes(run.stdout);(out/'stderr.bin').write_bytes(run.stderr)
 same=run.stdout==expected;unchanged=all(pin(x.read_bytes())==value for x,value in inputs.items())
 report=dict(schema='heptatorch.static-reachability.public-exact-replay.v1',status='PASS_ALL_ORIGINAL_PUBLIC_FRAME_BYTES' if run.returncode==0 and same and not run.stderr and unchanged else 'FAIL',exit_code=run.returncode,elapsed_seconds=time.monotonic()-start,stdout_EOF=True,stderr_EOF=True,frames=9748,stdout=pin(run.stdout),stderr=pin(run.stderr),all_original_response_bytes_identical=same,all_inputs_unchanged=unchanged,inputs={str(x):v for x,v in inputs.items()},only_public_protocol_used=True,process_memory_accessed=False,wide_optimizer_step_implemented=False,full_pytorch_rewrite_complete=False)
 (out/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,sort_keys=True));return int(report['status']=='FAIL')
if __name__=='__main__':raise SystemExit(main())
