#!/usr/bin/env python3
"""Decode and verify every original JSON byte without running HIA or Torch."""
import argparse,base64,hashlib,json,lzma,pathlib

def checked(path,pin):
    raw=path.read_bytes()
    if len(raw)!=pin['bytes'] or hashlib.sha256(raw).hexdigest()!=pin['sha256']:
        raise ValueError('complete input identity mismatch: '+str(path))
    return raw

def read(root,output=None):
    root=pathlib.Path(root)
    census=json.loads((root/'publication-files.json').read_bytes())
    if len({x['name'] for x in census})!=len(census):raise ValueError('duplicate complete file')
    for x in census:checked(root/x['name'],x)
    index=json.loads((root/'evidence-index.json').read_bytes())
    if output is not None:pathlib.Path(output).mkdir(parents=True,exist_ok=False)
    reports={}
    for name,pin in index['records'].items():
        parts=[checked(root/x['name'],x).decode('ascii').strip() for x in pin['parts']]
        packed=base64.b64decode(''.join(parts),validate=True)
        if len(packed)!=pin['xz_bytes'] or hashlib.sha256(packed).hexdigest()!=pin['xz_sha256']:
            raise ValueError('complete compressed identity mismatch: '+name)
        decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=decoder.decompress(packed)
        if not decoder.eof or decoder.unused_data or len(raw)!=pin['bytes'] or hashlib.sha256(raw).hexdigest()!=pin['sha256']:
            raise ValueError('complete original identity or EOF mismatch: '+name)
        report=json.loads(raw)
        if report.get('status')!=pin['status']:raise ValueError('original status mismatch: '+name)
        if output is not None:(pathlib.Path(output)/name).write_bytes(raw)
        reports[name]={'bytes':len(raw),'sha256':pin['sha256'],'status':report.get('status')}
    return {'status':'PASS_COMPLETE_ORIGINAL_RECORD_BYTES','records':reports,'native_executed':False,'Torch_executed':False}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=pathlib.Path,default=pathlib.Path(__file__).resolve().parent);p.add_argument('--output',type=pathlib.Path);a=p.parse_args();print(json.dumps(read(a.root,a.output),sort_keys=True,indent=2))
