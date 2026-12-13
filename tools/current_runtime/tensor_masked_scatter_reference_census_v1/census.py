#!/usr/bin/env python3
"""Read-only, full-stream census of the completed fixed-wheel masked_scatter observations.

This program does not import Torch, execute a candidate or predict masked_scatter
values. Byte projection checks the observer's own snapshots. The Bool table is
a description of recorded input/output bytes, not a candidate comparison.
"""
from pathlib import Path
import argparse, collections, hashlib, itertools, json, math, os, re, stat, sys, time

ROLES = ('self', 'mask', 'source')
FIELDS = frozenset(('shape', 'strides', 'numel', 'storage_offset', 'storage_bytes',
 'version', 'requires_grad', 'is_leaf', 'grad_fn', 'physical_hex', 'logical_hex',
 'contiguous', 'channels_last', 'dtype', 'element_width', 'is_view', 'base_is_none'))
WIDTHS = {'torch.float32': 4, 'torch.bool': 1, 'torch.int64': 8,
 'torch.float64': 8, 'torch.float16': 2, 'torch.bfloat16': 2}
ROW_BASE = {'spec', 'status', 'stage', 'before', 'input_relationship',
 'input_after', 'inputs_unchanged_by_operation', 'relationship_after'}
ROW_SUCCESS = ROW_BASE | {'output', 'output_relationship',
 'output_alias_before_mutation', 'output_alias_relationship', 'fill_returns_same_alias',
 'output_after_mutation', 'output_alias_after_mutation', 'inputs_after_output_mutation',
 'release_order', 'output_survivor', 'inputs_after_output_release',
 'input_version_witnesses', 'inputs_after_all_witness_releases'}
ROW_REFUSAL = ROW_BASE | {'error_type', 'message'}

def need(value, message):
 if not value:
  raise AssertionError(message)

def sha(raw):
 return hashlib.sha256(raw).hexdigest()

def strict_json(raw):
 def pairs(items):
  out = {}
  for key, value in items:
   need(key not in out, 'duplicate JSON member ' + key)
   out[key] = value
  return out
 return json.loads(raw, object_pairs_hook=pairs,
  parse_constant=lambda value: (_ for _ in ()).throw(ValueError('nonfinite JSON ' + value)))

def version(st):
 return ':'.join(str(x) for x in (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns))

def identity(st):
 return dict(version=version(st), mode=stat.S_IMODE(st.st_mode), links=st.st_nlink)

def read_pin(item, ledger, maximum=16*1024*1024):
 p = Path(item['path'])
 need(p.is_absolute() and p.resolve() == p, 'canonical regular input path ' + str(p))
 fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW)
 with os.fdopen(fd, 'rb') as f:
  before = os.fstat(f.fileno())
  need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'regular single-link input ' + str(p))
  need(before.st_size == item['bytes'] and before.st_size <= maximum, 'whole bounded size ' + str(p))
  if 'mode' in item:
   need(stat.S_IMODE(before.st_mode) == item['mode'], 'physical input mode ' + str(p))
  if 'version' in item:
   need(version(before) == item['version'], 'fixed input version ' + str(p))
  raw = f.read(maximum + 1)
  need(len(raw) == item['bytes'] and sha(raw) == item['sha256'], 'whole input bytes ' + str(p))
  need(identity(os.fstat(f.fileno())) == identity(before), 'unchanged descriptor during read ' + str(p))
  need(identity(os.stat(p, follow_symlinks=False)) == identity(before), 'unchanged path during read ' + str(p))
 ledger[str(p)] = dict(bytes=len(raw), sha256=sha(raw), **identity(before))
 return raw

def recheck_ledger(ledger):
 for path, saved in ledger.items():
  st = os.stat(path, follow_symlinks=False)
  need(stat.S_ISREG(st.st_mode) and identity(st) == {k:saved[k] for k in ('version', 'mode', 'links')},
   'all bound inputs retain complete identity ' + path)

def write_json(path, value):
 raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
 fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
 with os.fdopen(fd, 'wb') as f:
  f.write(raw)
 return dict(path=str(path), bytes=len(raw), sha256=sha(raw), mode=0o600)

class Jsonl:
 def __init__(self, path):
  self.path = path
  self.f = os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'wb')
  self.digest = hashlib.sha256()
  self.size = 0
  self.rows = 0
 def add(self, value):
  raw = (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()
  self.f.write(raw); self.digest.update(raw); self.size += len(raw); self.rows += 1
 def finish(self):
  self.f.close()
  st = self.path.stat()
  need(st.st_size == self.size and stat.S_IMODE(st.st_mode) == 0o600, 'own complete output extent/mode')
  return dict(path=str(self.path), bytes=self.size, sha256=self.digest.hexdigest(), rows=self.rows, mode=0o600)

def validate_authority(authority, cfg, physical_report):
 need(set(authority) == {'schema', 'request', 'job_id', 'launch_raw', 'terminal_raw', 'output_pages_raw'}, 'six-field original H authority')
 need(authority['schema'] == 'heptatorch.original-H-authority.v1', 'original H schema')
 need(authority['request'] == cfg['original_request'] and authority['job_id'] == cfg['original_job_id'], 'exact original Oracle request/job')
 launch = strict_json(authority['launch_raw']); terminal = strict_json(authority['terminal_raw'])
 need(launch['job']['id'] == cfg['original_job_id'] and launch['job']['request_digest'] == cfg['original_request_digest'], 'actual original launch identity')
 need(launch['reused'] is False and launch['job']['launch_state'] == 'launched', 'actual first launch')
 need(terminal['job_id'] == cfg['original_job_id'] and terminal['state'] == 'succeeded' and terminal['exit_code'] == 0, 'actual original terminal success')
 for key in ('cancelled', 'timed_out', 'automatic_retry'):
  need(terminal[key] is False, 'original terminal ' + key)
 for key in ('output_complete', 'output_durable', 'terminal_publication_confirmed'):
  need(terminal[key] is True, 'original terminal ' + key)
 streams = {'stdout':bytearray(), 'stderr':bytearray()}
 eof = {'stdout':False, 'stderr':False}
 for raw_page in authority['output_pages_raw']:
  page = strict_json(raw_page)
  need(page['job_id'] == cfg['original_job_id'], 'all output pages have original job identity')
  for stream in streams:
   part = page[stream]; raw = bytes.fromhex(part['bytes_hex'])
   need(raw.decode('utf-8') == part['text'], 'original output text equals exact hex')
   need(part['offset'] == len(streams[stream]) and part['next_offset'] == part['offset'] + len(raw), 'continuous original output offsets')
   need(part['size'] == terminal['log_bytes'][stream]['stored'], 'page size is full stream extent')
   need(not eof[stream] or not raw, 'no bytes after stream EOF')
   streams[stream].extend(raw); eof[stream] = part['eof']
 for stream, raw in streams.items():
  need(eof[stream] is True and len(raw) == terminal['log_bytes'][stream]['stored'] == terminal['log_bytes'][stream]['seen'], 'complete original stream')
  need(terminal['log_synced'][stream] is True and terminal['log_truncated'][stream] is False and terminal['log_errors'][stream] is None, 'durable original stream')
 need(not streams['stderr'], 'empty original stderr')
 lines = bytes(streams['stdout']).decode().splitlines()
 need(strict_json(lines[-1]) == physical_report, 'lossless complete original report equals physical report')
 return dict(job_id=cfg['original_job_id'], stdout_bytes=len(streams['stdout']), stderr_bytes=0,
  stdout_sha256=sha(streams['stdout']), request_exact=True, all_original_pages_complete=True)

def snapshot_fingerprint(x):
 return tuple(tuple(x[k]) if isinstance(x[k], list) else x[k] for k in sorted(FIELDS))

def validate_snapshot(x, seen):
 need(type(x) is dict and set(x) == FIELDS, 'all 17 actual snapshot fields')
 for name in ('shape', 'strides'):
  need(type(x[name]) is list and all(type(n) is int and n >= 0 for n in x[name]), 'integer nonnegative ' + name)
 need(len(x['shape']) == len(x['strides']) <= 64, 'snapshot rank')
 for name in ('numel', 'storage_offset', 'storage_bytes', 'version', 'requires_grad', 'element_width'):
  need(type(x[name]) is int and x[name] >= 0, 'integer field ' + name)
 for name in ('is_leaf', 'contiguous', 'channels_last', 'is_view', 'base_is_none'):
  need(type(x[name]) is bool, 'actual Boolean field ' + name)
 need(x['dtype'] in WIDTHS and x['element_width'] == WIDTHS[x['dtype']], 'actual dtype width')
 need(x['requires_grad'] == 0 and x['grad_fn'] is None and x['is_leaf'] is True, 'fixed noAD observer domain')
 key = snapshot_fingerprint(x)
 if key in seen:
  return
 seen.add(key)
 width = x['element_width']; raw = bytes.fromhex(x['physical_hex']); logical = bytes.fromhex(x['logical_hex'])
 need(raw.hex() == x['physical_hex'] and logical.hex() == x['logical_hex'], 'canonical exact hex representation')
 need(len(raw) == x['storage_bytes'] and len(raw) % width == 0, 'complete typed physical storage')
 need(math.prod(x['shape']) == x['numel'] and len(logical) == x['numel'] * width, 'full logical extent')
 # The inherited observer reports storage_offset in BYTES, not elements.
 need(x['storage_offset'] % width == 0 and x['storage_offset'] <= len(raw), 'byte offset and alignment')
 chunks = []
 for ix in itertools.product(*(range(n) for n in x['shape'])):
  offset = x['storage_offset'] + width * sum(i*s for i,s in zip(ix, x['strides']))
  need(0 <= offset and offset + width <= len(raw), 'snapshot physical coordinate bounds')
  chunks.append(raw[offset:offset+width])
 need(b''.join(chunks) == logical, 'complete physical-to-logical projection using byte offset')

def all_snapshots(value, seen):
 if isinstance(value, dict):
  if set(value) == FIELDS:
   validate_snapshot(value, seen)
   return 1
  return sum(all_snapshots(child, seen) for child in value.values())
 if isinstance(value, list):
  return sum(all_snapshots(child, seen) for child in value)
 return 0

def fixture_relationship(spec):
 tensors = {}; storages = {}
 for role in ROLES:
  b = spec['bindings'][role]
  if b['kind'] == 'new':
   tensors[role] = role; storages[role] = role
  else:
   need(b['of'] in tensors and b['kind'] in ('same', 'detached'), 'earlier fixed alias target')
   storages[role] = storages[b['of']]
   tensors[role] = tensors[b['of']] if b['kind'] == 'same' else role
 return tensors, storages

def relation(spec, snapshots):
 tensors, storages = fixture_relationship(spec)
 return {a+'--'+b:dict(same_tensor=tensors[a] == tensors[b], same_storage=storages[a] == storages[b],
  left_version=snapshots[a]['version'], right_version=snapshots[b]['version']) for a,b in itertools.combinations(ROLES, 2)}

def validate_fixture(spec, before):
 need(set(before) == set(ROLES), 'all three initial snapshots')
 for role in ROLES:
  actual = before[role]; g = spec[role]; binding = spec['bindings'][role]
  if binding['kind'] == 'same':
   need(actual == before[binding['of']], 'same-object input has complete equal snapshot')
   continue
  strides = g['strides']
  if spec['construction'][role] == 'expand' and binding['kind'] == 'new':
   strides = [1 if n == 1 else 0 for n in g['shape']]
  need(actual['shape'] == g['shape'] and actual['strides'] == strides, 'actual constructed shape/stride from frozen constructor')
  need(actual['dtype'] == 'torch.' + g['dtype_name'] and actual['element_width'] == g['element_width'], 'fixed input dtype')
  need(actual['numel'] == g['numel'] and actual['storage_offset'] == g['offset'] * g['element_width'], 'fixed input extent/offset unit conversion')
  raw = g['physical_hex'] if binding['kind'] == 'new' else before[binding['of']]['physical_hex']
  need(actual['physical_hex'] == raw and actual['is_view'] is False and actual['base_is_none'] is True, 'complete construction physical/identity fields')

def same_without_version(left, right):
 need(set(left) == FIELDS and set(right) == FIELDS, 'same full snapshot schemas')
 return all(left[k] == right[k] for k in FIELDS if k != 'version')

def validate_row(row, spec):
 need(row['spec'] == spec and row['stage'] == 'operator', 'exact ordinal frozen spec and actual operator stage')
 need(row['status'] in ('SUCCESS', 'REJECTED'), 'actual recorded status')
 need(set(row) == (ROW_SUCCESS if row['status'] == 'SUCCESS' else ROW_REFUSAL), 'whole actual row schema')
 before = row['before']; validate_fixture(spec, before)
 need(row['input_relationship'] == relation(spec, before), 'actual initial Tensor/Storage/Version relationship')
 need(row['input_after'] == before and row['inputs_unchanged_by_operation'] is True, 'all 17 fields unchanged by operation')
 need(row['relationship_after'] == relation(spec, before), 'all original input relationships retained')
 if row['status'] == 'REJECTED':
  need(row['error_type'] == 'RuntimeError' and type(row['message']) is str, 'actual frozen operator rejection class')
  return
 output = row['output']; alias = row['output_alias_before_mutation']
 need(row['output_relationship'] == {r:dict(same_tensor=False, same_storage=False) for r in ROLES}, 'fresh output independent of all three inputs')
 need(alias == output and row['output_alias_relationship'] == dict(same_tensor=False, same_storage=True), 'independent detached output alias shares whole snapshot')
 need(row['fill_returns_same_alias'] is True, 'observed output alias mutation returns same alias')
 after = row['output_after_mutation']
 need(row['output_alias_after_mutation'] == after and after['version'] == output['version'] + 1, 'single observed shared output Version increment')
 for key in FIELDS - {'physical_hex', 'logical_hex', 'version'}:
  need(after[key] == output[key], 'output mutation preserves metadata ' + key)
 need(row['release_order'] == ('alias_then_output' if spec['index'] % 2 else 'output_then_alias'), 'both predetermined release orders')
 need(row['output_survivor'] == after, 'full surviving output after one reference release')
 need(row['inputs_after_output_mutation'] == before and row['inputs_after_output_release'] == before, 'all full inputs unchanged through output mutation and releases')
 witnesses = row['input_version_witnesses']
 need(type(witnesses) is list and len(witnesses) == 3, 'three independent input Version witnesses')
 _, storage = fixture_relationship(spec)
 current = before
 for role, witness in zip(ROLES, witnesses):
  need(set(witness) == {'target', 'alias_before', 'alias_after', 'fill_returns_same_tensor', 'inputs_after', 'relationship_after'}, 'whole Version witness schema')
  need(witness['target'] == role and witness['fill_returns_same_tensor'] is True, 'ordered zero-length witness and same returned alias')
  a = witness['alias_before']; b = witness['alias_after']; target = current[role]
  need(a['shape'] == [0] and a['strides'] == [1] and a['storage_offset'] == 0 and a['numel'] == 0, 'empty alias geometry')
  need(a['dtype'] == target['dtype'] and a['physical_hex'] == target['physical_hex'] and a['storage_bytes'] == target['storage_bytes'], 'empty alias shares full typed storage')
  need(a['version'] == target['version'] and b['version'] == a['version'] + 1 and same_without_version(a, b), 'one actual empty-alias Version bump')
  need(set(witness['inputs_after']) == set(ROLES), 'all input snapshots after witness')
  for name in ROLES:
   observed = witness['inputs_after'][name]
   need(same_without_version(observed, before[name]), 'input witness leaves every non-Version field unchanged')
   need(observed['version'] == current[name]['version'] + int(storage[name] == storage[role]), 'Version increment follows actual shared Storage class')
  current = witness['inputs_after']
  need(witness['relationship_after'] == relation(spec, current), 'complete Tensor/Storage relationships after each witness')
 need(row['inputs_after_all_witness_releases'] == current, 'all three final input snapshots after releasing witnesses')

def message_category(message):
 if 'Number of elements of source < number of ones in mask' in message:
  return 'source_short'
 if 'expected self and source to have same dtypes' in message:
  return 'source_dtype'
 if 'only supports boolean masks' in message:
  return 'mask_dtype'
 if 'Stride calculation overflowed' in message:
  return 'canonical_stride_overflow'
 if ('must match the size of tensor' in message or 'must match the existing size' in message or
  'must match the size of the tensor' in message) and ('non-singleton dimension' in message or 'non-singleton' in message):
  return 'broadcast'
 return 'unclassified_original_message'

def output_geometry_key(output):
 return json.dumps({k:output[k] for k in ('dtype', 'shape', 'strides', 'storage_offset', 'storage_bytes', 'version', 'contiguous', 'channels_last', 'is_view', 'base_is_none')}, sort_keys=True, separators=(',', ':'))

def bool_description(row):
 spec = row['spec']; out = row['output']; before = row['before']
 result = dict(index=spec['index'], details=spec['details'], mask_pattern=spec['mask']['pattern'],
  initial_output={k:out[k] for k in FIELDS}, inputs={r:before[r] for r in ROLES}, input_relationship=row['input_relationship'])
 observed = bytes.fromhex(out['logical_hex']); src = bytes.fromhex(before['source']['logical_hex'])
 mask = before['mask']; self_t = before['self']; mask_raw = bytes.fromhex(mask['physical_hex']); self_raw = bytes.fromhex(self_t['physical_hex'])
 categories = {'selected':collections.Counter(), 'unselected':collections.Counter()}
 positions = {'selected':[], 'unselected':[]}; source_cursor = 0
 for ordinal, coord in enumerate(itertools.product(*(range(n) for n in out['shape']))):
  def raw_at(t, raw):
   pad = len(coord) - len(t['shape']); offset = t['storage_offset']
   for axis, (n, stride) in enumerate(zip(t['shape'], t['strides'])):
    offset += (0 if n == 1 else coord[pad + axis]) * stride
   need(0 <= offset < len(raw), 'recorded Bool coordinate bounds')
   return raw[offset]
  selected = raw_at(mask, mask_raw) != 0
  if selected:
   need(source_cursor < len(src), 'successful recorded output has an available consumed source position')
   value = src[source_cursor]; source_cursor += 1; name = 'selected'
  else:
   value = raw_at(self_t, self_raw); name = 'unselected'
  got = observed[ordinal]
  # Descriptive classification only: no class below is required to match.
  label = ('raw_and_normalized' if value in (0, 1) and got == value else
   'preserved_noncanonical' if got == value else 'normalized_nonzero' if got == int(value != 0) else 'other_observed_byte')
  categories[name][label] += 1
  if value not in (0, 1) or label == 'other_observed_byte':
   positions[name].append(dict(logical_index=ordinal, input_byte=value, output_byte=got))
 result.update(byte_behavior={k:dict(v) for k,v in categories.items()}, noncanonical_input_positions=positions,
  consumed_source_elements=source_cursor, initial_noncanonical_output_bytes=sum(x not in (0, 1) for x in observed))
 return result

def execution_guard(output, cases_path):
 output = str(output) + os.sep
 def audit(event, args):
  if event.startswith(('subprocess.', 'socket.', 'ctypes.')) or event in ('os.system', 'os.fork', 'os.forkpty', 'os.posix_spawn', 'os.exec'):
   raise RuntimeError('read-only census forbids process/network/native execution: ' + event)
  if event == 'import' and (args[0] == 'torch' or args[0].startswith(('torch.', 'numpy', 'hepta'))):
   raise RuntimeError('census forbids numerical/candidate imports')
  if event == 'exec':
   need(args[0].co_filename == str(cases_path), 'only frozen input-generator module may execute')
  if event == 'open':
   path, mode, flags = args
   writing = isinstance(mode, str) and any(c in mode for c in 'wax+')
   writing = writing or isinstance(flags, int) and bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
   if writing:
    target = os.readlink('/proc/self/fd/' + str(path)) if isinstance(path, int) else str(Path(path).absolute())
    need(target.startswith(output), 'writes only inside fresh census output')
 sys.addaudithook(audit)

def main(a):
 start = time.monotonic(); ledger = {}
 read_pin(dict(path=str(Path(__file__).resolve()), bytes=a.expected_controller_bytes,
  sha256=a.expected_controller_sha256, mode=0o600), ledger)
 input_item = dict(path=str(a.inputs), bytes=a.expected_inputs_bytes, sha256=a.expected_inputs_sha256, mode=0o600)
 cfg = strict_json(read_pin(input_item, ledger))
 need(cfg['schema'] == 'heptatorch.masked-scatter161.observation-census-inputs.v1' and cfg['candidate_and_Oracle_execution_forbidden'] is True, 'fixed observational-only contract')
 output = Path(cfg['output_directory']); here = Path(cfg['reference_directory']); original = Path(cfg['observation_directory'])
 need(a.output == output and not output.exists(), 'new fixed independent census output')
 need(here.is_absolute() and here.resolve() == here and original.resolve() == original, 'actual original paths')
 execution_guard(output, here / 'cases.py')
 raw_inputs = {}
 for item in cfg['complete_physical_small_files']:
  raw_inputs[item['path']] = read_pin(item, ledger)
 report = strict_json(raw_inputs[str(original / 'report.json')])
 need(report['counts'] == cfg['expected_counts'] and report['status'] == 'PASS_FIXED_REFERENCE_ONLY', 'complete actual Oracle report counts')
 need(report['observations'] == {k:cfg['observations'][k] for k in ('bytes', 'sha256')}, 'full observation pin agrees with actual report')
 need(report['candidate_executed'] is False and report['native_executed'] is False, 'original observations independent of candidate')
 need(report['custody']['installed_before_members'] == report['custody']['installed_after_members'] == 12567, 'completed original installed custody counts')
 need(len(report['custody']['original_eleven_checks']) == 11 and all(v is True for v in report['custody']['original_eleven_checks'].values()), 'all completed eleven original checks')
 authority_path = next(x['path'] for x in cfg['complete_physical_small_files'] if x['path'].endswith('actual-authority.json'))
 authority_proof = validate_authority(strict_json(raw_inputs[authority_path]), cfg, report)
 contract = strict_json(read_pin(cfg['reference_contract'], ledger))
 need(report['source_contract_sha256'] == cfg['reference_contract']['sha256'], 'actual report and frozen source contract')
 manifest = strict_json(raw_inputs[str(original / 'source-input-manifest.json')])
 need(len(manifest) == cfg['expected_source_manifest_items'] == 46, 'complete actual source-capture manifest')
 source_bytes = {}
 for path, item in sorted(manifest.items()):
  need(set(item) == {'bytes', 'mode', 'sha256', 'snapshot'}, 'complete actual source item')
  raw = read_pin(dict(path=path, **{k:item[k] for k in ('bytes', 'sha256', 'mode')}), ledger)
  snapshot_path = original / item['snapshot']
  need(item['snapshot'] == 'source-inputs/' + item['sha256'] + '.bin', 'actual full source snapshot identity')
  # The capture manifest gives the live source mode, not a mode for the
  # archival .bin. Observe and bind the latter's actual mode without guessing.
  archived = read_pin(dict(path=str(snapshot_path), bytes=item['bytes'], sha256=item['sha256']), ledger)
  need(archived == raw, 'complete live source equals its original actual capture')
  if Path(path).parent == here:
   source_bytes[Path(path).name] = raw
 need(len(cfg['all33_source_inputs']) == 33 and len(contract['local_inputs']) == 33, 'all complete 33 reference sources')
 for item in cfg['all33_source_inputs']:
  need(item['path'] == str(here / item['name']) and contract['local_inputs'][item['name']] == item['sha256'], 'all33 complete source mapping')
  need(manifest[item['path']] == {k:item[k] for k in ('bytes', 'mode', 'sha256', 'snapshot')}, 'all33 actual manifest metadata equal')
 need(set(contract['local_inputs']) == {i['name'] for i in cfg['all33_source_inputs']}, 'no omitted or added reference source')
 namespace = {'__name__':'fixed_masked_scatter_input_generator', '__file__':str(here / 'cases.py')}
 exec(compile(source_bytes['cases.py'], str(here / 'cases.py'), 'exec', dont_inherit=True, optimize=0), namespace)
 specs = namespace['rows']()
 need(len(specs) == 38472 == contract['cases'] and namespace['digest'](specs) == contract['cases_sha256'] == report['cases_sha256'], 'whole frozen ordered input matrix')
 need(namespace['census'](specs) == contract['matrix'] == report['matrix'], 'all original finite matrix denominators')
 output.mkdir(mode=0o700)
 outputs = {}
 raw_bool = Jsonl(output / 'raw-bool-all3136-descriptions.jsonl')
 outer_full = Jsonl(output / 'outer-gap65-all56-complete-observations.jsonl')
 outer_details = Jsonl(output / 'outer-gap65-all56-byte-descriptions.jsonl')
 groups_file = Jsonl(output / 'all1603-groups.jsonl')
 exceptions_file = Jsonl(output / 'all8008-original-refusal-messages.jsonl')
 variants_file = Jsonl(output / 'noncanonical-or-other-Bool-observations.jsonl')
 counts = dict(observed=0, success=0, rejected=0, operator_invocations=0, constructor_refusals=0,
  operator_refusals=0, reference_snapshots=0, by_stage={}, error_types={}, by_operation={'masked_scatter':dict(success=0, rejected=0)})
 versions = collections.Counter(); layouts = collections.Counter(); statuses = collections.Counter()
 messages = collections.Counter(); categories = collections.Counter(); raw_byte_counts = collections.Counter()
 before_versions = collections.Counter(); input_relations = collections.Counter(); output_empty = 0; max_snapshot_unique = 0
 groups = []; current_group = []; observations = cfg['observations']; observed_digest = hashlib.sha256(); observed_size = 0
 fd = os.open(observations['path'], os.O_RDONLY | os.O_NOFOLLOW)
 with os.fdopen(fd, 'rb') as stream:
  initial = os.fstat(stream.fileno())
  need(stat.S_ISREG(initial.st_mode) and initial.st_nlink == 1 and stat.S_IMODE(initial.st_mode) == observations['mode'], 'whole original observation regular mode')
  need(initial.st_size == observations['bytes'] and version(initial) == observations['version'], 'exact whole original observation version and size')
  for ordinal, spec in enumerate(specs):
   line = stream.readline(2*1024*1024 + 1)
   need(line.endswith(b'\n') and len(line) <= 2*1024*1024, 'one complete bounded original JSONL row')
   observed_digest.update(line); observed_size += len(line)
   row = strict_json(line); validate_row(row, spec)
   seen = set(); snapshots = all_snapshots(row, seen); max_snapshot_unique = max(max_snapshot_unique, len(seen))
   success = row['status'] == 'SUCCESS'
   need(snapshots == (35 if success else 6), 'all original 35/6 snapshots counted per case')
   counts['observed'] += 1; counts['operator_invocations'] += 1; counts['reference_snapshots'] += snapshots
   counts['success' if success else 'rejected'] += 1
   counts['operator_refusals'] += int(not success)
   counts['by_stage']['operator'] = counts['by_stage'].get('operator', 0) + 1
   counts['by_operation']['masked_scatter']['success' if success else 'rejected'] += 1
   statuses[spec['category'] + ':' + row['status']] += 1
   for role in ROLES:
    before_versions[role + ':' + str(row['before'][role]['version'])] += 1
   input_relations[json.dumps(row['input_relationship'], sort_keys=True, separators=(',', ':'))] += 1
   if success:
    out = row['output']; versions[str(out['version'])] += 1; layouts[output_geometry_key(out)] += 1
    output_empty += int(out['numel'] == 0)
   else:
    key = 'operator:' + row['error_type']; counts['error_types'][key] = counts['error_types'].get(key, 0) + 1
    category = message_category(row['message']); messages[row['message']] += 1; categories[category] += 1
    exceptions_file.add(dict(index=ordinal, category=spec['category'], message_category=category,
     error_type=row['error_type'], message=row['message'], stage=row['stage']))
   if spec['category'] == 'rawBool_layout_tail_cross':
    need(success, 'all frozen raw-Bool layout pairs observed successfully')
    description = bool_description(row); raw_bool.add(description)
    for group, table in description['byte_behavior'].items():
     for key, value in table.items():
      raw_byte_counts[group + ':' + key] += value
    if description['initial_noncanonical_output_bytes'] or any('other_observed_byte' in x for x in description['byte_behavior'].values()):
     variants_file.add(row)
    if spec['details']['inner_length'] == 65 and spec['details']['self_layout'] in ('outer_gap', 'outer_gap_offset'):
     outer_full.add(row); outer_details.add(description)
   owners = sum(b['kind'] != 'same' for b in spec['bindings'].values())
   current_group.append(dict(index=ordinal, status=row['status'], owned_input_references=owners,
    source_dtype=spec['source']['dtype'], mask_dtype=spec['mask']['dtype'], self_dtype=spec['self']['dtype']))
   if len(current_group) == 24:
    successes = sum(x['status'] == 'SUCCESS' for x in current_group)
    batches = 0; live = 0
    for item in current_group:
     if item['status'] == 'SUCCESS':
      live += 1
      if live == 24:
       batches += 1; live = 0
     elif live:
      batches += 1; live = 0
    batches += int(live > 0)
    group = dict(group_index=len(groups), first_index=current_group[0]['index'], last_index=ordinal,
     cases=24, success=successes, rejected=24-successes, success_batches_max24_with_refusal_flush=batches,
     owned_input_references=sum(x['owned_input_references'] for x in current_group),
     proposed_native_descriptor_creations=sum(x['owned_input_references'] for x in current_group)+5*successes,
     proposed_native_snapshot_comparisons=6*24+33*successes+3*(24-successes))
    groups.append(group); groups_file.add(group); current_group = []
   if (ordinal + 1) % 4096 == 0:
    print(json.dumps(dict(read_rows=ordinal+1, read_bytes=observed_size, snapshots=counts['reference_snapshots'])), flush=True)
  need(not current_group and not stream.read(1), 'all exact groups and original EOF with no extra row')
  need(identity(os.fstat(stream.fileno())) == identity(initial), 'observation descriptor unchanged through full stream')
  need(identity(os.stat(observations['path'], follow_symlinks=False)) == identity(initial), 'observation path unchanged through full stream')
 need(observed_size == observations['bytes'] and observed_digest.hexdigest() == observations['sha256'], 'full 747MB observation SHA and extent')
 need(counts == cfg['expected_counts'] == report['counts'], 'complete exact original count dictionary rebuilt')
 need(raw_bool.rows == cfg['raw_bool_subset'] == 3136 and outer_full.rows == outer_details.rows == cfg['outer_gap65_subset'] == 56, 'all predetermined raw-Bool and outer-gap subsets')
 need(len(groups) == 1603 and sum(x['success'] for x in groups) == 30464 and sum(x['rejected'] for x in groups) == 8008, 'all actual outcome groups')
 for item in (raw_bool, outer_full, outer_details, groups_file, exceptions_file, variants_file):
  receipt = item.finish(); outputs[item.path.name] = receipt
 outputs['actual-output-geometry-distribution.json'] = write_json(output / 'actual-output-geometry-distribution.json',
  [dict(snapshot_geometry=strict_json(key), cases=value) for key,value in sorted(layouts.items())])
 outputs['all-original-message-classes.json'] = write_json(output / 'all-original-message-classes.json',
  dict(category_counts=dict(categories), messages=[dict(message=key, cases=value, category=message_category(key)) for key,value in sorted(messages.items())]))
 recheck_ledger(ledger)
 need(not any(name == 'torch' or name.startswith(('torch.', 'numpy', 'hepta')) for name in sys.modules), 'no numerical library or candidate imported')
 outputs['complete-input-ledger.json'] = write_json(output / 'complete-input-ledger.json', ledger)
 final = dict(schema='heptatorch.masked-scatter161.full-observation-census.v1', status='PASS_READ_ONLY_OBSERVATION_CENSUS',
  original_job_id=cfg['original_job_id'], original_authority=authority_proof, observations={**observations, 'all_bytes_streamed':True, 'EOF':True},
  counts=counts, original_source_files=33, original_captured_source_items=46, all_live_and_captured_source_bytes_verified=True,
  original_eleven_and12567_custody_receipt=report['custody'], input_snapshot_initial_versions=dict(before_versions),
  output_initial_versions=dict(versions), output_empty_cases=output_empty, output_geometry_classes=len(layouts),
  category_status_counts=dict(statuses), original_message_category_counts=dict(categories),
  all_errors_classified=('unclassified_original_message' not in categories),
  input_relation_distribution=[dict(relationship=strict_json(k), cases=v) for k,v in sorted(input_relations.items())],
  raw_bool_cases=3136, outer_gap65_cases=56, raw_bool_byte_behavior=dict(raw_byte_counts),
  maximum_unique_snapshots_per_row=max_snapshot_unique, outputs=outputs,
  native_plan_only=dict(groups=1603, cases=38472, protocol_child_not_yet_frozen=True,
   input_owned_references=sum(x['owned_input_references'] for x in groups),
   success_batches_max24_with_refusal_flush=sum(x['success_batches_max24_with_refusal_flush'] for x in groups),
   descriptor_creations=sum(x['proposed_native_descriptor_creations'] for x in groups),
   snapshot_comparisons=sum(x['proposed_native_snapshot_comparisons'] for x in groups),
   executed=False, candidate_result_not_compared=True, exact_new_gate_must_still_be_frozen=True),
  reference_snapshots=1114288, storage_offset_unit='bytes', physical_projection_unit_conversion_explicit=True,
  candidate_executed=False, Torch_executed=False, HIA_interpreter_executed=False,
  candidate_numerical_qualification=False, native_status_mapping_not_qualified=True,
  source_files_and_observations_unmodified=True, duration_seconds=time.monotonic()-start)
 write_json(output / 'report.json', final)
 print(json.dumps(dict(status=final['status'], rows=counts['observed'], success=counts['success'], rejected=counts['rejected'],
  reference_snapshots=1114288, actual_output_initial_versions=dict(versions), raw_bool_byte_behavior=dict(raw_byte_counts),
  error_categories=dict(categories), complete_observation_bytes=observed_size,
  report_sha256=sha((output / 'report.json').read_bytes())), sort_keys=True), flush=True)

if __name__ == '__main__':
 p = argparse.ArgumentParser()
 p.add_argument('--inputs', type=lambda x:Path(x).absolute(), required=True)
 p.add_argument('--expected-inputs-bytes', type=int, required=True)
 p.add_argument('--expected-inputs-sha256', required=True)
 p.add_argument('--expected-controller-bytes', type=int, required=True)
 p.add_argument('--expected-controller-sha256', required=True)
 p.add_argument('--output', type=lambda x:Path(x).absolute(), required=True)
 main(p.parse_args())
