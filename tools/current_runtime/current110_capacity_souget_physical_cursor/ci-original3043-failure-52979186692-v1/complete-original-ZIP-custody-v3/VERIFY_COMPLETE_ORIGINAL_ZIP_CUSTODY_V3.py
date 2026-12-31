"""Verify every original ZIP byte and every complete Git custody receipt."""
from pathlib import Path, PurePosixPath
import argparse, base64, hashlib, json, os, resource, signal, stat, time
EXPECTED_ARCHIVE = {'bytes': 170348802, 'sha256': 'eb8db18a5d79af4e84495992641d724b405b5aa487e0a47a0f770b2003a64df5'}
EXPECTED_HEAD = '2d075d14639e336d692acfa7eb573091d0917bc8'
FIXED_INPUTS = {
 'inventory': (192195, 'aa0382faefb958c39968d4d385c573165091987d3cc7742950730263fbbb3143', 'a7a6aa22d0d61dc0c3912bad9bb9f5edfbad0459'),
 'chain': (303507, 'c5938e69a4bf8a21dfaada6014f138c37c88ab55f15c2299329648d996d38ba5', 'b49a0ade445560318bb521901d625c5b1541c350'),
}
def need(value, message):
 if not value: raise AssertionError(message)
def pin(raw):
 return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(), 'git_blob_sha': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}
def version(value):
 return {key: getattr(value, 'st_' + key) for key in ('dev', 'ino', 'mode', 'nlink', 'uid', 'gid', 'size', 'mtime_ns', 'ctime_ns')}
def read_exact(path, expected):
 need(not path.is_symlink(), 'ordinary file without final symlink')
 with path.open('rb') as source:
  before = version(os.fstat(source.fileno()))
  need(stat.S_ISREG(before['mode']), 'ordinary complete file')
  raw = source.read()
  need(version(os.fstat(source.fileno())) == before, 'all nine physical fields stable')
 need(pin(raw) == {key: expected[key] for key in ('bytes', 'sha256', 'git_blob_sha')}, 'complete bytes and both fixed digests: ' + str(path))
 return raw
def safe_path(root, name):
 p = PurePosixPath(name)
 need(not p.is_absolute() and '..' not in p.parts and str(p) == name, 'fixed normalized relative path')
 return root.joinpath(*p.parts)
def encode(value):
 return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
def write_new(path, raw):
 path.parent.mkdir(parents=True, exist_ok=True)
 with path.open('xb') as target: target.write(raw)
 need(path.read_bytes() == raw, 'complete new report readback')
def alarm(signum, frame):
 raise TimeoutError('complete custody reader 120 second wall limit')
def main():
 p = argparse.ArgumentParser()
 p.add_argument('--inventory', type=Path, required=True)
 p.add_argument('--chain', type=Path, required=True)
 p.add_argument('--parts-root', type=Path, required=True)
 p.add_argument('--documents-root', type=Path, required=True)
 p.add_argument('--original-zip', type=Path)
 p.add_argument('--output', type=Path, required=True)
 args = p.parse_args()
 need(not args.output.exists(), 'fresh audit output')
 resource.setrlimit(resource.RLIMIT_CPU, (90, 90))
 resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))
 resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
 signal.signal(signal.SIGALRM, alarm); signal.alarm(120); started = time.monotonic()
 inputs = {}
 for name in ('inventory', 'chain'):
  count, digest, git = FIXED_INPUTS[name]
  inputs[name] = json.loads(read_exact(getattr(args, name), {'bytes': count, 'sha256': digest, 'git_blob_sha': git}))
 inventory = inputs['inventory']; chain = inputs['chain']; by_name = {row['name']: row for row in inventory}
 need(len(inventory) == len(by_name) == 371, 'complete unique 371 component population')
 need(chain['head'] == EXPECTED_HEAD and chain['run_id'] == 52979186692 and chain['artifact_id'] == 18337414349, 'exact original custody identity')
 need(len(chain['journals']) == 93 and chain['order'] == 'oldest-to-newest', 'all 93 whole journal bodies')
 observed = []; previous = None; journal_pins = []
 for item in chain['journals']:
  raw = item['raw'].encode('utf-8'); identity = pin(raw)
  need(identity['git_blob_sha'] == item['git_blob_sha'], 'whole original Git journal identity')
  record = json.loads(raw)
  need(record['schema'] in ('heptatorch.physical-failure.complete-Git-readback-batch.v1', 'heptatorch.original-artifact-complete-git-transport-batch-journal.v1'), 'original journal schema')
  need((record.get('previous_journal') or record.get('previous')) == previous, 'complete unbroken original journal chain')
  need(record.get('start_offset', record.get('offset')) == len(observed), 'contiguous journal component offsets')
  for row in record['files']:
   need(row['name'] in by_name, 'original fixed component name')
   wanted = by_name[row['name']]
   need(all(row[key] == wanted[key] for key in ('bytes', 'sha256', 'git_blob_sha', 'install_target', 'path')), 'all original component bindings')
   need(row['whole_git_readback_equal'] is True and row['whole_local_pins_checked_for_every_chunk'] is True, 'actual complete prior Git readback receipt')
   observed.append(row)
  previous = item['git_blob_sha']; journal_pins.append(identity)
 need(previous == EXPECTED_HEAD and len(observed) == 371 and len({row['name'] for row in observed}) == 371, 'entire unique frozen custody population')
 need({row['name'] for row in observed} == set(by_name), 'no missing or extra frozen component')
 part_rows = [row for row in observed if row['name'].startswith('original-ZIP-transport/parts/')]
 document_rows = [row for row in inventory if not row['name'].startswith('original-ZIP-transport/parts/')]
 need(len(part_rows) == 355 and len(document_rows) == 16, 'all original ZIP parts and complete document bodies')
 for row in document_rows:
  read_exact(safe_path(args.documents_root, row['name']), row)
 manifest = json.loads(read_exact(safe_path(args.documents_root, 'original-ZIP-transport/MANIFEST.json'), by_name['original-ZIP-transport/MANIFEST.json']))
 need(manifest['original_archive'] == EXPECTED_ARCHIVE and manifest['parts_count'] == 355 and len(manifest['parts']) == 355, 'exact original full archive manifest')
 need(manifest['all_original_bytes_included'] is True and manifest['original_member_filtering'] is False and manifest['original_archive_recompressed'] is False, 'unchanged original archive byte domain')
 source = None; original_before = None
 if args.original_zip is not None:
  need(not args.original_zip.is_symlink(), 'ordinary original ZIP')
  source = args.original_zip.open('rb'); original_before = version(os.fstat(source.fileno()))
  need(stat.S_ISREG(original_before['mode']) and original_before['size'] == EXPECTED_ARCHIVE['bytes'], 'complete original ZIP extent')
 digest = hashlib.sha256(); extent = 0
 try:
  for index, (row, advertised) in enumerate(zip(part_rows, manifest['parts'])):
   name = 'original-ZIP-transport/parts/part-' + format(index, '04d') + '.json'
   need(row['name'] == name and advertised['name'] == name[len('original-ZIP-transport/'):], 'all 355 exact ordered part names')
   need(all(row[key] == advertised[key] for key in ('bytes', 'sha256', 'git_blob_sha')), 'manifest to frozen part whole-byte identity')
   raw = read_exact(safe_path(args.parts_root, name), row); item = json.loads(raw)
   block = base64.b64decode(item['data_base64'], validate=True)
   raw_pin = {'bytes': len(block), 'sha256': hashlib.sha256(block).hexdigest()}
   need(item['schema'] == 'heptatorch.complete-original-artifact-ZIP-part.v1' and item['index'] == index, 'original transport schema and index')
   need(item['offset'] == advertised['zip_offset'] == extent and item['raw'] == advertised['raw'] == raw_pin, 'all raw byte extents and exact chunk digests')
   if source is not None: need(source.read(len(block)) == block, 'every full original ZIP byte equals its transport inverse')
   digest.update(block); extent += len(block)
  if source is not None:
   need(not source.read(1) and version(os.fstat(source.fileno())) == original_before, 'original complete EOF and all nine physical fields unchanged')
 finally:
  if source is not None: source.close()
 need({'bytes': extent, 'sha256': digest.hexdigest()} == EXPECTED_ARCHIVE, 'complete original archive byte identity')
 report = {'schema': 'heptatorch.physical-original-ZIP-complete-custody-audit.v3', 'status': 'PASS_ALL_371_COMPONENTS_93_WHOLE_JOURNALS_355_PARTS_AND_EXACT_FULL_ORIGINAL_ZIP',
  'run_id': 52979186692, 'artifact_id': 18337414349, 'head_journal': EXPECTED_HEAD,
  'complete_components': 371, 'complete_component_bytes': sum(row['bytes'] for row in inventory),
  'complete_journal_bodies': 93, 'all_original_part_indices': [0, 354], 'complete_zip_parts': 355,
  'complete_document_bodies': 16, 'complete_document_bytes': sum(row['bytes'] for row in document_rows),
  'all_complete_component_identities_match_original_inventory': True, 'all_components_have_complete_Git_readback_receipts': True,
  'all355_complete_current_part_bodies_verified': True, 'all16_complete_original_document_bodies_verified': True,
  'archive': EXPECTED_ARCHIVE, 'original_zip_byte_for_byte_comparison_performed': args.original_zip is not None,
  'original_all9_physical_fields_before': original_before, 'original_all9_physical_fields_after': original_before,
  'unfrozen_zip_parts': 0, 'original_member_filtering': False, 'original_archive_recompressed': False,
  'native_or_CI_reexecution': False, 'original_run_outcome_unchanged': True, 'qualification_transfer': False,
  'limits': {'CPU_seconds': 90, 'wall_seconds': 120, 'address_space_bytes': 1 << 30},
  'elapsed_seconds': time.monotonic() - started, 'fixed_inputs': FIXED_INPUTS, 'all_complete_journal_pins': journal_pins}
 signal.alarm(0)
 args.output.mkdir(parents=True)
 write_new(args.output / 'REPORT.json', encode(report))
 write_new(args.output / 'ALL_371_FROZEN_ROWS.json', encode(observed))
 print(json.dumps({key: report[key] for key in ('status', 'complete_components', 'complete_component_bytes', 'complete_journal_bodies', 'complete_zip_parts', 'archive', 'elapsed_seconds')}, sort_keys=True))
if __name__ == '__main__': main()
