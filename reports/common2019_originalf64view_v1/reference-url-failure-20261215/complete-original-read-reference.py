def read_reference(read, report, context, actual):
    local = context['local_observed_oracle']
    receipt = json.loads(read('pytorch76/reference-inputs.json'))
    require(receipt['schema'] == 'heptatorch.rng-consumer.reference-inputs.v2'
            and receipt['local_observed_oracle'] is local
            and receipt['actual_process'] == actual
            and receipt['original_eleven_checks_recomputed'] is True
            and receipt['full_installation_provenance_verified'] is (not local)
            and receipt['production_oracle_qualified'] is (not local)
            and receipt['reference_device'] == 'cpu', 'actual independent reference process and scope')
    inputs = receipt['inputs']
    require(BASE_INPUTS <= set(inputs) <= BASE_INPUTS | OPTIONAL_INPUTS
            and receipt['missing_inputs'] == sorted(OPTIONAL_INPUTS-set(inputs)),
            'complete actual reference raw-input census')
    if not local:
        require(set(inputs) == BASE_INPUTS | OPTIONAL_INPUTS, 'all strict raw reference inputs are present')
    raw = {}
    for name, record in inputs.items():
        raw[name] = read('pytorch76/reference-inputs/'+name, record['sha256'])
        require(len(raw[name]) == record['bytes'] and type(record['mode']) is int
                and str(PurePosixPath(record['path'])) == record['path']
                and record['path'].startswith('/'), 'actual complete reference input entity: '+name)
    for name, relative, pin in (
        ('support.py','tests/pytorch_oracle.py',SUPPORT),
        ('oracle-lock.json','compatibility/pytorch-oracle-lock.json',LOCK),
        ('inventory-lock.json','compatibility/upstream-lock.json',INVENTORY),
        ('reference-requirements.txt','compatibility/pytorch-reference-requirements.txt',REQUIREMENTS)):
        require(sha(raw[name]) == pin and raw[name] == read('inputs/repository/'+relative)
                and inputs[name]['path'] == context['paths']['repository']+'/'+relative,
                'actual exact original source/lock input: '+relative)
    require(raw['python.bin'] == read('inputs/runtime/python.bin') and inputs['python.bin'] == actual['python'],
            'actual reference interpreter entity equals supervised interpreter')
    lock, inventory = json.loads(raw['oracle-lock.json']), json.loads(raw['inventory-lock.json'])
    expected = lock['oracle']
    require(lock['format'] == 'heptatorch.pytorch-oracle-lock.v1'
            and lock['inventory_commit'] == inventory['commit'] == PIN
            and lock['inventory_tag'] == 'v2.15.0'
            and lock['release_source_equivalence']['inventory_commit'] == PIN
            and lock['release_source_equivalence']['wheel_build_commit'] == expected['git_commit'],
            'original exact source-inventory/wheel equivalence preconditions')
    distribution = receipt['distribution']
    require(distribution['name'] == 'torch' and PurePosixPath(distribution['dist_info']).parent == PurePosixPath(distribution['root'])
            and PurePosixPath(distribution['dist_info']).name.endswith('.dist-info'), 'actual installed distribution paths')
    meta = email.parser.BytesParser().parsebytes(raw['torch-METADATA'])
    require(meta['Name'].lower() == 'torch' and meta['Version'] == distribution['version'],
            'raw installed distribution metadata')
    package_root = PurePosixPath(distribution['root'])
    require(inputs['torch-init.py']['path'] == str(package_root/'torch/__init__.py')
            and inputs['torch-version.py']['path'] == str(package_root/'torch/version.py')
            and PurePosixPath(inputs['torch-extension.bin']['path']).parent == package_root/'torch'
            and PurePosixPath(inputs['torch-extension.bin']['path']).name.startswith('_C.')
            and raw['torch-extension.bin'][:4] == b'\x7fELF', 'actual imported Torch package and extension entities')
    records = list(csv.reader(io.StringIO(raw['torch-RECORD'].decode())))
    require(all(len(r) == 3 for r in records) and len({r[0] for r in records}) == len(records),
            'complete unique installed wheel RECORD')
    record_map = {r[0]: r[1:] for r in records}
    # Installed RECORD is mutable. Its identities must independently match the
    # complete fixed official wheel, whose original RECORD is a different file.
    anchor_raw=read('inputs/repository/'+WHEEL_MEMBER_PATH)
    require(sha(anchor_raw)==WHEEL_MEMBERS,'independent official wheel anchor cannot be rewritten with installed RECORD')
    anchor=json.loads(anchor_raw);wheel=read('inputs/repository/'+WHEEL_ARCHIVE_PATH)
    require(sha(wheel)==WHEEL_SHA256 and len(wheel)==WHEEL_BYTES
        and anchor['wheel']['sha256']==WHEEL_SHA256,'complete independent original official wheel archive')
    for name,member in immutable_members(anchor).items():
        encoded=base64.urlsafe_b64encode(bytes.fromhex(member['sha256'])).decode().rstrip('=')
        require(record_map.get(name)==['sha256='+encoded,str(member['bytes'])],
                'installed RECORD preserves every immutable original official member: '+name)
    for name,member in anchor['captured_core_members'].items():
        if name=='original-wheel-RECORD':continue
        expected_member=anchor['members'][member]
        require(sha(raw[name])==expected_member['sha256'] and len(raw[name])==expected_member['bytes']
            and inputs[name]['mode']==installed_mode(expected_member),
            'captured imported code/metadata independently matches original official wheel: '+name)
    for name in ('torch-METADATA','torch-WHEEL','torch-INSTALLER','torch-direct_url.json'):
        if name in inputs:
            suffix = name.removeprefix('torch-')
            require(inputs[name]['path'] == distribution['dist_info']+'/'+suffix,
                    'actual metadata input path: '+name)
    require(inputs['torch-RECORD']['path'] == distribution['dist_info']+'/RECORD', 'actual installed RECORD path')
    for name in ('torch-init.py','torch-version.py','torch-extension.bin','torch-METADATA','torch-WHEEL','torch-INSTALLER','torch-direct_url.json'):
        if name not in inputs:
            continue
        relative = str(PurePosixPath(inputs[name]['path']).relative_to(package_root))
        encoded = base64.urlsafe_b64encode(bytes.fromhex(sha(raw[name]))).decode().rstrip('=')
        require(record_map.get(relative) == ['sha256='+encoded, str(len(raw[name]))],
                'actual installed input is byte-bound by full wheel RECORD: '+name)
    values = _version_values(raw['torch-version.py'])
    require(values == receipt['torch_values'] and values['__version__'] == distribution['version'],
            'actual observed Torch identity matches installed version source and metadata')
    observed = _observed_base(actual, values)
    error = None
    direct = json.loads(raw['torch-direct_url.json']) if 'torch-direct_url.json' in raw else None
    pip = json.loads(raw['pip-install.json']) if 'pip-install.json' in raw else None
    if direct is None:
        error = 'ValueError: Installed torch lacks PEP610 direct_url.json'
    elif pip is None:
        error = 'ValueError: Original pip install report is absent'
    else:
        observed.update(distribution_version=distribution['version'], direct_url=direct,
                        install_report=_installed_record(pip))
    for name, path in (('pip-install.json','build/pytorch-install.json'),
                       ('numpy-pip-install.json','build/pytorch-reference-support-install.json')):
        if name in raw:
            require(raw[name] == read('inputs/repository/'+path)
                    and inputs[name]['path'] == context['paths']['repository']+'/'+path,
                    'actual same-execution raw pip report: '+path)
    require(observed == receipt['observed'] and error == receipt['metadata_error'],
            'all observed metadata fields reconstructed from raw interpreter/version/PEP610/pip entities')
    checks = checks_from_original(raw['support.py'], observed, expected)
    require(receipt['checks'] == checks and set(receipt['checks']) == set(CHECK_NAMES)
            and all(type(v) is bool for v in receipt['checks'].values()), 'exact original checks independently recomputed')
    provenance = report['oracle_provenance']
    require(receipt['original_provenance'] == provenance, 'actual raw reference receipt and comparison report agree')
    for channel in ('stdout','stderr'):
        stream = read('pytorch76/torch-import.'+channel, receipt['import_streams'][channel]['sha256'])
        require(len(stream) == receipt['import_streams'][channel]['bytes'] and stream == b'',
                'complete silent actual reference import stream: '+channel)
    if local:
        signbit=context.get('script_relative')=='tests/signbit/reference.py'
        local_checks=dict(
            python_matches=observed['python']['implementation']==expected['python']['implementation']
                and observed['python']['version']==expected['python']['version'],
            platform_matches=observed['platform']==expected['platform'],
            version_backend_matches=values['__version__']==expected['version']
                and {key:values[key] for key in expected['backend_versions']}==expected['backend_versions'],
            git_matches_oracle_build_pin=values['git_version']==expected['git_commit'],
            distribution_version_matches=distribution['version']==expected['version'])
        require(provenance['status']==('OBSERVED_INSTALLED_WHEEL_IDENTITY_ONLY' if signbit else 'EXPLORATORY_NOT_PINNED_WHEEL_QUALIFICATION')
                and provenance['full_installation_provenance_verified'] is False
                and report['allow_unverified_local'] is True
                and ('--local-observed-oracle' if signbit else '--allow-unverified-local') in actual['argv']
                and provenance['checks']==local_checks and all(local_checks.values())
                and all(type(value) is bool for value in provenance['checks'].values())
                and provenance['expected']==expected and provenance['lock_sha256']==LOCK,
                'actual exploratory process and five raw-derived local identity predicates cannot gain strict qualification')
        for label,name in (('package','torch-init.py'),('extension','torch-extension.bin')):
            require(provenance[label]==inputs[name],'actual exploratory package and extension entities')
        if signbit:
            require(provenance['version']==values['__version__'] and provenance['git_commit']==values['git_version']
                and provenance['direct_url']==direct and provenance['direct_url_record_available'] is (direct is not None)
                and provenance['original_pip_report_available'] is False and provenance['cpu_capability']==receipt['cpu_capability'],
                'exact unchanged legacy signbit local identity and explicit limited scope')
        else:
            require(provenance['version']==values['__version__'] and provenance['git_version']==values['git_version']
                    and provenance['metadata_location']==distribution['dist_info']
                    and provenance['direct_url_present'] is ('torch-direct_url.json' in inputs),
                    'actual exploratory installed metadata identity')
    else:
        require(report['allow_unverified_local'] is False and '--allow-unverified-local' not in actual['argv']
                and '--local-observed-oracle' not in actual['argv']
                and provenance['status'] == 'PASS' and provenance['metadata_error'] is None
                and error is None and all(checks.values())
                and set(provenance['checks']) == set(CHECK_NAMES) and provenance['checks'] == checks
                and all(type(v) is bool for v in provenance['checks'].values())
                and provenance['lock_path'] == context['paths']['repository']+'/compatibility/pytorch-oracle-lock.json'
                and provenance['lock_sha256'] == LOCK and provenance['expected'] == expected
                and provenance['observed'] == observed
                and provenance['release_source_equivalence'] == lock['release_source_equivalence'],
                'all eleven original strict conditions and raw input/source identities independently recomputed')
        require(sha(raw['torch-METADATA']) == expected['wheel']['metadata_sha256'], 'original official wheel metadata entity')
        support_rows = [x for x in json.loads(raw['numpy-pip-install.json'])['install']
                        if x.get('metadata',{}).get('name','').lower() == 'numpy']
        requirement = [s.strip() for s in raw['reference-requirements.txt'].decode().splitlines()
                       if s.strip() and not s.lstrip().startswith('#')]
        require(len(requirement) == len(support_rows) == 1, 'one fixed NumPy support requirement and actual install row')
        url, digest = requirement[0].split('#sha256=')
        require(support_rows[0]['download_info']['url'] == url
                and support_rows[0]['download_info']['archive_info']['hashes']['sha256'] == digest
                and support_rows[0]['metadata']['version'] == '2.3.5' and support_rows[0]['requested'] is True,
                'same-execution fixed support dependency install receipt')
    return {'original_check_names': list(CHECK_NAMES), 'original_checks': checks,
            'raw_reference_entities': len(inputs), 'actual_process_verified': True,
            'original_eleven_checks_recomputed_from_raw_inputs': True,
            'full_installation_provenance_verified': not local,
            'independent_official_wheel_member_anchor_verified': True,
            'complete_official_wheel_archive_verified': True,
            'official_wheel_sha256': WHEEL_SHA256,'official_member_anchor_sha256': WHEEL_MEMBERS}


