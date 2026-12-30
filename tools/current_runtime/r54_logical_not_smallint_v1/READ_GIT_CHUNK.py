from pathlib import Path
import base64, hashlib, json, sys
d, index, offset = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rows = json.loads((d / 'REQUEST.json').read_bytes())
r = rows[index]
b = Path(r['path']).read_bytes()
assert len(b) == r['bytes'] and hashlib.sha256(b).hexdigest() == r['sha256']
assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest() == r['git_blob_sha1']
assert offset >= 0 and offset <= len(b) and offset % 49152 == 0
part = b[offset:offset+49152]
end = offset+len(part)
print(json.dumps({'data_base64':base64.b64encode(part).decode(),'next_offset':end,'eof':end==len(b)}))
