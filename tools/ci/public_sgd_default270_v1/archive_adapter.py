"""Pure whole-file derivation of the original270 public-state adapter.

No Torch import, subprocess, compilation or native call occurs here.
The original archive remains a separate immutable ancestor.
"""
import ast
import hashlib
import json


def need(value, rule):
    if not value:
        raise AssertionError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def patch(raw, changes):
    before = raw.decode()
    text = before
    for old, new, count in changes:
        need(old != new and text.count(old) == count, "whole forward endpoint: " + old[:90])
        text = text.replace(old, new)
    reverse = text
    for old, new, count in reversed(changes):
        need(reverse.count(new) == count, "whole inverse endpoint: " + new[:90])
        reverse = reverse.replace(new, old)
    need(reverse == before, "entire ancestor bytes reconstructed")
    ast.parse(text)
    return text.encode(), dict(before=dict(pin(raw), text=before),
        after=dict(pin(text.encode()), text=text),
        edits=[dict(before=a, after=b, count=c) for a, b, c in changes],
        whole_inverse_exact=True)


def functions(raw):
    text = raw.decode()
    lines = text.splitlines(keepends=True)
    return {n.name: "".join(lines[n.lineno - 1:n.end_lineno])
            for n in ast.parse(text).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}


def verify_first_oracle(parent, candidate, proof):
    need(pin(parent) == proof["parent"] and pin(candidate) == proof["candidate"],
         "entire fixed oracle and first three-consumer derivation")
    need(pin(parent)["sha256"] == "ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"
         and pin(candidate)["sha256"] == "bf3ed272d260271f94f3b28100f212016a4629d4ba469f86c91088b2bfc9fec3",
         "the original270 ancestor and complete reviewed first migration")
    text = candidate.decode()
    introduction = ("from public_sgd_default_consumer import program_type, execute as execute_public_state\n"
                    "PublicStateProgram = program_type(Program)\n\n\n")
    original = proof["original_compare_whole"]
    inserted = original + "\n\n" + introduction + proof["new_compare_whole"] + "\n\n"
    need(text.count(inserted) == 1, "complete first compare insertion")
    text = text.replace(inserted, original, 1)
    need(text.count(proof["new_optimizer_whole"]) == 1, "complete first optimizers body")
    text = text.replace(proof["new_optimizer_whole"], proof["original_optimizer_whole"], 1)
    need(text.encode() == parent, "first candidate whole inverse to original270")
    compare = proof["new_compare_whole"]
    for old, new in reversed(proof["whole_compare_edits"]):
        need(compare.count(new) == 1, "first numerical compare inverse")
        compare = compare.replace(new, old, 1)
    need(compare == original, "entire original numerical comparison restored")
    old_funcs, new_funcs = functions(parent), functions(candidate)
    need(all(new_funcs[name] == body for name, body in old_funcs.items() if name != "optimizers"),
         "every original non-optimizer function and class unchanged")
    return dict(whole_inverse_exact=True, original_functions=len(old_funcs),
                unchanged_original_functions=len(old_funcs) - 1,
                original_numeric_compare=pin(original.encode()),
                original_three_SGD_edits=proof["three_consumer_edits"])


def derive_oracle(parent, first, proof):
    ancestor = verify_first_oracle(parent, first, proof)
    old_import = "from public_sgd_default_consumer import program_type, execute as execute_public_state\nPublicStateProgram = program_type(Program)\n"
    new_import = ("from public_sgd_default_consumer import program_type\n"
                  "from owned_plan import execute_recorded as execute_public_state, record_entry\n"
                  "PublicStateProgram = program_type(Program)\nOWNED_CASES = []\n")
    old_compare = proof["new_compare_whole"]
    marker = "        assert row['mismatches'] == 0, f\"{row['mismatches']} values outside predeclared tolerances\"\n"
    need(old_compare.count(marker) == 1, "whole original strict numerical conclusion")
    new_compare = old_compare.replace(marker, marker +
        "        OWNED_CASES.append(record_entry(name, root / hashlib.sha256(name.encode()).hexdigest()[:16]))\n")
    result, inverse = patch(first, [(old_import, new_import, 1), (old_compare, new_compare, 1)])
    old_numeric = proof["original_compare_whole"]
    numeric = old_numeric[old_numeric.index("            if i not in expected: continue"):
                          old_numeric.index("        assert offset == len(raw)")]
    need(numeric in new_compare, "all original values, isclose, NaN and tolerance predicates verbatim")
    need(functions(result)["optimizers"] == functions(first)["optimizers"],
         "all input generation and mathematical optimizer operations unchanged")
    return result, dict(ancestor=ancestor, metadata_only_extension=inverse,
                        original_numeric_block_sha256=hashlib.sha256(numeric.encode()).hexdigest())


def derive_runner(raw):
    need(pin(raw)["sha256"] == "93b042b0a7be2c5bd050a239784e7981d6d022152d1d4d181ad41be47f99361f",
         "complete original archive run.py")
    old_doc = raw.decode().split('"""', 2)[1]
    new_doc = ("Run all original270 mathematics with three explicit owned-state consumers.\n\n"
               "Other267 case transports and all14 original refusal pairs remain unchanged.\n"
               "Three six-step SGD consumers use real returned-state identities and retain\n"
               "old aliases and Saved values under the unchanged Torch comparison.\n")
    changes = [
        (old_doc, new_doc, 1),
        ("from wire import tracking_program\n",
         "from wire import tracking_program\nfrom owned_plan import CASES as OWNED_NAMES\n", 1),
        ("'schema': 'heptatorch.current701-original270.v1'",
         "'schema': 'heptatorch.current270.public-state-migration.v1'", 1),
        ("'expected_cases': 270, 'expected_frames': 284,",
         "'expected_cases': 270, 'expected_legacy_cases': 267, 'expected_legacy_frames': 281,\n"
         "              'expected_owned_cases': 3, 'expected_owned_steps_each': 6,\n"
         "              'Version_exceptions_allowed': 0, 'original_public_state283': 'PRESERVED_HISTORICAL_API',", 1),
        ("    transport = None\n", "    transport = None\n    owned_cases = []\n", 1),
        ("        (args.output / 'executed-comparators.py').write_text(ast.unparse(overlay) + '\\n')\n",
         "        (args.output / 'executed-comparators.py').write_text(ast.unparse(overlay) + '\\n')\n"
         "        executed_oracle = args.output / 'executed-public-state-oracle.py'\n"
         "        with executed_oracle.open('xb') as stream:\n"
         "            stream.write(raw)\n"
         "        require(executed_oracle.read_bytes() == raw, 'complete actual derived oracle source')\n", 1),
        ("        custody = {name: file_record(path) for name, path in paths.items()}\n",
         "        paths[str(executed_oracle)] = executed_oracle\n"
         "        custody = {name: file_record(path) for name, path in paths.items()}\n", 1),
        ("'__file__': str(args.repository / 'tests/pytorch_oracle.py')",
         "'__file__': str(executed_oracle)", 1),
        ("                    require(scope['PROVENANCE']['status'] == 'PASS'\n",
         "                    owned_cases = scope['OWNED_CASES']\n"
         "                    require(scope['PROVENANCE']['status'] == 'PASS'\n", 1),
        ("            require(len(transport.cases) == 270 and\n"
         "                    [r['case'] for r in original['rows']] == [r['case'] for r in transport.cases],\n"
         "                    'each original numeric case requires its own new actual native execution')\n",
         "            require(len(transport.cases) == 267 and\n"
         "                    [r['case'] for r in original['rows'] if r['case'] not in OWNED_NAMES]\n"
         "                    == [r['case'] for r in transport.cases],\n"
         "                    'all267 unchanged consumers require their own actual native execution')\n"
         "            require([r['case'] for r in owned_cases] == list(OWNED_NAMES)\n"
         "                    and [r['case'] for r in original['rows'] if r['case'] in OWNED_NAMES] == list(OWNED_NAMES)\n"
         "                    and all(r['original_steps'] == 6 and r['Version_exceptions_allowed'] == 0\n"
         "                            and r['all_eight_tables_reclaimed'] is True\n"
         "                            and r['legacy25_or33_executed'] is False\n"
         "                            and r['native_sha256'] == args.expected_native_sha256 for r in owned_cases),\n"
         "                    'all three real six-step new-state consumers and complete lifetimes')\n", 1),
        ("                    and sum(len(c['requests']) for c in transport.cases) == 284,\n"
         "                    'complete 256 ordinary cases plus 14 actual prefix/refusal pairs')",
         "                    and sum(len(c['requests']) for c in transport.cases) == 281,\n"
         "                    'complete253 unchanged ordinary cases plus14 original prefix/refusal pairs')", 1),
        ("            report.update(status='PASS_CURRENT701_ORIGINAL270', cases=270, frames=284,\n",
         "            report.update(status='PASS_CURRENT270_PUBLIC_STATE_MIGRATION', cases=270,\n"
         "                          legacy_cases=267, legacy_frames=281, owned_cases=3,\n"
         "                          frames=281+sum(r['frames'] for r in owned_cases),\n"
         "                          owned_frames=sum(r['frames'] for r in owned_cases),\n"
         "                          owned_whole_Owner=sum(r['whole_Owner'] for r in owned_cases),\n", 1),
        ("        report['native_executed'] = transport is not None and any(c['native_started'] for c in transport.cases)\n",
         "        report['native_executed'] = bool(owned_cases) or (transport is not None and any(c['native_started'] for c in transport.cases))\n"
         "        report['public_state_cases'] = owned_cases\n"
         "        report['actual_process_orig_argv'] = list(sys.orig_argv)\n"
         "        report['actual_process_argv_restored'] = list(sys.argv)\n", 1),
    ]
    result, proof = patch(raw, changes)
    old, new = functions(raw), functions(result)
    need(old["file_record"] == new["file_record"] and old["save"] == new["save"],
         "both original auxiliary runner functions unchanged")
    return result, proof


def derive_reader(raw):
    need(pin(raw)["sha256"] == "0ebd0e996b25cebf73a7e7a8ea1e120a63a04ad0f243812988359bd1d7b28458",
         "entire frozen original270 physical reader")
    text = raw.decode()
    loop = text[text.index("    for index, row in enumerate(transports):"):
                text.index("    return dict(cases=270")]
    old_population = """    require(len(transports) == 270 and len({row['case'] for row in transports}) == 270
            and [row['case'] for row in transports] == [row['case'] for row in original['rows']],
            'each original numeric case has its own new actual native execution')
    require(sum(bool(row['expected_status']) for row in transports) == 14
            and sum(len(row['requests']) for row in transports) == 284, 'all actual native frames and refusal pairs')
"""
    new_population = """    require(len(transports) == 267 and len({row['case'] for row in transports}) == 267
            and [row['case'] for row in transports] ==
                [row['case'] for row in original['rows'] if row['case'] not in OWNED_NAMES],
            'all267 unchanged actual native case transports')
    require(sum(bool(row['expected_status']) for row in transports) == 14
            and sum(len(row['requests']) for row in transports) == 281, 'all281 legacy frames and14 unchanged refusal pairs')
"""
    old_return = """    return dict(cases=270, frames=284, native_sessions=270, refusal_pairs=14,
                compared_values=original['compared_values'], oracle_provenance_checks=11,
                actual_Torch_reference=True)
"""
    new_return = """    owned = report['public_state_cases']
    require([row['case'] for row in owned] == list(OWNED_NAMES)
            and [row['case'] for row in original['rows'] if row['case'] in OWNED_NAMES] == list(OWNED_NAMES),
            'exact three independent owned-state numerical rows')
    pure_output = Path(pure_output).absolute()
    require(pure_output.parent.resolve(strict=True) == pure_output.parent
            and not pure_output.exists() and not pure_output.is_symlink(),
            'new independent complete-record replay output')
    pure_output.mkdir()
    replays = []
    for index, row in enumerate(owned, 1):
        case = directory / 'public-state-default-SGD' / sha(row['case'].encode())[:16]
        require(record_entry(row['case'], case) == row, 'every original actual owned-case dynamic field')
        numerical = next(value for value in original['rows'] if value['case'] == row['case'])
        require(numerical['compared_values'] == 21 and numerical['mismatches'] == 0
                and numerical['rtol'] == 5e-5 and numerical['atol'] == 5e-6,
                'seven three-value queries under the unchanged original Torch predicate')
        require(numerical['public_state_consumer']['frames'] == row['frames']
                and numerical['public_state_consumer']['full_owner_captures'] == row['whole_Owner']
                and numerical['public_state_consumer']['Version_exceptions_allowed'] == 0
                and numerical['public_state_consumer']['legacy_wire25_executed'] is False
                and numerical['public_state_consumer']['legacy_wire33_executed'] is False,
                'the actual mathematical comparison used these exact owned-state records')
        replays.append(replay_case(row['case'], case, binary, pure_output / ('case-' + str(index))))
    owned_frames = sum(row['frames'] for row in owned)
    owned_owners = sum(row['whole_Owner'] for row in owned)
    require(report['frames'] == 281 + owned_frames and report['owned_frames'] == owned_frames
            and report['owned_whole_Owner'] == owned_owners,
            'actual frame and whole Owner denominators, separate from historical284')
    return dict(cases=270, unchanged_consumers=267, migrated_SGD_consumers=3,
                frames=281 + owned_frames, legacy_frames=281, owned_frames=owned_frames,
                owned_whole_Owner=owned_owners, native_sessions=270, refusal_pairs=14,
                compared_values=original['compared_values'], oracle_provenance_checks=11,
                original_SGD_compared_values=63, original_SGD_steps=18,
                actual_Torch_reference=True, Version_exceptions_allowed=0,
                owned_complete_pure_replays=replays,
                old_public_state283='PRESERVED_HISTORICAL_DIFFERENT_API')
"""
    changes = [
        ("from admission2044 import SOURCE, IMAGE\n",
         "from admission2090 import SOURCE, IMAGE\n"
         "from owned_plan import CASES as OWNED_NAMES, record_entry, replay_case\n", 1),
        ("def qualify_current270(report, build_sha, directory, inputs):",
         "def qualify_public270(report, build_sha, directory, inputs, binary, pure_output):", 1),
        ("'heptatorch.current701-original270.v1'", "'heptatorch.current270.public-state-migration.v1'", 1),
        ("'PASS_CURRENT701_ORIGINAL270'", "'PASS_CURRENT270_PUBLIC_STATE_MIGRATION'", 1),
        ("    require(report['expected_cases'] == report['cases'] == 270 and report['expected_frames'] == report['frames'] == 284,\n"
         "            'all original270 cases and fourteen actual prefix/refusal pairs')",
         "    require(report['expected_cases'] == report['cases'] == 270\n"
         "            and report['expected_legacy_cases'] == report['legacy_cases'] == 267\n"
         "            and report['expected_legacy_frames'] == report['legacy_frames'] == 281\n"
         "            and report['expected_owned_cases'] == report['owned_cases'] == 3\n"
         "            and report['expected_owned_steps_each'] == 6 and report['Version_exceptions_allowed'] == 0,\n"
         "            'complete original270 mathematics,14 refusals and3 real returned-state consumers')", 1),
        (old_population, new_population, 1),
        (old_return, new_return, 1),
    ]
    result, proof = patch(raw, changes)
    need(loop in result.decode(), "entire267 legacy raw-stream/Owner reader loop byte-for-byte")
    old, new = functions(raw), functions(result)
    need(all(new[name] == body for name, body in old.items() if name != "qualify_current270"),
         "four complete original physical-reader helpers unchanged")
    return result, proof
