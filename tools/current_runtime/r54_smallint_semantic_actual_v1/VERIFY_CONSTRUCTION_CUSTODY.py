"""Verify exact, version-pinned original H responses without regenerating result JSON."""
import base64, hashlib, json, struct, sys, zlib
from pathlib import Path

H = '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
REMOTE = H + '/r54-smallint-semantic-construction-v1'
ROWS = {
 'REPORT': ('REPORT.json', 173701, 'a7367b30c1e5c32b57067b59c6e88dbe821e71148acaead54315eb92a3de723f'),
 'READBACK': ('COMPLETE_INPUT_READBACK.json', 299115, '90e934688f9687473d221cf3946b4548bbe3e8fd9bbfddf02b6e2d856d1a46bf'),
 'NEGATIVES': ('COMPLETE_CONSTRUCTION_NEGATIVES.json.zlib', 175595, '255c234fb0dc044caf3f37602b59af066231a9bdd49ec80e15b9cdf8672da317'),
}
DECODED = dict(bytes=1429596, sha256='8e32dc865749ec99dbd1645f3011627839f82a7bdadb15f28cd453553da74d7a')

def need(v, m):
 if not v: raise AssertionError(m)

def pin(b):
 return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())

def unique(pairs):
 r = {}
 for k, v in pairs:
  need(k not in r, 'duplicate JSON key')
  r[k] = v
 return r

def parse(b):
 return json.loads(b, object_pairs_hook=unique, parse_constant=lambda s: (_ for _ in ()).throw(ValueError(s)))

def write_exact(p, b):
 if p.exists(): need(p.read_bytes() == b, 'existing exact local artifact ' + p.name)
 else:
  with p.open('xb') as f: f.write(b)

def main(directory):
 d = Path(directory); receipts = []; files = {}; parsed = {}
 def raw(name):
  b = (d / name).read_bytes(); outer = parse(b)
  need(not outer.get('isError', False), 'successful original MCP response ' + name)
  texts = [x['text'] for x in outer['content'] if x['type'] == 'text']
  need(len(texts) == 1, 'one complete original MCP text')
  value = parse(texts[0])
  receipts.append(dict(name=name, **pin(b)))
  return value
 for label, (filename, length, sha) in ROWS.items():
  before = raw(label + '_FILE_INFO_BEFORE.raw.json')
  after = raw(label + '_FILE_INFO_AFTER.raw.json')
  need(before == after, 'entire pre/post file_info identity ' + label)
  need(before['path'] == REMOTE + '/' + filename and before['size'] == length and before['sha256'] == sha,
       'fixed complete file identity ' + label)
  need(before['metadata']['link_count'] == 1, 'original single-link file')
  chunks = []; offset = 0; chunk_records = []
  while offset < length:
   name = label + '_BINARY_READ_' + str(offset).zfill(8) + '.raw.json'
   row = raw(name)
   need(row['path'] == before['path'] and row['version'] == before['version'] and row['size'] == length,
        'same version for every complete chunk')
   b = base64.b64decode(row['data_base64'], validate=True)
   need(row['offset'] == offset and len(b) == min(65536, length-offset), 'exact consecutive chunk range')
   need(hashlib.sha256(b).hexdigest() == row['chunk_sha256'], 'independent whole chunk SHA256')
   offset += len(b)
   need(row['next_offset'] == offset and row['eof'] is (offset == length), 'exact next offset and final EOF')
   chunks.append(b); chunk_records.append(dict(raw=name, offset=row['offset'], eof=row['eof'], **pin(b)))
  b = b''.join(chunks)
  need(pin(b) == dict(bytes=length, sha256=sha), 'whole original byte stream ' + label)
  write_exact(d / filename, b)
  files[label] = dict(path=before['path'], version=before['version'], local_file=filename, **pin(b), chunks=chunk_records)
  if label != 'NEGATIVES': parsed[label] = parse(b.decode('utf-8', 'strict'))
  else:
   inflater = zlib.decompressobj(); decoded = inflater.decompress(b, DECODED['bytes']+1)
   need(inflater.eof and not inflater.unused_data and not inflater.unconsumed_tail and inflater.flush() == b'',
        'strict complete single zlib stream and no trailing bytes')
   need(pin(decoded) == DECODED, 'whole bounded decoded length and SHA256')
   need(struct.unpack('>I', b[-4:])[0] == zlib.adler32(decoded), 'complete original Adler32 trailer')
   parsed[label] = parse(decoded.decode('utf-8', 'strict'))
   write_exact(d / 'COMPLETE_CONSTRUCTION_NEGATIVES.json', decoded)
   files[label]['decoded'] = DECODED
 r = parsed['REPORT']
 need(r['schema'] == 'r54.smallint.complete-semantic-owner-union-inputs-report.v1' and
      r['status'] == 'PASS_COMPLETE_SMALLINT_SEMANTIC_OWNER_INPUT_CONSTRUCTION_ONLY', 'actual construction status')
 need(r['negative_controls'] == dict(previous=8,current=8,total=16), 'full original and current negative populations')
 need(r['counts'] == dict(physical=dict(functions=4470,blocks=44363,instructions=211358),
      semantic=dict(functions=4470,blocks=44456,instructions=211686),owner_functions=132,owner_helpers=14,
      original_baseline_functions=4456), 'actual complete construction counts')
 need(r['stable_input_count'] == 240 and r['complete_read_count'] == 480, 'all actual first and final input reads')
 need(r['resource'] == dict(cpu_seconds=60,wall_seconds=90,memory_bytes=2147483648), 'unchanged construction resource')
 need(r['semantic_models_executed'] is False and r['compiler_linker_native_executed'] is False and
      r['full_SOURCE_admission'] is None, 'construction does not grant model or SOURCE qualification')
 for label, key in [('READBACK','complete_input_readback'),('NEGATIVES','negative_controls')]:
  row = r['outputs'][key]
  if label == 'NEGATIVES':
   need(row['decoded'] == DECODED, 'actual negative decoded identity'); row = row['compressed']
  need(row == {k:files[label][k] for k in ['path','bytes','sha256']}, 'report exact result cross-reference')
 negative = parsed['NEGATIVES']
 need(set(negative) == {'previous','current'}, 'two complete negative groups')
 for name, group in negative.items():
  need(group['count'] == 8 and len(group['controls']) == 8 and all(x['rejected'] is True for x in group['controls']),
       'all actual complete negatives ' + name)
 result = dict(schema='r54.smallint.construction-original-response-custody.v1', status='PASS_COMPLETE_ORIGINAL_BYTES',
  checker=pin(Path(__file__).read_bytes()), files=files, original_MCP_receipts=receipts,
  negative_groups={n:dict(count=v['count'], control_keys=[list(c) for c in v['controls']]) for n,v in negative.items()},
  readback_keys=list(parsed['READBACK']), integer_lexemes_preserved_in_original_MCP=True,
  original_json_bytes_retained=True, decoded_result_not_reserialized=True,
  semantic_models_executed=False, full_SOURCE_admission=None)
 encoded=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 write_exact(d / 'COMPLETE_CUSTODY_CHECK.json', encoded)
 print(json.dumps(dict(status=result['status'], files=len(files), original_MCP_receipts=len(receipts),
  negatives=16, report=pin(encoded), readback_keys=result['readback_keys']),sort_keys=True))

if __name__ == '__main__': main(sys.argv[1])
