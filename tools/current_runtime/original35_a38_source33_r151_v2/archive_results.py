"""Archive already-completed original33 bytes without executing any observer."""
import base64
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path('/data/heptatorch-original35-a38-source33-r151-v2/source33-execution-r151-v2')
OUT = ROOT / 'second-result-archive-r151-v2'
EXECUTION = {'bytes':12272,'sha256':'0333181922b576ddaa7a062237306567ac5481eafb4d55c824e924b7790d7082'}


def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def read(path,expected):
    raw=path.read_bytes()
    if pin(raw)!=expected:
        raise ValueError('complete unchanged result mismatch: '+str(path))
    return raw


def main():
    OUT.mkdir(exist_ok=False)
    execution_raw=read(ROOT/'execution-report.json',EXECUTION)
    execution=json.loads(execution_raw)
    if execution['stage_count']!=33 or len(execution['failures'])!=2 or execution['terminal']['exit_code']!=1:
        raise ValueError('preserve the actual failed original33 run')
    rows=[]
    outputs=execution['outputs']
    for name in sorted(n for n in outputs if n.endswith('.json.gz')):
        raw_name=name[:-3]
        compressed=read(ROOT/'source33'/name,outputs[name])
        raw=read(ROOT/'source33'/raw_name,outputs[raw_name])
        if gzip.decompress(compressed)!=raw:
            raise ValueError('entire compressed/raw equality: '+name)
        rows.append(dict(path='source33/'+name,identity=pin(compressed),
                         uncompressed_path='source33/'+raw_name,uncompressed=pin(raw),
                         base64=base64.b64encode(compressed).decode()))
    if set(outputs)!={key for row in rows for key in (row['path'].split('/',1)[1],row['uncompressed_path'].split('/',1)[1])}:
        raise ValueError('every indexed output must be included exactly once')
    terminal=[]
    for name,expected in sorted(execution['terminal_files'].items()):
        raw=read(ROOT/'terminal'/name,expected)
        terminal.append(dict(path='terminal/'+name,identity=pin(raw),base64=base64.b64encode(raw).decode()))
    terminal.append(dict(path='execution-report.json',identity=pin(execution_raw),base64=base64.b64encode(execution_raw).decode()))
    package=dict(schema='heptatorch.original3397.source33-second-result-archive.r151.v2',
                 immutable_execution=EXECUTION,compressed_original_outputs=rows,
                 complete_terminal_files=terminal,original_stage_count=33,original_failures=execution['failures'],
                 original_exit_code=1,native_executed=False,Torch_executed=False,
                 proof_or_reference_reexecuted=False)
    raw=(json.dumps(package,sort_keys=True,separators=(',',':'))+'\n').encode()
    compressed=gzip.compress(raw,mtime=0)
    (OUT/'complete-results.json.gz').write_bytes(compressed)
    index=dict(schema=package['schema'],package=pin(raw),gzip=pin(compressed),
               complete_raw_outputs=len(outputs),archive_rows=len(rows),terminal_rows=len(terminal),
               entries=[{k:v for k,v in row.items() if k!='base64'} for row in rows+terminal],
               native_executed=False,Torch_executed=False,proof_or_reference_reexecuted=False)
    (OUT/'index.json').write_text(json.dumps(index,indent=2,sort_keys=True)+'\n')
    print(json.dumps({k:index[k] for k in ('package','gzip','complete_raw_outputs','archive_rows','terminal_rows')},sort_keys=True),flush=True)


if __name__=='__main__':
    main()
