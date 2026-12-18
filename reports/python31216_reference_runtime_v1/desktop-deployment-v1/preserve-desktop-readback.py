import base64
import hashlib
import json
from pathlib import Path
import stat
import zlib

ROOT = Path('/workspace/scratch/c10d27f434b9/python31216-runtime-deploy-c10d-v1')
REPO = ROOT / 'repository'
OUT = REPO / 'reports/python31216_reference_runtime_v1/desktop-deployment-v1'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()

def mcp(value):
    assert not value['isError']
    return json.loads(next(c['text'] for c in value['content'] if c['type'] == 'text'))

transfer = json.loads((ROOT / 'desktop-readback-transfer.json').read_bytes())
pins = json.loads((ROOT / 'fixed-desktop-transport-pins.json').read_bytes())
launch, status, streams = [mcp(transfer[k]) for k in ('launch', 'status', 'streams')]
job = '1a2898a33ad-774e-5955'
assert launch['job']['id'] == status['job_id'] == streams['job_id'] == job
assert launch['job']['request_digest'] == 'a1614f767c050949ea4b9fdd16b7d44a9a51cf1b5c70a860ea3e6e3207408a1f'
assert status['state'] == 'succeeded' and status['exit_code'] == 0
assert status['output_complete'] and status['output_durable'] and status['terminal_publication_confirmed']
assert not status['timed_out'] and not status['cancelled'] and not status['automatic_retry']
for name, count in [('stdout', 700), ('stderr', 0)]:
    data = bytes.fromhex(streams[name]['bytes_hex'])
    assert len(data) == streams[name]['size'] == streams[name]['next_offset'] == count
    assert streams[name]['offset'] == 0 and streams[name]['eof']
    assert not status['log_truncated'][name] and status['log_synced'][name] and status['log_errors'][name] is None

small = transfer['small_files']
assert not small['truncated'] and len(small['files']) == 9
files = {}
for f in small['files']:
    data = f['text'].encode()
    assert f['eof'] and len(data) == f['size'] and digest(data) == f['sha256']
    assert f['path'] not in files
    files[f['path']] = data
transport_prefix = pins['transport_root'] + '/'
deployment_prefix = pins['deployment_root'] + '/'
transport = json.loads(files[transport_prefix + 'transport-report.json'])
chunks, next_offset, version = [], 0, transfer['chunks'][0]['version']
for c in transfer['chunks']:
    data = base64.b64decode(c['data_base64'], validate=True)
    assert c['offset'] == next_offset and c['version'] == version and c['size'] == 240465
    assert digest(data) == c['chunk_sha256'] and len(data) <= 65536
    next_offset += len(data)
    assert c['next_offset'] == next_offset
    chunks.append(data)
assert transfer['chunks'][-1]['eof'] and next_offset == 240465
compressed = b''.join(chunks)
assert digest(compressed) == 'ef37a3820016a2f2db35f697cdc6aa8a3cbfffbafcb9e767b5ace53c53bd4231'
decoder = zlib.decompressobj(31)
raw = decoder.decompress(compressed) + decoder.flush()
assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
assert len(raw) == 1757686 and digest(raw) == 'b40d6092decd38ff7f528fc6a6fd94b2ccd01d986608d9ae2e3798992a441fcd'
report = json.loads(raw)
manifest_raw = Path('/dev/shm/heptatorch-python31216-runtime-package-c10d-v1/manifest.json').read_bytes()
assert len(manifest_raw) == 1884494 and digest(manifest_raw) == pins['manifest_sha256']
manifest = json.loads(manifest_raw)
members = {r['path']: r for r in manifest['members']}
assert len(members) == len(manifest['members']) == len(report['members']) == 4272
assert members.keys() == report['members'].keys()
for path, expected in members.items():
    actual = report['members'][path]
    assert {k: v for k, v in expected.items() if k not in ('path', 'source_physical')} == {k: v for k, v in actual.items() if k != 'physical'}
    physical = actual['physical']
    assert stat.S_IMODE(physical['st_mode']) == expected['mode']
    if expected['kind'] == 'file':
        assert stat.S_ISREG(physical['st_mode']) and physical['st_nlink'] == 1 and physical['st_size'] == expected['bytes']
    elif expected['kind'] == 'symlink':
        assert stat.S_ISLNK(physical['st_mode']) and physical['st_nlink'] == 1
    else:
        assert expected['kind'] == 'directory' and stat.S_ISDIR(physical['st_mode'])
assert report['all_runtime_members_unchanged'] and report['all_members_single_link_regular_or_declared_internal_symlink']
assert report['runtime_root'] == pins['deployment_root'] + '/runtime'
assert report['manifest']['sha256'] == pins['manifest_sha256']
assert report['archive']['sha256'] == pins['archive_sha256'] and report['archive']['bytes'] == pins['archive_bytes']
probe = json.loads(files[deployment_prefix + 'probe.stdout'])
assert probe == report['actual_probe'] and probe['version_info'] == [3, 12, 16]
assert probe['isolated'] == probe['no_site'] == probe['dont_write_bytecode'] == 1
assert probe['executable'] == report['runtime_root'] + '/bin/python3.12'
assert len(probe['stdlib_extensions']) == 11
assert json.loads(files[deployment_prefix + 'probe-terminal.json']) == report['probe_terminal']
assert report['probe_terminal']['returncode'] == 0 and not report['probe_terminal']['timed_out']
assert not report['Torch_executed'] and not report['HIA_native_executed'] and not report['reference_installation_qualified'] and not report['original35_execution_qualified']
actual_inputs = {r['path']: r for r in transport['inputs']}
assert len(actual_inputs) == len(pins['files']) == 44
for row in pins['files']:
    actual = actual_inputs[row['path']]
    assert all(actual[k] == row[k] for k in ('bytes', 'sha256', 'git_sha'))
    data = (REPO / row['path']).read_bytes()
    assert len(data) == row['bytes'] and digest(data) == row['sha256']
    assert hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest() == row['git_sha']
assert transport['all_inputs_unchanged']
assert transport['actual_deployment']['report_sha256'] == digest(raw)
assert transport['complete_deployment_report_gzip']['sha256'] == digest(compressed)
bootstrap = (OUT / 'deploy-from-fixed-git.py').read_bytes()
assert len(bootstrap) == 18193 and digest(bootstrap) == '48c0527be93920921a5474d63d20d2f7710887638fd3969d36bb11988c35ff3a'

def write(name, data):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(data)

for remote, data in files.items():
    if remote.startswith(transport_prefix):
        name = 'transport/' + remote[len(transport_prefix):]
    else:
        assert remote.startswith(deployment_prefix)
        name = 'deployment/' + remote[len(deployment_prefix):]
    write(name, data)
write('desktop-complete-deployment-report.json.gz', compressed)
write('fixed-git-inputs.json', encode(pins))
write('actual-tool-records.json', encode({k: transfer[k] for k in ('request', 'launch', 'status', 'streams')}))
write('whole-readback-receipts.json', encode({'small_files': small, 'chunks': [{k: v for k, v in c.items() if k != 'data_base64'} for c in transfer['chunks']], 'complete_chunk_payload': 'desktop-complete-deployment-report.json.gz; reconstruct each received chunk using its exact offset and next_offset'}))
write('preserve-desktop-readback.py', Path(__file__).read_bytes())
for name in ('stdout', 'stderr'):
    write('process/' + name, bytes.fromhex(streams[name]['bytes_hex']))
result = {'schema': 'heptatorch.python31216.actual-desktop-complete-readback.v1', 'status': 'PASS_ACTUAL_EXACT_INTERPRETER_AND_ALL_4272_RUNTIME_MEMBERS_ONLY', 'job_id': job, 'source_commit': pins['ref'], 'fixed_complete_git_inputs': 44, 'fixed_git_input_bytes': sum(x['bytes'] for x in pins['files']), 'runtime_members': 4272, 'complete_report_bytes': len(raw), 'complete_report_sha256': digest(raw), 'gzip_bytes': len(compressed), 'gzip_sha256': digest(compressed), 'complete_gzip_CRC_EOF_and_all_members_verified': True, 'actual_version': probe['version_info'], 'runtime_root': report['runtime_root'], 'executable': probe['executable'], 'whole_runtime_unchanged_after_actual_probe': True, 'full_stdout_bytes': 700, 'full_stderr_bytes': 0, 'both_streams_EOF': True, 'native_executed': False, 'Torch_executed': False, 'reference_installation_qualified': False, 'original35_qualified': False, 'full_pytorch_rewrite_complete': False}
write('index.json', encode(result))
print(json.dumps(result, sort_keys=True))
