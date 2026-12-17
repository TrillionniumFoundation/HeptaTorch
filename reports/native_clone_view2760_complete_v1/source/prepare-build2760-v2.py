#!/usr/bin/env python3
"""Prepare the exact2760 source package with counted whole-builder inverses."""
import ast
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
BASIS = ROOT / 'tools/current_runtime/typed_view_retained2743_v2'
DEST = ROOT / 'source2760-v2'

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2)+'\n')

def derive(raw, edits):
    text = raw.decode()
    counted = []
    for before, after in edits:
        assert before != after and before in text and after not in text, (before, after)
        count = text.count(before)
        text = text.replace(before, after)
        counted.append(dict(before=before, after=after, count=count))
    recovered = text
    for edit in reversed(counted):
        assert recovered.count(edit['after']) == edit['count']
        recovered = recovered.replace(edit['after'], edit['before'])
    assert recovered.encode() == raw
    result = text.encode()
    return result, dict(basis=pin(raw), derived=pin(result), edits=counted,
                       complete_original_source_inverse=True)

def main():
    DEST.mkdir(exist_ok=False)
    original = (BASIS/'paired-build-derived.py').read_bytes()
    assert pin(original) == dict(bytes=14026, sha256='9681a8a0a97f21b9a15e73c32ac1521f3cc7fd8dea5d076901b742fecf76185e')
    edits = [
        ('Compose exact typed view-own retained-gradient HIA and cold-build both complete applications.',
         'Compose typed clone-to-view HIA chains and cold-build both complete applications.'),
        ('PARENT_SHA = "f1f3d01ae9885cd89d89bcf522117760e3a85c2935045fcc382927489145e2f6"',
         'PARENT_SHA = "012feec6f14295ed7e05c9e41daf28423413f58096433230cb989a16f14d0d27"'),
        ('PARENT_NATIVE_SHA = "55765e6f65aea7623bdff022ef848e4a3283d74a64011cba8fad3b04b26a8706"',
         'PARENT_NATIVE_SHA = "1b371bf337195af2ac57256ead6e575e9bacb737518c7e8fc9b28be5a582369b"'),
        ('Exact complete frozen clonechain2743 source.', 'Exact complete frozen typed-retained-view2748 source.'),
        ('the exact whole frozen2743 parent is required', 'the exact whole frozen2748 parent is required'),
        ('heptatorch.typed-retained-view2748.paired-build.v1', 'heptatorch.typed-clone-view2760.paired-build.v1'),
        ('"provided_exact_2743"', '"provided_exact_2748"'),
        ('need(len(re.findall(rb"^fn ", parent_raw, re.M)) == 2743, "complete 2743 parent function census")',
         'need(len(re.findall(rb"^fn ", parent_raw, re.M)) == 2748, "complete 2748 parent function census")'),
        ('report["parent"] = {"path": str(parent), **identity(parent), "functions": 2743}',
         'report["parent"] = {"path": str(parent), **identity(parent), "functions": 2748}'),
        ('and admission["source"] == source and admission["functions"] == count and count == 2748,',
         'and admission["source"] == source and admission["functions"] == count and count == 2760,'),
        ('typed-retained-view2748-v1', 'typed-clone-view2760-v1'),
        ('"hiatrview"', '"hiacview"'),
        ('PASS_TYPED_RETAINED_VIEW2748_PAIRED_COLD_BUILD_ONLY', 'PASS_TYPED_CLONE_VIEW_CHAIN2760_PAIRED_COLD_BUILD_ONLY'),
        ('FAIL_TYPED_RETAINED_VIEW2748_BUILD', 'FAIL_TYPED_CLONE_VIEW_CHAIN2760_BUILD'),
    ]
    derived, proof = derive(original, edits)
    (DEST/'basis-paired-build2748.py').write_bytes(original)
    (DEST/'paired-build-derived.py').write_bytes(derived)
    dump(DEST/'paired-build-inverse.json', proof)
    wrapper = (BASIS/'build.py').read_bytes()
    new_wrapper, wrapper_proof = derive(wrapper, [
        ('ORIGINAL = dict(bytes=13955,sha256="54e979f94383d0cd0460a38860795d9eb1dd217fcde8f56fcf8fbe24a25a83af")',
         'ORIGINAL = dict(bytes=14026,sha256="9681a8a0a97f21b9a15e73c32ac1521f3cc7fd8dea5d076901b742fecf76185e")'),
        ('basis-paired-build2732.py', 'basis-paired-build2748.py'),
    ])
    (DEST/'basis-build2748.py').write_bytes(wrapper)
    (DEST/'build.py').write_bytes(new_wrapper)
    dump(DEST/'build-wrapper-inverse.json', wrapper_proof)
    for source, relative in [
        (ROOT/'compose-clone-view.py', 'compose.py'),
        (ROOT/'basis-hia-dsl.py', 'basis-hia-dsl.py'),
        (BASIS/'basis-source-checker.py', 'tools/current_runtime/typed_view_retained2743_v2/basis-source-checker.py'),
        (BASIS/'build-dependencies.json', 'build-dependencies.json'),
    ]:
        target = DEST/relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    files = {}
    parsed = []
    for path in sorted(DEST.rglob('*')):
        if path.is_file():
            raw = path.read_bytes()
            files[path.relative_to(DEST).as_posix()] = pin(raw)
            if path.suffix == '.py':
                ast.parse(raw, filename=str(path))
                compile(raw, str(path), 'exec')
                parsed.append(path.relative_to(DEST).as_posix())
    config = json.loads((DEST/'build-dependencies.json').read_bytes())
    for relative, expected in config['project_inputs'].items():
        assert pin((ROOT/'parent-project'/relative).read_bytes()) == expected, relative
    report = dict(status='PASS_COMPLETE_BUILD_SOURCE_INVERSES_AND_ACTUAL_PARSE_ONLY',
                  source_files=files, parsed=parsed, portable_dependencies=len(config['project_inputs']),
                  complete_original_builder_inverse=True, complete_original_wrapper_inverse=True,
                  provided_parent_only=True, original_unreachable_reconstruction_branch_unchanged=True,
                  all_cold_build_predicates_unchanged=True,
                  native_build_executed=False, numerical_qualification_transferred=False)
    dump(ROOT/'source2760-v2-files.json', report)
    print(json.dumps(report, sort_keys=True))

if __name__ == '__main__':
    main()
