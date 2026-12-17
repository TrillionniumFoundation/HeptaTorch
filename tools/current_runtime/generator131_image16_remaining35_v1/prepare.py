#!/usr/bin/env python3
"""Derive the complete original62 package; do not run a Tensor or Torch process."""
import argparse
import ast
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
assert sys.path.pop(0) == str(HERE)

def bodies(raw):
    return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body
            if isinstance(n,(ast.FunctionDef,ast.ClassDef))}

def replace(raw, edits):
    original = raw; rows = []
    for before,after,count in edits:
        a,b = before.encode(),after.encode()
        C.need(raw.count(a) == count and b not in raw, 'unique explicit source adaptation')
        raw = raw.replace(a,b); rows.append(dict(before=before,after=after,count=count))
    inverse = raw
    for row in reversed(rows):
        a,b = row['before'].encode(),row['after'].encode()
        C.need(inverse.count(b) == row['count'], 'complete inverse occurrence census')
        inverse = inverse.replace(b,a)
    C.need(inverse == original and bodies(raw) == bodies(original), 'all whole original function/class bodies and byte inverse')
    compile(raw,'explicitly-derived-source','exec',dont_inherit=True,optimize=0)
    return raw,dict(original=C.pin(original),derived=C.pin(raw),edits=rows,
                    whole_file_inverse_exact=True,all_function_and_class_bodies_unchanged=True)

def derive_sources(original, inputs):
    original = Path(original).resolve(strict=True)
    mraw = inputs.bind(original/'package-manifest.json',C.MANIFEST); m = json.loads(mraw)
    C.need(m['file_count'] == len(m['files']) == 62, 'complete original62 source manifest')
    paths = list(original.rglob('*'))
    C.need(all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in paths)
           and {p.relative_to(original).as_posix() for p in paths if p.is_file()} == set(m['files'])|{'package-manifest.json'},
           'exact complete original source tree')
    files = {}; modes = {}
    for name,row in m['files'].items():
        C.safe_name(name); p = original/name; raw = inputs.bind(p,row['sha256'])
        C.need(dict(**C.pin(raw),mode=stat.S_IMODE(p.stat().st_mode)) == row, 'whole original file mode and bytes')
        files[name] = raw; modes[name] = row['mode']
    changes = {}
    files['admission.py'],changes['admission.py'] = replace(files['admission.py'],[
      ('24011e3c861e3b0e77c6a25c07116375cded2225c1f05f42cd84aa1e4a139215',C.SOURCE,1),
      ('52e89b1cb6f4b859d3c9c2f5b528c8c22ddd983e21990a4a4dd5357625c3aba2',C.IMAGE,1),
      ('761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e',C.LINKER,1)])
    for name,pin in C.BASIS.items():
        raw = inputs.bind(HERE/'basis'/name,pin)
        if name == 'pure59.py':
            raw,proof = replace(raw,[('sys.path.insert(0, str(HERE))\nimport support as S\nS.flags()\nif __name__ == "__main__":\n    sys.addaudithook(S.pure_audit)\nimport native59 as N\nimport stage as source_stage\nassert sys.path.pop(0) == str(HERE)',
              'import generator35_common as S\nS.flags()\n# This scoped reader calls only the entire original replay_sessions function.\n# Other original ABI entrypoints remain uninvoked and unavailable.',1)])
        elif name == 'raw_reader.py':
            raw,proof = replace(raw,[('from current_runtime_fixtures import require, safe_name, sha\nfrom current_runtime_generator_fixtures import verify_qualifier, QUALIFIER_MANIFEST',
              'from generator35_common import need as require, safe_name, sha\n# Only whole original payload, owner_snapshot and children readers are invoked.\n# The unrelated historical cold qualifier entrypoint is not exposed.',1)])
        else:
            proof = dict(original=C.pin(raw),derived=C.pin(raw),whole_file_unchanged=True)
        files['readers/'+name] = raw; modes['readers/'+name] = 0o644; changes['readers/'+name] = proof
    # Keep the original package reader's schema. Its entire package() function
    # checks this explicitly derived complete population and all frozen bodies.
    derived = dict(m)
    derived['files'] = {n:dict(**C.pin(raw),mode=modes[n]) for n,raw in sorted(files.items())}
    derived['file_count'] = len(files); derived['payload_bytes'] = sum(map(len,files.values()))
    derived['scope'] = dict(parent_manifest_sha256=C.MANIFEST,original_payload_files=62,
                           original_complete_cold_admit_invoked=False,new_link_record_required=True,
                           original_numeric_body_modified=False,native_executed=False,Torch_executed=False)
    restored = dict(derived); restored.pop('scope')
    restored['files'] = dict(m['files']); restored['file_count'] = m['file_count']; restored['payload_bytes'] = m['payload_bytes']
    C.need(C.same(restored,m), 'entire original manifest reconstructed')
    files['package-manifest.json'] = C.encoded(derived); modes['package-manifest.json'] = 0o644
    C.need(C.sha(files['run.py']) == '52a0271958d814dde6e1e3105a64605c7efde5c184acdca688fa03eeb019524c',
           'entire unchanged original run including both whole numeric functions')
    proof = dict(schema='heptatorch.generator35.complete-source-inverse.v1',
        original_manifest=C.pin(mraw),original_files=62,original_unchanged_files=61,
        explicit_original_changed_files=['admission.py'],declared_top_level_identity_changes=3,
        complete_original_manifest_inverse=True,derived_manifest=C.pin(files['package-manifest.json']),
        additions=sorted('readers/'+n for n in C.BASIS),changes=changes,
        entire_run_py_unchanged=True,whole_original_oracle24_and_native11_bodies_unchanged=True,
        whole_original_Cpp_seccomp_quota_and_Owner_assertions_unchanged=True,
        unused_historical_admit_never_called=True,native_executed=False,Torch_executed=False)
    return files,modes,proof

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--original-source',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a = p.parse_args(); C.flags()
    out = a.output.absolute(); C.need(out.resolve() == out and not out.exists(), 'new canonical source output')
    inputs = C.Inputs(); inputs.bind(HERE/'common.py'); own = inputs.bind(Path(__file__))
    files,modes,proof = derive_sources(a.original_source,inputs)
    out.mkdir(parents=True); active = out/'active'; active.mkdir()
    for name,raw in files.items():
        path = active/name; path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as stream: stream.write(raw)
        path.chmod(modes[name]); C.need(path.read_bytes() == raw, 'source output full readback')
    with C.originals(out,inputs) as original:
        C.need(original['run'].IMAGE == C.IMAGE and original['run'].SOURCE == C.SOURCE, 'only current executable/source selectors')
    result = dict(schema='heptatorch.generator35.source-preparation.v1',
        status='PASS_ALL62_SOURCE_INVERSES_PREPARED_NOT_EXECUTED',original_source=str(a.original_source.resolve()),
        producer_sha256=C.sha(own),source_inverse=proof,original_cases=dict(oracle24=24,native11=11),
        inputs=inputs.finish(),native_executed=False,Torch_executed=False,
        full_original131_qualified=False,full_pytorch_rewrite_complete=False)
    C.save(out/'source-admission.json',result)
    print(json.dumps({k:result[k] for k in ('status','original_cases','native_executed','Torch_executed')}))

if __name__ == '__main__': main()
