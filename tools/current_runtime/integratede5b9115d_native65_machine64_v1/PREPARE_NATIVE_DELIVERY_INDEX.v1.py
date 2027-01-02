#!/usr/bin/env python3
"""Select complete existing native/machine records without starting execution."""
import base64, hashlib, json
from pathlib import Path
B = Path('/workspace/library-files/heptatorch-execution-cp175/root-integrated-runtime-v5')
T = Path('/tmp/heptatorch-root-integrated-runtime-v5')
PREFIX = 'tools/current_runtime/integratede5b9115d_native65_machine64_v1'
rows = []
def add(source, relative):
    raw = source.read_bytes()
    raw.decode('utf-8')
    rows.append({'path': PREFIX+'/'+relative, 'local_path': str(source), 'bytes': len(raw),
                 'sha256': hashlib.sha256(raw).hexdigest(),
                 'sha': hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()})
for source in sorted((T/'native-custody-v1').iterdir()):
    if source.is_file() and (source.suffix == '.b64' or source.name in ('CAPTURE_REPORT.json','COMPLETE_ORIGINALS.MANIFEST.json')):
        add(source, 'capsule/'+source.name)
assert sum(row['path'].endswith('.b64') for row in rows) == 84
for directory in ['durable-native-core','native-capture-process-v1','machine-process-v1',
                  'durable-complete-machine','machine-process-v2','machine-v2',
                  'native-binding-controls-v1','native-binding-v1','native-binding-process-v1']:
    for source in sorted((B/directory).rglob('*')):
        if source.is_file():
            relative = str(source.relative_to(B))
            if source.suffix == '.zlib':
                carrier = T/'delivery-carriers'/relative
                carrier = carrier.with_name(carrier.name+'.b64')
                carrier.parent.mkdir(parents=True, exist_ok=True)
                encoded = base64.b64encode(source.read_bytes())+b'\n'
                with carrier.open('xb') as f:
                    assert f.write(encoded) == len(encoded)
                assert base64.b64decode(carrier.read_bytes().strip(), validate=True) == source.read_bytes()
                add(carrier, relative+'.b64')
            else:
                add(source, relative)
for name in ['RUN_NATIVE65.v1.py','PREPARE_NATIVE65.v1.py','NATIVE65_CONTROL_RELATION.json',
             'NATIVE_COMPLETE_SELECTION.json','PREPARE_MACHINE64.v1.py','MACHINE_PREPARER_RELATION.json',
             'PREPARE_MACHINE_CENSUS.v2.py','PREPARE_MACHINE_CENSUS.v3.py',
             'ALL64_IMPORTED_CALL_CENSUS.v2.json','PREPARE_NATIVE_DELIVERY_INDEX.v1.py']:
    add(B/name, name)
assert len({row['path'] for row in rows}) == len(rows)
target = B/'NATIVE_DELIVERY_INDEX.v1.json'
assert not target.exists()
record = {'schema':'heptatorch.integratede5b9115d.native-delivery-index.v1', 'prefix':PREFIX,
          'files':rows,'payload_files':len(rows),'payload_bytes':sum(row['bytes'] for row in rows)}
target.write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
print(json.dumps({'status':'PASS_COMPLETE_EXISTING_NATIVE_AND_MACHINE_SELECTION',
                  'files':len(rows),'bytes':record['payload_bytes'],'index':str(target)}))
