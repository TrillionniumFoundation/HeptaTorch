#!/usr/bin/env python3
"""Bind actual helper identities while retaining explicit original source pins."""


def edit(label, before, after):
    return dict(label=label, before=before, after=after, count=1)


def recipes(originals, profile):
    result = {}

    def add(path, changed, rows):
        assert path in originals and path not in result
        result[path] = dict(replacements=rows, changed_definitions=changed)

    add('tests/current_runtime_half_div_successor.py', ['Successor', 'Successor.__init__'], [
        edit('actual predecessor helper retains its whole original observer inverse',
             '        inputs.bind(helper,ADDSUB_HELPER)\n',
             '        actual_helper=inputs.bind(helper)\n'
             "        historical_helper,helper_inverse=current_admission.restore_observer(\n"
             "            'tests/current_runtime_half_addsub_successor.py',actual_helper,inputs.bind)\n"
             "        require(sha(historical_helper)==ADDSUB_HELPER,'complete original add/sub helper source is retained')\n"),
        edit('record both actual and historical predecessor helper identities',
             '            predecessor_addsub_helper_sha256=ADDSUB_HELPER,\n',
             '            predecessor_addsub_helper_sha256=ADDSUB_HELPER,\n'
             '            actual_predecessor_addsub_helper_sha256=sha(actual_helper),\n'
             '            predecessor_helper_source_inverse=helper_inverse,\n'),
    ])

    add('tests/current_runtime_metadata10/common.py', ['admit'], [
        edit('the original dependency manifest remains an explicit historical input',
             "        path=repository/name;raw=inputs.bind(path,pin['sha256'])\n",
             "        path=repository/name;raw=current_admission.historical_bind(inputs.bind)(path,pin['sha256'])\n"),
        edit('the actual metadata image has its own complete source admission',
             "    require(built['source_sha256']==pins['source_sha256'] and built['native_sha256']==pins['native_sha256'],\n",
             "    canonical,actual_inverse=current_admission.canonical_source(inputs.bind)\n"
             "    actual_profile=current_admission.profile(inputs.bind)\n"
             "    require(actual_inverse['canonical_source_sha256']==pins['source_sha256'],\n"
             "            'the original metadata manifest still names the historical800 source')\n"
             "    require(built['source_sha256']==actual_inverse['source_sha256'] and built['native_sha256']==actual_profile['native_sha256'],\n"),
    ])

    add('tests/current_runtime_typed_relu_controls.py', ['read_reference'], [
        edit('the four original ReLU controls retain their complete historical observer source proof',
             '    _, observer_proof = inverse.restore_observers(inputs.bind)\n',
             '    _, observer_proof = inverse.restore_observers(current_admission.historical_bind(inputs.bind))\n'
             "    observer_proof = dict(observer_proof, explicit_subject='original canonical800 observer source only',\n"
             '                          actual_derived_sources_and_complete_inverses_bound=True)\n'),
    ])

    add('tests/current_runtime_public_f64_logical192.py', ['frozen_reader', 'qualify_public192'], [
        edit('actual wrappers retain all original file pins through complete inverses',
             "    wrapper_source = {name: inputs.bind(here / name, expected)\n                      for name, expected in WRAPPER_FILES.items()}\n",
             "    wrapper_source = {}\n"
             "    for name, expected in WRAPPER_FILES.items():\n"
             "        actual = inputs.bind(here / name)\n"
             "        historical, inverse = current_admission.restore_observer('tests/public_f64_logical/' + name, actual, inputs.bind)\n"
             "        require(sha(historical) == expected, 'every original wrapper byte is retained: ' + name)\n"
             "        wrapper_source[name] = actual\n"),
        edit('bind every actual and original dependency of the source-only generator',
             "        generated, _ = modules['derive736'].derive(original_source, wrapper_source['derive736.py'])\n",
             "        generated, derivation = modules['derive736'].derive(original_source, wrapper_source['derive736.py'])\n"
             "        for path, identity in derivation['source_admission_inputs'].items():\n"
             "            data = inputs.bind(Path(path), identity['sha256'])\n"
             "            require(identity == dict(bytes=len(data), sha256=sha(data), mode=stat.S_IMODE(Path(path).stat().st_mode)),\n"
             "                    'complete physical current-wrapper derivation input')\n"),
        edit('all actual17-object build inputs remain mandatory in outer public192 replay',
             "and report['cold_admission_inputs'] == cold_inputs and len(cold_inputs) == 73,",
             "and report['cold_admission_inputs'] == cold_inputs and len(cold_inputs) == " + str(4 * profile['units'] + 13) + ','),
    ])
    return result
