"""Create only the complete fixed inputs for an independent Python 3.14 source test."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import urllib.request
import zlib

EXPECTED_MANIFEST='276ae34c8cdc33947ef044627ddf8c78465f9b55369a186ea76055a99f8b0d2e'
ROOT=Path('/tmp/heptatorch-argument3485-python314-inputs-ai395-c10d-v2')
RAW='https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/'
FIELDS=('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def read(p,want=None):
 need(p.is_absolute() and p.resolve(strict=True)==p,'canonical complete file')
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and stat.S_IMODE(a.st_mode)==0o644,'regular independent mode644 file')
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in FIELDS),'stable whole input')
 if want is not None:need(pin(b)=={k:want[k] for k in ('bytes','sha256')},'whole fixed file bytes')
 return b,dict(path=str(p),**pin(b),mode=0o644,physical={k:getattr(z,k) for k in FIELDS})
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644)
 return read(p,pin(b))[1]
def fetch(url,size=None):
 need(url.startswith(RAW) and '?' not in url and '#' not in url,'fixed public repository URL')
 with urllib.request.urlopen(url,timeout=60) as response:
  need(response.status==200 and response.geturl()==url,'exact fixed URL without redirects')
  body=response.read((size+1) if size is not None else 65537)
 need(size is None or len(body)==size,'whole HTTP length')
 return body
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument('--manifest-url',required=True);p.add_argument('--expected-manifest-sha256',required=True)
 p.add_argument('--expected-program-sha256',required=True);p.add_argument('--expected-program-mode',type=int,required=True)
 a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.implementation.name=='cpython' and sys.version_info[:2]==(3,14),'actual isolated target CPython3.14')
 need(a.expected_manifest_sha256==EXPECTED_MANIFEST,'caller-fixed complete manifest')
 program=Path(__file__).resolve();first=program.lstat();program_bytes=program.read_bytes();last=program.lstat()
 need(stat.S_ISREG(first.st_mode) and first.st_nlink==1 and a.expected_program_mode in (0o600,0o644) and stat.S_IMODE(first.st_mode)==a.expected_program_mode,'exact direct transport program mode')
 need(all(getattr(first,k)==getattr(last,k) for k in FIELDS) and pin(program_bytes)['sha256']==a.expected_program_sha256,'stable complete caller-fixed executed program')
 loaded_program=dict(path=str(program),**pin(program_bytes),mode=a.expected_program_mode,physical={k:getattr(last,k) for k in FIELDS})
 raw=fetch(a.manifest_url);need(pin(raw)['sha256']==EXPECTED_MANIFEST,'whole fixed deployment manifest')
 d=json.loads(raw);need(d['schema']=='heptatorch.argument-python314.fixed-deployment.v1' and d['root']==str(ROOT),'fixed independent input root')
 need(not ROOT.exists() and not ROOT.is_symlink() and ROOT.parent.resolve(strict=True)==ROOT.parent,'fresh canonical deployment')
 need(len(d['files'])==27 and len({r['destination'] for r in d['files']})==27,'complete 27 files')
 ROOT.mkdir(exist_ok=False);rows=[]
 try:
  save(ROOT/'fixed-inputs.json',raw)
  for r in d['files']:
   rel=PurePosixPath(r['destination'])
   need(not rel.is_absolute() and '..' not in rel.parts and rel.parts[0] in ('original','compat','parent-parts'),'fixed confined input destination')
   need(r['mode']==0o644 and len(r['ref'])==40 and r['url']==RAW+r['ref']+'/'+r['repository_path'],'complete input origin')
   b=fetch(r['url'],r['bytes']);need(pin(b)=={k:r[k] for k in ('bytes','sha256')},'whole downloaded source pin')
   need(hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()==r['git_sha1'],'complete original Git blob identity')
   rows.append(dict(origin=r,actual=save(ROOT/rel,b)))
  compressed=b''.join(read(ROOT/name)[0] for name in d['parent']['parts'])
  need(pin(compressed)==d['parent']['gzip'],'whole compressed FE source')
  z=zlib.decompressobj(31);source=z.decompress(compressed)+z.flush()
  need(z.eof and not z.unused_data and not z.unconsumed_tail,'whole single gzip CRC and EOF')
  need(pin(source)==d['parent']['complete'],'whole fixed FE parent source')
  save(ROOT/'parent/aggregate.hepta.gz',compressed)
  parent=save(ROOT/'parent/aggregate.hepta',source)
  ending=[dict(origin=r,actual=read(ROOT/r['destination'],r)[1]) for r in d['files']]
  need(rows==ending,'entire input population unchanged after restoration')
  ending_program=program.lstat();need(program.read_bytes()==program_bytes and all(getattr(ending_program,k)==getattr(last,k) for k in FIELDS),'complete executed program unchanged')
  own=loaded_program
  report=dict(schema='heptatorch.argument-python314.fixed-deployment-result.v1',status='PASS_COMPLETE_FIXED_ARGUMENT_PYTHON314_INPUT_DEPLOYMENT_ONLY',
   interpreter=dict(path=sys.executable,version=sys.version),manifest=read(ROOT/'fixed-inputs.json')[1],
   producer=own,whole_inputs_before=rows,whole_inputs_after=ending,parent=parent,
   original_producer_files=12,original_control_files=1,compatibility_files=3,compressed_parent_parts=11,
   complete_source_CLI_executed=False,original_semantic_controls_executed=False,HIA_executed=False,Torch_executed=False)
  result=save(ROOT/'report.json',encoded(report))
  print(json.dumps(dict(status=report['status'],inputs=27,parent=pin(source),report=result),sort_keys=True),flush=True)
 except BaseException:
  if not (ROOT/'failure.json').exists():save(ROOT/'failure.json',encoded(dict(status='FAIL_FIXED_ARGUMENT_INPUT_DEPLOYMENT',completed_files=rows,traceback=traceback.format_exc())))
  raise
if __name__=='__main__':main()
