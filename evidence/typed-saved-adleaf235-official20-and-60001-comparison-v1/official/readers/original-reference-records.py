"""Full raw SavedOriginal220 reference records with strict custody; no Torch or candidate execution."""
from pathlib import Path
import json
import itertools
import math
import stat

from reader_support import need, sha

SOURCES = {'collect.py': (8217, 'f9ec6e7fa5d7282e236676ff83fd30eb179fee1ba61a0dd64899d1a23779d5ec'), 'fixed-inputs.json': (14316, '77d2d102d32ce405b85bbe2998c5aee6e6b1756237239b96ddb898fa9720cd30'), 'reference-observer.py': (14817, '505f1b11197a75e2f14894dda873989c65d49231dc1fb7054d70a6ada8357143'), 'reference.py': (5213, '63e2e23d2adc6c3f95d4661e053d6abab15faad6886e432d6a31157d126ba62e'), 'reference_support.py': (5224, '5278cf84c614073a551f52a9dd4210a1f774bf3bf061e3801965f526c199723f')}
COORDINATORS = {
    'tests/current_runtime_process.py': (9586, '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),
    'tests/rankn_float_copysign_v1/reference_environment.py': (7644, '04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1'),
    'tests/pinned_reference_custody.py': (52536, 'fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e'),
}
WHEEL_SHA = '0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3'
ANCHOR_SHA = '0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0'
PRIVATE_CODE = ("import pathlib,sys; p=pathlib.Path(sys.argv[1]); "
    "assert pathlib.Path(sys.executable)==p/'bin/python3.12'; "
    "assert pathlib.Path(sys.prefix)==p and pathlib.Path(sys.base_prefix)==p; "
    "assert all(not pathlib.Path(x).exists() or pathlib.Path(x).resolve().is_relative_to(p) for x in sys.path); "
    "print(sys.version)")
STAGES = ('installation-before', 'private-interpreter',
          'fixed20-typed-saved-adleaf228', 'installation-after')
FIELDS = ('shape', 'strides', 'numel', 'storage_offset', 'storage_bytes', 'version',
          'requires_grad', 'is_leaf', 'grad_fn', 'physical_hex', 'logical_hex',
          'contiguous', 'channels_last', 'dtype', 'element_width', 'is_view', 'base_is_none')


def record(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def ordinary_absolute(value):
    need(isinstance(value, str), 'original absolute path string')
    path = Path(value)
    need(path.is_absolute() and '..' not in path.parts and str(path) == value,
         'canonical original path syntax')
    return path


def process(root, label, inputs):
    folder = root / 'processes' / label
    receipt = inputs.json(folder / 'runner.json')
    streams = {name: inputs.read(folder / ('runner.' + name)) for name in ('stdout', 'stderr')}
    need(receipt['started'] is True and receipt['exit_code'] == 0
         and receipt['timeout_seconds'] == 900
         and receipt['stdout_EOF'] is True and receipt['stderr_EOF'] is True
         and receipt['forced_cleanup'] is False
         and not receipt.get('timed_out') and not receipt.get('execution_error')
         and receipt['cleanup_errors'] == [] and receipt['running_descendants_after_cleanup'] == []
         and receipt['terminated_process_groups'] == []
         and receipt['termination_method'] == 'exact-PID-starttime-and-pidfd-signals',
         ('complete original clean custody process', label))
    need(type(receipt['pid']) is int and receipt['pid'] > 0
         and any(row['pid'] == receipt['pid'] for row in receipt['tracked_processes']),
         'original child PID is represented in its original process tree')
    for name, raw in streams.items():
        need(len(raw) == receipt[name + '_bytes'] and sha(raw) == receipt[name + '_sha256'],
             ('whole original process stream through EOF', label, name))
    need(set(p.name for p in folder.iterdir()) == {'runner.json', 'runner.stdout', 'runner.stderr'},
         'complete exact three-file original child record directory')
    return receipt, streams


def read_all(root, repository, inputs):
    root = Path(root).resolve(strict=True)
    repository = Path(repository).resolve(strict=True)
    here = Path(__file__).resolve().parent.parent / "reference"
    custody = inputs.json(root / 'report.json')
    need(custody['schema'] == 'heptatorch.typed-saved-adleaf228.reference-custody.v1'
         and custody['status'] == 'PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION'
         and custody['native_executed'] is False
         and custody['full_pytorch_rewrite_complete'] is False
         and custody['wheel_members'] == 12567
         and custody['complete_installation_verified_before_and_after'] is True
         and custody['fresh_staged_reference_sources_executed'] is True
         and custody['private_interpreter_executed'] is True,
         'complete successful original custody collection, not a numerical comparison')
    source_inventory = {}
    for name, (size, digest) in SOURCES.items():
        wanted = dict(bytes=size, sha256=digest)
        current = inputs.read(here / name, wanted)
        staged = inputs.read(root / 'producer' / name, wanted)
        need(current == staged, 'whole frozen and actually staged reference source')
        source_inventory[name] = record(staged)
    need(custody['source_files'] == source_inventory
         and set(p.name for p in (root / 'producer').iterdir()) == set(SOURCES),
         'complete original five-source inventory and staged directory')
    coordinator_inventory = {}
    for name, (size, digest) in COORDINATORS.items():
        path = repository / name
        raw = inputs.read(path, dict(bytes=size, sha256=digest))
        coordinator_inventory[str(path)] = record(raw)
    need(custody['coordinator_files'] == coordinator_inventory,
         'whole exact original three custody and process coordinator sources')
    prefix = ordinary_absolute(custody['private_prefix'])
    python = prefix / 'bin/python3.12'
    rows = custody['processes']
    need(len(rows) == 4 and [row['stage'] for row in rows] == list(STAGES),
         'all four original custody processes in order')
    receipts, streams = {}, {}
    for row, label in zip(rows, STAGES):
        need(set(row) == {'stage', 'receipt'}
             and row['receipt'] == str(root / 'processes' / label / 'runner.json'),
             'original process receipt path, not a synthesized process identity')
        receipts[label], streams[label] = process(root, label, inputs)
    first_argv = receipts['installation-before']['argv']
    need(type(first_argv) is list and len(first_argv) == 17, 'whole original installation argv')
    copied_path = ordinary_absolute(first_argv[14])
    copied = inputs.read(copied_path, custody['copied_manifest'])
    head = ['/usr/bin/env', 'ATEN_CPU_CAPABILITY=avx2', 'OMP_NUM_THREADS=1',
            'MKL_NUM_THREADS=1', 'OPENBLAS_NUM_THREADS=1', str(python), '-I', '-B']
    verifier = repository / 'tests/rankn_float_copysign_v1/reference_environment.py'
    commands = {
        label: head + [str(verifier), '--prefix', str(prefix),
            '--wheel', str(prefix / 'pytorch-reference-wheel.whl'),
            '--copied-manifest', str(copied_path), '--output', str(root / (label + '.json'))]
        for label in ('installation-before', 'installation-after')}
    commands['private-interpreter'] = head + ['-c', PRIVATE_CODE, str(prefix)]
    commands['fixed20-typed-saved-adleaf228'] = head + [
        str(root / 'producer/reference.py'), '--output', str(root / 'reference')]
    for label in STAGES:
        need(receipts[label]['argv'] == commands[label], ('entire actual unmodified argv', label))
    version_raw = streams['private-interpreter']['stdout']
    need(version_raw.startswith(b'3.12.') and version_raw.endswith(b'\n')
         and len(version_raw.splitlines()) == 1, 'actual isolated private CPython3.12 startup output')
    before = inputs.json(root / 'installation-before.json')
    after = inputs.json(root / 'installation-after.json')
    need(before == after and json.loads(streams['installation-before']['stdout']) == before
         and json.loads(streams['installation-after']['stdout']) == after,
         'both whole original installation reports agree with their own entire stdout')
    need(before['status'] == 'PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION'
         and before['prefix'] == str(prefix) and before['python'] == str(python)
         and before['wheel'] == dict(path=str(prefix / 'pytorch-reference-wheel.whl'),
                                    bytes=209530490, sha256=WHEEL_SHA)
         and before['wheel_members'] == 12567 and before['wheel_member_bytes'] == 751277549
         and before['copied_manifest_sha256'] == sha(copied)
         and before['original_custodian_sha256'] == COORDINATORS['tests/pinned_reference_custody.py'][1]
         and before['original_wheel_anchor_sha256'] == ANCHOR_SHA
         and before['native_executed'] is False and before['torch_executed'] is False,
         'entire fixed official wheel, anchor and actual copied Python/support manifest')
    for flag in ('complete_wheel_member_bytes_and_modes_verified',
                 'original_immutable_member_and_installed_mode_predicates_used',
                 'pip_rewritten_RECORD_checked_as_copied_installation_metadata',
                 'all_regular_files', 'all_single_link', 'all_private_inodes_unique',
                 'public_installation_not_reused'):
        need(before[flag] is True, ('original full installation predicate', flag))
    need(custody['wheel'] == before['wheel']
         and custody['installation_files'] == before['installation_files'],
         'custody summary equals its complete installation reports')
    reference_root = root / 'reference'
    report = inputs.json(reference_root / 'report.json')
    observer_raw = inputs.read(reference_root / 'observer-report.json')
    observations_raw = inputs.read(reference_root / 'observations.jsonl')
    observer = json.loads(observer_raw)
    need(report == custody['reference']
         and report['schema'] == 'heptatorch.typed-saved-adleaf228.reference-capture.v1'
         and report['status'] == 'PASS_REFERENCE_CAPTURE_COMPLETE20'
         and report['source_inventory'] == source_inventory
         and report['observations'] == record(observations_raw)
         and report['observer_report'] == record(observer_raw)
         and report['torch_version'] == '2.15.0+cpu'
         and report['torch_git_version'] == 'd0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
         and report['python'] == str(python),
         'whole original worker report, producer identities and both full outputs')
    for flag in ('no_candidate_executed', 'integer_model_not_used_as_reference',
                 'all_errors_preserved', 'observation_equality_not_yet_established',
                 'original_denominator_preserved', 'current_private_custody_provided_by_collector'):
        need(report[flag] is True, ('original worker declaration', flag))
    need(observer['schema']=='heptatorch.typed-saved-adleaf228.reference-observer.v1'
         and observer['fixed_recipe_sha256']==SOURCES['fixed-inputs.json'][1]
         and observer['original_recipes']==20
         and observer['torch_runtime_custody']=='EXTERNAL_SUPERVISOR_REQUIRED'
         and observer['candidate_executed'] is False and observer['source_model_executed'] is False
         and observer['Torch_outcome_is_observed_not_prescribed'] is True,
         'entire actual SavedVariable observations without model expectations')
    plan=inputs.json(here/'fixed-inputs.json');recipes=plan['cases']
    need(plan['case_count']==len(recipes)==20,'all original20 unchanged recipes')
    lines=observations_raw.splitlines(keepends=True)
    need(len(lines)==len(observer['rows'])==20,'complete16 observation lines and original ledger')
    actual=[];counts=dict(cases=20,lifetimes=20,success=0,errors=0,checkpoints=0,snapshots=0,fields=0,saved_events=0,public_accesses=0,backward_calls=0,gradient_accesses=0)
    for recipe,line,ledger in zip(recipes,lines,observer['rows']):
        need(line.endswith(b'\n') and len(line)==ledger['bytes']and sha(line)==ledger['sha256'],
             'whole exact original line')
        value=json.loads(line);validate_observation(value,recipe,plan['release_order'][recipe['case_id']])
        need(value['case_id']==ledger['case_id']and value['status']==ledger['status']
             and value['snapshots']==ledger['snapshots']==sum(len(t['snapshots'])for t in value['timeline'])
             and len(value['timeline'])==ledger['checkpoints']
             and len(value['saved_events'])==ledger['saved_events']
             and len(value['public_accesses'])==ledger['public_accesses']
             and len(value['backward_calls'])==ledger['backward_calls']
             and len(value['gradient_accesses'])==ledger['gradient_accesses'],'entire original row and ledger')
        actual.append(value)
        counts['success'if value['status']=='ok'else'errors']+=1
        counts['checkpoints']+=ledger['checkpoints'];counts['snapshots']+=ledger['snapshots']
        counts['saved_events']+=ledger['saved_events'];counts['public_accesses']+=ledger['public_accesses']
        counts['backward_calls']+=ledger['backward_calls'];counts['gradient_accesses']+=ledger['gradient_accesses']
    counts['fields']=17*counts['snapshots']
    need(counts==report['counts']and json.loads(streams['fixed20-typed-saved-adleaf228']['stdout'])==
         dict(status=report['status'],counts=counts),'complete worker stdout and actual full20 census')
    need(observer['actual_counts']=={k:counts[k]for k in ('cases','errors','snapshots','fields','saved_events','public_accesses','backward_calls','gradient_accesses')},
         'full actual observer census')
    wanted_files={'report.json','installation-before.json','installation-after.json'}
    wanted_files.update('producer/'+n for n in SOURCES)
    wanted_files.update('processes/'+stage+'/'+f for stage in STAGES
                        for f in ('runner.json','runner.stdout','runner.stderr'))
    wanted_files.update('reference/'+n for n in ('report.json','observer-report.json','observations.jsonl'))
    actual_files=set()
    for path in root.rglob('*'):
        st=path.lstat()
        if stat.S_ISREG(st.st_mode):
            need(st.st_nlink==1,'single-link original reference record')
            actual_files.add(path.relative_to(root).as_posix())
        else:need(stat.S_ISDIR(st.st_mode),'no symlink or special evidence entry')
    need(actual_files==wanted_files,'complete reference evidence file census')
    return actual,dict(schema='heptatorch.typed-saved-adleaf228.reference-record-proof.v1',
        counts=counts,original_processes=receipts,original_process_streams={
            label:{name:record(raw)for name,raw in streams[label].items()}for label in STAGES},
        source_files=source_inventory,coordinator_files=coordinator_inventory,copied_manifest=record(copied),
        whole_installation_reports_equal=True,wheel_members=12567,wheel_member_bytes=751277549,
        actual_observation_errors_retained=True,reader_Torch_executed=False,reader_native_executed=False,
        complete_capture_is_not_numerical_equality=True)


def validate_snapshot(snap,dtype):
    need(set(snap)==set(FIELDS),'all exact17 original fields')
    shape=snap['shape'];strides=snap['strides']
    widths={0:4,1:1,2:8,4:8,5:2,6:2}
    names={0:'torch.float32',1:'torch.bool',2:'torch.int64',4:'torch.float64',5:'torch.float16',6:'torch.bfloat16'}
    width=widths[dtype]
    need(type(shape)is list and type(strides)is list and 0<=len(shape)==len(strides)<=64
         and all(type(x)is int and x>=0 for x in shape+strides),'entire observed geometry')
    need(type(snap['numel'])is int and snap['numel']==math.prod(shape)
         and type(snap['version'])is int and snap['version']>=0
         and type(snap['storage_offset'])is int and snap['storage_offset']>=0
         and snap['storage_offset']%width==0 and snap['element_width']==width
         and snap['dtype']==names[dtype],'typed extent and actual unmodified Version')
    need(type(snap['requires_grad'])is int and snap['requires_grad']in (0,1)
         and all(type(snap[k])is bool for k in ('is_leaf','contiguous','channels_last','is_view','base_is_none'))
         and (snap['grad_fn']is None or type(snap['grad_fn'])is str),'actual flags and grad_fn')
    raw=bytes.fromhex(snap['physical_hex']);logical=bytes.fromhex(snap['logical_hex'])
    need(raw.hex()==snap['physical_hex']and logical.hex()==snap['logical_hex']
         and len(raw)==snap['storage_bytes']and len(raw)%width==0 and len(logical)==width*snap['numel'],
         'entire original physical and logical bytes')
    gathered=bytearray()
    for coord in itertools.product(*(range(n)for n in shape)):
        at=snap['storage_offset']+width*sum(i*s for i,s in zip(coord,strides))
        need(0<=at<=len(raw)-width,'every logical address within full physical storage')
        gathered.extend(raw[at:at+width])
    need(bytes(gathered)==logical,'actual logical bytes are full observed storage projection')
    # Layout flags are retained as actual booleans, never normalized or inferred here.

def lifecycle_states(recipe,release_order):
    roles={};saved=set();states=[]
    def at(label,add=None,drop=None,save=None,release=None):
        if add is not None:roles[add]=None
        if drop is not None:del roles[drop]
        if save is not None:saved.add(save)
        if release is not None:saved.remove(release)
        states.append((label,sorted(roles),sorted(saved)))
    at('created-noAD',add='original');at('requires-grad-leaf');at('seed-created',add='seed')
    if recipe['save_phase']=='after-backward':
        at('backward-before-save');at('public-prior-grad',add='prior_grad')
    at('saved-first',save='first');at('saved-twin',save='twin')
    at('unpacked-same-original',add='unpacked')
    at('backward-after-unpack');at('get-real-grad',add='grad')
    at('release-original',drop='original');at('Saved-only-original-with-grad',drop='unpacked')
    at('revived-same-AD-node',add='revived');at('revived-same-grad',add='same_grad')
    at('accumulate-existing-grad');at('cleared-grad-old-public-survives')
    at('rebuild-grad');at('get-rebuilt-grad',add='rebuilt_grad')
    at('current-requires-grad-false');at('unpack-current-metadata',add='toggled')
    at('current-requires-grad-true');at('stale-saved-current-original')
    at('release-stale-first',release='first');at('release-stale-twin',release='twin')
    at('save-current-Version',save='current');at('drop-revived',drop='revived')
    at('Saved-only-second-with-real-grad',drop='toggled');at('republish-final-original',add='last')
    if release_order=='saved-last':
        at('last-public-first',drop='last');at('last-Saved-reclaims-leaf',release='current')
    else:
        at('last-Saved-first',release='current');at('last-public-reclaims-leaf',drop='last')
    for name in list(roles):at('release-'+name,drop=name)
    return states


def validate_identity(facts):
    need(set(facts)=={'tensor_impl','storage_impl','python_id'}
         and all(type(x)is int and x>0 for x in facts.values()),'three exact raw identity facts')


def validate_grad_image(facts):
    need(type(facts)is dict and type(facts.get('present'))is bool,'actual optional gradient binding')
    if not facts['present']:
        need(set(facts)=={'present'},'absent gradient has no synthesized data')
    else:
        need(set(facts)=={'present','snapshot','identity'},'whole present gradient observation')
        validate_snapshot(facts['snapshot'],0);validate_identity(facts['identity'])


def validate_observation(value,recipe,release_order):
    need(value['case_id']==recipe['case_id']and value['dtype']==recipe['dtype']==0 and value['recipe']==recipe
         and value['release_order']==release_order and value['status']in ('ok','error'),
         'exact original20 recipe, release order and actual outcome')
    for key in ('no_model_expectation_used','actual_SavedVariable','public_unpack_returns_actual_saved_tensor',
                'saved_holder_backward_never_called','does_not_claim_hooks_nonleaf_or_general_autograd',
                'native_error_controls_are_separate'):
        need(value[key]is True,('explicit finite raw AD identity boundary',key))
    need(value['public_unpack_explicit_detach']is False and value['candidate_executed']is False
         and value['holder_kind']=='save_for_backward_without_leaf_input_edge'
         and type(value['backward_executed'])is bool,'raw unpack and actual independent Saved holder')
    states=lifecycle_states(recipe,release_order)
    all_roles={n for _,names,_ in states for n in names}
    timeline=value['timeline'];need(len(timeline)<=len(states),'bounded original20 lifecycle')
    known_roles=set();known_holders=set()
    for item,(label,names,saved)in zip(timeline,states):
        need(item['label']==label and sorted(item['snapshots'])==names and sorted(item['identities'])==names
             and item['saved_owners']==saved,'exact original public and Saved roles at this checkpoint')
        known_roles.update(names);known_holders.update(saved)
        need(set(item['known_holder_weak_liveness'])==known_holders
             and all(type(x)is bool for x in item['known_holder_weak_liveness'].values()),
             'complete actual Saved-holder graph weak liveness')
        need(set(item['known_public_weak_liveness'])==known_roles
             and all(type(x)is bool for x in item['known_public_weak_liveness'].values())
             and type(item['storage_expired'])is bool,'actual weak liveness and storage lifetime without outcome assumptions')
        for name,snap in item['snapshots'].items():
            validate_snapshot(snap,0);validate_identity(item['identities'][name])
        pairs={a+'--'+b:(a,b)for a,b in itertools.combinations(names,2)}
        need(set(item['relations'])==set(pairs),'every directed public alias/Version pair')
        for key,(a,b)in pairs.items():
            relation=item['relations'][key]
            need(set(relation)=={'same_tensor','same_storage','left_version','right_version'}
                 and type(relation['same_tensor'])is bool and type(relation['same_storage'])is bool,
                 'all four directed relationship fields')
            need(relation['left_version']==item['snapshots'][a]['version']
                 and relation['right_version']==item['snapshots'][b]['version']
                 and relation['same_tensor']==(item['identities'][a]['python_id']==item['identities'][b]['python_id'])
                 and relation['same_storage']==(item['identities'][a]['storage_impl']==item['identities'][b]['storage_impl']),
                 'mechanical equality of simultaneously observed identities and Versions')
        expected_bindings={n for n in names if item['identities'][n]['tensor_impl']==value['original_identity']['tensor_impl']}
        need(set(item['gradient_bindings'])==expected_bindings,'actual .grad observed for every current original alias')
        for binding in item['gradient_bindings'].values():validate_grad_image(binding)
    if timeline:
        first=timeline[0]['snapshots']['original']
        need(first['shape']==recipe['shape']and first['strides']==recipe['strides']
             and first['storage_offset']==recipe['offset']*recipe['width']
             and first['physical_hex']==recipe['physical_hex'],'complete original input geometry and bytes')
        validate_identity(value['original_identity'])
        need(value['original_identity']==timeline[0]['identities']['original'],'original identity captured before AD enable and saves')
    if value['status']=='ok':
        need(len(timeline)==len(states)and value['stage']=='complete','whole AD leaf lifecycle including both Saved-only phases')
    else:
        need(type(value['error'])is dict and all(type(value['error'][k])is str for k in ('type','message','traceback')),
             'complete original error preserved')
        for snap in value.get('error_snapshots',{}).values():validate_snapshot(snap,0)
    expected_events=[('save','first','saved-first'),('save','twin','saved-twin'),
        ('check','first','checked-first'),('check','first','check-private-AD-original'),
        ('check','first','check-after-AD-toggle'),
        ('after-mutation-check','first','stale-Version-first-2'),
        ('after-mutation-check','first','stale-Version-first-3'),
        ('after-mutation-check','twin','stale-Version-twin-2'),
        ('after-mutation-check','twin','stale-Version-twin-3'),
        ('save','current','save-current-Version')]
    events=value['saved_events']
    need(len(events)<=len(expected_events)
         and [(e['action'],e['name'],e['label'])for e in events]==expected_events[:len(events)],
         'full Saved access order without prescribing version-error outcomes')
    for event in events:
        if event['action']=='save':
            validate_snapshot(event['saved_snapshot'],0)
            validate_identity(event['saved_identity']);validate_identity(event['source_identity'])
            validate_grad_image(event['gradient_binding'])
            need(event['captured_version']==event['saved_snapshot']['version']
                 and all(type(event[k])is bool for k in ('same_storage_as_source','same_tensor_impl_as_source','same_python_as_source')),
                 'raw captured Version and identity relations')
            need(event['same_storage_as_source']==(event['saved_identity']['storage_impl']==event['source_identity']['storage_impl'])
                 and event['same_tensor_impl_as_source']==(event['saved_identity']['tensor_impl']==event['source_identity']['tensor_impl'])
                 and event['same_python_as_source']==(event['saved_identity']['python_id']==event['source_identity']['python_id']),
                 'only direct equality of simultaneously recorded original identities')
            need(event['holder_needs_input_grad']==[True,False]
                 and event['holder_declared_clear_saved_tensors_on_access']is False
                 and len(event['holder_next_edges'])==1,'declared non-clearing holder and actual input flags/edge census')
            validate_identity(event['holder_trigger_identity'])
            edge=event['holder_next_edges'][0];validate_identity(edge['variable_identity'])
            need(type(edge['input_nr'])is int and edge['input_nr']>=0 and type(edge['node_type'])is str
                 and edge['variable_identity']==event['holder_trigger_identity']
                 and edge['same_tensor_impl_as_source']is False and edge['same_python_as_source']is False
                 and edge['variable_identity']['tensor_impl']!=event['source_identity']['tensor_impl']
                 and edge['variable_identity']['python_id']!=event['source_identity']['python_id'],
                 'actual holder graph edge owns only the independent trigger')
        elif event['action']=='check':
            validate_snapshot(event['snapshot'],0);validate_identity(event['identity'])
            validate_grad_image(event['gradient_binding'])
            need(event['version']==event['snapshot']['version'],'unmodified check Version')
        else:
            need(event['outcome']in ('exception','returned'),'actual mutation-check outcome retained')
            if event['outcome']=='returned':
                validate_snapshot(event['snapshot'],0);validate_identity(event['identity'])
            else:
                need(all(type(event['error'][k])is str for k in ('type','message','traceback')),
                     'full original mismatch exception')
    access_order=[('unpacked','first','unpacked-same-original'),('revived','first','revived-same-AD-node'),
                  ('toggled','first','unpack-current-metadata'),('last','current','republish-final-original')]
    accesses=value['public_accesses']
    need(len(accesses)<=len(access_order)
         and [(a['name'],a['saved'],a['label'])for a in accesses]==access_order[:len(accesses)],
         'four raw public unpack requests in order')
    states_by_label={s['label']:s for s in timeline}
    for access in accesses:
        validate_identity(access['identity']);validate_grad_image(access['gradient_binding'])
        need(type(access['version'])is int and access['version']>=0
             and access['public_unpack_explicit_detach']is False,'unmodified public access')
        if access['label']in states_by_label:
            state=states_by_label[access['label']]
            need(access['identity']==state['identities'][access['name']]
                 and access['version']==state['snapshots'][access['name']]['version'],
                 'raw public access and immediately recorded checkpoint agree')
    backwards=value['backward_calls']
    expected_backward=([('original','backward-before-save')]if recipe['save_phase']=='after-backward'else[])
    expected_backward+=[('unpacked','backward-after-unpack'),('revived','accumulate-existing-grad'),('revived','rebuild-grad')]
    need(len(backwards)<=len(expected_backward)
         and [(b['source'],b['label'])for b in backwards]==expected_backward[:len(backwards)]
         and value['backward_executed']==bool(backwards),'every actual successful backward call, in original order')
    for call in backwards:
        need(call['retain_graph']is False and call['create_graph']is False,'exact explicit backward flags')
        for side in ('before','after'):
            part=call[side];validate_snapshot(part['leaf'],0)
            validate_identity(part['identity']);validate_grad_image(part['gradient_binding'])
    gradient_access=value['gradient_accesses']
    expected_gradient=([('prior_grad','original','public-prior-grad')]if recipe['save_phase']=='after-backward'else[])
    expected_gradient+=[('grad','unpacked','get-real-grad'),('same_grad','revived','revived-same-grad'),
                       ('rebuilt_grad','revived','get-rebuilt-grad')]
    need(len(gradient_access)<=len(expected_gradient)
         and [(g['name'],g['source'],g['label'])for g in gradient_access]==expected_gradient[:len(gradient_access)],
         'every actual public .grad access')
    for access in gradient_access:
        validate_identity(access['identity']);validate_snapshot(access['snapshot'],0)
        if access['label']in states_by_label:
            state=states_by_label[access['label']]
            need(access['identity']==state['identities'][access['name']]
                 and access['snapshot']==state['snapshots'][access['name']],
                 'gradient access equals its complete immediate observation')
    if value['status']=='ok':
        need(len(events)==10 and len(accesses)==4
             and len(backwards)==len(expected_backward)and len(gradient_access)==len(expected_gradient)
             and set(value['final_tensor_weak_liveness'])==all_roles,'complete fixed AD leaf events and public roles')
    need(set(value['final_holder_weak_liveness'])<= {'first','twin','current'}
         and all(type(x)is bool for x in value['final_holder_weak_liveness'].values()),
         'actual final Saved-holder graph weak liveness')
    if value['status']=='ok':need(set(value['final_holder_weak_liveness'])=={'first','twin','current'},'all three holder graph lifetimes')
    need(set(value['final_tensor_weak_liveness'])<=all_roles
         and all(type(x)is bool for x in value['final_tensor_weak_liveness'].values())
         and (value['final_storage_expired']is None or type(value['final_storage_expired'])is bool),
         'actual final weak liveness, not an expected lifetime outcome')
