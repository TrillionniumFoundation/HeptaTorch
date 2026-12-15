import hashlib,json,stat,subprocess,sys
from pathlib import Path
assembler=Path('/workspace/scratch/96be4b2d4f31/runtime_main2296_formal_v1/assemble_complete_exact.py')
parts=Path('/workspace/scratch/96be4b2d4f31/runtime_main2296_formal_v1/complete-package')
root=Path('/tmp/heptatorch_root_main2296_source_v765')
root.mkdir()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
raw=assembler.read_bytes()
assert pin(raw)==json.loads("{\"bytes\":5062,\"sha256\":\"42e2b7bd14a1cd9908d0d8325244b252116b949e0ae573422e06239a11156348\",\"git_blob_sha1\":\"15803d8f36a0ac2816f25edaeb8aae2cf139d1d3\"}")
assert pin((parts/'index.json').read_bytes())==json.loads("{\"bytes\":52727,\"sha256\":\"42f3c72c47f4cdf2f4553cc437924000510e06d3862cd075cc56d616e76a740c\",\"git_blob_sha1\":\"1d34df1e7abd686367e1189e96fcacd51a454e09\"}")
cmd=[sys.executable,'-I','-S','-B',str(assembler),'--parts',str(parts),'--output',str(root/'restored')]
p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180)
(root/'stdout').write_bytes(p.stdout)
(root/'stderr').write_bytes(p.stderr)
r=dict(schema='heptatorch.root-main2296-exact147-source-assembly-process.v765',argv=cmd,exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,stdout=pin(p.stdout),stderr=pin(p.stderr),exact_assembler=pin(raw),product_executed=False)
if p.returncode==0:
 result=(root/'restored/assembly-result.json').read_bytes()
 assert pin(result)==json.loads("{\"bytes\":45740,\"sha256\":\"eec79d7cb5cbe71c89d091d430761a3ee5969d7b5bfd38748d3e94d482b67022\",\"git_blob_sha1\":\"27b59b47c88bcc37c3c923fa58f3c710c777f91b\"}")
 r['assembly_result']=pin(result)
 r['complete_result_byte_identical_to_original']=True
 r['restored_files']=147
 r['restored_body_bytes']=61158912
(root/'report.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(report=pin((root/'report.json').read_bytes()),process=r),sort_keys=True))
print(p.stdout.decode(),end='')
if p.stderr:print(p.stderr.decode(),file=sys.stderr,end='')
raise SystemExit(p.returncode)
