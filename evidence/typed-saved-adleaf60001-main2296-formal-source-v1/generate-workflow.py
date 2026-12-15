#!/usr/bin/env python3
import ast,difflib,hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT/'repository'
OLD='tools/ci/typed_saved_adleaf60001_cold_v1'
NEW='tools/ci/typed_saved_adleaf60001_main2296_cold_v1'
PRODUCT='tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1'
WF='.github/workflows/typed-saved-adleaf60001-main2296-source-cold.yml'
PARENT_WF='.github/workflows/typed-saved-adleaf60001-source-cold.yml'
context=json.loads((ROOT/'context.json').read_text())
def pin(b):
    if isinstance(b,str):b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def assign(path,name):
    raw=path.read_text()
    node=next(n for n in ast.parse(raw).body if isinstance(n,ast.Assign)
        and any(isinstance(x,ast.Name) and x.id==name for x in n.targets))
    return ast.literal_eval(node.value)
def once(s,b,a):
    assert s.count(b)==1,(b,s.count(b))
    return s.replace(b,a,1)
def write(path,body):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():assert path.read_text()==body,str(path)
    else:path.write_text(body)
fixed=dict(context['fixed'])
for n in ['build.py','source.py','pair.py']:
    fixed[NEW+'/'+n]=pin((REPO/NEW/n).read_bytes())
fixed[NEW+'/fixed-parent2275.hepta']=context['constants']['pp']
fixed[PRODUCT+'/aggregate.hepta']=context['constants']['cp']
fixed.update(assign(REPO/NEW/'pair.py','CI_SUPPORT'))
assert len(fixed)==53
modules=sum(p.endswith('.py') for p in fixed)
expected={p:[v['bytes'],v['sha256']] for p,v in fixed.items()}
before=(ROOT/'parent-files'/PARENT_WF).read_text()
t=before
start=t.index('    paths:\n')
end=t.index('\npermissions:',start)
paths=[WF,*sorted(fixed)]
t=t[:start]+'    paths:\n'+''.join('      - '+p+'\n' for p in paths)+t[end:]
t=once(t,'name: Typed SavedADleaf60001 formal SOURCE and two complete cold builds',
       'name: Fixed-main2296 SavedADleaf60001 formal SOURCE and two complete42 cold builds')
t=t.replace('typed-saved-adleaf60001-source-cold','typed-saved-adleaf60001-main2296-source-cold')
t=t.replace('typed-saved-adleaf60001-main2296-main2296-source-cold','typed-saved-adleaf60001-main2296-source-cold')
t=t.replace(OLD,NEW)
t=once(t,re.search(r'^          expected = .*$',t,re.M)[0],
       '          expected = '+json.dumps(expected,separators=(',',':')))
t=once(t,'assert len(result) == 52 and modules == 24',
       'assert len(result) == 53 and modules == '+str(modules))
t=t.replace('"$GITHUB_WORKSPACE/tools/current_runtime/typed_saved_adleaf60001_v1/aggregate.hepta"',
            '"$GITHUB_WORKSPACE/'+PRODUCT+'/aggregate.hepta"')
t=t.replace('"7cbe60a7d6accecfd80b0fdd49b6c1ed0b73078a7403cf518cb3cc061f50fb25" --source-bytes 6749142',
            '"39cc470e7cbead686035b2f109b0c2ed9a8e246fb94c637ca1039f7ee3041acb" --source-bytes 7169339')
for a,b in [('complete39-unit SOURCE','complete42-unit SOURCE'),
            ('First39 fresh objects','First42 fresh objects'),
            ('Second39 fresh objects','Second42 fresh objects'),
            ('complete2136 Saved source','complete2296 fixed-main Saved source'),
            ('all123 complete physical artifacts','all132 complete physical artifacts')]:
    t=once(t,a,b)
archive_start=t.index('            --include runner-temp/typed-saved-adleaf60001-main2296-source-cold-ci')
archive_end=t.index('\n\n\n      - name: Upload complete raw evidence',archive_start)
selection=['runner-temp/typed-saved-adleaf60001-main2296-source-cold-ci',
           'runner-temp/combined-ci/stage-processes','workspace/'+WF]
selection.extend('workspace/'+p for p in fixed)
t=t[:archive_start]+''.join('            --include '+p+(' \\\n' if i+1<len(selection) else '\n')
       for i,p in enumerate(selection))+t[archive_end:]
old_summary=next(line for line in t.splitlines() if "printf 'Scope:" in line)
new_summary="          printf 'Scope: independently fixed main7fbd weight-decay2275 to Saved60001 candidate2296; four whole wrappers,21 appended helpers,2271 unchanged main bodies,2275 preserved typed ABIs and one explicit saved_release declaration-name/entry rebind. Exact main16MiB linker;8MiB stack and16-parameter gate. Original Python partition42; two fresh42-object builds plus links,86 tool processes,132 full artifacts with independent physical identities. No Tensor/Torch execution or inherited native qualification.\\n' >> \"$GITHUB_STEP_SUMMARY\""
t=once(t,old_summary,new_summary)
assert len(re.findall(r'--source-bytes 7169339',t))==3
assert OLD not in t and 'combined2044-complete.tar.xz' not in t
assert re.findall(r'^      - (.+)$',t[t.index('    paths:\n'):t.index('\npermissions:')],re.M)==paths
assert [line.strip().removeprefix('--include ').removesuffix(' \\') for line in t.splitlines()
        if line.strip().startswith('--include ')]==selection
write(REPO/WF,t)
inverse=list(difflib.ndiff(before.splitlines(keepends=True),t.splitlines(keepends=True)))
assert ''.join(difflib.restore(inverse,1))==before and ''.join(difflib.restore(inverse,2))==t
write(ROOT/'workflow-whole-inverse.json',json.dumps(dict(schema='heptatorch.main2296.workflow-whole-inverse.v1',
    before=before,after=t,before_pin=pin(before),after_pin=pin(t),full_ndiff=inverse,
    all53_input_pins=fixed,ordered_archive_selection=selection,branch='codex/hia-native-20261210-closure',
    unchanged_actions_and_resource_controls=True,new_product_stages=None),sort_keys=True,indent=2)+'\n')
readme="""# Fixed-main2296 SavedADleaf60001 formal SOURCE and dual cold builds

This independent entry consumes the exact published main7fbd candidate:
7,169,339 bytes; SHA-256 39cc470e7cbead686035b2f109b0c2ed9a8e246fb94c637ca1039f7ee3041acb.
Its immediate parent is the complete fixed-main7fbd weight-decay2275 aggregate, preserved in
fixed-parent2275.hepta. The old independent60001 candidate and its qualification remain separate.

The formal SOURCE controller calls the original complete Python parser and partitioner. It verifies
all 2,275 original typed signatures, 2,274 byte-identical declaration lines, the exact saved_release
parameter-name/entry-label rebinding, all 2,271 unchanged bodies, four complete replacements and
21 appended bodies. It executes the unchanged product composer against the exact whole parent,
independent Saved source and old registry, then checks all six regenerated files. The first local
authoring SOURCE incorrectly required the saved_release declaration to be byte-identical; that
admission failure is retained. The corrected contract explicitly binds both full declaration lines.

Source prediction is independently frozen against all 42 complete original partition bodies.
Formal inputs are 49 whole files, generated SOURCE records 48, and complete outputs before report
51. Compiler execution and all numerical qualification are false in SOURCE.

The cold controller consumes 45 fixed files plus its own source, both whole HIA endpoints, and the
45 original partition outputs: 93 complete input records. Its archive transport reconstructs the
exact original 5,376,540-byte xz archive from 18 fixed base64 parts, checks the full 213-member
inventory and 70,763,569 payload bytes, and materializes only the original compiler and image16
linker. The external original member manifest is preserved exactly; historical metadata is not
represented as current tool metadata. Decompression is capped before tar parsing. No archived ELF
is extracted or executed.

The unchanged main image16 wrapper preserves the original portable build checks and exact
16-parameter/3-result ABI, 8 MiB stack, 1 MiB source/object limits, 32 MiB input bound and 16 MiB image
bound. Each build uses 42 fresh objects and one fresh link. Its complete build input census is 50,
including the original portable builder, image16 wrapper and lock. The original whole-inverse
42-unit artifact reader is byte-identical to the scope implementation.

The pair controller reopens the actual SOURCE, both independent build directories, every original
process receipt and full stdout/stderr, all input and generated records, and all 132 physical
artifacts in each build. It rejects shared artifact inodes and compares every byte. It reports the
actual ELF only after reading it. The ELF, cold/pair, native20, pure20, official20 and strict comparison
stages have no prefilled qualification. The pair native identity has its original bytes/SHA two-field
schema; future admission must independently read the whole ELF to add its Git identity.

The workflow uses only push on codex/hia-native-20261210-closure, a finite list of 53 source paths,
the fixed checkout/upload actions and unchanged capture supervisor. It does not cancel an active
run. It always preserves both complete outputs and original failure records. ROOT publishes the
workflow; this source package does not dispatch any workflow or move any ref.

Independent output layout: source/, first/, second/, pair.json. Each cold root contains
native/build.json, native/manifest.json, native/runtime.hepta, native/heptatorch,
42 native/*.o bodies and the remaining raw requests, sources, tools and streams. Artifact reader
paths are relative to native/; the full artifact set is exactly 132.

The local source-only result is development evidence. The future GitHub run must generate its own
SOURCE, both cold builds and pair before any new numerical gate can bind the image.
"""
write(REPO/NEW/'README.md',readme)
write(ROOT/'workflow-source-lock.json',json.dumps(fixed,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status='PASS_WORKFLOW_DERIVATION_ONLY',workflow=pin(t),readme=pin(readme),
    fixed_input_count=len(fixed),python_modules=modules,exact_trigger_count=len(paths),
    archive_selection_count=len(selection),future_CI=None),sort_keys=True))

