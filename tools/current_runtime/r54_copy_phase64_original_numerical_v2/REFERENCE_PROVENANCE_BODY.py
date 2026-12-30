def function_source(raw, name):
    text = raw.decode() if isinstance(raw, bytes) else raw
    lines = text.splitlines(keepends=True)
    item = next(n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == name)
    return ''.join(lines[item.lineno - 1:item.end_lineno]).encode()


def bind(strict, current_root, q, original_run, added_module):
    """Keep both whole readers; bind only their two source-location globals."""
    need, read, pin = strict.need, strict.read, strict.pin
    current_root = Path(current_root).resolve(strict=True)
    origin = Path(K['original_repository'])
    need(origin.is_absolute() and origin.resolve(strict=True) == origin,
         'exact physical original producer repository')
    watched = {}

    def take(path, expected=None):
        path = Path(path)
        first = strict.identity(path.lstat())
        raw = read(path, expected)
        need(first == strict.identity(path.lstat()), 'complete provenance entity unchanged')
        item = dict(**pin(raw), identity=[str(x) for x in first])
        need(str(path) not in watched or watched[str(path)] == item,
             'repeated complete provenance entity agrees')
        watched[str(path)] = item
        return raw

    install = json.loads(take(K['original_installation']['path'], K['original_installation']))
    need(install['status'] == 'PASS_COMPLETE_FROZEN_COMPARISON_INPUTS_AND_AST_ONLY'
         and len(install['files']) == 92, 'whole original producer installation')
    declared = json.loads(take(origin / 'tests/r54_smallint_classify_v1/COMPLETE_SOURCE_INPUTS.json',
                               K['original_manifest']))
    need(declared['files'] == K['original_files'] and len(declared['files']) == 88,
         'entire original producer file identities')
    functions = {'original731': original_run.read_reference,
                 'additional1068': added_module.read_reference}
    sources = {'original731': function_source(original_run.scope['source'], 'read_reference'),
               'additional1068': added_module.source.encode()}
    readers, details = {}, {}
    for role, contract in K['roles'].items():
        endpoint = q[contract['request_key']]
        need(endpoint == contract['endpoint'], 'exact genuine original reference endpoint')
        directory = Path(endpoint['directory'])
        report = json.loads(take(endpoint['report']['path'], endpoint['report']))
        process = json.loads(take(contract['process']['path'], contract['process']))
        here = origin / contract['relative_directory']
        need(process['argv'] == contract['actual_argv']
             and process['argv'][0] == report['interpreter'] == K['interpreter']
             and process['argv'][1:4] == ['-I', '-B', str(here / 'reference.py')]
             and process['argv'][4:6] == ['--output', str(directory)]
             and process['exit_code'] == 0 and process['stderr_bytes'] == 0
             and process['stdout_EOF'] is True and process['stderr_EOF'] is True
             and process['timed_out'] is False,
             'complete actual argv, interpreter, source locator and successful process')
        need(report['source_files'] == contract['captured_source_files'],
             'complete original captured producer census')
        source_rows = {}
        mandatory = {contract['reader_file'], contract['relative_directory'] + '/reference.py',
                     contract['relative_directory'] + '/collect_reference.py',
                     contract['relative_directory'] + '/installation.py',
                     contract['relative_directory'] + '/installation_readback.py'}
        for relative in sorted(set(report['source_files']) | mandatory):
            wanted = K['original_files'][relative]
            need(install['files']['repository/' + relative]['path'] == str(origin / relative)
                 and {k: install['files']['repository/' + relative][k] for k in ('bytes', 'sha256')} == wanted,
                 'original full materialization row for reference producer')
            old = take(origin / relative, wanted)
            current = take(current_root / relative, wanted)
            need(old == current, 'whole old/new reader and producer bytes are identical')
            captured = None
            if relative in report['source_files']:
                need(wanted['sha256'] == report['source_files'][relative], 'actual captured source SHA')
                captured = take(directory / 'producer' / relative, wanted)
                need(captured == old == current, 'whole old/current/captured source byte equality')
            source_rows[relative] = dict(**wanted, captured_verified=captured is not None)
        need(process['collector_sha256'] == K['original_files'][contract['relative_directory'] + '/collect_reference.py']['sha256'],
             'actual process complete collector identity')
        fn = functions[role]
        need(pin(sources[role]) == contract['reader_body'], 'complete original reader body identity')
        original_globals = fn.__globals__
        need(original_globals['HERE'] == current_root / contract['relative_directory']
             and original_globals['ROOT'] == current_root,
             'current whole reader has its unmodified current physical globals')
        namespace = dict(original_globals)
        namespace['HERE'], namespace['ROOT'] = here, origin
        rebound = FunctionType(fn.__code__, namespace, fn.__name__, fn.__defaults__, fn.__closure__)
        rebound.__kwdefaults__ = fn.__kwdefaults__
        need(rebound.__code__ is fn.__code__ and set(namespace) == set(original_globals)
             and all(namespace[k] is value for k, value in original_globals.items() if k not in ('HERE', 'ROOT')),
             'same complete reader code and every non-location global identity')
        need(namespace['__file__'] is original_globals['__file__'], '__file__ is never rewritten')
        readers[role] = rebound
        details[role] = dict(reader_body=contract['reader_body'], original_code_object_identical=True,
                             changed_global_names=['HERE', 'ROOT'], all_other_globals_identical=True,
                             original___file___retained=True, current_root=str(current_root),
                             actual_producer_root=str(origin), actual_here=str(here),
                             actual_process=contract['process'], actual_argv=process['argv'],
                             source_rows=source_rows, captured_source_count=len(report['source_files']))
    proof = dict(schema='r54.copy-phase64.original-reference-producer-binding.v1',
                 complete_readers=details, inputs=watched, actual_reference_reports_unchanged=True,
                 native_endpoint_untouched=q['cold'], numerical_qualification=None)
    final_read(strict, proof)
    return readers, proof


def final_read(strict, proof):
    for path, item in proof['inputs'].items():
        raw = strict.read(path, item)
        strict.need(strict.pin(raw) == {k: item[k] for k in ('bytes', 'sha256')}
                    and [str(x) for x in strict.identity(Path(path).lstat())] == item['identity'],
                    'every original/current/captured provenance entity survives complete final read')
