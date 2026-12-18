"""Preserve every byte of the observed native report in deterministic gzip."""
import gzip, hashlib, json, os, stat
from pathlib import Path

SOURCE = Path('/tmp/HeptaTorch-training-joint3368-retained96-pure-v1/execution/report.json')
OUTPUT = Path('/tmp/HeptaTorch-retained96-joint3368-pure-complete-transport-v1')
EXPECTED = {'bytes': 43075146, 'sha256': '4019d80a1c636111c33149cc3fb72e098b8e1b8cb0d77818b33e17fe2d4f4ddc'}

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
assert value['status'] == 'PASS_96_NATIVE_F64_RETAINED_OPTIMIZER_INTERACTIONS_FULL_RAW_REPLAY'
assert value['mode']=='replay' and value['native_executed_here'] is False and value['Torch_executed_here'] is False
native_path=Path('/tmp/HeptaTorch-training-joint3368-retained96-native-v1/execution/report.json')
native_before=native_path.lstat();native_raw=native_path.read_bytes()
assert signature(native_path.lstat())==signature(native_before)
assert pin(native_raw)=={'bytes': 43075129, 'sha256': 'd0d2b4a44d405ec255e550c177591a9df37ddaebac64a5f71b5fe61daabe21fa'}
native=json.loads(native_raw)
assert value.keys()==native.keys()
differences=sorted(key for key in native if native[key]!=value[key])
assert differences==['mode','native_executed_here','schema','status']
assert native['schema']=='heptatorch.f64-retained-optimizer.native.v1' and value['schema']=='heptatorch.f64-retained-optimizer.replay.v1'
assert value['results']==native['results'] and len(value['results'])==96
assert value['cases']==96 and value['failed_cases']==0
assert all(row['result']['status']=='PASS_F64_RETAINED_OPTIMIZER_INTERACTION_CASE' for row in value['results'])
compressed = gzip.compress(raw, compresslevel=9, mtime=0)
assert gzip.decompress(compressed) == raw
OUTPUT.mkdir(exist_ok=False)
with (OUTPUT/'complete-pure-report.json.gz').open('xb') as stream:
    stream.write(compressed)
assert (OUTPUT/'complete-pure-report.json.gz').read_bytes() == compressed
assert signature(SOURCE.lstat()) == signature(before)
receipt = dict(schema='heptatorch.retained96.complete-report-transport.v1', status='PASS_COMPLETE_BYTES_ROUNDTRIP', source=str(SOURCE), source_signature=signature(before), whole_source=EXPECTED, gzip=pin(compressed), compression=dict(format='gzip',level=9,mtime=0), full_decompressed_bytes_identical=True, original_source_unchanged=True, numeric_status=value['status'], top_level_keys=sorted(value), scalar_fields={key:item for key,item in value.items() if isinstance(item,(str,int,float,bool)) or item is None}, counts=value.get('counts'), original_raw_report_preserved=True, replay_result_claimed=True, complete_native_report=pin(native_raw), full_original_result_rows_equal=True, all_original_reference_sources_counts_and_raw_fields_equal=True, exact_changed_top_level_fields=differences)
with (OUTPUT/'report.json').open('x') as stream:
    stream.write(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
print(json.dumps(receipt,sort_keys=True))
