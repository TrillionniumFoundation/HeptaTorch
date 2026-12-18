"""Preserve every byte of the observed native report in deterministic gzip."""
import gzip, hashlib, json, os, stat
from pathlib import Path

SOURCE = Path('/tmp/HeptaTorch-training-joint3368-retained96-native-v1/execution/report.json')
OUTPUT = Path('/tmp/HeptaTorch-retained96-joint3368-native-complete-transport-v1')
EXPECTED = {'bytes': 43075129, 'sha256': 'd0d2b4a44d405ec255e550c177591a9df37ddaebac64a5f71b5fe61daabe21fa'}

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def signature(value):
    return [value.st_dev, value.st_ino, value.st_mode, value.st_nlink, value.st_size, value.st_mtime_ns, value.st_ctime_ns]

before = SOURCE.lstat()
assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not SOURCE.is_symlink()
with SOURCE.open('rb') as stream:
    assert signature(os.fstat(stream.fileno())) == signature(before)
    raw = stream.read()
    assert signature(os.fstat(stream.fileno())) == signature(before)
assert signature(SOURCE.lstat()) == signature(before)
assert pin(raw) == EXPECTED
value = json.loads(raw)
assert value['status'] == 'PASS_96_NATIVE_F64_RETAINED_OPTIMIZER_INTERACTIONS'
compressed = gzip.compress(raw, compresslevel=9, mtime=0)
assert gzip.decompress(compressed) == raw
OUTPUT.mkdir(exist_ok=False)
with (OUTPUT/'complete-native-report.json.gz').open('xb') as stream:
    stream.write(compressed)
assert (OUTPUT/'complete-native-report.json.gz').read_bytes() == compressed
assert signature(SOURCE.lstat()) == signature(before)
receipt = dict(schema='heptatorch.retained96.complete-report-transport.v1', status='PASS_COMPLETE_BYTES_ROUNDTRIP', source=str(SOURCE), source_signature=signature(before), whole_source=EXPECTED, gzip=pin(compressed), compression=dict(format='gzip',level=9,mtime=0), full_decompressed_bytes_identical=True, original_source_unchanged=True, numeric_status=value['status'], top_level_keys=sorted(value), scalar_fields={key:item for key,item in value.items() if isinstance(item,(str,int,float,bool)) or item is None}, counts=value.get('counts'), original_raw_report_preserved=True, replay_result_claimed=False)
with (OUTPUT/'report.json').open('x') as stream:
    stream.write(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
print(json.dumps(receipt,sort_keys=True))
