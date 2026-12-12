"""Whole-file derivations for three typed-detach successors over exact V6 readers."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path

HELPER_SHA = "c01590c17cc50b259182379e4394b6d354e959ca8df6f3bd19b313c3cbee570e"
REFERENCE_READER_SHA = "f527bf6df69a3be7d11cef4149555d046b608b0dbfd7c1d0c5d80402bd9ec2b1"
BASE_PINS = {'tools/current_runtime/original35_activation1247_exact_dtype_bound_c234e40d5ee5/f64_sqrt_successor.py': 'b75ba9b30d2615d4d5eb061ae1c1ce36812b8e08da30d8fb697e26404deb3b27', 'tools/current_runtime/canonical927_integration/semantic_half47.py': 'e2d4635d401dec39286941444916862c936df2ab18fd0acee39debe76a91ee13', 'tests/current_runtime_f64_readback.py': '7318fb20093c2fa16f93dd568ed000948d58678164f5a63e7f3882dad2494b39', 'tests/current_runtime_half_readback.py': '8e36a4fab9979d9f5908083fedeaa85afa67e6e532e07329f061c6f749965a53', 'tests/qualify_current_runtime.py': '98d2791cd077c379b78e150511b49671d5cd002ba8a667476557878dc036aee6', 'tools/current_runtime/canonical927_integration/canonical35_semantic_preflight.py': 'd1c0c784a914145a9deeacd880dd97610b008375f5f6fe2332b1d26ad7ae9988', 'tests/f64_view/legacy_successors.py': 'd07fcfcc0429161ea876a28259f6acc02a8cf2a7c1b8f2113f16a240a39b7dc0', 'tests/current_runtime_half_div_successor.py': '65adb28da0b5cdf262b2e89c4f37ff8f710f996950e45faba195f78f7faf0926', 'tools/current_runtime/canonical927_integration/semantic_half47_terminal.py': '5d0ce36bd8e87faf674de2705ab0b9baf9b1c926d520302f6c557f26488855f9'}
REFERENCE_FILES = {'collection-process.json': {'bytes': 963, 'sha256': 'cc628eccb421af51774cf2437cc21b33dbeaac3159fbf2e83dc458491337f306'}, 'collection.stderr': {'bytes': 0, 'sha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'}, 'collection.stdout': {'bytes': 16580, 'sha256': '97af84b79b849766d8aa5296288e61421d22e1c3a44efd12b475f46ecb31e5b6'}, 'reference/maps-after.txt': {'bytes': 20570, 'sha256': '384a319001ee2456847ef4e3a1b4e7a61c5733059258685982e378468211c34d'}, 'reference/maps-before.txt': {'bytes': 20521, 'sha256': '6fd2ab00fe1976cea3ba605d0a02520e0537fc9e9738005458bb24a163725656'}, 'reference/observations.jsonl.gz': {'bytes': 1213, 'sha256': '7491a15c18bd377d17195bea8cd6ecefc0738c1746d51655dd693f155f2c2488'}, 'reference/process.json': {'bytes': 7207, 'sha256': 'ddef5b5ffd1d9f78fa4025f0e3e02635ff5bd01f76444b4acee329b67c73986e'}, 'reference/process.stderr': {'bytes': 0, 'sha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'}, 'reference/process.stdout': {'bytes': 10207, 'sha256': 'a6d10bd354d39b4d608bedc0642d042f5de6c1c970a2997019695f0cbe13937e'}, 'reference/report.json': {'bytes': 11789, 'sha256': 'd5568e8d72e5bb1afaa5d4a4385dff70040259c528c42b1bf4eecbb5b2fd229e'}, 'source-manifest.json': {'bytes': 1231, 'sha256': 'e593deaa91fd85af04515457338c0218c52fbb2bef511527dbdd60c1fe2314d2'}, 'tests/rankn_kernels_original35/typed_detach_cases.py': {'bytes': 1279, 'sha256': 'f4d7ad52452281731cd8ca3dc243daccc88147c3089c2774a28a139a655bff71'}, 'tests/rankn_kernels_original35/typed_detach_collect.py': {'bytes': 3126, 'sha256': '36fa67c06fecfd72c89ceb2ba6fb8f36391fa97988c3cfb69d867dbdd15bb640'}, 'tests/rankn_kernels_original35/typed_detach_reference.py': {'bytes': 11363, 'sha256': 'bc7d10fbc5846d60e401144f99f7a2fdbc75d6dff48d44ebc03dfc68fb75a914'}, 'tests/rankn_tensor/cases.py': {'bytes': 3736, 'sha256': '9b816817a214ec2f9af90d106e213bdffa03f608578282cdab49aaa3206fd432'}, 'tests/rankn_views/cases.py': {'bytes': 3805, 'sha256': '3b904c98c92fbc28c2849d8df8836b2e11ea3e42f67f6a8e365df37f441d3ea1'}, 'tests/rankn_views/collect_reference.py': {'bytes': 3494, 'sha256': 'b750fe0edc63a38d18266a9d45bdd605f8a2ba2e02d0fba95344acdb834c3947'}, 'tests/rankn_views/reference.py': {'bytes': 14525, 'sha256': '4eee98a5af944408ecbfc31c866d908d8304c11c69bdc5307b8ba522fa42015e'}, 'tests/rankn_views/reference_identity.py': {'bytes': 5258, 'sha256': 'df7c32d2fd12d515c479ae0d44988b96ea8385e9d5c6e12d20cb0ef6da75577a'}}
EDITS = {'tools/current_runtime/original35_activation1247_exact_dtype_bound_c234e40d5ee5/f64_sqrt_successor.py': [('import importlib\n', 'import importlib\nimport importlib.util\n', 'explicit bound integration module loader', 1), ('def overlay_inverse(inputs):\n    actual = inputs.bind(Path(__file__).resolve())\n', "def overlay_inverse(inputs):\n    actual = inputs.bind(Path(__file__).resolve())\n    current_source = actual\n    integration = _typed_detach_loader(ROOT, inputs)\n    actual, typed_source_inverse = integration.restore(\n        'tools/current_runtime/original35_activation1247_exact_dtype_bound_c234e40d5ee5/f64_sqrt_successor.py', current_source)\n", 'prove complete current helper before applying unchanged sqrt predicates to explicit historical subject', 1), ('        original_old_refusal_not_credited=True)\n', '        original_old_refusal_not_credited=True, historical_sqrt_overlay_subject=True,\n        typed_current_source_inverse=typed_source_inverse)\n', 'record exact whole-file current-to-historical relation alongside every original overlay predicate', 1), ('        self.previous, self.sqrt = previous, sqrt\n', '        self.previous, self.sqrt = previous, sqrt\n        self.typed_detach_integration = _typed_detach_loader(previous.repository, previous.view.inputs)\n        self.typed_detach_successor = self.typed_detach_integration.install_from_view(previous.repository, previous.view)\n', 'install exact typed reference after the prior view build admission', 1), ("        original_entry,accepted_views=self.view.prepare_entry(original_entry,original_entry.__globals__['WIRE'])\n", "        original_entry,accepted_views=self.view.prepare_entry(original_entry,original_entry.__globals__['WIRE'])\n        original_entry,accepted_detach=self.typed_detach_successor.prepare_entry(original_entry,original_entry.__globals__['WIRE'])\n", 'exact dispatch composition', 1), ("and not accepted_sqrt,'fresh complete87", "and not accepted_sqrt and not accepted_detach,'fresh complete87", 'fresh typed log', 1), ('and accepted_sqrt==[LABEL],', "and accepted_sqrt==[LABEL] and accepted_detach==['unsupported-F64-detach'],", 'one exact ordered F64 detach request', 1), ("len(retained)==60 and [row['label'] for row in successful if row['label'] not in LABELS]==expected_labels", "len(retained)==59 and [row['label'] for row in successful if row['label'] not in (*LABELS,'unsupported-F64-detach')]==expected_labels", 'retain all prior numeric ordering and isolate one typed label', 1), ('and len(successful)==27 and', 'and len(successful)==28 and', 'exact original87 partition', 1), ('exact60 original refusals,25 explicit numeric successors and2 explicit view successors', 'exact59 original refusals,25 numeric,2 view and1 typed detach successors', 'literal terminal scope', 1), ('return dict(details,actual_refusals=60,', 'return dict(details,actual_refusals=59,', 'actual terminal refusal census', 1), ('actual_successful_sqrts=1,explicit_f64_sqrt_successor=self.sqrt.proof)', 'actual_successful_sqrts=1,explicit_f64_sqrt_successor=self.sqrt.proof,\n                actual_successful_detaches=1,typed_detach_successor=self.typed_detach_successor.proof)', 'complete typed proof in entry result', 1), ('retained_refusals=60, actual_numeric_successors=25, actual_view_successors=2,', 'retained_refusals=59, actual_numeric_successors=25, actual_view_successors=2,', 'source-admission partition', 1), ('actual_sqrt_successors=1, unchanged_other_refusal_expectations=58)', 'actual_sqrt_successors=1, unchanged_other_refusal_expectations=57, actual_detach_successors=1,\n                typed_detach_source_contract=self.public_f64_arithmetic_successor.typed_detach_integration.source_contract(\n                    self.public_f64_arithmetic_successor.typed_detach_successor))', 'immutable source/reference/cold binding', 1), ('    return Adapter\n', "    return Adapter\n\n\ndef _typed_detach_loader(repository, inputs):\n    path = Path(repository) / 'tools/current_runtime/rankn_kernels_original35_v1/typed_detach_integration.py'\n    raw = inputs.bind(path, '@INTEGRATION_SHA@')\n    spec = importlib.util.spec_from_file_location('bound_typed_detach_integration', path)\n    value = importlib.util.module_from_spec(spec)\n    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), value.__dict__)\n    return value\n", 'fixed integration source identity', 1)], 'tools/current_runtime/canonical927_integration/semantic_half47.py': [("        need(cloned.__code__ is original_entry.__code__,'whole original239 code object, no recipe rewritten')\n", "        need(cloned.__code__ is original_entry.__code__,'whole original239 code object, no recipe rewritten')\n        cloned,accepted_detach=self.typed_detach_successor.prepare_entry(cloned,wire)\n", 'preserve all prior dispatcher closure checks before adding typed contract', 1), ('return self.terminal.terminal(driver,cloned,previous,self,', 'return self.typed_detach_integration.half_terminal(driver,cloned,previous,self,', 'explicit complete terminal successor', 1), ("old['accepted_addsub'],old['accepted_fe'],old['accepted_div'],accepted)", "old['accepted_addsub'],old['accepted_fe'],old['accepted_div'],accepted,self.typed_detach_successor,accepted_detach)", 'exact additional typed dispatcher log', 1), ('            return digest\n    return Adapter\n', "            return digest\n\n        def cold_admission(self,directory,image_sha,report_sha,*args):\n            result=super().cold_admission(directory,image_sha,report_sha,*args)\n            inputs=args[-1];current=self.half_div_successor\n            current.typed_detach_integration=_typed_detach_loader(current.repository,inputs)\n            current.typed_detach_successor=current.typed_detach_integration.install(current.repository,directory,report_sha,inputs)\n            return dict(result,typed_detach_source_contract=current.typed_detach_integration.source_contract(current.typed_detach_successor))\n    return Adapter\n\n\ndef _typed_detach_loader(repository, inputs):\n    path = Path(repository) / 'tools/current_runtime/rankn_kernels_original35_v1/typed_detach_integration.py'\n    raw = inputs.bind(path, '@INTEGRATION_SHA@')\n    spec = importlib.util.spec_from_file_location('bound_typed_detach_integration', path)\n    value = importlib.util.module_from_spec(spec)\n    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), value.__dict__)\n    return value\n", 'install only after all unchanged actual cold predicates pass', 1)], 'tests/current_runtime_f64_readback.py': [('    bindings = {name: method_binding(function, bound) for name, function in methods.items()}\n', "    typed = adapter.public_f64_arithmetic_successor.typed_detach_successor\n    methods.update({'typed_detach.success': typed.success, 'typed_detach.observe': typed.observe,\n                    'typed_detach.companion': typed.companion, 'typed_detach.frame': typed.frame,\n                    'typed_detach.prepare_entry': typed.prepare_entry})\n    bindings = {name: method_binding(function, bound) for name, function in methods.items()}\n", 'bind every actually executed typed comparator method', 1), ("details['actual_refusals'] == 60 and details['actual_successful_views'] == 2", "details['actual_refusals'] == 59 and details['actual_successful_views'] == 2\n                        and details['actual_successful_detaches'] == 1", 'full original87 success partition', 1), ('all original87 requests,60 retained refusals,two checked views,one checked sqrt,one checked negation and23 checked arithmetic results', 'all original87 requests,59 refusals,one checked detach,two views,one sqrt,one negation and23 arithmetic results', 'explicit current original87 categories', 1), ('unchanged_other_refusal_expectations=58, retained_refusals=60,', 'unchanged_other_refusal_expectations=57, retained_refusals=59, actual_detach_successors=1,', 'qualified original87 summary', 1), ('        actual_sqrt_successors=1, explicit_f64_sqrt_successor=adapter.f64_sqrt_successor.proof,\n', '        actual_sqrt_successors=1, explicit_f64_sqrt_successor=adapter.f64_sqrt_successor.proof,\n        typed_detach_successor=adapter.public_f64_arithmetic_successor.typed_detach_successor.proof,\n', 'complete actual typed proof in independent replay', 1)], 'tests/current_runtime_half_readback.py': [('    bindings={name:method_binding(fn,bound) for name,fn in methods.items()}\n', "    typed=adapter.half_div_successor.typed_detach_successor\n    methods.update({'typed_detach.success':typed.success,'typed_detach.observe':typed.observe,\n        'typed_detach.companion':typed.companion,'typed_detach.frame':typed.frame,\n        'typed_detach.prepare_entry':typed.prepare_entry,\n        'typed_detach.terminal':adapter.half_div_successor.typed_detach_integration.half_terminal})\n    bindings={name:method_binding(fn,bound) for name,fn in methods.items()}\n", 'bind actual typed methods and full terminal predicate', 1), ("details['actual_refusals']==145 and details['actual_successful_sqrts']==2", "details['actual_refusals']==143 and details['actual_successful_sqrts']==2\n                    and details['actual_successful_detaches']==2", 'full original239 current partition', 1), ('all original239 requests:145 refusals,22/2/40/2/22 arithmetic successes and2sqrt/4view successes', 'all original239 requests:143 refusals,22/2/40/2/22 arithmetic,2sqrt/4view and2detach successes', 'explicit current original239 categories', 1), ('retained_refusals=145,accepted_sqrt_successors=2,accepted_view_successors=4,accepted_new_semantic_successors=6,', 'retained_refusals=143,accepted_sqrt_successors=2,accepted_view_successors=4,accepted_new_semantic_successors=6,\n        accepted_detach_successors=2,typed_detach_successor=adapter.half_div_successor.typed_detach_successor.proof,', 'qualified original239 summary and complete typed proof', 1)], 'tests/qualify_current_runtime.py': [('original_refusal_recipes=87, retained_refusals=60,', 'original_refusal_recipes=87, retained_refusals=59, actual_detach_successors=1,', 'top-level physical F64 qualifier requires one complete typed successor', 1), ('require60 refusals,25 checked numeric results including1 sqrt, and2 checked views', 'require59 refusals,25 numeric results including1 sqrt,2 views and1 detach', 'literal top-level F64 partition', 1), ('retained_refusals=145, accepted_sqrt_successors=2, accepted_view_successors=4,', 'retained_refusals=143, accepted_detach_successors=2, accepted_sqrt_successors=2, accepted_view_successors=4,', 'top-level physical Half qualifier requires both complete typed successors', 1), ('"original_f64_48_retained_refusals": 60', '"original_f64_48_retained_refusals": 59, "original_f64_48_detach_successors": 1', 'explicit current typed-detach scope summary: "original_f64_48_retained_refusals": 60', 2), ('"original_half47_retained_refusals": 145', '"original_half47_retained_refusals": 143, "original_half47_detach_successors": 2', 'explicit current typed-detach scope summary: "original_half47_retained_refusals": 145', 1), ('"entry_refusals": 60', '"entry_refusals": 59, "entry_detach_successors": 1', 'explicit current typed-detach scope summary: "entry_refusals": 60', 1), ('"entry_refusals": 145', '"entry_refusals": 143, "entry_detach_successors": 2', 'explicit current typed-detach scope summary: "entry_refusals": 145', 1), ('"other58_refusal_expectations_unchanged": True', '"other57_refusal_expectations_unchanged": True', 'explicit current typed-detach scope summary: "other58_refusal_expectations_unchanged": True', 1), ('"f64_48_entry_refusals": 61', '"f64_48_entry_refusals": 59, "f64_48_detach_successors": 1', 'explicit current typed-detach scope summary: "f64_48_entry_refusals": 61', 1), ('"half47_entry_refusals": 145', '"half47_entry_refusals": 143, "half47_detach_successors": 2', 'explicit current typed-detach scope summary: "half47_entry_refusals": 145', 1)], 'tools/current_runtime/canonical927_integration/canonical35_semantic_preflight.py': [('new_successes=6,previous_successes=88,total_successes=94,retained_refusals=145,', 'new_successes=8,previous_successes=88,total_successes=96,retained_refusals=143,\n        predecessor_semantic_six_successes=6,typed_detach_successes=2,', 'accurate current preflight totals with explicit preserved six-success profiler scope', 1), ("details['actual_refusals']==145 and details['actual_successful_multiplications']==22", "details['actual_refusals']==143 and details['actual_successful_detaches']==2\n            and details['actual_successful_multiplications']==22", 'preflight retains all original arithmetic/sqrt/view predicates plus typed proof', 1), ('all original239 slots with explicit94 success and145 refusal partition', 'all original239 slots with explicit96 success including2 detach and143 refusals', 'literal whole entry preflight partition', 1)], 'tests/f64_view/legacy_successors.py': [], 'tests/current_runtime_half_div_successor.py': [], 'tools/current_runtime/canonical927_integration/semantic_half47_terminal.py': []}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def function(raw, name):
    nodes = [node for node in ast.parse(raw).body if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(nodes) == 1, "one complete named predicate")
    node = nodes[0]
    return b"".join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def edits(relative):
    identity = sha(Path(__file__).read_bytes())
    return [(old, new.replace("@INTEGRATION_SHA@", identity), reason, count)
            for old, new, reason, count in EDITS[str(relative)]]


def derive(relative, original):
    relative = Path(relative).as_posix()
    need(relative in BASE_PINS and sha(original) == BASE_PINS[relative], "exact complete V6 predecessor file")
    current, sites = original, []
    for before, after, reason, count in edits(relative):
        old, new = before.encode(), after.encode()
        need(current.count(old) == count and old != new, "exact declared forward site: " + reason)
        current = current.replace(old, new)
        sites.append(dict(before=before, after=after, reason=reason, count=count))
    ast.parse(current)
    restored = current
    for site in reversed(sites):
        old, new = site["before"].encode(), site["after"].encode()
        need(restored.count(new) == site["count"], "exact inverse site: " + site["reason"])
        restored = restored.replace(new, old)
    need(restored == original, "complete source file inverse restores every predecessor byte")
    return current, dict(schema="heptatorch.typed-detach.complete-source-inverse.v1", path=relative,
                         original_sha256=sha(original), derived_sha256=sha(current), original_bytes=len(original),
                         derived_bytes=len(current), sites=sites, whole_file_inverse_exact=True,
                         original_controls_modified=False, original_numeric_resource_Owner_predicates_modified=False,
                         expected_numerical_values_changed=False, native_executed=False, torch_executed=False)


def restore(relative, current):
    relative = Path(relative).as_posix()
    original = current
    for before, after, reason, count in reversed(edits(relative)):
        need(original.count(after.encode()) == count, "complete inverse site: " + reason)
        original = original.replace(after.encode(), before.encode())
    again, proof = derive(relative, original)
    need(again == current, "complete forward replay equals the actual derived source")
    return original, proof


def source_contract(successor):
    return {key: value for key, value in successor.proof.items() if key != "completed"}


def install(repository, build, build_sha, inputs):
    repository, build = Path(repository).resolve(strict=True), Path(build).resolve(strict=True)
    inputs.bind(Path(__file__).resolve())
    root = repository / "tests/rankn_kernels_original35/typed_detach_reference"
    actual = {path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file()}
    need(actual == set(REFERENCE_FILES), "all19 original actual collector files, without missing or extra files")
    for name, expected in REFERENCE_FILES.items():
        raw = inputs.bind(root / name, expected["sha256"])
        need(len(raw) == expected["bytes"], "complete actual reference file extent")
    path = repository / "tools/current_runtime/rankn_kernels_original35_v1/typed_detach_successors.py"
    raw = inputs.bind(path, HELPER_SHA)
    spec = importlib.util.spec_from_file_location("typed_detach_actual_successor", path)
    helper = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), helper.__dict__)
    actual_build = json.loads(inputs.bind(build / "build.json", build_sha))
    result = helper.Successor(root / "reference", actual_build, inputs, build / "runtime.hepta", build / "heptatorch",
                              repository / "tests")
    result.proof["terminal_predicate_inverse"] = verify_half_terminal(repository, inputs)
    return result


def install_from_view(repository, view):
    inputs, digest = view.inputs, view.proof["actual_build_sha256"]
    reports = [Path(name) for name, identity in inputs.rows.items()
               if Path(name).name == "build.json" and identity["sha256"] == digest]
    need(len(reports) == 1, "one already admitted exact actual cold build receipt")
    return install(repository, reports[0].parent, digest, inputs)


HALF_TERMINAL_PATH = 'tools/current_runtime/canonical927_integration/semantic_half47_terminal.py'
HALF_TERMINAL_SHA = 'c9c0432f9270ca4f612a96c3d64830184bd2bbdd5d6833262315becf647a1571'
HALF_TERMINAL_ORIGINAL_SHA = '8d36c30d4aa162bd40d60bcd4258c00e787d5397a6b67b9dbde0cfb302c99823'
HALF_TERMINAL_EDITS = [('def terminal(driver,cloned,previous,semantic,accepted_mul,accepted_neg,accepted_addsub,accepted_fe,accepted_div,accepted_semantic):', 'def half_terminal(driver,cloned,previous,semantic,accepted_mul,accepted_neg,accepted_addsub,accepted_fe,accepted_div,accepted_semantic,typed,accepted_detach):', 'explicit typed terminal parameters', 1), ('accepted_fe,accepted_div,accepted_semantic)),', 'accepted_fe,accepted_div,accepted_semantic,accepted_detach)),', 'fresh additional typed log', 1), ('and accepted_semantic==semantic.labels,', "and accepted_semantic==semantic.labels and accepted_detach==['unsupported-half5-detach','unsupported-half6-detach'],", 'exact two ordered original typed labels', 1), ('original88 arithmetic successes and explicit six new successes execute in exact original order', 'original88 arithmetic, six semantic and two typed detach successes execute in exact original order', 'exact original239 scope', 1), ('(previous.rows,accepted_div),(semantic.rows,accepted_semantic))', '(previous.rows,accepted_div),(semantic.rows,accepted_semantic),(typed.rows,accepted_detach))', 'all prior domain order predicates plus typed domain', 1), ('len(successful)==94 and len(retained)==145', 'len(successful)==96 and len(retained)==143', 'exact additional two successful requests', 1), ('exact145 refusals plus22/2/40/2/22 prior successes and2sqrt/4view successes with no unmatched request', 'exact143 refusals plus22/2/40/2/22 prior successes,2sqrt/4view and2detach with no unmatched request', 'whole current request census', 1), ('return dict(details,actual_refusals=145,', 'return dict(details,actual_refusals=143,', 'actual terminal refusal count', 1), ('semantic_successor=semantic.proof)', 'semantic_successor=semantic.proof,actual_successful_detaches=2,typed_detach_successor=typed.proof,\n        semantic_six_is_preserved_predecessor_scoped_contract=True)', 'full typed proof with explicitly preserved predecessor scope', 1)]

require = need


def half_terminal(driver,cloned,previous,semantic,accepted_mul,accepted_neg,accepted_addsub,accepted_fe,accepted_div,accepted_semantic,typed,accepted_detach):
    require(not driver.operations and not any((accepted_mul,accepted_neg,accepted_addsub,accepted_fe,accepted_div,accepted_semantic,accepted_detach)),
        'fresh complete239 entry driver and all five successor logs')
    details=cloned(driver)
    require(details['actual_refusals']==len(driver.operations)==239
        and accepted_mul==previous.multiplication.proof['labels'] and accepted_neg==previous.negation.proof['labels']
        and accepted_addsub==previous.addsub.proof['single_command_labels']
        and accepted_fe==previous.addsub.proof['same_frame_FE_labels'] and accepted_div==previous.proof['labels']
        and accepted_semantic==semantic.labels and accepted_detach==['unsupported-half5-detach','unsupported-half6-detach'],
        'all239 original requests, original88 arithmetic, six semantic and two typed detach successes execute in exact original order')
    successful=[row for row in driver.operations if row['expected_status']==0]
    retained=[row for row in driver.operations if row['expected_status']!=0]
    domains=((previous.multiplication.rows,accepted_mul),(previous.negation.rows,accepted_neg),
        (previous.addsub.rows,accepted_addsub),(previous.addsub.fe_rows,accepted_fe),(previous.rows,accepted_div),(semantic.rows,accepted_semantic),(typed.rows,accepted_detach))
    require(len(successful)==96 and len(retained)==143
        and all([row['label'] for row in successful if row['label'] in domain]==labels for domain,labels in domains)
        and [row['label'] for row in successful if row['label'] in previous.addsub.rows or row['label'] in previous.addsub.fe_rows]==previous.addsub.proof['labels']
        and all(row['actual_status']==row['expected_status'] for row in driver.operations),
        'exact143 refusals plus22/2/40/2/22 prior successes,2sqrt/4view and2detach with no unmatched request')
    for labels in (previous.addsub.proof['retained_actual_Bool_error_labels'],previous.addsub.proof['retained_private3_protocol_refusal_labels']):
        actual=[row for row in retained if row['label'] in labels]
        require([row['label'] for row in actual]==labels and all(row['expected_status']==row['actual_status']==7 for row in actual),
            'all four actual Bool subtraction errors and eight private3 add/sub refusals stay intact')
    private_div=[f'half-binary-{side}-{half}-3-4' for half in (5,6) for side in ('left','right')]
    actual=[row for row in retained if row['label'] in private_div]
    require([row['label'] for row in actual]==private_div and all(row['actual_status']==row['expected_status']==7 for row in actual),
        'all four original private3 division requests remain explicit refusals')
    require(sum(previous.addsub.operations[label]==1 for label in accepted_addsub)==22
        and sum(previous.addsub.operations[label]==2 for label in accepted_addsub)==18,'unchanged actual add/sub partition')
    return dict(details,actual_refusals=143,actual_successful_multiplications=22,
        actual_successful_negations=2,actual_successful_additions=24,actual_successful_subtractions=18,
        actual_successful_addsub=42,actual_successful_single_command_addsub=40,actual_successful_FE_addsub=2,
        actual_successful_divisions=22,original_entry_requests=239,
        multiplication_successor=previous.multiplication.proof,negation_successor=previous.negation.proof,
        addsub_successor=previous.addsub.proof,division_successor=previous.proof,
        actual_successful_sqrts=2,actual_successful_views=4,actual_new_semantic_successors=6,
        semantic_successor=semantic.proof,actual_successful_detaches=2,typed_detach_successor=typed.proof,
        semantic_six_is_preserved_predecessor_scoped_contract=True)


def verify_half_terminal(repository, inputs):
    current_file = inputs.bind(Path(__file__).resolve())
    current = function(current_file, "half_terminal")
    need(sha(current) == HALF_TERMINAL_SHA, "complete current terminal predicate")
    old = current
    for before, after, reason, count in reversed(HALF_TERMINAL_EDITS):
        need(old.count(after.encode()) == count, "exact terminal inverse site: " + reason)
        old = old.replace(after.encode(), before.encode())
    predecessor_file = inputs.bind(Path(repository) / HALF_TERMINAL_PATH, BASE_PINS[HALF_TERMINAL_PATH])
    predecessor = function(predecessor_file, "terminal")
    need(old == predecessor and sha(old) == HALF_TERMINAL_ORIGINAL_SHA,
         "every original semantic terminal byte and predicate restored")
    return dict(schema="heptatorch.typed-detach.terminal-predicate-inverse.v1",
                original_file_sha256=sha(predecessor_file), original_terminal_sha256=sha(old),
                derived_terminal_sha256=sha(current), complete_function_inverse_exact=True,
                original_94_success_assertions_retained=True, exact_two_new_detach_labels=True,
                original_Bool_private3_arithmetic_sqrt_view_assertions_retained=True,
                native_executed=False, torch_executed=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    reports = {}
    for relative in BASE_PINS:
        original = (args.source_root / relative).read_bytes()
        current, proof = derive(relative, original)
        restored, inverse = restore(relative, current)
        need(restored == original and inverse == proof, "complete recorded source proof is reproducible")
        path = args.output / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(current)
        reports[relative] = proof
    report = dict(status="PASS_TYPED_DETACH_ALL_SOURCE_INVERSES", files=len(reports),
                  changed_files=sum(bool(row["sites"]) for row in reports.values()), files_detail=reports,
                  integration_sha256=sha(Path(__file__).read_bytes()), native_executed=False, torch_executed=False)
    (args.output / "source-inverses.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "files_detail"}, sort_keys=True))


if __name__ == "__main__":
    main()
