#!/usr/bin/env python3
"""Run the exact original source-envelope parser and partitioner, no compiler."""
from pathlib import Path
import hashlib,json,sys,types,time

HERE=Path(__file__).resolve().parent
ORIGIN=HERE/'original-parser-basis'
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def deny(event,args):
 if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp','socket.connect','resource.prlimit','resource.setrlimit'):raise RuntimeError('local parser only: '+event)
 if event=='import' and args and (args[0]=='torch' or args[0].startswith('torch.')):raise RuntimeError('no Torch import')
def main():
 need(len(sys.argv)==3,'source-directory fresh-result')
 source=Path(sys.argv[1]);dest=Path(sys.argv[2]);need(not dest.exists(),'fresh local result')
 basis_raw=(ORIGIN/'basis.json').read_bytes()
 need(sha(basis_raw)=='9faecd0170fd5a2cc7f781ccc86530a09ecb41c631584bd66817f47bff309ff3','whole original parser basis')
 aux=json.loads(basis_raw)['files']
 prefix='portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/'
 tools_root=ORIGIN/prefix
 pins={}
 def load(name,alias):
  path=tools_root/name;raw=path.read_bytes();row=aux[prefix+name]
  need(len(raw)==row['bytes'] and sha(raw)==row['sha256'] and raw==row['text'].encode(),'original tool whole bytes')
  pins[str(path)]=dict(bytes=len(raw),sha256=sha(raw))
  module=types.ModuleType(alias);module.__file__=str(path);sys.modules[alias]=module
  exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
  return module
 sys.addaudithook(deny);started=time.monotonic()
 build=load('build_portable.py','local_vjp166_frozen_build')
 part=load('partition_portable.py','local_vjp166_frozen_partition')
 raw=(source/'aggregate.hepta').read_bytes();deriv=json.loads((source/'whole-derivation.json').read_bytes())
 need(sha(raw)==deriv['candidate']['sha256'] and len(raw)==deriv['candidate']['bytes'],'whole candidate')
 rng=aux['portable/HeptaTorch/tools/current_runtime/source/units/rng03.hepta']['text'].encode()
 owners=aux[prefix+'owners.hepta']['text'].encode()
 need(sha(rng)==build.SUPPORT['rng03'] and sha(owners)==build.SUPPORT['owners'],'exact support sources')
 parsed=build.parse_source(raw)
 units=part.partition(raw,rng,owners,'rankn_floating_view_vjp1556')
 manifest=dict(schema='heptatorch.complete-runtime-source.v1',name='rankn_floating_view_vjp1556',runtime=dict(path='runtime.hepta',sha256=sha(raw),**{k:parsed[k]for k in ('functions','blocks','instructions')}),units=[dict(name=n,path=n+'.hepta',sha256=sha(b))for n,b in units])
 virtual=source/'virtual-partition';whole={virtual/'runtime.hepta':raw};whole.update({virtual/(n+'.hepta'):b for n,b in units})
 def bind(path,digest):
  b=whole[path];need(sha(b)==digest,'whole unit source');return b
 checked,checked_units,summary=build.check_sources(manifest,virtual,bind)
 need(checked==raw and len(checked_units)==len(units) and parsed['functions']==deriv['functions'],'complete source coverage')
 result=dict(status='PASS_LOCAL_ORIGINAL_ENVELOPE_PARSER_AND_PARTITION_ONLY',candidate=deriv['candidate'],source_summary=summary,whole_manifest=manifest,tool_inputs=pins,support_sha256=build.SUPPORT,limits=build.LIMITS,seconds=time.monotonic()-started,compiler_executed=False,HIA_executed=False,Torch_executed=False,remote_SOURCE_executed=False,full_HIA_SSA_semantics_claimed=False)
 encoded=js(result)
 with dest.open('xb')as f:f.write(encoded)
 need(dest.read_bytes()==encoded,'complete local result')
 print(json.dumps(dict(status=result['status'],functions=parsed['functions'],units=len(units),result=str(dest),bytes=len(encoded),sha256=sha(encoded)),sort_keys=True),flush=True)
if __name__=='__main__':main()
