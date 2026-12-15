#!/usr/bin/env python3
"""Generate an independent formal2075 V2 SOURCE and two-cold-build package."""
import argparse
import ast
import difflib
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shutil
import sys

OLD = 'tools/ci/typed_chain2073_cold_v1'
NEW = 'tools/ci/typed_chain2075_metadata_v2_cold_v1'
PROFILE = 'typed_chain2075_metadata_v2'
PARENT = 'tools/current_runtime/typed_view_chain218_v1/aggregate.hepta'
CANDIDATE = 'tools/current_runtime/typed_view_chain218_v1/gradient_state2075_v2/aggregate.hepta'
WORKFLOW = '.github/workflows/typed-chain2075-metadata-v2-source-cold.yml'
KEYS = ('bytes', 'sha256', 'git_blob_sha1')

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())

def js(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    out = importlib.util.module_from_spec(spec)
    sys.modules[name] = out
    spec.loader.exec_module(out)
    return out

def assign(text, name, value):
    node = next(n for n in ast.parse(text).body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == name for t in n.targets))
    lines = text.splitlines(keepends=True)
    return ''.join(lines[:node.lineno-1]) + name + ' = ' + repr(value) + '\n' + ''.join(lines[node.end_lineno:])

def function(text, name, replacement):
    node = next(n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == name)
    lines = text.splitlines(keepends=True)
    return ''.join(lines[:node.lineno-1]) + replacement.rstrip('\n') + '\n' + ''.join(lines[node.end_lineno:])

def functions(text):
    lines = text.splitlines(keepends=True)
    return {n.name: ''.join(lines[n.lineno-1:n.end_lineno])
            for n in ast.parse(text).body if isinstance(n, ast.FunctionDef)}

def inverse(before, after):
    a, b = before.splitlines(keepends=True), after.splitlines(keepends=True)
    edits = [dict(old_lines=[i,j], new_lines=[x,y], before=''.join(a[i:j]), after=''.join(b[x:y]))
             for tag,i,j,x,y in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes()
             if tag != 'equal']
    forward = a[:]
    for row in reversed(edits):
        i,j = row['old_lines']; assert ''.join(forward[i:j]) == row['before']
        forward[i:j] = row['after'].splitlines(keepends=True)
    reverse = b[:]
    for row in reversed(edits):
        i,j = row['new_lines']; assert ''.join(reverse[i:j]) == row['after']
        reverse[i:j] = row['before'].splitlines(keepends=True)
    assert ''.join(forward) == after and ''.join(reverse) == before
    return dict(before=dict(**pin(before.encode()), text=before),
                after=dict(**pin(after.encode()), text=after), edits=edits,
                complete_forward=True, complete_inverse=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--old-repository', type=Path, required=True)
    ap.add_argument('--old-workflow', type=Path, required=True)
    ap.add_argument('--candidate', type=Path, required=True)
    ap.add_argument('--first-inverse', type=Path, required=True)
    ap.add_argument('--second-inverse', type=Path, required=True)
    ap.add_argument('--partition', type=Path, required=True)
    ap.add_argument('--verify-source-body', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    root = args.output.resolve()
    assert not root.exists(), 'fresh generated package'
    root.mkdir(parents=True)
    files = root/'files'; files.mkdir()
    prior = args.old_repository.resolve()
    source_module = module(prior/'tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py', 'frozen_source_parser')
    old_build = module(prior/OLD/'build.py', 'frozen2073_build')
    old_pair = module(prior/OLD/'pair.py', 'frozen2073_pair')
    parent_raw = (prior/PARENT).read_bytes()
    candidate_raw = args.candidate.read_bytes()
    assert pin(parent_raw) == old_build.CANDIDATE_PIN
    assert pin(candidate_raw) == dict(bytes=6515895,
        sha256='fc6fbb572ec66b837271e9db32a145eb4b8a0d01a8c3f3f5003257eec2b1b3ba',
        git_blob_sha1='38e71f732a4c3d2dec89be9698aa303ec637f850')
    old = source_module.parse_source(parent_raw)
    new = source_module.parse_source(candidate_raw)
    names, new_names = list(old['definitions']), list(new['definitions'])
    changed = [n for n in names if old['definitions'][n] != new['definitions'][n]]
    added = new_names[len(names):]
    assert len(names) == 2073 and len(new_names) == 2075 and new_names[:2073] == names
    assert changed == ['tad218_backward'] and added == ['tad218_leaf_edge','tad218_gradient_policy']
    header = parent_raw[:len(parent_raw)-sum(map(len,old['definitions'].values()))]
    assert header + b''.join(old['definitions'].values()) == parent_raw
    assert header + b''.join(new['definitions'].values()) == candidate_raw
    for n in names: assert old['signatures'][n] == new['signatures'][n]
    assert new['blocks'] == 22686 and new['instructions'] == 89067
    first_raw, second_raw = args.first_inverse.read_bytes(), args.second_inverse.read_bytes()
    first, second = json.loads(first_raw), json.loads(second_raw)
    assert first['parent'] == pin(parent_raw) and second['candidate'] == pin(candidate_raw)
    assert first['candidate'] == second['parent'] == dict(bytes=6515068,
        sha256='abb998b392c60fa8b9207a040ce479dc0e2576e833657c2ba22002c0e44ab236',
        git_blob_sha1='a2305f8a9bc24d26d47917ab0bc21cab08119b9e')
    protected = json.loads((prior/old_build.SOURCE_CONTRACT).read_bytes())['protected']
    for row in protected:
        assert old['definitions'][row['name']] == new['definitions'][row['name']]
        assert pin(new['definitions'][row['name']]) == {k: row[k] for k in KEYS}
    direct = dict(schema='heptatorch.typed-chain2075.gradient-state-v2.whole-source-inverse.v1',
        parent=pin(parent_raw), candidate=pin(candidate_raw), header=header.decode(),
        order=names, added_order=added,
        replaced=[dict(name=n,before=old['definitions'][n].decode(),after=new['definitions'][n].decode(),
                       before_pin=pin(old['definitions'][n]),after_pin=pin(new['definitions'][n])) for n in changed],
        added=[dict(name=n,text=new['definitions'][n].decode(),pin=pin(new['definitions'][n])) for n in added],
        unchanged=[dict(name=n,**pin(old['definitions'][n])) for n in names if n not in changed],
        protected=protected)
    contract = dict(schema='heptatorch.typed-chain2075.gradient-state-v2.source-contract.v1',
        parent=pin(parent_raw), candidate=pin(candidate_raw), wire=218,
        functions=2075,changes=1,added_functions=2,unchanged_functions=2072,
        blocks=22686,instructions=89067,
        functions_full_identity={n:pin(new['definitions'][n]) for n in changed+added},
        protected=protected,lineage_inverse_pins=[pin(first_raw),pin(second_raw)],
        actual=dict(formal_SOURCE=None,cold=None,ELF=None,native=None,reference=None,pure=None),
        single_direct_empty_edge_policy='SOURCE_DERIVED_NOT_YET_INDEPENDENTLY_OBSERVED',
        reference30_and_native44_unchanged=True)
    prediction_manifest = json.loads((args.partition/'manifest.json').read_bytes())
    partition = json.loads((args.partition/'partition.json').read_bytes())
    assert prediction_manifest['name'] == PROFILE and partition['functions'] == 2075
    assert partition['blocks'] == 22686 and partition['instructions'] == 89067
    units=[]
    for row in prediction_manifest['units']:
        raw=(args.partition/row['path']).read_bytes()
        assert pin(raw)['sha256'] == row['sha256']
        units.append(dict(name=row['name'],**pin(raw)))
    assert len(units)==38
    prediction = dict(schema='heptatorch.typed-chain2075.gradient-state-v2.frozen-source-partition.v1',
        source=pin(candidate_raw),original_parser=old_build.FIXED[old_build.FIXED_BASE+'/build_portable.py'],
        original_partition=old_build.FIXED[old_build.FIXED_BASE+'/partition_portable.py'],
        summary={k:partition[k] for k in ('functions','blocks','instructions','global_exports','module_dependencies')},
        manifest=prediction_manifest,units=units,
        derivation=dict(original_parser_executed_locally=True, original_partitioner_executed_locally=True,
                        original_local_partition_report=pin((args.partition/'partition.json').read_bytes()),
                        compiler_executed=False, candidate_executed=False, actual_current_ELF=None))
    prediction['summary']['units']=38
    generated = {}
    def output(relative, raw):
        assert relative not in generated
        path=files/relative;path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(raw);generated[relative]=raw
    output(NEW+'/source-contract.json',js(contract))
    output(NEW+'/whole-inverse.json',js(direct))
    output(NEW+'/lineage/original2073-to-draft1.json',first_raw)
    output(NEW+'/lineage/draft1-to-final-v2.json',second_raw)
    output(NEW+'/expected-partition.json',js(prediction))
    parent_reader=(prior/OLD/'artifacts38.py').read_text()
    new_reader=parent_reader.replace('FUNCTIONS = 2073','FUNCTIONS = 2075').replace('PREFIX = "typed_chain2073_v1"', 'PREFIX = '+json.dumps(PROFILE))
    new_reader=new_reader.replace('all38 typed-chain2073 units.', 'all38 final2075 V2 units; original reader format and bodies retained.')
    assert functions(parent_reader)==functions(new_reader)
    output(NEW+'/artifacts38.py',new_reader.encode())
    fixed={k.replace(OLD,NEW):v for k,v in old_build.FIXED.items()}
    for k,raw in generated.items(): fixed[k]=pin(raw)
    assert len(fixed)==23
    original_build=(prior/OLD/'build.py').read_text()
    build=original_build.replace(OLD,NEW).replace('typed-chain2073','typed-chain2075.gradient-state-v2')
    build=build.replace('typed_chain2073_v1',PROFILE).replace('typed_chain2073_',PROFILE+'_')
    # Full source admission is a new policy. Low-level tools/readers/limits remain inherited.
    build=function(build,'verify_source',args.verify_source_body.read_text())
    for fn in ('validate_new_build','main'):
        whole=functions(build)[fn]
        changed_fn=whole.replace('2073','2075').replace('unchanged_functions=2040','unchanged_functions=2072')
        build=function(build,fn,changed_fn)
    build=assign(build,'PARENT',PARENT);build=assign(build,'PARENT_PIN',pin(parent_raw))
    build=assign(build,'CANDIDATE',CANDIDATE);build=assign(build,'CANDIDATE_PIN',pin(candidate_raw))
    build=assign(build,'CHANGED',changed)
    build=assign(build,'SOURCE_CONTRACT',NEW+'/source-contract.json')
    build=assign(build,'SOURCE_INVERSE',NEW+'/whole-inverse.json')
    build=assign(build,'PARTITION_PREDICTION',NEW+'/expected-partition.json')
    build=assign(build,'FIXED',fixed)
    build=assign(build,'PROFILE',PROFILE)
    marker='EXTERNALS = '
    ix=build.index(marker)
    build=build[:ix]+('LINEAGE_INVERSES = '+repr([NEW+'/lineage/original2073-to-draft1.json',NEW+'/lineage/draft1-to-final-v2.json'])+'\nDRAFT_PIN = '+repr(first['candidate'])+'\n')+build[ix:]
    doc=ast.get_docstring(ast.parse(build))
    build=build.replace(doc,'Frozen-parser SOURCE admission and pinned-toolchain cold build for final2075 V2.\n\nThe complete original2073 -> draft1 -> final V2 chain, one direct replacement,\ntwo new bodies, all2072 retained bodies and38 original-parser units are bound\nbefore compilation. New ELF identity is read only after actual cold output.')
    for n,t in functions(original_build).items():
        if n not in ('verify_source','validate_new_build','main'): assert functions(build)[n]==t,n
    output(NEW+'/build.py',build.encode())
    original_source=(prior/OLD/'source.py').read_text()
    source=original_source.replace(OLD,NEW).replace('typed-chain2073','typed-chain2075.gradient-state-v2').replace('typed_chain2073_',PROFILE+'_')
    source=source.replace('2073','2075').replace('22659','22686').replace('88990','89067').replace('unchanged_functions=2040','unchanged_functions=2072')
    source=assign(source,'BUILD_PIN',pin(build.encode()))
    output(NEW+'/source.py',source.encode())
    original_pair=(prior/OLD/'pair.py').read_text()
    pair=original_pair.replace(OLD,NEW).replace('typed-chain2073','typed-chain2075.gradient-state-v2').replace('typed_chain2073_',PROFILE+'_')
    pair=pair.replace('2073','2075').replace('22659','22686').replace('88990','89067').replace('== 2040','== 2072').replace('unchanged_functions=2040','unchanged_functions=2072')
    pair=pair.replace('len(source_input_paths) == 23','len(source_input_paths) == 27').replace('all23 explicit formal SOURCE inputs','all27 explicit formal SOURCE inputs')
    pair=pair.replace('len(input_paths) == 64','len(input_paths) == 68').replace('all64 independently enumerated build inputs','all68 independently enumerated build inputs')
    pair=assign(pair,'BUILD_PIN',pin(build.encode()));pair=assign(pair,'SOURCE_PIN',pin(source.encode()))
    output(NEW+'/pair.py',pair.encode())
    for relative in fixed:
        if relative in generated: continue
        path=prior/relative
        assert path.is_file() and pin(path.read_bytes())==fixed[relative],relative
        destination=files/relative;destination.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,destination)
    for relative,raw in [(PARENT,parent_raw),(CANDIDATE,candidate_raw)]:
        dest=files/relative;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
    for relative in [*old_pair.CI_SUPPORT,old_build.ARCHIVE]:
        dest=files/relative;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(prior/relative,dest)
    expected=dict(fixed)
    expected.update({NEW+'/'+n:pin(generated[NEW+'/'+n]) for n in ('build.py','source.py','pair.py')})
    expected.update({PARENT:pin(parent_raw),CANDIDATE:pin(candidate_raw)})
    expected.update(old_pair.CI_SUPPORT);expected[old_build.ARCHIVE]=old_build.ARCHIVE_PIN
    assert len(expected)==32
    assert sum(p.endswith('.py') for p in expected)==13
    original_workflow=args.old_workflow.read_text()
    workflow=original_workflow.replace('typed-chain2073','typed-chain2075-metadata-v2').replace(OLD,NEW)
    workflow=workflow.replace('chain2073','chain2075 V2').replace('complete2073','complete2075 V2')
    workflow=workflow.replace('"$GITHUB_WORKSPACE/'+PARENT+'"','"$GITHUB_WORKSPACE/'+CANDIDATE+'"')
    workflow=workflow.replace(old_build.CANDIDATE_PIN['sha256'],pin(candidate_raw)['sha256']).replace('--source-bytes 6508671','--source-bytes 6515895')
    path_start=workflow.index('    paths:\n');path_end=workflow.index('\npermissions:',path_start)
    workflow=workflow[:path_start]+'    paths:\n'+''.join('      - '+p+'\n' for p in sorted([WORKFLOW,*expected]))+workflow[path_end:]
    start=workflow.index('          expected = ');end=workflow.index('\n',start)
    workflow=workflow[:start]+'          expected = '+json.dumps({p:[v['bytes'],v['sha256']] for p,v in expected.items()},separators=(',',':'))+workflow[end:]
    workflow=workflow.replace('assert len(result) == 28 and modules == 13','assert len(result) == 32 and modules == 13')
    include_start=workflow.index('            --include workspace/.github/workflows/')
    include_end=workflow.index('\n      - name: Upload complete raw evidence',include_start)
    include_paths=[WORKFLOW,*expected]
    includes=''.join('            --include workspace/'+p+(' \\\n' if i<len(include_paths)-1 else '\n') for i,p in enumerate(include_paths))
    workflow=workflow[:include_start]+includes.rstrip('\n')+workflow[include_end:]
    workflow=workflow.replace('4 complete replacements,29 additions and2040 unchanged parent bodies',
        'one complete backward replacement,two additions and2072 unchanged original2073 bodies; both original scope correction stages fully reconstructed')
    assert '.github/workflows/typed-chain2075-metadata-v2-source-cold.yml' in workflow
    output(WORKFLOW,workflow.encode())
    readme=f'''# Final2075 V2 formal SOURCE and two independent cold builds

This package admits the exact source `{pin(candidate_raw)['sha256']}` ({len(candidate_raw)} bytes).
It is a new source identity. The previous2073 source and its recorded numerical differences remain unchanged.

The source gate reconstructs both original scope-owned stages: original2073 to draft1, then draft1 to final V2. It also verifies a direct full inverse with one replacement (`tad218_backward`), two additions (`tad218_leaf_edge`, `tad218_gradient_policy`), and2072 complete unchanged bodies. All2073 original signatures, the nine external support bindings, protected217/Bool bodies, and complete function order are checked. The frozen fixed parser produced2075 functions,22686 blocks and89067 instructions. Its original partitioner generated38 units. The38 unit predictions are complete source identities, not compiled qualification.

The workflow runs formal SOURCE, then two independent38-object/one-link cold builds in distinct directories, then the complete original120-artifact reader. The six original36-to38 reader edits and all eight reader functions are unchanged; only the admitted function count/profile constants are rebound. Its inherited reader-proof schema retains its original label. Every raw tool stream, link request, source/object/tool byte and physical record is checked.78 compiler/linker processes belong to the two builds. No ELF digest is prefilled.

The original fixed compiler/linker archive and all resource gates remain unchanged: CPython3.12 with `-I -S -B`,1.5GiB address-space limit,900 CPU seconds per process,64MiB individual file limit,512MiB initial free-space gate,8MiB ELF limit,16 HIA parameters,3 results, and the complete stack/object/link bounds. The SOURCE/partition supervisor limits remain60s and cold supervision1800s; workflow timeout90 minutes.

SOURCE binds27 explicit inputs; each cold build binds68 including its41 newly generated partition files. Each build has120 complete native artifacts and39 original tool process receipts. The parser/partition/toolchain/transport helpers are inherited verbatim except the explicit source/profile and full source-policy substitutions recorded in the review.

All actual formal SOURCE/cold/ELF/native/reference/pure slots are null at generation. The final V2 single direct-empty-edge Version1 rule is source-derived and not independently observed by the existing official42 probe. This workflow executes no candidate tensor code and no Torch; it does not establish numerical equality. Original reference30 and native44 predicates will be reused separately with this candidate's own actual cold identity.

Output layout is unchanged: `source/`, `first/`, `second/`, and `pair.json`; each cold root contains `native/build.json`, `native/manifest.json`, `native/runtime.hepta`, `native/heptatorch`, and the38 source/object/stdout sets plus toolchain/request files. Inventory paths are relative to each cold `native/` directory.
'''
    output(NEW+'/README.md',readme.encode())
    changes=[]
    for name in ('artifacts38.py','build.py','source.py','pair.py','expected-partition.json'):
        before=(prior/OLD/name).read_text();after=generated[NEW+'/'+name].decode()
        changes.append(dict(path=NEW+'/'+name,parent_path=OLD+'/'+name,**inverse(before,after)))
    changes.append(dict(path=WORKFLOW,parent_path='.github/workflows/typed-chain2073-source-cold.yml',**inverse(original_workflow,workflow)))
    for p,raw in generated.items():
        if p.endswith('.py'): compile(raw,p,'exec',dont_inherit=True,optimize=0)
    source_only_functions={}
    for name in ('source.py','pair.py'):
        a=functions((prior/OLD/name).read_text());b=functions(generated[NEW+'/'+name].decode())
        same=[k for k in a if a[k]==b[k]];assert same==[k for k in a if k!='main']
        source_only_functions[name]=same
    preserved_build=[k for k in functions(original_build) if k not in ('verify_source','validate_new_build','main')]
    review=dict(schema='heptatorch.typed-chain2075.formal-cold-complete-derivation.v1',
        source=pin(candidate_raw),parent=pin(parent_raw),draft1=first['candidate'],
        generated_files={p:dict(**pin(raw),text=raw.decode()) for p,raw in generated.items()},
        complete_inputs={p:dict(**pin((files/p).read_bytes()),text=(files/p).read_text()) for p in expected if not p.endswith('.xz')},
        binary_inputs={old_build.ARCHIVE:old_build.ARCHIVE_PIN},
        exact32_input_manifest=expected,full_module_inverses=changes,
        preserved_build_functions=preserved_build,preserved_source_pair_helpers=source_only_functions,
        preserved_reader_functions=list(functions(parent_reader)),
        original_process_limits=old_build.PROCESS_LIMITS,original_backend_limits=old_build.BACKEND_LIMITS,
        actual_local_source_parser=pin((args.partition/'partition.json').read_bytes()),
        formal_SOURCE=None,cold=None,ELF=None,native=None,reference=None,pure=None,
        product_scope='SOURCE and two cold builds only; no candidate or Torch execution')
    (root/'complete-review.json').write_bytes(js(review))
    manifest=[dict(path=p,mode='100644',**pin(raw)) for p,raw in generated.items()]
    (root/'publication-manifest.json').write_bytes(js(manifest))
    (root/'plain-tree.json').write_bytes(js([dict(path=r['path'],mode=r['mode'],type='blob',sha=r['git_blob_sha1']) for r in manifest]))
    (root/'generation-result.json').write_bytes(js(dict(status='PASS_COMPLETE_GENERATION_AND_PYTHON_AST',
        source=pin(candidate_raw),source_functions=2075,source_blocks=22686,source_instructions=89067,
        generated_files=len(generated),fixed_inputs=len(fixed),workflow_inputs=len(expected),
        original_parser_unit_count=len(units),source_inputs=27,cold_inputs=68,
        helper_preservation=dict(build=len(preserved_build),source=10,pair=10,reader=len(functions(parent_reader))),
        formal_SOURCE_executed=False,cold_executed=False,candidate_executed=False)))
    print(json.dumps(dict(status='GENERATED',output=str(root),review=pin((root/'complete-review.json').read_bytes()),
                         source=pin(candidate_raw),publication=len(manifest)),sort_keys=True))

if __name__=='__main__':
    main()
