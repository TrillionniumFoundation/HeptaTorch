"""Create only the exact reviewed observer package and execute its SOURCE gate."""
from pathlib import Path
import base64,hashlib,json,os,stat,sys,types,zlib

def need(value,message):
 if not value:raise ValueError('dense detach exact SOURCE installation: '+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def decode_payload(transport):
 need(type(transport)is bytes and 0<len(transport)<=1048576,'complete transport fits original H stdin limit')
 e=json.loads(transport)
 need(type(e)is dict and set(e)=={'schema','payload_bytes','payload_sha256','compressed_bytes','compressed_sha256','compressed_base64'}
      and e['schema']=='heptatorch.default1445.dense-detach-source-zlib.v1',
      'one exact lossless source transport envelope')
 need(type(e['payload_bytes'])is int and 0<e['payload_bytes']<=8388608
      and type(e['compressed_bytes'])is int and 0<e['compressed_bytes']<=1048576,
      'bounded complete payload and compressed extents')
 packed=base64.b64decode(e['compressed_base64'],validate=True)
 need(len(packed)==e['compressed_bytes'] and sha(packed)==e['compressed_sha256']
      and base64.b64encode(packed).decode()==e['compressed_base64'],'whole canonical compressed bytes')
 decoder=zlib.decompressobj();raw=decoder.decompress(packed,e['payload_bytes']+1)
 need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
      and len(raw)==e['payload_bytes'] and sha(raw)==e['payload_sha256'],
      'one complete bounded zlib member and exact original payload bytes')
 return raw
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
      and not sys.flags.optimize and sys.version_info[:2]==(3,12),'original isolated Python3.12')
 payload_raw=decode_payload(sys.stdin.buffer.read(1048577));payload=json.loads(payload_raw)
 need(payload['schema']=='heptatorch.default1445.dense-detach-source-install.v1','exact input payload schema')
 root=Path(payload['directory']);out=Path(payload['output']);files=payload['files']
 need(str(root)=='/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/default_runtime1445_dense_detach_producer_census_v3'
      and str(out)=='/home/qq/heptatorch-work/20261210-96be4b2d/default-runtime1445-dense-detach-entry-successors-producer-census-v3/source-admission-v1'
      and not root.exists()and not out.exists(),'two exact fresh isolated output trees')
 need(set(files)>={'source-contract.json','source_controller.py','source_controls.py','qualify.py','install_source.py'},
      'whole source package, not a partial loader')
 for name,row in files.items():
  relative=Path(name);raw=row['text'].encode()
  need(not relative.is_absolute()and'..'not in relative.parts and str(relative)==name
       and row['mode']==384 and row['bytes']==len(raw)and row['sha256']==sha(raw),
       'complete unaliased input payload '+name)
 contract_raw=files['source-contract.json']['text'].encode();c=json.loads(contract_raw)
 need(sha(contract_raw)==payload['expected_contract_sha256']
      and c['package_directory']==str(root)and c['source_output']==str(out)
      and set(c['local_inputs'])==set(files)-{'source-contract.json'},'exact contract and complete package census')
 for name,pin in c['local_inputs'].items():
  need({k:files[name][k]for k in('bytes','sha256','mode')}==pin,'full declared local identity '+name)
 root.mkdir(parents=True,exist_ok=False)
 for name,row in files.items():
  p=root/name;p.parent.mkdir(parents=True,exist_ok=True);raw=row['text'].encode()
  with p.open('xb')as f:f.write(raw)
  os.chmod(p,0o600)
  need(p.read_bytes()==raw and stat.S_IMODE(p.stat().st_mode)==row['mode'],'create-only full bytes and mode '+name)
 controller=root/'source_controller.py';module=types.ModuleType('explicit_dense_detach_source_controller')
 module.__file__=str(controller);module.__package__=''
 exec(compile(files['source_controller.py']['text'],str(controller),'exec',dont_inherit=True,optimize=0),module.__dict__)
 return module.run(payload['expected_contract_sha256'])
if __name__=='__main__':raise SystemExit(main())
