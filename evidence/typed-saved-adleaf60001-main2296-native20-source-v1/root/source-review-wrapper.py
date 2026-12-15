import hashlib,json,subprocess,sys
from pathlib import Path
root=Path("/tmp/heptatorch_root_main2296_native20_v779")
root.mkdir()
parts=Path("/workspace/scratch/96be4b2d4f31/runtime_main2296_native20_v1/complete-package-v2")
assembler=Path("/workspace/scratch/96be4b2d4f31/runtime_main2296_native20_v1/assemble_complete.py")
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def exact(path,wanted):
 raw=path.read_bytes()
 assert pin(raw)==wanted,(str(path),pin(raw),wanted)
 return raw
exact(assembler,json.loads("{\"bytes\":5089,\"sha256\":\"1dd5d0a3a87b0db37a368ca2ffd835f7940efd072cdbece6973c7057ef0fd4ad\",\"git_blob_sha1\":\"3fb89ade90fc5400eb6aef2d9aae0aa31933c01a\"}"))
exact(parts/'index.json',json.loads("{\"bytes\":67005,\"sha256\":\"b42df0384b1a88ed37965023f4aca35dad186c3c98d755c1d2abdcda006f2b0f\",\"git_blob_sha1\":\"e25cf87ded90cfb70230e9e1d125f03a4964456c\"}"))
processes=[]
def run(name,args,timeout=180):
 cmd=[sys.executable,'-I','-S','-B']+[str(x)for x in args]
 p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
 (root/(name+'.stdout')).write_bytes(p.stdout)
 (root/(name+'.stderr')).write_bytes(p.stderr)
 row=dict(name=name,argv=cmd,exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,stdout=pin(p.stdout),stderr=pin(p.stderr),complete_stdout=p.stdout.decode(),complete_stderr=p.stderr.decode(),forced_cleanup=False)
 processes.append(row)
 (root/'processes.json').write_text(json.dumps(processes,sort_keys=True,indent=2)+'\n')
 print(json.dumps(dict(name=name,exit_code=p.returncode,stdout_bytes=len(p.stdout),stderr_bytes=len(p.stderr))),flush=True)
 assert p.returncode==0,row
run('assembly',[assembler,'--parts',parts,'--output',root/'restored'])
assembly=exact(root/'restored/assembly-result.json',json.loads("{\"bytes\":60018,\"sha256\":\"cecfd696c703b2ff752322858a3b2aba54fc5e0c4cf5dfe447b40eb58fc68af1\",\"git_blob_sha1\":\"315d0eab90795680f6a7fae7cf1ae970e2755f4c\"}"))
support=root/'restored/support'
repository=root/'restored/repository'
generator=support/'generate_integration.py'
checker=support/'check_integration.py'
exact(generator,json.loads("{\"bytes\":24722,\"sha256\":\"f1c26209ca3ceb15d0804a1eec634bca156a97d7160aa544a7e9fe88036e8931\",\"git_blob_sha1\":\"4ab784df6681bb3897c495616683cd8e85ad7034\"}"))
exact(checker,json.loads("{\"bytes\":19525,\"sha256\":\"9b13c5286924b2374e856651110ecd511ca65b976e2fe2f59f581f51c44bab0d\",\"git_blob_sha1\":\"27146330d8758ce7f5ffb54d2eec6a055952d56d\"}"))
run('generation',[generator,'--inputs',support/'inputs/original-inputs.json','--output',root/'generated'])
run('checker',[checker,'--root',support,'--generated',root/'generated','--repository',repository,'--output',root/'checked'])
checker_result=(root/'checked/result.json').read_bytes()
check=json.loads(checker_result)
assert check['available_input_count']==82 and check['actual_python_AST_modules']==31 and len(check['workflow_shells'])==19
assert len(check['unbound_rejections'])==2 and len(check['derived_sources'])==34
census=repository/'tools/ci/typed_saved_adleaf60001_main2296_native_v1/verify_sources.py'
exact(census,json.loads("{\"bytes\":3520,\"sha256\":\"36dbe8d4056716ec947d5d9aa81c03f8914e458bee4c7c000b5a184ea03d1457\",\"git_blob_sha1\":\"d202588c800c150605b3d21b5f6b455c34149a3e\"}"))
for name in ('before','after'):
 args=[census,'--repository',repository,'--lock-sha256','27aaada5b0aa9eb80ffea39eb861edf8eb635fd41f6a2ac4d1af851d0c89eb4d','--output',root/(name+'.json')]
 if name=='after':args+=['--before',root/'before.json']
 run('census-'+name,args)
assert (root/'before.json').read_bytes()==(root/'after.json').read_bytes()
result=dict(schema='heptatorch.root-main2296-native20-complete-source-review.v779',status='PASS_COMPLETE194_RESTORE_82_INPUTS_SOURCE_ONLY',assembly=pin(assembly),restored_files=194,restored_body_bytes=58639409,source_checker=pin(checker_result),checker_result=check,source_census=pin((root/'before.json').read_bytes()),complete_actual_processes=processes,product_executed=False,compiler_executed=False,Torch_executed=False,full_native_contracts=0)
(root/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(report=pin((root/'report.json').read_bytes()),status=result['status'],processes=len(processes)),sort_keys=True))
