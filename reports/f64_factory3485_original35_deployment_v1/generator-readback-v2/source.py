import gzip,hashlib,json,sys,types,traceback
from pathlib import Path
source=Path('/tmp/heptatorch-full35-generator-tool-c10d-v1/build-v1/executed/common.py')
root=source.parents[1]
out=Path('/tmp/heptatorch-final3485-deployment-audit-c10d-v1/generator-readback-v2')
out.mkdir(parents=True,exist_ok=False)
raw=source.read_bytes()
assert len(raw)==17255 and hashlib.sha256(raw).hexdigest()=='5308515a6bd730ac4d3f583bbc7964abe03d22e4e48a32a7a55ac1367d666fd4'
def audit(event,args):
 if event in ('subprocess.Popen','os.system','os.posix_spawn','os.posix_spawnp','os.exec') or event.startswith('socket.'):raise RuntimeError('read-only original tool audit forbids execution/network')
sys.addaudithook(audit)
module=types.ModuleType('unchanged_generator_tool_reader');module.__file__=str(source)
failed=False
try:
 exec(compile(raw,str(source),'exec',dont_inherit=True,optimize=0),module.__dict__)
 value=module.readback(root,'877bcd13718edab5160d36fd4ab2da94c22078fa5301844c8f8d97c07ed7eeae')
 result={'status':'PASS_UNCHANGED_GENERATOR_TOOL_READBACK_ONLY','reader_sha256':hashlib.sha256(raw).hexdigest(),'original_readback':value,'native_executed_by_this_audit':False,'Torch_executed_by_this_audit':False,'final3485_runtime_qualified':False}
except BaseException:
 failed=True;result={'status':'FAIL_UNCHANGED_GENERATOR_TOOL_READBACK','error':traceback.format_exc(),'native_executed_by_this_audit':False,'Torch_executed_by_this_audit':False}
assert source.read_bytes()==raw
encoded=(json.dumps(result,sort_keys=True,indent=2) + chr(10)).encode();packed=gzip.compress(encoded,mtime=0)
(out/'report.json.gz').write_bytes(packed)
meta={'status':result['status'],'report_bytes':len(encoded),'report_sha256':hashlib.sha256(encoded).hexdigest(),'gzip_bytes':len(packed),'gzip_sha256':hashlib.sha256(packed).hexdigest(),'path':str(out/'report.json.gz'),'native_executed_by_this_audit':False,'Torch_executed_by_this_audit':False}
(out/'summary.json').write_text(json.dumps(meta,sort_keys=True,indent=2) + chr(10))
print(json.dumps(meta,sort_keys=True));sys.exit(int(failed))
