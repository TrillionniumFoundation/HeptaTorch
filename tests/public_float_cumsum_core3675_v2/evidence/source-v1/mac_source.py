from pathlib import Path,PurePosixPath
import argparse,base64,gzip,hashlib,json,os,subprocess,sys,urllib.request
ROOT=Path('/private/tmp/HeptaTorch-cumsum3675-capacity-json-source-v2')
LOCK={"bytes":6238,"sha256":"e64a53da5aeb8c3afd4ae84dfae5b8dc0086eb7f99cf732e0b13dde497abd3e9"}
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'whole created source')
def save(p,v):write(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--bundle-url',required=True);p.add_argument('--bundle-sha256',required=True);p.add_argument('--bundle-bytes',type=int,required=True);a=p.parse_args()
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source-only process')
with urllib.request.urlopen(a.bundle_url,timeout=60) as response:raw=response.read(a.bundle_bytes+1)
need(pin(raw)==dict(bytes=a.bundle_bytes,sha256=a.bundle_sha256),'entire frozen44 source bundle')
bundle=json.loads(raw);need(len(bundle['files'])==44,'complete44')
ROOT.mkdir(exist_ok=False);P=ROOT/'package';P.mkdir();inputs={}
for row in bundle['files']:
 n=PurePosixPath(row['name']);need(str(n)==row['name'] and not n.is_absolute() and '..' not in n.parts and row['name'] not in inputs,'complete safe unique source')
 b=base64.b64decode(row['base64'],validate=True);need(pin(b)==dict(bytes=row['bytes'],sha256=row['sha256']),'complete source pin')
 write(P/row['name'],b);inputs[row['name']]=pin(b)
 if row['name'].endswith('.py'):compile(b,str(P/row['name']),'exec',dont_inherit=True,optimize=0)
need(pin((P/'source-lock.json').read_bytes())==LOCK,'whole new source lock')
argv=[sys.executable,'-I','-S','-B',str(P/'check_source.py'),'--source-lock-sha256',LOCK['sha256'],'--output',str(ROOT/'source-admission')]
r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
write(ROOT/'stdout.bin',r.stdout);write(ROOT/'stderr.bin',r.stderr)
process=dict(argv=argv,exit_code=r.returncode,timeout_seconds=60,stdout=pin(r.stdout),stderr=pin(r.stderr))
save(ROOT/'process.json',process)
need(r.returncode==0 and r.stderr==b'','complete original and new source gates')
report_raw=(ROOT/'source-admission/report.json').read_bytes();checked=json.loads(report_raw)
need(checked['all38_source_controls_preserved'] and checked['original34_source_controls_preserved'] and checked['source_files']==43 and not checked['Torch_executed'] and not checked['native_executed'],'complete actual source result')
for name,want in inputs.items():need(pin((P/name).read_bytes())==want,'every source reread')
compressed=gzip.compress(raw,compresslevel=9,mtime=0);need(gzip.decompress(compressed)==raw,'whole gzip transport inverse')
write(ROOT/'complete44-source.json',raw);write(ROOT/'complete44-source.json.gz',compressed)
report=dict(status='PASS_COMPLETE_CUMSUM3675_CAPACITY_SOURCE_ONLY',source_files=44,source_lock=LOCK,source_report=pin(report_raw),whole_inputs=inputs,process=process,compressed_bundle=pin(compressed),raw_bundle=pin(raw),all_inputs_unchanged=True,old34_negative_controls_preserved=True,new4_negative_controls=True,original224_unchanged=True,Torch_executed=False,native_executed=False,cold_admission_executed=False,numerical_qualification=False)
save(ROOT/'report.json',report);print(json.dumps({k:v for k,v in report.items() if k not in ('whole_inputs','process')},sort_keys=True),flush=True)
