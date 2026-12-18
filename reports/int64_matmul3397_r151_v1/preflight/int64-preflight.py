#!/usr/bin/env python3
"""Bind all original Int64 sources and ten whole view contracts to exact a38 source."""
import argparse,base64,hashlib,json,re,stat,subprocess,sys,traceback,zlib
from pathlib import Path
def need(value,message):
 if not value:raise ValueError(message)
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary whole input')
 data=p.read_bytes();b=p.lstat();need(len(data)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable whole input');return data
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual isolated source preflight')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--config',required=True);p.add_argument('--config-sha256',required=True);a=p.parse_args()
 raw=read(a.config);need(pin(raw)['sha256']==a.config_sha256,'whole caller-pinned config');C=json.loads(raw);out=Path(C['output']);out.mkdir(parents=True,exist_ok=False)
 result=dict(status='FAIL_SOURCE_PREFLIGHT',native_executed=False,Torch_executed=False,original_reference_rerun=False,inputs={a.config:pin(raw)},error=None)
 try:
  def fixed(path,wanted):
   data=read(path);need(pin(data)==wanted,'whole pinned source '+str(path));result['inputs'][str(path)]=wanted;return data
  source_root=Path(C['original_root']);index_raw=fixed(source_root/'source-index.json',C['original_index']);index=json.loads(index_raw)
  need({p.relative_to(source_root).as_posix() for p in source_root.rglob('*') if p.is_file()}==set(index['files'])|{'source-index.json'},'whole original41 source census')
  for name,want in index['files'].items():fixed(source_root/name,want)
  archive=fixed(C['archive']['path'],C['archive']['pin']);packed=base64.b64decode(archive.strip(),validate=True);need(pin(packed)==C['gzip'],'whole source gzip')
  decoder=zlib.decompressobj(31);source=decoder.decompress(packed,C['source']['bytes']+1);need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and pin(source)==C['source'],'whole source CRC EOF bytes SHA256')
  matches=list(re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',source,re.M));functions={m[1].decode():m[0] for m in matches};need(len(functions)==len(matches)==3397,'whole current function census')
  contracts=json.loads(fixed(source_root/'basis-native/basis/original-true-asstrided-contracts.json',C['contracts']))
  need(len(contracts)==10,'all ten original complete contracts')
  for name,body in contracts.items():need(functions[name]==body.encode(),'whole original contract '+name)
  (out/'aggregate.hepta').write_bytes(source)
  argv=[sys.executable,'-I','-S','-B',str(source_root/'source-check.py'),'--output',str(out/'original-source-check')]
  process=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=600,check=False);(out/'source-check.stdout').write_bytes(process.stdout);(out/'source-check.stderr').write_bytes(process.stderr)
  need(process.returncode==0 and process.stderr==b'','complete original source format checker actual success')
  original=read(out/'original-source-check/report.json');report=json.loads(original)
  need(report['status']=='PASS_COMPLETE3033_SUITE_SOURCE_FORMAT_ONLY' and len(report['source_inputs'])==41 and report['native_executed'] is False and report['Torch_executed'] is False,'complete original source format report')
  for path,want in result['inputs'].items():need(pin(read(path))==want,'all complete inputs unchanged')
  result.update(status='PASS_ORIGINAL41_SOURCE_AND_ALL10_COMPLETE_CONTRACTS_ON_A38',functions=3397,source=C['source'],contracts={n:pin(b.encode()) for n,b in contracts.items()},original_source_checker=dict(argv=argv,exit_code=process.returncode,stdout=pin(process.stdout),stderr=pin(process.stderr),report=pin(original)),all_inputs_unchanged=True)
 except BaseException:result['error']=traceback.format_exc()
 (out/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n');print(json.dumps({k:result[k] for k in ('status','native_executed','Torch_executed','error')}),flush=True);return int(result['status']!='PASS_ORIGINAL41_SOURCE_AND_ALL10_COMPLETE_CONTRACTS_ON_A38')
if __name__=='__main__':raise SystemExit(main())
