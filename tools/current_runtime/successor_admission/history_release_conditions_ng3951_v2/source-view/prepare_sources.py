#!/usr/bin/env python3
"""Capture exact selected HIA bodies from the newly recovered complete basis."""
import hashlib,json,os,stat,sys
from pathlib import Path
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'source'))
import history_release_effects as M
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 basis=R/'basis';unit_raw={p.name:p.read_bytes() for p in sorted((basis/'units').glob('*.hepta'))}
 manifest=(basis/'manifest.json').read_bytes();definitions,resolutions,exports,units,calls=M.linked(unit_raw,manifest)
 projected=(basis/'runtime.hepta').read_bytes();aggregate=(basis/'full-aggregate.hepta').read_bytes()
 assert pin(projected)['sha256']==M.C.ACTUAL and pin(aggregate)['sha256']==M.C.FULL
 rows=[]
 for name in M.SELECTED:
  b=definitions[exports[name]];save(R/'inputs'/(name+'.hepta'),b)
  rows.append(dict(function=name,unit=exports[name][0],**pin(b)))
 result=dict(schema='heptatorch.history-release.v2.exact-source-capture',exact_selected_bodies=rows,
  projected=pin(projected),aggregate=pin(aggregate),manifest=pin(manifest),
  compiled_units=units,compiled_definitions=len(definitions),new_physical_basis=True,
  original_hia_modified=False,native_executed=False,source33_admitted=False)
 save(R/'source-capture.json',enc(result));print(json.dumps(dict(status='PASS_EXACT_FRESH_SOURCE_CAPTURE',bodies=len(rows),source_capture=pin(enc(result))),sort_keys=True))
if __name__=='__main__':main()
