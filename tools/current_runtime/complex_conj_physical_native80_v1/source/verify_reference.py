"""Independently reassemble the exact original oracle from all five read SDKs."""
import argparse,base64,hashlib,json,lzma
from pathlib import Path
EXPECTED=dict(bytes=288514,sha256='1cea45328554fd9a4e9cb2d03cf5ff78e6fa4c47e987b32fa508fa20d2c5e9c0')
VERSION='66306:107545710:288514:1797830707421081915:1797830707421081915'
PATH='/var/tmp/HeptaTorch-complex-conj-physical-v1/oracle-v1/report.json'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def unpack(result):
    assert result['isError']is False and len(result['content'])==1 and result['content'][0]['type']=='text'
    return json.loads(result['content'][0]['text'])
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--reference',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    text=(a.reference/'full-read-sdk.json.xz.b64').read_bytes();assert text.endswith(b'\n')
    raw=base64.b64decode(text[:-1],validate=True);assert base64.b64encode(raw)+b'\n'==text
    assert pin(raw)==dict(bytes=10804,sha256='772335f8ce4c4666f2f315daedd46436215a4789b88a77805da6e228aba6f331')
    decoded=lzma.decompress(raw);assert pin(decoded)==dict(bytes=387432,sha256='e452ad5aeff1b5af75c6a3f55bb5c2993612bfa96927ecc9111a3070862f3367')
    sdk=json.loads(decoded);info=unpack(sdk['file_info']);assert info['path']==PATH and info['version']==VERSION
    assert info['size']==EXPECTED['bytes']and info['sha256']==EXPECTED['sha256']
    assert len(sdk['chunks'])==5
    parts=[];offset=0
    for number,result in enumerate(sdk['chunks']):
        chunk=unpack(result);assert chunk['path']==PATH and chunk['version']==VERSION and chunk['size']==EXPECTED['bytes']
        block=base64.b64decode(chunk['data_base64'],validate=True)
        assert hashlib.sha256(block).hexdigest()==chunk['chunk_sha256']
        assert chunk['offset']==offset and chunk['next_offset']==offset+len(block)
        assert chunk['eof']==(number==4);offset+=len(block);parts.append(block)
    report=b''.join(parts);assert pin(report)==EXPECTED and report==(a.reference/'torch64-report.json').read_bytes()
    result=dict(schema='heptatorch.conj.original-oracle-sdk-replay.v1',status='PASS',report=EXPECTED,
        chunks=5,original_path=PATH,original_version=VERSION,all_original_read_versions_equal=True,
        new_H_calls=0,new_torch_capture=False,full_original_torch_capture_archive_recovered=False)
    (a.output/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
