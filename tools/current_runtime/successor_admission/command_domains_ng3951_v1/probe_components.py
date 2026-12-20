"""Read-only component admission probe against the fixed NG source.

Every original checker remains byte-exact. Failures are retained as failures;
this probe does not grant source or native qualification.
"""
from pathlib import Path
import gzip,hashlib,json,os,re,sys,time,traceback,types

Q=Path(__file__).resolve().parent
S=Path('/run/heptatorch-original35-ng-adapters-v2/complete-frozen-sources-v1')
NG=Path('/run/heptatorch-original35-ng-adapters-v2/NG-complete-source-archive-v1/extracted/artifact-0/runtime.hepta')
P=S/'helpers/tools/current_runtime/successor_admission/command_domains_v1'
O=Path('/run/heptatorch-ng3951-command-domain-v1/component-probe-v1')
def sha(b):return hashlib.sha256(b).hexdigest()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def dump(p,x):write(p,(json.dumps(x,sort_keys=True,indent=2)+'\n').encode())
def module(p):
 raw=p.read_bytes();m=types.ModuleType('NG_command_original_api_probe');m.__file__=str(p);sys.modules[m.__name__]=m
 exec(compile(raw,str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 O.mkdir(parents=True,exist_ok=False)
 inputs={}
 def bind(p,pin=None):
  p=Path(p);before=p.stat();b=p.read_bytes();after=p.stat()
  fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')
  assert all(getattr(before,x)==getattr(after,x)for x in fields)
  assert pin is None or sha(b)==pin
  row=dict(bytes=len(b),sha256=sha(b),mode=after.st_mode&0o7777)
  assert str(p)not in inputs or inputs[str(p)]==row
  inputs[str(p)]=row;return b
 raw=bind(NG,'0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3')
 prior=bind(S/'native-source/runtime.hepta','8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2')
 historical=bind(S/'native-source/canonical800.hepta','aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c')
 api_raw=bind(P/'api.py','cf72e82b02963d1abf506b3efc356b87f7e01b133a9fc45c7ec7cdaa01c366b9')
 api=module(P/'api.py');M,C,G,contents=api.load(bind)
 a,o,h=C.functions(raw),C.functions(prior),C.functions(historical)
 stages=[('lookup-current',lambda:M['lookup'].prove(a,h,G)),
         ('lookup-previous',lambda:M['lookup'].prove(o,h,G)),
         ('argument-current',lambda:M['argument'].argument_domain(a,h,G)),
         ('prefix-current',lambda:M['prefix'].prove(a,h,G)),
         ('publication-current',lambda:M['publish'].prove(a,h,G)),
         ('entry-current',lambda:M['entry'].prove(a,h,G,C)),
         ('core-command-current',lambda:api.core_command(a,h,C,G)),
         ('to-command-current',lambda:C.to_command_routes(a['to_command'],h['to_command'])),
         ('logical-previous-current',lambda:C.logical_previous_route(a,h)),
         ('binary-current',lambda:M['binary'].prove(a,h,G,C)),
         ('predicates-current',lambda:M['predicates'].prove(a,h,G)),
         ('owner-offset-current',lambda:C.original_owner_offset_path(a,h))]
 rows=[]
 for name,fn in stages:
  at=time.monotonic()
  try:
   proof=fn();row=dict(stage=name,status='PASS',elapsed_seconds=time.monotonic()-at,proof=proof)
  except BaseException as error:
   row=dict(stage=name,status='FAIL',elapsed_seconds=time.monotonic()-at,error=repr(error),traceback=traceback.format_exc())
  dump(O/(name+'.json'),row);rows.append(row)
  print(json.dumps({k:v for k,v in row.items()if k not in('proof','traceback')},sort_keys=True),flush=True)
 for path,row in list(inputs.items()):bind(Path(path),row['sha256'])
 report=dict(schema='heptatorch.ng3951.original-command.component-probe.v1',status='COMPLETE_COMPONENT_PROBE_NO_QUALIFICATION',rows=rows,inputs=inputs,all_inputs_unchanged=True,source_sha256=sha(raw),previous_sha256=sha(prior),canonical_sha256=sha(historical),native_executed=False,original_checker_bytes_changed=False)
 data=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();dump(O/'summary.json',{k:v for k,v in report.items()if k not in('rows','inputs')})
 with (Q/'component-probe-v1.json.gz').open('xb')as f:
  with gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0,compresslevel=6)as g:g.write(data)
  f.flush();os.fsync(f.fileno())
 assert gzip.decompress((Q/'component-probe-v1.json.gz').read_bytes())==data
 dump(Q/'component-probe-v1-summary.json',dict(schema=report['schema'],status=report['status'],stages=[{k:v for k,v in r.items()if k not in('proof','traceback')}for r in rows],complete_report=dict(bytes=len(data),sha256=sha(data)),compressed_report=dict(bytes=(Q/'component-probe-v1.json.gz').stat().st_size,sha256=sha((Q/'component-probe-v1.json.gz').read_bytes())),native_executed=False))
if __name__=='__main__':main()
