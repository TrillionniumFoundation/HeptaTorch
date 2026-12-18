#!/usr/bin/env python3
"""Inspect every original source-domain component on exact current3395; no native qualification."""
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import time
import traceback
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OUT=ROOT.parent/'inspection'
SOURCE=Path('/tmp/HeptaTorch-training-f32-joint3395-source-v1/source/aggregate.hepta')
CANONICAL=Path('/tmp/HeptaTorch-joint3395-full35-complete-inputs-v1/repository/tools/current_runtime/source/runtime.hepta')
CURRENT_SHA='fc490a6d79ef389fb86b2fa4ba7a398589ef7931a8bfe0477a0bd8403ea86795'
CANONICAL_SHA='aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
BASIS=ROOT/'tools/current_runtime/successor_image16_v1'
PINS={
  "command_dispatch.py": "753fb63c8a8e0315864338a6b395a03cc0da4cec0cc2859a87936dd0db5102b5",
  "command_routes_basis.py": "75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9",
  "bounded_guard.py": "573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6"
}

def need(value, message):
    if not value: raise ValueError(message)

def sha(raw): return hashlib.sha256(raw).hexdigest()
def encoded(value): return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def identity(path):
    a=path.stat();raw=path.read_bytes();b=path.stat()
    fields=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
    need(path.resolve(strict=True)==path and a.st_nlink==1 and all(getattr(a,k)==getattr(b,k) for k in fields),'complete canonical unchanged file')
    return dict(path=str(path),bytes=len(raw),sha256=sha(raw),physical={k:getattr(b,k) for k in fields})

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated source interpretation')
    need(sys.version_info[:2]==(3,12),'original CPython3.12 source semantics')
    os.umask(0o022);started=time.monotonic()
    mem=[x.split() for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')]
    need(len(mem)==1 and mem[0][2]=='kB' and int(mem[0][1])*1024>=2<<30 and shutil.disk_usage(ROOT.parent).free>=2<<30,'two GiB source-only startup reserves')
    paths=[Path(__file__).resolve(),SOURCE,CANONICAL]+[BASIS/name for name in PINS]
    before={str(p):identity(p) for p in paths}
    for name,digest in PINS.items():need(before[str(BASIS/name)]['sha256']==digest,'complete original helper pin')
    source=SOURCE.read_bytes();canonical=CANONICAL.read_bytes()
    need((len(source),sha(source))==(11117635,CURRENT_SHA) and sha(canonical)==CANONICAL_SHA,'exact complete current/historical sources')
    mod=types.ModuleType('actual3395_complete_original_dispatch_inspection');mod.__file__=str(BASIS/'command_dispatch.py')
    sys.modules[mod.__name__]=mod
    exec(compile((BASIS/'command_dispatch.py').read_bytes(),mod.__file__,'exec',dont_inherit=True,optimize=0),mod.__dict__)
    actual,old=mod.functions(source),mod.functions(canonical)
    need((len(actual),len(old))==(3395,800),'complete source populations')
    basis=mod.load(BASIS/'command_routes_basis.py',PINS['command_routes_basis.py'],'actual3395_basis')
    guard=mod.load(BASIS/'bounded_guard.py',PINS['bounded_guard.py'],'actual3395_guard')
    tests={
      'retained_bodies':lambda:mod.retained_bodies(actual,old,basis),
      'command_prefixes':lambda:mod.command_prefixes(actual,guard),
      'command_family_suffix':lambda:mod.command_family_suffix(actual,guard,basis),
      'frame_family_induction':lambda:mod.frame_family_induction(actual,old,guard,basis),
      'entry_protocol':lambda:mod.entry_protocol(actual,old,basis),
      'lookup_domains':lambda:mod.lookup_domains(actual,old,guard),
      'command_argument_domain':lambda:mod.command_argument_domain(actual,old,basis),
      'predicate_routes':lambda:basis.predicate_routes(actual),
      'to_command_routes':lambda:basis.to_command_routes(actual['to_command'],old['to_command']),
      'logical_previous_route':lambda:basis.logical_previous_route(actual,old),
      'original_owner_offset_path':lambda:basis.original_owner_offset_path(actual,old),
      'resource_binary_path':lambda:basis.resource_binary_path(actual,old)}
    results={}
    for name,fn in tests.items():
        try: results[name]=dict(status='PASS_ORIGINAL_COMPONENT_ONLY',proof=fn())
        except Exception as exc:
            results[name]=dict(status='ORIGINAL_COMPONENT_REJECTED_CURRENT',exception_type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc())
    calls={name:set(re.findall(rb'"function":"([A-Za-z_][A-Za-z_0-9]*)"',body)) for name,body in actual.items()}
    calls={n:{x.decode() for x in v} for n,v in calls.items()}
    roots={n for n in actual if n=='binary' or n=='command_argument' or n.endswith('previous_binary') or n.endswith('previous_command_argument')}
    roots.update(n for n in ('entry','ua2019_entry','ua_frame_family','ua_family','frame_valid','rankn_previous_public_node','ranknf64suffix_graph','valid','scalar_peek_public','rankn_previous_valid','rankn_previous_scalar_peek_public','command','to_command') if n in actual)
    selected=set(roots)
    for _ in range(2):
        selected.update(c for n in list(selected) for c in calls[n] if c in actual)
    selected.update(n for n in actual if n.endswith('previous_command'))
    bodies={n:dict(body=actual[n].decode(),bytes=len(actual[n]),sha256=sha(actual[n]),callees=sorted(calls[n])) for n in sorted(selected)}
    need(before=={str(p):identity(p) for p in paths},'every source and producer unchanged after complete static components')
    OUT.mkdir(exist_ok=False)
    body_raw=encoded(dict(schema='heptatorch.actual3395.current-route-bodies.v1',source_sha256=CURRENT_SHA,functions=3395,roots=sorted(roots),selected=bodies))
    (OUT/'complete-route-bodies.json').write_bytes(body_raw)
    report=dict(schema='heptatorch.actual3395.original-dispatch-component-inspection.v1',
      status='COMPLETED_STATIC_INSPECTION_NOT_QUALIFICATION',complete_source_sha256=CURRENT_SHA,
      canonical_source_sha256=CANONICAL_SHA,source_functions=3395,canonical_functions=800,
      components=results,complete_route_bodies=dict(path=str(OUT/'complete-route-bodies.json'),bytes=len(body_raw),sha256=sha(body_raw),functions=len(bodies)),
      all_source_and_producer_inputs_unchanged=True,inputs=before,
      native_executed=False,Torch_executed=False,original33_executed=False,original35_qualified=False,
      elapsed_seconds=time.monotonic()-started)
    raw=encoded(report);(OUT/'report.json').write_bytes(raw)
    for name in ('report.json','complete-route-bodies.json'):
        compressed=gzip.compress((OUT/name).read_bytes(),mtime=0)
        (OUT/(name+'.gz')).write_bytes(compressed)
    summary=dict(status=report['status'],components={n:{k:v for k,v in row.items() if k in ('status','error','exception_type')} for n,row in results.items()},
       report=dict(bytes=len(raw),sha256=sha(raw)),bodies=report['complete_route_bodies'],
       compressed={name:dict(bytes=(OUT/name).stat().st_size,sha256=sha((OUT/name).read_bytes())) for name in ('report.json.gz','complete-route-bodies.json.gz')},
       native_executed=False,Torch_executed=False)
    (OUT/'summary.json').write_bytes(encoded(summary))
    print(json.dumps(summary,sort_keys=True),flush=True)

if __name__=='__main__':main()
