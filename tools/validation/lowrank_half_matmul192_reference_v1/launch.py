import ast,hashlib,importlib.util,inspect,json,sys,traceback
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
data=json.load(sys.stdin);root=Path(data['root']);root.mkdir(parents=True,exist_ok=False);source=root/'source';source.mkdir()
(root/'request.json').write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
for name,value in data['files'].items():
 p=source/name;need(p.parent==source and pin(value.encode())==data['pins'][name],'whole safe materialized source')
 with p.open('xb') as f:f.write(value.encode())
 if name.endswith('.py'):ast.parse(value);compile(value,str(p),'exec')
need(pin((source/'source-manifest.json').read_bytes())['sha256']==data['manifest_sha256'],'whole new source manifest')
spec=importlib.util.spec_from_file_location('half192_original_supervisor',source/'process.py');process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
out=dict(status='RUNNING',processes={})
try:
 for script,label,args in [('run.py','actual192',['--fixed',data['fixed'],'--environment',data['environment'],'--environment-sha256',data['environment_sha256'],'--source-manifest-sha256',data['manifest_sha256'],'--output',str(root/'actual192')]),('pure.py','pure192',['--source-manifest-sha256',data['manifest_sha256'],'--input',str(root/'actual192'),'--output',str(root/'pure192')])]:
  proc=root/(label+'-process');proc.mkdir();command=[sys.executable,'-I','-S','-B',str(source/script),*args]
  inspect.signature(process.execute).bind(command,proc,2400,cwd=root,mirror_stderr=True)
  receipt=process.execute(command,proc,2400,cwd=root,mirror_stderr=True);out['processes'][label]=receipt
  need(receipt.get('exit_code')==0 and receipt.get('stdout_EOF') and receipt.get('stderr_EOF') and receipt.get('stderr_bytes')==0 and not receipt.get('forced_cleanup') and not receipt.get('timed_out') and not receipt.get('cleanup_errors') and not receipt.get('running_descendants_after_cleanup'),'complete original supervisor child '+label)
 out['status']='PASS_NEW_FIXED_HALF_MATMUL192_AND_INDEPENDENT_PURE'
except BaseException as e:out.update(status='FAIL_NEW_FIXED_HALF_MATMUL192_OR_PURE',error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
(root/'outcome.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out),flush=True)
raise SystemExit(int(out['status']!='PASS_NEW_FIXED_HALF_MATMUL192_AND_INDEPENDENT_PURE'))
