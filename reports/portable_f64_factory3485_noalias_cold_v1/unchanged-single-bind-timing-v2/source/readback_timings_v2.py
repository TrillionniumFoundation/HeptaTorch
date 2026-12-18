import base64, hashlib, json, zlib
from pathlib import Path

ROOT = Path('/workspace/scratch/c10d27f434b9/heptatorch-noalias-pair-reader-c10d-v1')
CHUNKS = ROOT / 'timing6178-preserved-chunks'
OUT = Path('/dev/shm/heptatorch-noalias-pair-timing-publication-c10d-v1/restored-v2')

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def response(path):
    obj = json.loads(path.read_bytes())
    data = base64.b64decode(obj['data_base64'], validate=True)
    assert digest(data) == obj['chunk_sha256']
    assert obj['next_offset'] == obj['offset'] + len(data)
    return obj, data

def put(path, data):
    if path.exists():
        assert path.read_bytes() == data
    else:
        path.write_bytes(data)

def main():
    OUT.mkdir(exist_ok=True)
    record, raw = response(CHUNKS / 'preservation.json')
    assert record['offset'] == 0 and record['eof'] is True
    assert len(raw) == 3777 and digest(raw) == '3eaea0660dee7c73b50d17dd8c748a0f40d37ccb2b8999e7694a6aaa4c361bf3'
    put(OUT / 'preservation.json', raw)
    manifest = json.loads(raw)
    recovered = []
    for name, item in sorted(manifest['originals'].items()):
        if name == 'all-call-timings.json':
            selected = [CHUNKS / ('allcalls-%03d.json' % i) for i in range(20)]
        else:
            selected = [CHUNKS / (name + '.gz.response.json')]
        blocks = []; offset = 0; version = None
        for index, path in enumerate(selected):
            block, data = response(path)
            if version is None:
                version = block['version']
            assert block['version'] == version
            assert block['offset'] == offset and block['size'] == item['gzip']['bytes']
            assert block['path'] == item['gzip']['path']
            assert block['eof'] is (index == len(selected) - 1)
            blocks.append(data); offset += len(data)
        encoded = b''.join(blocks)
        assert len(encoded) == item['gzip']['bytes'] and digest(encoded) == item['gzip']['sha256']
        decompressor = zlib.decompressobj(31)
        decoded = decompressor.decompress(encoded) + decompressor.flush()
        assert decompressor.eof and not decompressor.unused_data and not decompressor.unconsumed_tail
        assert len(decoded) == item['original']['bytes'] and digest(decoded) == item['original']['sha256']
        put(OUT / (name + '.gz'), encoded)
        put(OUT / name, decoded)
        recovered.append({'name':name,'compressed':item['gzip'],'decoded':item['original'],'chunk_version':version,'chunks':len(selected),'complete_decoded_bytes_and_crc_eof_verified':True})
    assert (OUT/'report.json').read_bytes() == (ROOT/'timing6178-report.json').read_bytes()
    assert (OUT/'executed-timing.py').read_bytes() == (ROOT/'timing-v2.py').read_bytes()
    report={'schema':'heptatorch.noalias3485.timing-originals-offhost-readback.v1','status':'PASS_COMPLETE_THREE_ORIGINALS_TRANSPORT_ONLY','originals':recovered,'compiler_executed':False,'native_executed':False,'Torch_executed':False,'source_reader_reexecuted':False,'original605d_timeout_unchanged':True,'pair_qualified':False}
    put(OUT/'offhost-readback.json', (json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps({'status':report['status'],'files':len(recovered),'decoded_bytes':sum(x['decoded']['bytes'] for x in recovered)},sort_keys=True))

if __name__ == '__main__':
    main()
