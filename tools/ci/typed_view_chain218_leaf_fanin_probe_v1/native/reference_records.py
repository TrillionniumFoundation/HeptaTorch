"""Complete original records for forty-two independent leaf-fan-in metadata probes.

The custody/process prefix is derived from the published217 complete reader.
The chain population validator is new; this module does not execute Torch.
"""
from pathlib import Path
import json
import itertools
import math
import stat

from reader_support import need, sha

SOURCES = {
    "fixed-inputs.json": [
        103632,
        "5443ea476e41b5e57be4100fc7f4534688b2c1f72d859196c017329fa50f42be"
    ],
    "reference-observer.py": [
        8096,
        "95183dac3c6724b6ee808ec1827ccb21d556b259982649404ceac6b77163df3e"
    ],
    "reference.py": [
        5046,
        "a0636e7a8643ab9ff022269fb1a36305b7b88b5ea5dbe9fd31381f6e463f3469"
    ],
    "collect.py": [
        8384,
        "0cc2c857931682e7e879d290349db0cda1c183fc033147d567db1495a866826e"
    ],
    "reference_support.py": [
        5224,
        "5278cf84c614073a551f52a9dd4210a1f774bf3bf061e3801965f526c199723f"
    ]
}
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
          'fixed42-leaf-fanin218', 'installation-after')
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
    need(custody['schema'] == 'heptatorch.typed-chain218.leaf-fanin-probe.reference-custody.v1'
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
    commands['fixed42-leaf-fanin218'] = head + [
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
         and report['schema'] == 'heptatorch.typed-chain218.leaf-fanin-probe.reference-capture.v1'
         and report['status'] == 'PASS_REFERENCE_CAPTURE_COMPLETE42'
         and report['source_inventory'] == source_inventory
         and report['observations'] == record(observations_raw)
         and report['observer_report'] == record(observer_raw)
         and report['torch_version'] == '2.15.0+cpu' and report['python'] == str(python),
         'whole original worker report, producer identities and both full outputs')
    for flag in ('no_candidate_executed', 'integer_model_not_used_as_reference',
                 'all_errors_preserved', 'observation_equality_not_yet_established',
                 'original_denominator_preserved', 'current_private_custody_provided_by_collector'):
        need(report[flag] is True, ('original worker declaration', flag))
    need(observer['schema']=='heptatorch.typed-chain218.leaf-fanin-probe.reference-observer.v1'
         and observer['fixed_recipe_sha256']==SOURCES['fixed-inputs.json'][1]
         and observer['original_recipes']==42 and observer['supported_inputs']==42
         and observer['separate_domain_observations']==0
         and observer['torch_runtime_custody']=='EXTERNAL_SUPERVISOR_REQUIRED'
         and observer['candidate_executed'] is False and observer['source_model_executed'] is False
         and observer['Torch_outcome_is_observed_not_prescribed'] is True,
         'separate upstream observations and native domain claims')
    plan=inputs.json(here/'fixed-inputs.json')
    need(plan['schema']=='heptatorch.typed-chain218.leaf-fanin-probe.fixed-inputs.v1'
         and plan['planned_supported_cases']==42 and plan['planned_domain_observations']==0
         and len(plan['cases'])==42 and plan['actual_reference'] is None
         and plan['actual_native'] is None,'original input contract contains no fabricated future actuals')
    lines=observations_raw.splitlines(keepends=True);rows=observer['rows']
    need(len(lines)==len(rows)==42,'all forty-two whole original lines')
    counts=dict(cases=42,lifetimes=42,supported_inputs=42,domain_observations=0,
        success=0,errors=0,checkpoints=0,snapshots=0,fields=0,successful_backward_calls=0)
    actual=[]
    for line,row,recipe in zip(lines,rows,plan['cases']):
        value=json.loads(line)
        need(line.endswith(b'\n') and record(line)=={'bytes':row['bytes'],'sha256':row['sha256']},
             'every full original line matches its actual byte ledger')
        need(value['case_id']==row['case_id']==recipe['case_id']
             and value['dtype']==recipe['dtype'] and value['domain']==row['domain']==recipe['domain']
             and value['recipe']==recipe and value['status']==row['status']
             and value['status'] in ('ok','error') and value['candidate_executed'] is False
             and value['no_model_expectation_used'] is True and value['automatic_backward'] is True
             and value['retain_graph_argument_supplied'] is False
             and value['create_graph_argument_supplied'] is False,
             'whole fixed input and original upstream outcome without model replacement')
        timeline=value['timeline'];labels=[v['label']for v in timeline];wanted=checkpoint_labels(recipe)
        need(len(set(labels))==len(labels) and labels==wanted[:len(labels)],
             'actual ordered checkpoints are an unmodified frozen prefix')
        snapshots=0
        for item in timeline:
            roles=set(item['snapshots'])
            need(roles==set(item['identities']),'all actual snapshots and original identity roles')
            for snap in item['snapshots'].values():validate_snapshot(snap)
            for ident in item['identities'].values():
                need(set(ident)=={'python_id','tensor_impl','storage_impl'}
                     and all(type(x)is int and x>0 for x in ident.values()),'actual physical identity fields')
            relation_keys={frozenset((a,b))for a,b in itertools.combinations(item['snapshots'],2)}
            need(len(item['relations'])==len(relation_keys)
                 and {frozenset(k.split('--'))for k in item['relations']}==relation_keys,
                 'all observed pairs with their original left/right orientation')
            for key,relation in item['relations'].items():
                a,b=key.split('--');ia,ib=item['identities'][a],item['identities'][b]
                need(relation==dict(same_tensor=ia['python_id']==ib['python_id'],
                     same_storage=ia['storage_impl']==ib['storage_impl'],
                     left_version=item['snapshots'][a]['version'],right_version=item['snapshots'][b]['version']),
                     'actual alias relation and unmodified Version observations')
            need(set(item['leaf_binding'])=={'leaf_public','gradient_is_none'}
                 and item['leaf_binding']['leaf_public']==('base'in roles),'original public leaf binding metadata')
            snapshots+=len(roles)
        need(len(timeline)==row['checkpoints'] and snapshots==row['snapshots']==value['snapshots']
             and value['successful_backward_calls']==row['successful_backward_calls'],
             'all original checkpoints, seventeen-field snapshots and actual backward calls')
        if value['status']=='ok':
            need(labels==wanted and value['stage']=='complete','all original successful checkpoints')
            need(value['successful_backward_calls']==(3 if recipe['domain']=='candidate-supported-finite'else 1),
                 'successful fixed sequence fully reached')
        else:
            need(set(value['error'])=={'type','message','traceback'} and value['error']['traceback'],
                 'full original upstream exception retained')
        actual.append(value);counts['success'if value['status']=='ok'else'errors']+=1
        counts['checkpoints']+=len(timeline);counts['snapshots']+=snapshots
        counts['successful_backward_calls']+=value['successful_backward_calls']
    counts['fields']=17*counts['snapshots']
    need(counts==report['counts'] and json.loads(streams['fixed42-leaf-fanin218']['stdout'])==
         dict(status=report['status'],counts=counts),'complete worker stdout and actual full line census')
    need(observer['actual_counts']==dict(cases=42,errors=counts['errors'],snapshots=counts['snapshots'],
         fields=counts['fields'],successful_backward_calls=counts['successful_backward_calls']),
         'full observer actual census')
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
    return actual,dict(schema='heptatorch.typed-chain218.leaf-fanin-probe.reference-record-proof.v1',
        counts=counts,original_processes=receipts,original_process_streams={
            label:{name:record(raw)for name,raw in streams[label].items()}for label in STAGES},
        source_files=source_inventory,coordinator_files=coordinator_inventory,copied_manifest=record(copied),
        whole_installation_reports_equal=True,wheel_members=12567,wheel_member_bytes=751277549,
        actual_observation_errors_retained=True,reader_Torch_executed=False,reader_native_executed=False,
        complete_capture_is_not_numerical_equality=True)


def checkpoint_labels(recipe):
    names=['base','seed'];labels=['created','leaf']
    for edge in recipe['graph']:
        names.append(edge['name']);labels.append('after-'+edge['name'])
    if recipe['domain']=='candidate-supported-finite':
        for edge in recipe['graph']:
            if edge['name']!=recipe['root']:
                names.remove(edge['name']);labels.append('private-'+edge['name'])
    labels.append('first-backward')
    if recipe['domain']=='candidate-supported-finite':
        labels+=['get-first-gradient','repeat-backward','clear-gradient-old-public-survives',
                 'recreate-backward','get-recreated-gradient']
        names+=['oldgrad','newgrad']
    order=['base',recipe['root']]if recipe.get('release_order')=='base-first'else[recipe['root'],'base']
    for name in dict.fromkeys(order+names):
        if name in names:names.remove(name);labels.append('released-'+name)
    need(not names,'all public roles in fixed lifetime released')
    return labels

def validate_snapshot(snap):
    need(set(snap)==set(FIELDS),'complete exact seventeen-field observation')
    shape=snap['shape'];strides=snap['strides']
    need(type(shape)is list and type(strides)is list and 5<=len(shape)==len(strides)<=64
         and all(type(x)is int and x>=0 for x in shape+strides),'full original rank-N geometry')
    need(type(snap['numel'])is int and snap['numel']==math.prod(shape)
         and type(snap['version'])is int and snap['version']>=0
         and type(snap['storage_offset'])is int and snap['storage_offset']>=0
         and snap['storage_offset']%2==0 and snap['element_width']==2
         and snap['dtype']in ('torch.float16','torch.bfloat16'),'typed count, offset and actual Version')
    need(type(snap['requires_grad'])is int and snap['requires_grad']in (0,1)
         and all(type(snap[k])is bool for k in ('is_leaf','contiguous','channels_last','is_view','base_is_none'))
         and (snap['grad_fn']is None or type(snap['grad_fn'])is str),'actual flags and grad_fn representation')
    raw=bytes.fromhex(snap['physical_hex']);logical=bytes.fromhex(snap['logical_hex'])
    need(raw.hex()==snap['physical_hex'] and logical.hex()==snap['logical_hex']
         and len(raw)==snap['storage_bytes'] and len(raw)%2==0
         and len(logical)==2*snap['numel'],'all original physical and logical bytes')
    gathered=bytearray()
    for coord in itertools.product(*(range(n)for n in shape)):
        at=snap['storage_offset']+2*sum(i*s for i,s in zip(coord,strides))
        need(0<=at<=len(raw)-2,'each observed logical address lies in observed full storage')
        gathered.extend(raw[at:at+2])
    need(bytes(gathered)==logical,'observed logical bytes project exactly from full observed storage')
    contiguous=True;step=1
    if snap['numel']:
        for size,stride in reversed(list(zip(shape,strides))):
            if size!=1 and stride!=step:contiguous=False
            step*=size
    need(snap['contiguous']==contiguous and snap['channels_last']is False,'observed layout fields agree with full rank-N geometry')
