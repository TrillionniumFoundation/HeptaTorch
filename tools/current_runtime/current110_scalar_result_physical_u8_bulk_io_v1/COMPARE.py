import hashlib,json,re,resource,runpy,signal,time
from pathlib import Path
R=Path(__file__).resolve().parent
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90)
started=time.monotonic()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
code=(R/'FROZEN_BOOTSTRAP.py').read_bytes()
assert pin(code)==dict(bytes=17473,sha256='879feb59b2a90f42583fbda5809b83f403d1c063a48570ab46ed2b20bc83d34c')
ns=runpy.run_path(str(R/'FROZEN_BOOTSTRAP.py'))
restored=ns['restore_source'](R,R,json.loads((R/'LOCAL_SOURCE_LOOKUP.json').read_bytes()))
A=Path('/tmp/heptatorch-scalar-runtime52999943024-capture-v1/artifact')
paths={'baseline':A/'restored','scalar':A/'preparation/package','bulk':R/'v5-source/package'}
sources={k:(v/'source82/tools/current_runtime/source/runtime.hepta').read_bytes()for k,v in paths.items()}
def functions(raw):
 out={}
 for m in re.finditer(rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\(',raw,re.M):
  name=m[1].decode();assert name not in out
  end=raw.index(b'\nend\n',m.start())+5;out[name]=raw[m.start():end]
 return out
maps={k:functions(v)for k,v in sources.items()};base=maps['baseline'];deltas={}
assert len(base)==4470 and len(maps['scalar'])==4482 and len(maps['bulk'])==4470
for k in ('scalar','bulk'):
 value=maps[k];changed=sorted(n for n in base.keys()&value.keys()if base[n]!=value[n])
 deltas[k]=dict(changed=[dict(name=n,before=pin(base[n]),after=pin(value[n]))for n in changed],added=sorted(value.keys()-base.keys()),removed=sorted(base.keys()-value.keys()))
overlap=sorted({r['name']for r in deltas['scalar']['changed']}&{r['name']for r in deltas['bulk']['changed']})
report=dict(schema='heptatorch.root.scalar-bulk-whole-source-comparison.v1',status='PASS_COMPLETE_SOURCE_COMPARISON',source_restoration=restored,aggregate_sources={k:pin(v)for k,v in sources.items()},deltas=deltas,changed_function_overlap=overlap,elapsed_seconds=time.monotonic()-started,source_lookup_paths_relocated_only=True,native_executed=False,model_executed=False,qualification_transferred=False)
(R/'SOURCE_COMPARISON.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=report['status'],deltas=deltas,overlap=overlap,seconds=report['elapsed_seconds'])))
