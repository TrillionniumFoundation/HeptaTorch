#!/usr/bin/env python3
"""Source-only derivation of formal2115 from the complete frozen formal2090 modules."""
import ast
import difflib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys

BASE = Path(__file__).resolve().parent
OLD = 'tools/ci/typed_saved2090_cold_v1'
NEW = 'tools/ci/typed_saved_original2115_cold_v1'
OLDWORKFLOW = '.github/workflows/typed-saved2090-source-cold.yml'
WORKFLOW = '.github/workflows/typed-saved-original2115-source-cold.yml'
SAVED = 'tools/current_runtime/typed_saved_original220_v1'
PARENT = 'tools/current_runtime/typed_saved219_v1/aggregate.hepta'
CANDIDATE = SAVED + '/aggregate.hepta'
PROFILE = 'typed_saved_original2115_v1'
REPOSITORY = BASE / 'repository'
DERIVATIONS = []

exec(compile((BASE / 'generator-helpers.py').read_bytes(), str(BASE / 'generator-helpers.py'), 'exec'), globals())

def translate(text, numbers):
    text = text.replace(OLD, NEW).replace('typed-saved2090', 'typed-saved-original2115')
    text = text.replace('typed_saved2090_v1', PROFILE)
    text = text.replace('artifacts38.py', 'artifacts39.py')
    # Simultaneous integer/literal substitution: never cascade38->39->40.
    text = re.sub(r'(?<![0-9A-Za-z_])(' + '|'.join(map(str,numbers)) + r')(?![0-9A-Za-z_])',
                  lambda m: str(numbers[int(m.group())]), text)
    for old,new in [('all120','all123'),('original120','original123'),('actual120','actual123'),
                    ('full38','full39'),('all38','all39'),('actual38','actual39'),('frozen38','frozen39'),
                    ('own38','own39'),('complete38','complete39'),('complete2090','complete2115'),
                    ('derived2090','derived2115'),('new2090','new2115'),('formal2090','formal2115'),
                    ('Saved2090','SavedOriginal2115')]:
        text = text.replace(old,new)
    return text

def replace_once(text, before, after):
    need(text.count(before)==1, ('one full exact source region', before[:100]))
    return text.replace(before,after,1)

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2]==(3,12), 'isolated CPython3.12 source-only derivation')
    bundle=json.loads((BASE/'frozen-inputs.json').read_bytes())
    oldfiles=bundle['formal_parent']; oldbuild=oldfiles[OLD+'/build.py']; oldconst=literals(oldbuild)
    fixed={n:p for n,p in oldconst['FIXED'].items()
           if not n.startswith(OLD+'/') and not n.startswith('tools/current_runtime/typed_saved219_v1/')}
    need(len(fixed)==8,'eight unchanged complete compiler/parser/process/reader support inputs')
    for n,row in bundle['saved_original_sources'].items():
        body=row['text'].encode(); need(pin(body)=={k:row[k] for k in ('bytes','sha256','git_blob_sha1')},('full source220',n))
        need((REPOSITORY/SAVED/n).read_bytes()==body,('restored exact220 source',n));fixed[SAVED+'/'+n]=pin(body)
    for n in ['upstream/saved_variable.cpp','upstream/saved_variable.h']:
        row=bundle['upstream_sources'][n]; body=row['text'].encode(); path='tools/current_runtime/typed_saved219_v1/'+n
        need(pin(body)=={k:row[k] for k in ('bytes','sha256','git_blob_sha1')} and (REPOSITORY/path).read_bytes()==body,('locked upstream',n));fixed[path]=pin(body)
    need(len(fixed)==20,'eight support, ten published220 sources, two pinned upstream files')
    for n,p in fixed.items():need(pin((REPOSITORY/n).read_bytes())==p,('complete source input',n))
    parent=(REPOSITORY/PARENT).read_bytes();candidate=(REPOSITORY/CANDIDATE).read_bytes()
    need(pin(parent)==oldconst['CANDIDATE_PIN'],'the exact full frozen2090 immediate parent')
    source_report=json.loads(bundle['saved_original_sources']['source-report.json']['text'])
    scope_inv=json.loads(bundle['saved_original_sources']['whole-inverse.json']['text'])
    need(pin(candidate)==source_report['candidate'] and pin(parent)==source_report['parent'],'full published220 candidate/parent')
    parser=module(REPOSITORY/oldconst['FIXED_BASE']/'build_portable.py','formal2115_fixed_original_parser')
    old,new=parser.parse_source(parent),parser.parse_source(candidate)
    need(tuple(old[k] for k in ('functions','blocks','instructions'))==(2090,22845,90104)
         and tuple(new[k] for k in ('functions','blocks','instructions'))==(2115,23137,91728),'actual original full parser counts')
    before,after=old['definitions'],new['definitions'];oldorder,neworder=list(before),list(after)
    changed=[n for n in oldorder if before[n]!=after.get(n)];added=[r['name'] for r in scope_inv['added']]
    need(set(changed)==set(source_report['changed']) and len(changed)==7 and added==source_report['added'] and len(added)==25,
         'all seven changed and25 added complete body names')
    need(neworder==[c for n in oldorder for c in (added+[n] if n=='command' else [n])], 'all25 before command; old physical order exact')
    header=parent[:parent.index(b'fn ')];need(header==candidate[:candidate.index(b'fn ')],'same full source header')
    unchanged=[dict(name=n,**pin(before[n])) for n in oldorder if n not in changed]
    protected=[dict(name=n,**p) for n,p in source_report['protected_function_pins'].items()]
    need(len(unchanged)==2083 and all(r['name'] not in changed and before[r['name']]==after[r['name']] and pin(after[r['name']])=={k:r[k] for k in ('bytes','sha256','git_blob_sha1')} for r in protected),'all2083 and explicit219/AD numerical protected full bodies')
    sourceformat=source_report['protocol']
    inv=dict(schema='heptatorch.typed-saved-original2115.complete-immediate-parent-inverse.v1',parent=pin(parent),candidate=pin(candidate),
        header=header.decode(),original_order=oldorder,candidate_order=neworder,
        replacements=[dict(name=n,before=before[n].decode(),after=after[n].decode()) for n in changed],
        additions=[dict(name=n,body=after[n].decode()) for n in added],unchanged_full_functions=unchanged,scope_inverse=fixed[SAVED+'/whole-inverse.json'])
    contract=dict(schema='heptatorch.typed-saved-original2115.source-contract.v1',parent=pin(parent),candidate=pin(candidate),parent_functions=2090,
        functions=2115,blocks=23137,instructions=91728,changes=7,added_functions=25,unchanged_functions=2083,
        changed_function_names=changed,added_function_names=added,wire=220,
        functions_full_identity={n:pin(after[n]) for n in changed+added},protected=protected,
        published_scope_inverse=fixed[SAVED+'/whole-inverse.json'],source_format=sourceformat,
        published_derivation_names=[r['name'] for r in scope_inv['full_derivations']],
        actual={k:None for k in ('formal_SOURCE','first_cold','second_cold','pair','ELF','native16','pure16','raw_reference16','comparison')},
        old219_detached36_qualification_transferred=False,old_local2115_cold_qualification_transferred=False)
    own={NEW+'/whole-inverse.json':jbytes(inv),NEW+'/source-contract.json':jbytes(contract)}
    partout=BASE/'original-python-partition'
    command=[sys.executable,'-I','-S','-B',str(REPOSITORY/oldconst['FIXED_BASE']/'partition_portable.py'),
        '--runtime',str(REPOSITORY/CANDIDATE),'--rng',str(REPOSITORY/oldconst['FIXED_BASE']/'rng03.hepta'),
        '--owners',str(REPOSITORY/oldconst['FIXED_BASE']/'owners.hepta'),'--name',PROFILE,'--prefix',PROFILE,'--output',str(partout)]
    result=subprocess.run(command,cwd=REPOSITORY,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60,check=False)
    write(BASE/'partition.stdout',result.stdout,0o600);write(BASE/'partition.stderr',result.stderr,0o600)
    receipt=dict(argv=command,exit_code=result.returncode,stdout=pin(result.stdout),stderr=pin(result.stderr),stdout_EOF=True,stderr_EOF=True,compiler_executed=False,candidate_executed=False)
    write(BASE/'partition-receipt.json',jbytes(receipt),0o600);need(result.returncode==0,'fresh actual fixed Python partition source-only')
    manifest=json.loads((partout/'manifest.json').read_bytes());partition=json.loads((partout/'partition.json').read_bytes())
    need(len(manifest['units'])==39 and partition['units_planned']==39 and manifest['name']==PROFILE,'own39 full source units')
    need(manifest==json.loads(bundle['saved_original_sources']['formal-manifest.json']['text']),'all previously published source-unit identities reproduced without borrowing native qualification')
    prediction=dict(schema='heptatorch.typed-saved-original2115.frozen-source-partition.v1',source=pin(candidate),manifest=manifest,
        units=[dict(name=r['name'],**pin((partout/r['path']).read_bytes())) for r in manifest['units']],
        origin='fixed original Python parser and partition; source generation only',candidate_executed=False,compiler_executed=False)
    own[NEW+'/expected-partition.json']=jbytes(prediction)
    reader=translate(oldfiles[OLD+'/artifacts38.py'],{2090:2115,38:39,39:40,120:123})
    # The original reader remains36; only current core count and range become37.
    reader=reader.replace("b'range(36)'", "b'range(37)'")
    reader=reader.replace('current_core_units=36','current_core_units=37').replace('_38_units','_39_units').replace('declared38unit','declared39unit')
    own[NEW+'/artifacts39.py']=reader.encode()
    for n,b in own.items():write(REPOSITORY/n,b);fixed[n]=pin(b)
    need(len(fixed)==24,'complete24 explicitly frozen build inputs')
    build=translate(oldbuild,{2077:2090,2090:2115,2075:2083,22721:22845,89254:90104,22845:23137,90104:91728,38:39,39:40,36:37,120:123,44:45})
    # Replace whole source policy region from the frozen parent, preserving all general checks.
    policy=block(build,'verify_source')
    policy=policy.replace("contract['changes'] == 2", "contract['changes'] == 7").replace("contract['added_functions'] == 13", "contract['added_functions'] == 25")
    policy=policy.replace("contract['wire'] == 219", "contract['wire'] == 220")
    policy=policy.replace('len(set(declared)) == 2','len(set(declared)) == 7').replace('len(set(added)) == 13','len(set(added)) == 25')
    policy=policy.replace('two exact replacements and thirteen helpers','seven exact replacements and twenty-five helpers').replace('all fifteen complete','all thirty-two complete')
    start=policy.index("    need(scope_inverse['parent']")
    end=policy.index("    need(contract['source_format']",start)
    region="""    need(scope_inverse['parent'] == PARENT_PIN and scope_inverse['candidate'] == CANDIDATE_PIN
         and scope_inverse['original_order'] == old_order
         and [row['name'] for row in scope_inverse['replaced']] == PUBLISHED_REPLACEMENT_ORDER
         and set(PUBLISHED_REPLACEMENT_ORDER) == set(CHANGED)
         and [row['name'] for row in scope_inverse['added']] == added,
         'complete published220 parent/inverse and all seven replacements and25 additions')
    for row in scope_inverse['replaced']:
        need(row['before'].encode() == before[row['name']]
             and row['after'].encode() == after[row['name']], 'published complete replacement bodies')
    for row in scope_inverse['added']:
        need(row['body'].encode() == after[row['name']], 'published complete added bodies')
    derivations = scope_inverse['full_derivations']
    need([row['name'] for row in derivations] == PUBLISHED_DERIVATION_ORDER
         and contract['published_derivation_names'] == PUBLISHED_DERIVATION_ORDER,
         'all18 original full-function derivations and declaration order')
    retained_functions = []
    for row in derivations:
        name = row['name']
        original_name = row['parent'] if row['kind'] == 'new-derived-function' else name
        need(row['before'].encode() == before[original_name]
             and row['after'].encode() == after[name], ('published complete parent/child function', name))
        if row['kind'] == 'replace-function-with-delegate':
            retained_name = row['retained_as']
            retained = row['retained_body'].encode()
            need(retained_name in added and retained == after[retained_name]
                 and retained.replace(('fn ' + retained_name + '(').encode(),
                                      ('fn ' + name + '(').encode(), 1) == before[name],
                 ('complete original function preserved under explicit delegate name', name))
            retained_functions.append(dict(name=name, retained_as=retained_name, body=pin(retained)))
    need(len(retained_functions) == 5 and retained_functions[-1]['name'] == 'command',
         'five complete original delegating bodies including prior command are preserved')
"""
    policy=policy[:start]+region+policy[end:]
    header_change = {'saved_release': {
        'before': 'fn saved_release(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)',
        'after': 'fn saved_release(s:mutbuf,handle:u64) -> (u64) effects(read,write,trap) entry(start)',
        'parameters': ['mutbuf','u64'], 'results': ['u64'], 'effects': ['read','write','trap'],
        'retained_as': 'typed_saved220_previous_release'}}
    old_condition="and before[name].split(b'\\n', 1)[0] == after[name].split(b'\\n', 1)[0],"
    assert policy.count(old_condition)==1
    policy=policy.replace(old_condition,"and old['signatures'][name] == new['signatures'][name],",1)
    old_loop="""    for name in old_order:
        need(before[name].split(b'\\n', 1)[0] == after[name].split(b'\\n', 1)[0],
             ('every original public signature preserved', name))
        if name not in changed:
"""
    new_loop="""    actual_header_changes = {}
    for name in old_order:
        need(old['signatures'][name] == new['signatures'][name],
             ('original parameter type/order, result and effect ABI preserved', name))
        old_header, new_header = [body.split(b'\\n', 1)[0] for body in (before[name], after[name])]
        if name == 'saved_release':
            exact = HEADER_REBINDING[name]
            need(old_header.decode() == exact['before'] and new_header.decode() == exact['after']
                 and old['signatures'][name] == (tuple(x.encode() for x in exact['parameters']),
                     tuple(x.encode() for x in exact['results']), tuple(sorted(x.encode() for x in exact['effects']))),
                 'single exact saved_release local parameter/entry-label rebinding; ABI remains original')
            actual_header_changes[name] = exact
        else:
            need(old_header == new_header, ('all2089 other complete original declaration lines unchanged', name))
        if name not in changed:
"""
    assert policy.count(old_loop)==1
    policy=policy.replace(old_loop,new_loop,1)
    policy=policy.replace('all_original_signatures_preserved=2090, complete_parent_inverse=True,',
        'all_original_signatures_preserved=2090, unchanged_original_declaration_lines=2089,\n        exact_header_rebindings=actual_header_changes, complete_parent_inverse=True,')
    # This late contract update is explicit and acyclic; source-policy fixes its full identity.
    contract['exact_header_rebindings']=header_change
    own[NEW+'/source-contract.json']=jbytes(contract)
    contract_path=REPOSITORY/NEW/'source-contract.json'
    need(contract_path.read_bytes()==jbytes({k:v for k,v in contract.items() if k!='exact_header_rebindings'}),
         'only generated draft contract gains the one declared header exception')
    contract_path.write_bytes(own[NEW+'/source-contract.json'])
    fixed[NEW+'/source-contract.json']=pin(own[NEW+'/source-contract.json'])
    policy=policy.replace("and contract['wire'] == 220", "and contract['wire'] == 220\n         and contract['exact_header_rebindings'] == HEADER_REBINDING")

    policy=policy.replace('exact frozen Saved wire219 source protocol','exact frozen SavedOriginal wire220 source protocol')
    policy=policy.replace('published_four_full_derivations=True','published_full_derivations=18, retained_original_functions=retained_functions')
    build=replace_once(build,block(build,'verify_source'),policy)
    build=replace_once(build,"SOURCE_CONTRACT = "+repr(NEW+'/source-contract.json')+'\n',"HEADER_REBINDING = "+repr(header_change)+'\nSOURCE_CONTRACT = '+repr(NEW+'/source-contract.json')+'\n')
    newdoc='Complete immediate2090-to-SavedOriginal2115 SOURCE and pinned-toolchain cold build.\n\nSeven complete old bodies change and25 helpers are inserted; all2083 others remain\nbyte-exact. Only the original-noAD-root wire220 domain is added. ELF is actual-only.'
    olddoc=ast.get_docstring(ast.parse(build),clean=False);build=replace_once(build,olddoc,newdoc)
    for key,value in dict(PARENT=PARENT,PARENT_PIN=pin(parent),CANDIDATE=CANDIDATE,CANDIDATE_PIN=pin(candidate),CHANGED=changed,
        SOURCE_CONTRACT=NEW+'/source-contract.json',SOURCE_INVERSE=NEW+'/whole-inverse.json',PARTITION_PREDICTION=NEW+'/expected-partition.json',
        SAVED_INVERSE=SAVED+'/whole-inverse.json',SAVED_FORMAT=sourceformat,FIXED=fixed,PROFILE=PROFILE,ARTIFACT_READER=NEW+'/artifacts39.py').items():build=assign(build,key,value)
    build=replace_once(build,"CHANGED = "+repr(changed)+'\n',"CHANGED = "+repr(changed)+'\nPUBLISHED_REPLACEMENT_ORDER = '+repr([r['name'] for r in scope_inv['replaced']])+'\nPUBLISHED_DERIVATION_ORDER = '+repr([r['name'] for r in scope_inv['full_derivations']])+'\n')
    own[NEW+'/build.py']=build.encode();write(REPOSITORY/NEW/'build.py',build.encode())
    numbers={2090:2115,2075:2083,22845:23137,90104:91728,38:39,36:37,120:123,41:42,44:45}
    source=translate(oldfiles[OLD+'/source.py'],numbers);source=assign(source,'BUILD_PIN',pin(build.encode()))
    own[NEW+'/source.py']=source.encode();write(REPOSITORY/NEW/'source.py',source.encode())
    pair=translate(oldfiles[OLD+'/pair.py'],{**numbers,39:40,25:28,47:48,66:70,78:80})
    pair=assign(pair,'BUILD_PIN',pin(build.encode()));pair=assign(pair,'SOURCE_PIN',pin(source.encode()))
    pair=pair.replace('all25','all28').replace('all44','all45').replace('all47','all48').replace('all66','all70')
    own[NEW+'/pair.py']=pair.encode();write(REPOSITORY/NEW/'pair.py',pair.encode())
    ci=literals(pair)['CI_SUPPORT']
    expected={**fixed,NEW+'/build.py':pin(build.encode()),NEW+'/source.py':pin(source.encode()),NEW+'/pair.py':pin(pair.encode()),
              PARENT:pin(parent),CANDIDATE:pin(candidate),**ci,oldconst['ARCHIVE']:oldconst['ARCHIVE_PIN']}
    need(len(expected)==33,'all33 complete workflow input files')
    wf=translate(oldfiles[OLDWORKFLOW],{2090:2115,2077:2090,2075:2083,38:39,36:37,120:123})
    wf=wf.replace('typed-saved2090-source-cold','typed-saved-original2115-source-cold')
    start=wf.index('    paths:\n');end=wf.index('\npermissions:',start)
    wf=wf[:start]+'    paths:\n'+''.join('      - '+n+'\n' for n in [WORKFLOW,*sorted(expected)])+wf[end:]
    st=wf.index('          expected = ');en=wf.index('\n',st)
    wf=wf[:st]+'          expected = '+json.dumps({n:[p['bytes'],p['sha256']] for n,p in expected.items()},separators=(',',':'))+wf[en:]
    wf=wf.replace('len(result) == 30','len(result) == 33')
    wf=wf.replace('"$GITHUB_WORKSPACE/tools/current_runtime/typed_saved219_v1/aggregate.hepta"','"$GITHUB_WORKSPACE/'+CANDIDATE+'"')
    wf=wf.replace('--source-sha256 "'+oldconst['CANDIDATE_PIN']['sha256']+'"','--source-sha256 "'+pin(candidate)['sha256']+'"').replace('--source-bytes 6586178','--source-bytes 6683011')
    st=wf.index('            --include workspace/.github/workflows/');en=wf.index('\n\n      - name: Upload complete raw evidence',st)
    paths=[WORKFLOW,*expected]
    wf=wf[:st]+''.join('            --include workspace/'+n+(' \\\n' if i+1<len(paths) else '\n') for i,n in enumerate(paths))+wf[en:]
    wf=wf.replace('First38','First39').replace('Second38','Second39')
    st=wf.index("          printf 'Scope:");wf=wf[:st]+"          printf 'Scope: complete frozen2090-to-SavedOriginal2115 SOURCE with seven whole replacements,25 inserted helpers and2083 unchanged original bodies. All2090 original signatures and five complete delegated bodies remain. The original parser generates39 units. Two new39-object builds and two links must compare all123 artifacts byte-for-byte with independent physical identities. No candidate, Torch or numerical qualification is claimed. Wire219 detached36 and wire220 original-noAD-root remain separate.\\n' >> \"$GITHUB_STEP_SUMMARY\"\n"
    own[WORKFLOW]=wf.encode();write(REPOSITORY/WORKFLOW,wf.encode())
    readme='''# SavedOriginal2115 formal SOURCE and two complete cold builds

This independent entry binds the published2115 source, its exact2090 parent and the complete seven-replacement/25-addition inverse. All2083 other full bodies and all2090 original function signatures remain exact. The published18 whole-function derivations, five retained delegate bodies and73 explicitly protected219/AD numerical bodies are checked in addition to the complete source population.

The source stage executes the original frozen Python parser and partitioner. It checks2115 functions,23137 blocks,91728 instructions,37 core units plus two support units. Its28 full source inputs produce45 generated files, three original supervised-process files and the final report (49 total). No compiler, linker, Tensor or Torch runs in this stage.

Each cold stage rereads70 complete inputs and seven generated tool/source/evidence files, recovers the two fixed tools from all3545 original archive members, and creates39 new objects plus one link. The portable builder independently binds45 inputs. No old object or ELF is reused. The full123 artifact population is39 triples plus runtime, link request, ELF, link stderr and two complete tool copies. build.json and manifest.json are bound separately. The pair stage replays SOURCE plus both builds and uses the original reader predicates for all123 bytes, independent inodes, complete streams, exact nanosecond metadata, stack limits and actual execution receipts.

Resource limits stay unchanged:1536MiB address space,900s per process,64MiB per file,512MiB free-capacity minimum,8MiB image,16 parameters,3 results,32MiB link input. Parent archive,compiler,linker,parser,partitioner,supervisor,stack inspector and original artifact-reader bytes stay unchanged.

Every future actual slot is null in the immutable source contract. Actual SOURCE, each cold result, pair, ELF,native16,pure16,raw reference16 and comparison must be independently bound in later evidence. The old local2115 cold result is an ancestor only. This workflow never executes the candidate or Torch and never obtains native numerical qualification.

Wire219 is the explicit detached-unpack contract, including its original36 recipes. Wire220 is the bounded original-noAD-root contract: Saved privately retains the original Tensor node/UID; public unpack acquires that same Tensor or republishes its public handle. Actual autograd restoration is excluded. The original16 recipes and raw official16 observer are separate downstream artifacts and are not replaced by detached219 results.

Identity stages have no self-hash cycle: published HIA/inverse and frozen parser produce the source contract/own inverse/partition; those bind the build helper and artifact reader; source binds build; pair binds source/build; workflow binds all33 complete inputs. Receipts are external, never backfilled into frozen source. The workflow self path plus all33 exact dependencies trigger it on the actual closure branch. Every original output, failure record, stream and complete source is archived; finalized artifact ID and digest remain required.
'''
    own[NEW+'/README.md']=readme.encode();write(REPOSITORY/NEW/'README.md',readme.encode())
    for newname,raw in own.items():
        oldname=OLDWORKFLOW if newname==WORKFLOW else OLD+'/'+Path(newname).name.replace('artifacts39.py','artifacts38.py')
        complete_inverse(newname,oldfiles[oldname],raw.decode())
    immutable_helpers={}
    for name in ['build.py','source.py','pair.py']:
        a=oldfiles[OLD+'/'+name];b=own[NEW+'/'+name].decode();oldfunc={n.name:block(a,n.name) for n in ast.parse(a).body if isinstance(n,ast.FunctionDef)};newfunc={n.name:block(b,n.name) for n in ast.parse(b).body if isinstance(n,ast.FunctionDef)}
        immutable_helpers[name]=[n for n in oldfunc if oldfunc[n]==newfunc[n]]
    need(len(immutable_helpers['build.py'])==11 and len(immutable_helpers['source.py'])==9 and len(immutable_helpers['pair.py'])==9,'all original non-domain helpers byte-exact')
    write(BASE/'complete-module-inverse.json',jbytes(dict(schema='heptatorch.saved-original2115.formal-modules-whole-inverse.v1',derivations=DERIVATIONS,unchanged_helpers=immutable_helpers)),0o600)
    manifest0={n:pin(b) for n,b in own.items()};write(BASE/'production-manifest.json',jbytes(manifest0),0o600)
    write(BASE/'workflow-inputs.json',jbytes(expected),0o600)
    print(json.dumps(dict(status='PASS_SOURCE_GENERATION_ONLY',files=manifest0,inputs=len(expected),changed=changed,added=added,protected=len(protected),objects=39,artifacts=123,partition_receipt=receipt,unchanged_helpers=immutable_helpers,actual_ELF=None),sort_keys=True))

if __name__=='__main__':main()
