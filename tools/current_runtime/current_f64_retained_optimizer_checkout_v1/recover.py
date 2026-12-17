"""Recover the complete recorded HIA ancestors from this Git checkout only."""
import base64
import hashlib
import json
import lzma
import re
import stat
from pathlib import Path

EVIDENCE = Path('tools/current_runtime/current_saved3125_v1/evidence/complete-final-source-and-H-paired-v1')
BASE = dict(bytes=9998305, sha256='7103ec39d86ad66a9ec271491e272d0b25b9dfdbdd4cfee385a4a546aaeb5397')
BASE_XZ = dict(bytes=752784, sha256='fc83c129b65cfd1a98330830fd00b5b1c31fb9a690f87fff593c0a3c0aecb034')
TRANSPORT = dict(bytes=289000, sha256='afddbd711a3e6236f539b0458e85f2202450e3e8a8b1b511478b0abcd21aeb32')
EXPANDED = dict(bytes=3505458, sha256='4c23013996a10d9b4dba5267f03a46667784fdff0a6205da33447ff1c677cd21')
TARGETS = {
 '2812.hepta': dict(bytes=9219023, sha256='768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b'),
 '3061.hepta': dict(bytes=10020515, sha256='c141ca5a04e48b3e8cafdaefbb32b7dca699d319b05fa136c5f4ba4161f53393'),
 '3112.hepta': dict(bytes=10173445, sha256='2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17'),
 '3118.hepta': dict(bytes=10198862, sha256='2f459dee64084f28ef26bacbb47f25bab8c6a634d96bb5e9a712372ae287a05d'),
 '3125.hepta': dict(bytes=10237090, sha256='16456ce6bc379aca3f721c98f5e2fd059d9549bf3faa7d0d5641967ea38f14d5'),
}
PATTERN = re.compile(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n', re.M)

def need(value, message):
 if not value:
  raise ValueError(message)

def pin(raw):
 return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path):
 path = Path(path)
 before = path.lstat()
 need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(), 'ordinary single-link source: ' + str(path))
 raw = path.read_bytes()
 after = path.lstat()
 need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')), 'stable entire source: ' + str(path))
 return raw

def unique(items):
 result = {}
 for key, value in items:
  need(key not in result, 'unique JSON key')
  result[key] = value
 return result

def parse(raw):
 return json.loads(raw, object_pairs_hook=unique)

def relative(value):
 path = Path(value)
 need(not path.is_absolute() and '..' not in path.parts and str(path) == value, 'canonical bounded relative source')
 return path

def unpack(raw, expected):
 decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=512 << 20)
 expanded = decoder.decompress(raw, max_length=expected['bytes'] + 1)
 need(decoder.eof and not decoder.unused_data and pin(expanded) == expected, 'full XZ integrity, EOF and expected expanded bytes')
 return expanded

def functions(raw, count):
 rows = list(PATTERN.finditer(raw))
 bodies = {row[1].decode(): row[0] for row in rows}
 need(len(bodies) == len(rows) == len(re.findall(rb'^fn ', raw, re.M)) == count, 'complete unique HIA function census')
 return bodies

def recover(project, output):
 request_path = project / EVIDENCE / 'request.json'
 base_path = project / EVIDENCE / 'base3056.hepta.xz.base64'
 request_raw, base_encoded = read(request_path), read(base_path)
 need(pin(request_raw) == dict(bytes=397696, sha256='0bfe8be2049411d495ae6f70f627de74a24771df0addf36ed0ffe5179d90d50a'), 'whole original transport container')
 need(pin(base_encoded) == dict(bytes=1003713, sha256='020027b1e09f50a8e67b48470ca49425650f69d1101133dde60f9d74e3022924'), 'whole Git-preserved base encoding')
 payload = parse(parse(request_raw)['stdin'])
 need(set(payload) == {'xz_base64','controller'}, 'exact original transport fields')
 packed = base64.b64decode(payload['xz_base64'], validate=True)
 need(pin(packed) == TRANSPORT, 'complete frozen source transport')
 packet = parse(unpack(packed, EXPANDED))
 need(packet['schema'] == 'heptatorch.current-saved3125.whole-function-lossless-transfer.v2', 'complete fixed transport schema')
 base_xz = base64.b64decode(base_encoded.strip(), validate=True)
 need(pin(base_xz) == BASE_XZ, 'complete Git base XZ')
 base = unpack(base_xz, BASE)
 originals = functions(base, 3056)
 need({k:packet['base'][k] for k in ('bytes','sha256')} == BASE and packet['base']['functions'] == 3056, 'transport base identity')
 literals = {}
 for digest, record in packet['literals'].items():
  body = record['content'].encode()
  need(pin(body) == {k:record[k] for k in ('bytes','sha256')} and digest == record['sha256'], 'entire literal body')
  literals[digest] = body
 need(len(literals) == 247 and len(packet['targets']) == 5 and len(packet['files']) == 38, 'all original transport populations')
 producer_pins = {}
 for record in packet['files']:
  part = relative(record['path'])
  need(str(part) not in producer_pins, 'unique original producer')
  body = record['content'].encode()
  need(pin(body) == {k:record[k] for k in ('bytes','sha256')} and read(project / part) == body, 'entire original producer agrees with Git checkout: ' + str(part))
  producer_pins[str(part)] = pin(body)
 restored = {}
 for target in packet['targets']:
  name = target['path']
  need(name in TARGETS and name not in restored, 'exact unique ancestor population')
  parts = []
  for segment in target['segments']:
   if 'base_function' in segment:
    need(set(segment) == {'base_function','bytes','sha256'} and segment['base_function'] in originals, 'whole original function reference')
    body = originals[segment['base_function']]
    need(pin(body) == {k:segment[k] for k in ('bytes','sha256')}, 'whole original function identity')
   else:
    need(set(segment) == {'literal_sha256'} and segment['literal_sha256'] in literals, 'complete literal reference')
    body = literals[segment['literal_sha256']]
   parts.append(body)
  source = b''.join(parts)
  need(pin(source) == TARGETS[name] == {k:target[k] for k in ('bytes','sha256')}, 'every reconstructed source byte')
  count = int(Path(name).stem)
  need(target['functions'] == count, 'exact ancestor function population')
  functions(source, count)
  restored[name] = source
 need(set(restored) == set(TARGETS), 'all five complete ancestors reconstructed')
 need(read(request_path) == request_raw and read(base_path) == base_encoded, 'both original transport containers unchanged')
 output.mkdir(parents=True, exist_ok=False)
 (output / '3056.hepta').write_bytes(base)
 for name, source in restored.items():
  (output / name).write_bytes(source)
 report = dict(schema='heptatorch.current3146.checkout-full-ancestor-recovery.v1', status='PASS_COMPLETE_ANCESTOR_BYTES',
  base=BASE, ancestors=TARGETS, exact_original_producers=producer_pins,
  entire_nonfunction_gaps_retained=True, historical_controller_executed=False,
  network_access_used=False, remote_runtime_or_temporary_paths_used=False,
  native_executed=False, Torch_executed=False)
 return report
