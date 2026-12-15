#!/usr/bin/env python3
"""Derive portable formal60001 from the unchanged complete formal2115 modules."""
import ast
import difflib
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

BASE=Path(__file__).resolve().parent
REPOSITORY=BASE/'repository'
OLD='tools/ci/typed_saved_original2115_cold_v1'
NEW='tools/ci/typed_saved_adleaf60001_cold_v1'
OLDWORKFLOW='.github/workflows/typed-saved-original2115-source-cold.yml'
WORKFLOW='.github/workflows/typed-saved-adleaf60001-source-cold.yml'
SAVED='tools/current_runtime/typed_saved_adleaf60001_v1'
PARENT='tools/current_runtime/typed_saved_original220_v1/aggregate.hepta'
WIRE_PARENT='tools/current_runtime/typed_saved_adleaf228_v1/aggregate.hepta'
CANDIDATE=SAVED+'/aggregate.hepta'
PROFILE='typed_saved_adleaf60001_v1'
DERIVATIONS=[]
exec(compile((BASE/'generator-helpers.py').read_bytes(),str(BASE/'generator-helpers.py'),'exec'),globals())

def once(text,before,after):
    need(text.count(before)==1,('one exact complete region',before[:100]))
    return text.replace(before,after,1)

def translate(text,numbers=None):
    text=text.replace(OLD,NEW).replace('typed-saved-original2115','typed-saved-adleaf60001').replace('typed_saved_original2115_v1',PROFILE)
    text=text.replace('SavedOriginal2115','SavedADleaf60001').replace('formal2115','formal60001').replace('complete2115','complete2136').replace('new2115','new2136').replace('derived2115','derived2136')
    numbers=numbers or {2115:2136,2083:2111,23137:23371,91728:92811}
    return re.sub(r'(?<![0-9A-Za-z_])('+'|'.join(map(str,numbers))+r')(?![0-9A-Za-z_])',lambda m:str(numbers[int(m.group())]),text)

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:2]==(3,12),'isolated source-only generator')
    review=json.loads((BASE/'parent-formal-review.json').read_bytes());oldfiles={n:r['text'] for n,r in review['files'].items()}
    oldbuild=oldfiles[OLD+'/build.py'];oldconst=literals(oldbuild)
    savedfiles=json.loads((BASE/'registered-source-files.json').read_bytes())
    fixed={n:p for n,p in oldconst['FIXED'].items() if not n.startswith(OLD+'/') and not n.startswith('tools/current_runtime/typed_saved_original220_v1/') and '/upstream/' not in n}
    need(len(fixed)==8,'eight unchanged parser/compiler/process/reader support sources')
    for n,text in savedfiles.items():
        raw=text.encode();need((REPOSITORY/SAVED/n).read_bytes()==raw,('all28 exact source files',n));fixed[SAVED+'/'+n]=pin(raw)
    need(len(savedfiles)==28,'all actual registered source leaves')
    fixed[WIRE_PARENT]=pin((REPOSITORY/WIRE_PARENT).read_bytes())
    for n in ['tools/current_runtime/typed_saved219_v1/upstream/saved_variable.cpp','tools/current_runtime/typed_saved219_v1/upstream/saved_variable.h']:
        fixed[n]=oldconst['FIXED'][n]
    need(len(fixed)==39,'eight supports plus28 source leaves plus228 ancestor plus two upstreams')
    for n,p in fixed.items():need(pin((REPOSITORY/n).read_bytes())==p,('complete frozen input',n))
    parent=(REPOSITORY/PARENT).read_bytes();candidate=(REPOSITORY/CANDIDATE).read_bytes()
    need(pin(parent)==oldconst['CANDIDATE_PIN'],'actual immediate2115 parent')
    parser=module(REPOSITORY/oldconst['FIXED_BASE']/'build_portable.py','saved60001_frozen_source_parser')
    old,new=parser.parse_source(parent),parser.parse_source(candidate)
    need(tuple(old[k] for k in ('functions','blocks','instructions'))==(2115,23137,91728) and tuple(new[k] for k in ('functions','blocks','instructions'))==(2136,23371,92811),'actual fixed parser counts')
    before,after=old['definitions'],new['definitions'];oldorder,neworder=list(before),list(after)
    scope_inv=json.loads(savedfiles['generated-v1/whole-2115-inverse.json']);wire_inv=json.loads(savedfiles['generated-v1/whole-inverse.json'])
    changed=[n for n in oldorder if before[n]!=after.get(n)];added=[r['name'] for r in scope_inv['added']]
    need(len(changed)==4 and set(changed)=={'saved_release','optimizer_audit','so_audit_records','command'} and len(added)==21,'exact four wrappers and21 additions')
    need(neworder==[c for n in oldorder for c in (added+[n] if n=='command' else [n])],'full old order plus new helpers')
    need(all(before[n].split(b'\n',1)[0]==after[n].split(b'\n',1)[0] and old['signatures'][n]==new['signatures'][n] for n in oldorder),'every original complete declaration and ABI')
    header=parent[:parent.index(b'fn ')];need(header==candidate[:candidate.index(b'fn ')],'same header')
    unchanged=[dict(name=n,**pin(before[n])) for n in oldorder if n not in changed]
    source_report=json.loads((BASE/'old228-source-report.json').read_bytes())
    protected=[dict(name=n,**p) for n,p in source_report['protected_function_pins'].items()]
    need(len(unchanged)==2111 and len(protected)==126 and all(r['name'] not in changed and before[r['name']]==after[r['name']] and pin(after[r['name']])=={k:r[k] for k in ('bytes','sha256','git_blob_sha1')} for r in protected),'all2111 and126 protected full bodies')
    sourceformat=dict(source_report['protocol']);sourceformat['wire']=60001;sourceformat['magic']='3544385916372079688'
    inverse=dict(schema='heptatorch.typed-saved-adleaf60001.complete-immediate-parent-inverse.v1',parent=pin(parent),candidate=pin(candidate),header=header.decode(),original_order=oldorder,candidate_order=neworder,replacements=[dict(name=n,before=before[n].decode(),after=after[n].decode()) for n in changed],additions=[dict(name=n,body=after[n].decode()) for n in added],unchanged_full_functions=unchanged,scope_inverse=fixed[SAVED+'/generated-v1/whole-2115-inverse.json'])
    contract=dict(schema='heptatorch.typed-saved-adleaf60001.source-contract.v1',parent=pin(parent),candidate=pin(candidate),parent_functions=2115,functions=2136,blocks=23371,instructions=92811,changes=4,added_functions=21,unchanged_functions=2111,changed_function_names=changed,added_function_names=added,wire=60001,functions_full_identity={n:pin(after[n]) for n in changed+added},protected=protected,published_scope_inverse=fixed[SAVED+'/generated-v1/whole-2115-inverse.json'],source_format=sourceformat,exact_header_rebindings={},registered_main='fa111912acc9165225b956e16284feefad056a53',actual={k:None for k in ('formal_SOURCE','first_cold','second_cold','pair','ELF','native20','pure20','raw_reference20','comparison')},old228_qualification_transferred=False,old_local60001_cold_qualification_transferred=False,current_main_numeric_qualification=False,future_main_requires_new_check=True)
    own={NEW+'/whole-inverse.json':jbytes(inverse),NEW+'/source-contract.json':jbytes(contract)}
    partout=BASE/'prediction-partition-v1';manifest=json.loads((partout/'manifest.json').read_bytes());partition=json.loads((partout/'partition.json').read_bytes())
    need(len(manifest['units'])==partition['units_planned']==39 and manifest['name']==PROFILE,'actual own39 Python partition')
    prediction=dict(schema='heptatorch.typed-saved-adleaf60001.frozen-source-partition.v1',source=pin(candidate),manifest=manifest,units=[dict(name=r['name'],**pin((partout/r['path']).read_bytes())) for r in manifest['units']],origin='complete fixed original Python parser and partition; source only',candidate_executed=False,compiler_executed=False)
    own[NEW+'/expected-partition.json']=jbytes(prediction)
    own[NEW+'/artifacts39.py']=translate(oldfiles[OLD+'/artifacts39.py']).encode()
    for n,raw in own.items():write(REPOSITORY/n,raw);fixed[n]=pin(raw)
    need(len(fixed)==43,'43 exact complete build inputs')
    build=translate(oldbuild)
    policy=(BASE/'verify-source-template.py').read_text()
    build=once(build,block(build,'verify_source'),policy)
    for obsolete in ['PUBLISHED_DERIVATION_ORDER']:
        build=delete_assign(build,obsolete)
    for key,value in dict(PARENT=PARENT,PARENT_PIN=pin(parent),CANDIDATE=CANDIDATE,CANDIDATE_PIN=pin(candidate),CHANGED=changed,PUBLISHED_REPLACEMENT_ORDER=[r['name'] for r in scope_inv['replaced']],HEADER_REBINDING={},SOURCE_CONTRACT=NEW+'/source-contract.json',SOURCE_INVERSE=NEW+'/whole-inverse.json',PARTITION_PREDICTION=NEW+'/expected-partition.json',SAVED_INVERSE=SAVED+'/generated-v1/whole-2115-inverse.json',SAVED_FORMAT=sourceformat,FIXED=fixed,PROFILE=PROFILE,ARTIFACT_READER=NEW+'/artifacts39.py').items():build=assign(build,key,value)
    doc=ast.get_docstring(ast.parse(build),clean=False)
    build=once(build,doc,'Portable independent wire60001 F32 AD-leaf Saved SOURCE and cold build.\n\nAll2111 other2115 bodies and126 protected numerical bodies remain byte-exact.\nFour wrappers and21 helpers change; all2115 complete declaration lines remain.\nThe fixed fa1119 registry is checked; later main heads require a new census.')
    own[NEW+'/build.py']=build.encode();write(REPOSITORY/NEW/'build.py',build.encode())
    source=translate(oldfiles[OLD+'/source.py']);source=assign(source,'BUILD_PIN',pin(build.encode()))
    own[NEW+'/source.py']=source.encode();write(REPOSITORY/NEW/'source.py',source.encode())
    pair=translate(oldfiles[OLD+'/pair.py']);pair=assign(pair,'BUILD_PIN',pin(build.encode()));pair=assign(pair,'SOURCE_PIN',pin(source.encode()))
    pair=once(pair,"len(source_input_paths) == 28, 'all28 explicit formal SOURCE inputs'","len(source_input_paths) == 47, 'all47 explicit formal SOURCE inputs'")
    pair=once(pair,"len(input_paths) == 70, 'all70 independently enumerated build inputs'","len(input_paths) == 89, 'all89 independently enumerated build inputs'")
    own[NEW+'/pair.py']=pair.encode();write(REPOSITORY/NEW/'pair.py',pair.encode())
    expected={**fixed,NEW+'/build.py':pin(build.encode()),NEW+'/source.py':pin(source.encode()),NEW+'/pair.py':pin(pair.encode()),PARENT:pin(parent),CANDIDATE:pin(candidate),**literals(pair)['CI_SUPPORT'],oldconst['ARCHIVE']:oldconst['ARCHIVE_PIN']}
    need(len(expected)==52,'all52 workflow source and archive dependencies')
    wf=translate(oldfiles[OLDWORKFLOW])
    st=wf.index('    paths:\n');en=wf.index('\npermissions:',st)
    wf=wf[:st]+'    paths:\n'+''.join('      - '+n+'\n' for n in [WORKFLOW,*sorted(expected)])+wf[en:]
    st=wf.index('          expected = ');en=wf.index('\n',st)
    wf=wf[:st]+'          expected = '+json.dumps({n:[p['bytes'],p['sha256']] for n,p in expected.items()},separators=(',',':'))+wf[en:]
    python_count=sum(n.endswith('.py') for n in expected)
    wf=once(wf,'len(result) == 33 and modules == 13','len(result) == 52 and modules == '+str(python_count))
    wf=wf.replace('"$GITHUB_WORKSPACE/'+PARENT+'"','"$GITHUB_WORKSPACE/'+CANDIDATE+'"')
    wf=wf.replace('--source-sha256 "'+oldconst['CANDIDATE_PIN']['sha256']+'"','--source-sha256 "'+pin(candidate)['sha256']+'"').replace('--source-bytes 6683011','--source-bytes 6749142')
    marker='      - name: Formal original parser and complete39-unit SOURCE\n        run: |\n'
    wf=once(wf,marker,marker+'          mkdir -p "$RUNNER_TEMP/typed-saved-adleaf60001-source-cold-ci"\n')
    st=wf.index('            --include workspace/.github/workflows/');en=wf.index('\n\n      - name: Upload complete raw evidence',st)
    paths=[WORKFLOW,*expected]
    wf=wf[:st]+''.join('            --include workspace/'+n+(' \\\n' if i+1<len(paths) else '\n') for i,n in enumerate(paths))+wf[en:]
    st=wf.index("          printf 'Scope:")
    wf=wf[:st]+"          printf 'Scope: independent wire60001 F32 requires-grad non-view leaf Saved; frozen2115 parent; four complete wrappers,21 new helpers,2111 unchanged bodies,126 protected bodies and2115 exact declarations. Fixed fa1119 registry; later main requires a new census. Original Python partition39; two fresh39-object builds and links,123 full artifacts with independent physical identities. No Tensor/Torch execution or inherited native qualification.\\n' >> \"$GITHUB_STEP_SUMMARY\"\n"
    need('--path ' not in wf and '--root "runner-temp=$RUNNER_TEMP" --root "workspace=$GITHUB_WORKSPACE"' in wf,'real original archiver root/include interface')
    own[WORKFLOW]=wf.encode();write(REPOSITORY/WORKFLOW,wf.encode())
    readme='''# Saved F32 AD-leaf wire60001: formal SOURCE and two complete cold builds

The immutable candidate contains2136 functions. Its immediate2115 parent has four complete wrappers replaced and21 helpers inserted before command; all2111 other bodies, all2115 complete declarations and126 protected numerical/Saved/Owner bodies remain byte-identical. The original228-to60001 full25-function wire/namespace inverse is separately regenerated. The complete fixed fa1119 source census and supplemental registry admit60001 alone. Later concurrent main commits have not been merged or qualified and require a new complete census at integration time.

The SOURCE stage executes the frozen original Python parser and partitioner:2136 functions,23371 blocks,92811 instructions,37 core plus two support units. Its47 complete inputs produce45 generated files, three supervised-process records and a report. It does not invoke the compiler, linker, candidate or Torch.

Each cold stage binds89 original inputs and seven generated tool/source files. It checks all3545 archive members before recovering fixed compiler/linker bytes; creates39 fresh objects and one link; and uses the unchanged portable builder with45 inputs. The pair reader verifies all123 complete artifacts, separate build/manifest metadata, four complete binds, original streams, exact nanosecond metadata and independent inodes. No prior object/ELF is reused. The original32MiB link input,8MiB image,16 parameters,3 results,900s process limits,1536MiB address space,64MiB individual file and512MiB available-capacity gates remain unchanged.

Contract actual slots for formal SOURCE, both cold builds, pair, ELF,native20,pure20,official20 and comparison remain null. The previously completed local60001 run is independent evidence and is never backfilled into this future CI. Wire228 is retired for this extension because current main owns it. No legacy alias is created. The main16MiB image does not authorize this candidate's unchanged8MiB gate.

The52 workflow dependencies are whole-byte pinned, including the fixed main census and full source composer. Trigger paths are exactly those inputs plus this workflow, on the actual closure branch. The output parent is created explicitly; each stage's output remains fresh. Evidence uses the real --root/--include archive interface, retains original failures and every selected file, and requires a finalized artifact ID/digest. Upload alone has a single bounded retry; no SOURCE/build/product retry is added.

Identity stages are acyclic: frozen HIA/registration/ancestors -> contract/inverse/partition/reader -> build helper -> SOURCE -> pair -> workflow. The immutable contract has no own hash or future result. Actual receipts are external. The subsequent same-run native20/pure20/official20 strict comparison is separate code and must bind this run's complete pair before creating ELF bindings. Python builds and independently observes; the product remains HIA.
'''
    own[NEW+'/README.md']=readme.encode();write(REPOSITORY/NEW/'README.md',readme.encode())
    for n,raw in own.items():
        parent_name=OLDWORKFLOW if n==WORKFLOW else OLD+'/'+Path(n).name
        complete_inverse(n,oldfiles[parent_name],raw.decode())
    immutable={}
    for name in ('build.py','source.py','pair.py'):
        a=oldfiles[OLD+'/'+name];b=own[NEW+'/'+name].decode()
        af={n.name:block(a,n.name) for n in ast.parse(a).body if isinstance(n,ast.FunctionDef)}
        bf={n.name:block(b,n.name) for n in ast.parse(b).body if isinstance(n,ast.FunctionDef)}
        immutable[name]=[n for n in af if n in bf and af[n]==bf[n]]
    need([len(immutable[n]) for n in ('build.py','source.py','pair.py')]==[11,9,9],'original non-domain helpers all remain whole-byte identical')
    for n,raw in own.items():
        if n.endswith('.py'):ast.parse(raw,filename=n)
    write(BASE/'complete-module-inverse.json',jbytes(dict(schema='heptatorch.saved60001.formal-whole-inverse.v1',derivations=DERIVATIONS,unchanged_helpers=immutable)),0o600)
    write(BASE/'production-manifest.json',jbytes({n:pin(raw) for n,raw in own.items()}),0o600)
    write(BASE/'workflow-inputs.json',jbytes(expected),0o600)
    summary=dict(status='PASS_SOURCE_GENERATION_ONLY',production_files={n:pin(raw) for n,raw in own.items()},workflow_input_count=len(expected),Python_modules=python_count,changed=changed,added=added,protected=len(protected),objects=39,artifacts=123,unchanged_helpers=immutable,actual_ELF=None)
    write(BASE/'generation-result.json',jbytes(summary),0o600)
    print(json.dumps(summary,sort_keys=True))

if __name__=='__main__':main()
