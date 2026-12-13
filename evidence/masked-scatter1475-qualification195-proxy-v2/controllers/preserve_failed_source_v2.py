"""Preserve only the complete failed1321e SOURCE output; no gate execution."""
from pathlib import Path, PurePosixPath
import ctypes, fcntl, hashlib, json, os, stat, sys
CONFIG_PATH = Path('/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-masked161-SOURCE1321e-preservation-input-v2.json')
CONFIG_PIN = {"bytes": 47592, "sha256": "46fe57a0eae00b4fc24700f167e02e70eb02ba005f83f4fc148feacf6aa844b4", "mode": 384}
OWNED = False
MOVED = False
TRANSITIONS = []

def need(x,m):
 if not x:raise ValueError(m)

def signature(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)

def version(s):return ':'.join(map(str,(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)))

def absent(p):
 try:p.lstat()
 except FileNotFoundError:return True
 return False

def encode(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def put(p,raw):
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'wb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 s=p.lstat();need(p.read_bytes()==raw and stat.S_IMODE(s.st_mode)==0o600 and stat.S_ISREG(s.st_mode)and s.st_nlink==1,'whole create-only external receipt')
 return dict(path=str(p),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=stat.S_IMODE(s.st_mode))

def safe_parent_chain(p):
 for q in [p,*p.parents]:
  s=q.lstat();need(stat.S_ISDIR(s.st_mode)and not stat.S_ISLNK(s.st_mode),'real directory parent '+str(q))

def read_hash(p,expected,retain=False):
 s=p.lstat()
 need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==expected['mode']and s.st_size==expected['bytes'],'exact ordinary file metadata '+str(p))
 need(s.st_uid==os.getuid()and s.st_gid==os.getgid(),'original ordinary file owner '+str(p))
 if 'version'in expected:need(version(s)==expected['version'],'original full physical version '+str(p))
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW);data=[]if retain else None;digest=hashlib.sha256();size=0
 with os.fdopen(fd,'rb')as stream:
  need(signature(os.fstat(stream.fileno()))==signature(s),'exact stable opened file '+str(p))
  while True:
   block=stream.read(1024*1024)
   if not block:break
   size+=len(block);digest.update(block)
   if retain:data.append(block)
  need(signature(os.fstat(stream.fileno()))==signature(s)and signature(p.lstat())==signature(s),'whole read stability '+str(p))
 need(size==expected['bytes']and digest.hexdigest()==expected['sha256'],'whole file identity '+str(p))
 row=dict(path=str(p),bytes=size,sha256=digest.hexdigest(),mode=stat.S_IMODE(s.st_mode),uid=s.st_uid,gid=s.st_gid,link_count=s.st_nlink,version=version(s),signature=list(signature(s)))
 return row,b''.join(data)if retain else None

def sync_dir(p):
 fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)

def census(root, expected, empty_dirs=(), directory_pins=None, allow_root_rename=False):
 before = root.lstat()
 need(stat.S_ISDIR(before.st_mode) and not stat.S_ISLNK(before.st_mode), 'real source root')
 actual = set(); directories = {'.'}; wanted_dirs = {'.'}
 need(isinstance(empty_dirs, (list, tuple)) and len(set(empty_dirs)) == len(empty_dirs), 'unique explicitly declared empty directories')
 for name in list(expected) + list(empty_dirs):
  rel = PurePosixPath(name)
  need(name and not rel.is_absolute() and '..' not in rel.parts and str(rel) == name and chr(92) not in name and name != '.', 'safe exact relative path')
  wanted_dirs.update(map(str, rel.parents))
 wanted_dirs.update(empty_dirs)
 statuses = {'.': before}
 for parent, dirs, files in os.walk(root, followlinks=False):
  for name in dirs:
   path = Path(parent) / name; status = path.lstat()
   need(stat.S_ISDIR(status.st_mode) and not stat.S_ISLNK(status.st_mode), 'no directory links')
   relative = path.relative_to(root).as_posix()
   directories.add(relative); statuses[relative] = status
  for name in files:
   path = Path(parent) / name; status = path.lstat()
   need(stat.S_ISREG(status.st_mode) and status.st_nlink == 1, 'only regular single-link source files')
   actual.add(path.relative_to(root).as_posix())
 need(actual == set(expected) and directories == wanted_dirs, 'exact whole directory and file census')
 for name in empty_dirs:
  need(not any(item.startswith(name + '/') for item in directories | actual), 'declared directory remains exactly empty ' + name)
 if directory_pins is not None:
  need(set(directory_pins) == directories, 'complete exact observed directory metadata population')
  for name, pin in directory_pins.items():
   status = statuses[name]
   need(set(pin) == {'mode', 'raw_mode', 'uid', 'gid', 'nlink', 'version'}, 'exact directory pin fields')
   need((stat.S_IMODE(status.st_mode), status.st_mode, status.st_uid, status.st_gid, status.st_nlink) == (pin['mode'], pin['raw_mode'], pin['uid'], pin['gid'], pin['nlink']), 'observed directory mode owner and links ' + name)
   if allow_root_rename and name == '.':
    need(version(status).split(':')[:-1] == pin['version'].split(':')[:-1], 'same renamed root dev inode size and mtime; ctime separately recorded')
   else:
    need(version(status) == pin['version'], 'exact observed directory physical version ' + name)
 rows = {name: read_hash(root / name, pin)[0] for name, pin in sorted(expected.items())}
 directory_rows = {}
 for name, status in sorted(statuses.items()):
  current = (root if name == '.' else root / name).lstat()
  need(signature(current) == signature(status) and (current.st_uid, current.st_gid) == (status.st_uid, status.st_gid), 'complete directory metadata stable during whole census ' + name)
  directory_rows[name] = dict(path=str(root if name == '.' else root / name), signature=list(signature(status)), mode=stat.S_IMODE(status.st_mode), uid=status.st_uid, gid=status.st_gid, version=version(status))
 need(signature(root.lstat()) == signature(before), 'root unchanged during whole census')
 return dict(root=str(root), directory_signature=list(signature(before)), directories=directory_rows, files=rows)

def main():
 global OWNED, MOVED, CONFIG, OUT, SOURCE, RETAINED
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, 'isolated stdlib-only controller')
 need(len(sys.argv) == 1, 'no undeclared controller arguments')
 config_metadata, config_raw = read_hash(CONFIG_PATH, CONFIG_PIN, True)
 CONFIG = json.loads(config_raw)
 need(CONFIG['schema'] == 'heptatorch.masked161.failed1321e-preservation-input.v2', 'exact preservation schema')
 base = Path(CONFIG['base']); SOURCE = Path(CONFIG['failed_source_output'])
 RETAINED = Path(CONFIG['preserved_source_output']); OUT = Path(CONFIG['preservation_receipt_output'])
 qualification = Path(CONFIG['qualification_root'])
 need(SOURCE.parent == RETAINED.parent == OUT.parent == base and len({SOURCE, RETAINED, OUT}) == 3, 'three independent exact sibling paths')
 need(SOURCE.name == 'masked-scatter1475-legal-proxy-qualification-source-v1', 'only own failed SOURCE output')
 need(RETAINED.name == 'masked-scatter1475-legal-proxy-qualification-source-failed1321e-v2', 'frozen retained output')
 need(OUT.name == 'masked-scatter1475-source1321e-preservation-receipt-v2', 'frozen external receipt output')
 need(CONFIG['failed_job_id'] == '1a26f07813f-10ced-1321e', 'only original failed job')
 need(set(CONFIG['failed_files']) == {'main-process.json', 'main.stdout', 'main.stderr'}, 'exact three original failure artifacts')
 need(sum(x['bytes'] for x in CONFIG['failed_files'].values()) == 3993, 'all complete failure bytes')
 need(CONFIG['failed_empty_directories'] == ['main'] and set(CONFIG['failed_directory_pins']) == {'.', 'main'}, 'only the actual observed empty main directory')
 observation_raw = CONFIG['readonly_inspection']['full_stdout_report_text'].encode()
 need(len(observation_raw) == 5086 and hashlib.sha256(observation_raw).hexdigest() == CONFIG['readonly_inspection']['full_stdout_sha256'] == 'e3f6f1cc8a35eb30a1ef4117a5326a1e9bfcf43c7ea2f99caa7341ed27c69ef8', 'whole original readonly observation text')
 observation = json.loads(observation_raw)
 need(observation['before'] == observation['after'] and set(observation['before']) == {'.', 'main'} | set(CONFIG['failed_files']), 'actual stable two directories and three files')
 need(observation['root'] == str(SOURCE) and observation['regular_bytes'] == 3993 and not observation['filesystem_writes'] and not observation['renames'], 'original readonly inspection scope')
 for name, pin in CONFIG['failed_directory_pins'].items():
  need(pin == {key: observation['before'][name][key] for key in pin}, 'exact directory fields from original lossless observation ' + name)
  need(pin['version'] == ':'.join(str(observation['before'][name][key]) for key in ('dev', 'inode', 'bytes', 'mtime_ns', 'ctime_ns')), 'full version string equals lossless integer metadata ' + name)
 for name, pin in CONFIG['failed_files'].items():
  need(pin['version'] == observation['before'][name]['version'] and {'bytes': pin['bytes'], 'sha256': pin['sha256']} == observation['files'][name], 'actual original failure file binding ' + name)
 need(len(CONFIG['qualification_files']) == 195 and sum(x['bytes'] for x in CONFIG['qualification_files'].values()) == 15149458, 'complete frozen195 qualification population')
 original_request = CONFIG['original_SOURCE_request']; successor_request = CONFIG['proposed_recovery_SOURCE_request']
 need(set(original_request) == set(successor_request), 'same complete request field set')
 need([k for k in original_request if original_request[k] != successor_request[k]] == ['idempotency_key'], 'SOURCE successor changes only the reviewed key')
 need(original_request['idempotency_key'] == 'runtime-validation-masked-scatter161-legal-proxy-full-source-controls-v1', 'exact original failed key')
 need(successor_request['idempotency_key'] == 'runtime-validation-masked-scatter161-proxy-source-after-parent-restoration-v1', 'explicit inactive recovery key')
 for path in (base, SOURCE, qualification, CONFIG_PATH.parent): safe_parent_chain(path)
 need(absent(RETAINED) and absent(OUT), 'no existing preservation or receipt destination')
 authority_pin = CONFIG['failed_authority']; controller_pin = CONFIG['SOURCE_controller']
 authority_before, authority_raw = read_hash(Path(authority_pin['path']), authority_pin, True)
 controller_before, unused = read_hash(Path(controller_pin['path']), controller_pin)
 authority = json.loads(authority_raw)
 need(authority['job_id'] == CONFIG['failed_job_id'] and authority['request'] == original_request, 'whole pinned actual failed authority and exact original request')
 need(original_request['args'] == ['-I', '-S', '-B', controller_pin['path']], 'unchanged original SOURCE controller')
 q_before = census(qualification, CONFIG['qualification_files'])
 contract_pin = CONFIG['qualification_files']['source-contract.json']
 need(contract_pin['sha256'] == CONFIG['qualification_contract_sha256'], 'exact frozen195 contract pin')
 unused, contract_raw = read_hash(qualification / 'source-contract.json', contract_pin, True)
 contract = json.loads(contract_raw)
 need(contract['local_inputs'] == {k: v for k, v in CONFIG['qualification_files'].items() if k != 'source-contract.json'}, 'all194 complete source pins and physical modes equal actual contract')
 before = census(SOURCE, CONFIG['failed_files'], CONFIG['failed_empty_directories'], CONFIG['failed_directory_pins'])
 for name, pin in CONFIG['failed_files'].items():
  need((SOURCE / name).read_bytes() == pin['text'].encode(), 'whole original failure text ' + name)
 process = json.loads(CONFIG['failed_files']['main-process.json']['text'])
 need(process['exit_code'] == 1 and process['stdout_bytes'] == 0 and process['stderr_bytes'] == 3152, 'actual failed main process retained')
 base_fd = os.open(base, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
 source_fd = os.open(SOURCE, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
 try:
  base_identity = os.fstat(base_fd)
  need(signature(os.fstat(source_fd)) == tuple(before['directory_signature']), 'held original failed directory identity')
  need(base_identity.st_dev == os.fstat(source_fd).st_dev, 'same-filesystem directory preservation')
  libc = ctypes.CDLL(None, use_errno=True); rename = libc.renameat2
  rename.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint); rename.restype = ctypes.c_int
  OUT.mkdir(mode=0o700); OWNED = True
  lock_fd = os.open(OUT / 'preservation.lock', os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
  with os.fdopen(lock_fd, 'w+b') as lock:
   fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
   preflight = put(OUT / 'preflight.json', encode(dict(schema='heptatorch.masked161.failed1321e-preservation-preflight.v2', config=config_metadata, authority=authority_before, controller=controller_before, original_failed_output=before, complete_qualification=q_before, original_request=original_request, proposed_inactive_recovery_request=successor_request)))
   need(census(SOURCE, CONFIG['failed_files'], CONFIG['failed_empty_directories'], CONFIG['failed_directory_pins']) == before, 'all three complete failure files stable immediately before rename')
   need(census(qualification, CONFIG['qualification_files']) == q_before, 'all195 qualification files unchanged before rename')
   need(read_hash(Path(authority_pin['path']), authority_pin)[0] == authority_before and read_hash(Path(controller_pin['path']), controller_pin)[0] == controller_before, 'complete original authority and controller unchanged')
   need(signature(os.fstat(source_fd)) == tuple(before['directory_signature']), 'held original directory unchanged immediately before rename')
   need((base.lstat().st_dev, base.lstat().st_ino, base.lstat().st_mode) == (base_identity.st_dev, base_identity.st_ino, base_identity.st_mode), 'same original parent identity')
   need(absent(RETAINED), 'retained destination remains absent')
   if rename(base_fd, os.fsencode(SOURCE.name), base_fd, os.fsencode(RETAINED.name), 1) != 0:
    raise OSError(ctypes.get_errno(), 'exact failed directory no-replace rename failed')
   MOVED = True
   TRANSITIONS.append(dict(source=str(SOURCE), destination=str(RETAINED), renameat2_flags=1, copied_bytes=0))
   os.fsync(base_fd)
   after = census(RETAINED, CONFIG['failed_files'], CONFIG['failed_empty_directories'], CONFIG['failed_directory_pins'], allow_root_rename=True)
   need(absent(SOURCE), 'original SOURCE output absent only after successful complete preservation')
   need(after['directory_signature'][:6] == before['directory_signature'][:6], 'same whole directory inode, mode, links, size and mtime; rename ctime recorded separately')
   need(list(signature(os.fstat(source_fd))) == after['directory_signature'], 'retained path still names held original directory')
   need(set(before['directories']) == set(after['directories']) == {'.', 'main'}, 'exact two preserved directories')
   need((before['directories']['.']['uid'], before['directories']['.']['gid']) == (after['directories']['.']['uid'], after['directories']['.']['gid']), 'renamed root owner unchanged')
   left_directory = dict(before['directories']['main']); right_directory = dict(after['directories']['main'])
   left_directory.pop('path'); right_directory.pop('path')
   need(left_directory == right_directory, 'empty main same inode and all metadata including ctime and mtime')
   for name in CONFIG['failed_files']:
    left = dict(before['files'][name]); right = dict(after['files'][name])
    left.pop('path'); right.pop('path')
    need(left == right, 'same complete original file bytes and all physical metadata after parent rename ' + name)
   q_after = census(qualification, CONFIG['qualification_files'])
   need(q_after == q_before, 'all195 qualification bytes, modes and versions unchanged after preservation')
   need(read_hash(CONFIG_PATH, CONFIG_PIN)[0] == config_metadata, 'fixed configuration unchanged')
   need(read_hash(Path(authority_pin['path']), authority_pin)[0] == authority_before and read_hash(Path(controller_pin['path']), controller_pin)[0] == controller_before, 'external actual authority and frozen SOURCE controller unchanged after preservation')
   final = put(OUT / 'preserved-manifest.json', encode(dict(schema='heptatorch.masked161.failed1321e-preserved-manifest.v2', before=before, after=after, qualification_before=q_before, qualification_after=q_after, transitions=TRANSITIONS)))
   result = dict(schema='heptatorch.masked161.failed1321e-preservation-report.v2', status='PASS_ORIGINAL_FAILED_SOURCE_DIRECTORY_PRESERVED', failed_job_id=CONFIG['failed_job_id'], original_status_remains='FAILED', original_source_output=str(SOURCE), retained_output=str(RETAINED), files=3, bytes=3993, directories=2, empty_directories=['main'], all_nested_directory_metadata_preserved=True, root_ctime_before=before['directory_signature'][6], root_ctime_after=after['directory_signature'][6], old_preserver_failed_job_remains_failed=CONFIG['old_preserver_failure']['job_id'], readonly_inspection_job=CONFIG['readonly_inspection']['job_id'], all_file_bytes_and_metadata_preserved=True, original_directory_inode_preserved=True, whole195_qualification_unchanged=True, qualification_files=195, qualification_bytes=15149458, qualification_contract_sha256=CONFIG['qualification_contract_sha256'], preflight=preflight, final_manifest=final, no_destination_replaced=True, source_controller_not_executed=True, SOURCE_controls_executed=False, native_executed=False, Torch_executed=False, qualification_advanced=False, proposed_SOURCE_request_is_inactive=True, transitions=TRANSITIONS)
   report = put(OUT / 'report.json', encode(result))
   sync_dir(OUT)
   print(json.dumps(dict(report=report, result=result), sort_keys=True), flush=True)
 finally:
  os.close(source_fd); os.close(base_fd)

if __name__ == '__main__':
 try: main()
 except BaseException as exc:
  if OWNED:
   failure = dict(schema='heptatorch.masked161.failed1321e-preservation-failure.v2', status='FAILED_NO_AUTOMATIC_RETRY', type=type(exc).__name__, error=str(exc), moved=MOVED, transitions=TRANSITIONS, original_path_exists=not absent(SOURCE), retained_path_exists=not absent(RETAINED), original_failed_job_remains_failed=True, qualification_advanced=False)
   try: put(OUT / 'failure.json', encode(failure))
   except BaseException: pass
  raise
