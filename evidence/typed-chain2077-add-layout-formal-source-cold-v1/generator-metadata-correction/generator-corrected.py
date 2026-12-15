#!/usr/bin/env python3
"""Generate the distinct Add-layout2077 formal SOURCE and two-cold-build package."""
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

OLD = 'tools/ci/typed_chain2075_metadata_v2_cold_v1'
NEW = 'tools/ci/typed_chain2077_add_layout_cold_v1'
PROFILE = 'typed_chain2077_add_layout_v1'
PARENT = 'tools/current_runtime/typed_view_chain218_v1/aggregate.hepta'
CANDIDATE = 'tools/current_runtime/typed_view_chain218_v1/add_layout2077_v1/generated/aggregate.hepta'
WORKFLOW = '.github/workflows/typed-chain2077-add-layout-v1-source-cold.yml'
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
    ap=argparse.ArgumentParser()
    ap.add_argument('--input-root',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    inputs=args.input_root.resolve(strict=True)
    corpus=json.loads((inputs/'derivation-inputs.json').read_bytes())
    prior=inputs/'prior/files'
    root=args.output.resolve()
    assert not root.exists(),'fresh generated package'
    root.mkdir(parents=True);files=root/'files';files.mkdir()
    for relative,text in corpus['complete_parent_formal11'].items():
        assert (prior/relative).read_bytes()==text.encode(),relative
    parser=module(prior/'tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py','frozen2077_source_parser')
    old_build=module(prior/OLD/'build.py','frozen2075_build_parent')
    old_pair=module(prior/OLD/'pair.py','frozen2075_pair_parent')
    parent_raw=(inputs/'parent2073.hepta').read_bytes()
    metadata_raw=(inputs/'parent2075.hepta').read_bytes()
    candidate_raw=(inputs/'candidate2077.hepta').read_bytes()
    assert pin(parent_raw)==old_build.PARENT_PIN==corpus['source_identities']['original2073']
    assert pin(metadata_raw)==old_build.CANDIDATE_PIN==corpus['source_identities']['parent2075']
    assert pin(candidate_raw)==corpus['source_identities']['candidate2077']
    assert pin(candidate_raw)==dict(bytes=6533180,sha256='faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8',git_blob_sha1='d3b06766b3dcf30ec4715aa2063ec1ee7dc2fa38')
    old=parser.parse_source(parent_raw);new=parser.parse_source(candidate_raw)
    names,new_names=list(old['definitions']),list(new['definitions'])
    changed=[n for n in names if old['definitions'][n]!=new['definitions'][n]]
    added=[n for n in new_names if n not in old['definitions']]
    assert len(names)==2073 and len(new_names)==2077
    assert changed==['tad218_create_add','tad218_backward']
    assert added==['tad218_add_layout_compare','tad218_add_output','tad218_leaf_edge','tad218_gradient_policy']
    expected_order=[item for name in names for item in (['tad218_add_layout_compare','tad218_add_output',name]if name=='tad218_create_add'else[name])]+['tad218_leaf_edge','tad218_gradient_policy']
    assert new_names==expected_order
    header=parent_raw[:len(parent_raw)-sum(map(len,old['definitions'].values()))]
    assert header+b''.join(old['definitions'].values())==parent_raw
    assert header+b''.join(new['definitions'].values())==candidate_raw
    for name in names:assert old['signatures'][name]==new['signatures'][name]
    assert (new['functions'],new['blocks'],new['instructions'])==(2077,22721,89254)
    first_raw=(prior/OLD/'lineage/original2073-to-draft1.json').read_bytes()
    second_raw=(prior/OLD/'lineage/draft1-to-final-v2.json').read_bytes()
    third_raw=corpus['scope_whole_inverse_text'].encode()
    first,second,third=map(json.loads,(first_raw,second_raw,third_raw))
    assert first['parent']==pin(parent_raw) and first['candidate']==second['parent']
    assert second['candidate']==third['parent']==pin(metadata_raw)
    assert third['candidate']==pin(candidate_raw)
    protected=json.loads((prior/old_build.SOURCE_CONTRACT).read_bytes())['protected']
    for row in protected:
        assert old['definitions'][row['name']]==new['definitions'][row['name']]
        assert pin(new['definitions'][row['name']])=={key:row[key]for key in KEYS}
    direct=dict(schema='heptatorch.typed-chain2077.add-layout-v1.whole-source-inverse.v1',
        parent=pin(parent_raw),candidate=pin(candidate_raw),header=header.decode(),
        order=names,new_order=new_names,added_order=added,
        replaced=[dict(name=name,before=old['definitions'][name].decode(),after=new['definitions'][name].decode(),before_pin=pin(old['definitions'][name]),after_pin=pin(new['definitions'][name]))for name in changed],
        added=[dict(name=name,text=new['definitions'][name].decode(),pin=pin(new['definitions'][name]))for name in added],
        unchanged=[dict(name=name,**pin(old['definitions'][name]))for name in names if name not in changed],protected=protected)
    contract=dict(schema='heptatorch.typed-chain2077.add-layout-v1.source-contract.v1',
        parent=pin(parent_raw),candidate=pin(candidate_raw),wire=218,
        functions=2077,changes=2,added_functions=4,unchanged_functions=2071,
        blocks=22721,instructions=89254,
        functions_full_identity={name:pin(new['definitions'][name])for name in changed+added},
        protected=protected,lineage_inverse_pins=[pin(first_raw),pin(second_raw),pin(third_raw)],
        actual=dict(formal_SOURCE=None,cold=None,ELF=None,native=None,reference=None,pure=None),
        single_direct_empty_edge_policy='SOURCE_DERIVED_NOT_YET_INDEPENDENTLY_OBSERVED',
        reference30_and_native44_unchanged=True,
        immediate2075_parent=pin(metadata_raw),immediate_changed=['tad218_create_add'],
        immediate_added=['tad218_add_layout_compare','tad218_add_output'],immediate_unchanged_functions=2074)
    prediction_root=inputs/'partition2077'
    manifest_raw=(prediction_root/'manifest.json').read_bytes()
    partition_raw=(prediction_root/'partition.json').read_bytes()
    predicted=json.loads(manifest_raw);partition=json.loads(partition_raw)
    assert predicted['name']==PROFILE
    assert (partition['functions'],partition['blocks'],partition['instructions'])==(2077,22721,89254)
    units=[]
    for row in predicted['units']:
        raw=(prediction_root/row['path']).read_bytes()
        assert pin(raw)['sha256']==row['sha256']
        units.append(dict(name=row['name'],**pin(raw)))
    assert len(units)==38
    scope_prediction=json.loads(corpus['scope_formal_parser_result'])
    assert [{k:row[k]for k in ('bytes','name','sha256')}for row in units]==scope_prediction['units']
    prediction=dict(schema='heptatorch.typed-chain2077.add-layout-v1.frozen-source-partition.v1',
        source=pin(candidate_raw),original_parser=old_build.FIXED[old_build.FIXED_BASE+'/build_portable.py'],
        original_partition=old_build.FIXED[old_build.FIXED_BASE+'/partition_portable.py'],
        summary={key:partition[key]for key in ('functions','blocks','instructions','global_exports','module_dependencies')},
        manifest=predicted,units=units,
        derivation=dict(original_parser_executed_locally=True,original_partitioner_executed_locally=True,
            original_local_partition_report=pin(partition_raw),compiler_executed=False,candidate_executed=False,actual_current_ELF=None))
    prediction['summary']['units']=38
    generated={}
    def output(relative,raw):
        assert relative not in generated
        path=files/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw);generated[relative]=raw
    output(NEW+'/source-contract.json',js(contract))
    output(NEW+'/whole-inverse.json',js(direct))
    output(NEW+'/lineage/original2073-to-draft1.json',first_raw)
    output(NEW+'/lineage/draft1-to-final-v2.json',second_raw)
    output(NEW+'/lineage/final2075-v2-to-add2077.json',third_raw)
    output(NEW+'/expected-partition.json',js(prediction))
    original_reader=(prior/OLD/'artifacts38.py').read_text()
    reader=original_reader.replace('FUNCTIONS = 2075','FUNCTIONS = 2077').replace('typed_chain2075_metadata_v2',PROFILE)
    reader=reader.replace('all38 final2075 V2 units; original reader format and bodies retained.','all38 Add-layout2077 units; original reader format and bodies retained.')
    assert functions(reader)==functions(original_reader)
    output(NEW+'/artifacts38.py',reader.encode())
    fixed={name.replace(OLD,NEW):value for name,value in old_build.FIXED.items()}
    for name,raw in generated.items():fixed[name]=pin(raw)
    assert len(fixed)==24
    def translate(text):
        return text.replace(OLD,NEW).replace('typed-chain2075.gradient-state-v2','typed-chain2077.add-layout-v1').replace('typed_chain2075_metadata_v2',PROFILE)
    original_build=(prior/OLD/'build.py').read_text()
    build=translate(original_build)
    build=function(build,'verify_source',(inputs/'verify_source2077.py.txt').read_text())
    for name in ('validate_new_build','main'):
        body=functions(build)[name]
        body=re.sub(r'\b2075\b','2077',body).replace('unchanged_functions=2072','unchanged_functions=2071')
        build=function(build,name,body)
    for name,value in [('PARENT',PARENT),('PARENT_PIN',pin(parent_raw)),('CANDIDATE',CANDIDATE),('CANDIDATE_PIN',pin(candidate_raw)),('CHANGED',changed),('SOURCE_CONTRACT',NEW+'/source-contract.json'),('SOURCE_INVERSE',NEW+'/whole-inverse.json'),('PARTITION_PREDICTION',NEW+'/expected-partition.json'),('FIXED',fixed),('PROFILE',PROFILE),('LINEAGE_INVERSES',[NEW+'/lineage/original2073-to-draft1.json',NEW+'/lineage/draft1-to-final-v2.json',NEW+'/lineage/final2075-v2-to-add2077.json']),('DRAFT_PIN',first['candidate'])]:
        build=assign(build,name,value)
    marker='EXTERNALS = ';at=build.index(marker)
    build=build[:at]+'METADATA_PIN = '+repr(pin(metadata_raw))+'\n'+build[at:]
    doc=ast.get_docstring(ast.parse(build))
    build=build.replace(doc,'Frozen-parser SOURCE admission and pinned-toolchain cold build for Add-layout2077.\n\nThe complete original2073 -> draft1 -> metadata2075 V2 -> Add-layout2077\nchain is reconstructed with exact body order, signatures and three full inverses.\nThe two layout helpers are inserted before the unchanged-signature Add caller.\nNew ELF identity is discovered only after complete actual cold output.')
    for name,body in functions(original_build).items():
        if name not in ('verify_source','validate_new_build','main'):assert functions(build)[name]==body,name
    output(NEW+'/build.py',build.encode())
    original_source=(prior/OLD/'source.py').read_text()
    source=translate(original_source)
    source=re.sub(r'\b2075\b','2077',source).replace('22686','22721').replace('89067','89254').replace('unchanged_functions=2072','unchanged_functions=2071')
    source=assign(source,'BUILD_PIN',pin(build.encode()))
    output(NEW+'/source.py',source.encode())
    original_pair=(prior/OLD/'pair.py').read_text()
    pair=translate(original_pair)
    pair=re.sub(r'\b2075\b','2077',pair).replace('22686','22721').replace('89067','89254').replace('== 2072','== 2071').replace('unchanged_functions=2072','unchanged_functions=2071')
    pair=pair.replace('len(source_input_paths) == 27','len(source_input_paths) == 28').replace('all27 explicit formal SOURCE inputs','all28 explicit formal SOURCE inputs')
    pair=pair.replace('len(input_paths) == 68','len(input_paths) == 69').replace('all68 independently enumerated build inputs','all69 independently enumerated build inputs')
    pair=assign(pair,'BUILD_PIN',pin(build.encode()));pair=assign(pair,'SOURCE_PIN',pin(source.encode()))
    output(NEW+'/pair.py',pair.encode())
    for relative,wanted in fixed.items():
        if relative in generated:continue
        raw=(prior/relative).read_bytes();assert pin(raw)==wanted,relative
        p=files/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
    for relative,raw in [(PARENT,parent_raw),(CANDIDATE,candidate_raw)]:
        p=files/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
    for relative in [*old_pair.CI_SUPPORT,old_build.ARCHIVE]:
        p=files/relative;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(prior/relative,p)
    expected=dict(fixed)
    expected.update({NEW+'/'+name:pin(generated[NEW+'/'+name])for name in ('build.py','source.py','pair.py')})
    expected.update({PARENT:pin(parent_raw),CANDIDATE:pin(candidate_raw)})
    expected.update(old_pair.CI_SUPPORT);expected[old_build.ARCHIVE]=old_build.ARCHIVE_PIN
    assert len(expected)==33 and sum(name.endswith('.py')for name in expected)==13
    for name,wanted in expected.items():assert pin((files/name).read_bytes())==wanted,name
    original_workflow=corpus['complete_parent_formal11']['.github/workflows/typed-chain2075-metadata-v2-source-cold.yml']
    workflow=original_workflow.replace(OLD,NEW).replace('typed-chain2075-metadata-v2','typed-chain2077-add-layout-v1')
    workflow=workflow.replace('2075 V2','2077 Add-layout').replace(old_build.CANDIDATE,CANDIDATE)
    workflow=workflow.replace(old_build.CANDIDATE_PIN['sha256'],pin(candidate_raw)['sha256']).replace('--source-bytes 6515895','--source-bytes 6533180')
    start=workflow.index('    paths:\n');end=workflow.index('\npermissions:',start)
    workflow=workflow[:start]+'    paths:\n'+''.join('      - '+name+'\n'for name in sorted([WORKFLOW,*expected]))+workflow[end:]
    start=workflow.index('          expected = ');end=workflow.index('\n',start)
    workflow=workflow[:start]+'          expected = '+json.dumps({name:[row['bytes'],row['sha256']]for name,row in expected.items()},separators=(',',':'))+workflow[end:]
    workflow=workflow.replace('assert len(result) == 32 and modules == 13','assert len(result) == 33 and modules == 13')
    start=workflow.index('            --include workspace/.github/workflows/')
    end=workflow.index('\n      - name: Upload complete raw evidence',start)
    include=[WORKFLOW,*expected]
    replacement=''.join('            --include workspace/'+name+(' \\\n'if i<len(include)-1 else'\n')for i,name in enumerate(include))
    workflow=workflow[:start]+replacement.rstrip('\n')+workflow[end:]
    workflow=workflow.replace('one complete backward replacement,two additions and2072 unchanged original2073 bodies; both original scope correction stages fully reconstructed','two complete replacements,four additions and2071 unchanged original2073 bodies; all three original scope stages and exact inserted helper order fully reconstructed')
    assert WORKFLOW in workflow and old_build.CANDIDATE not in workflow
    output(WORKFLOW,workflow.encode())
    readme='''# Add-layout2077 formal SOURCE and two independent cold builds

This package admits only aggregate faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8 (6,533,180 bytes). The source remains at tools/current_runtime/typed_view_chain218_v1/add_layout2077_v1/generated/aggregate.hepta. The previous2073 and final2075 sources and all recorded failures remain unchanged.

The source policy reconstructs all three complete scope-owned stages: original2073 to metadata draft1, draft1 to final2075 V2, then final2075 V2 to Add-layout2077. The third stage changes exactly one allocator call inside tad218_create_add and inserts tad218_add_layout_compare and tad218_add_output immediately before it. Relative to final2075,2074 bodies remain exact. The direct original2073 inverse contains two replacements,four additions and2071 unchanged complete bodies, with the entire function order and every original signature accounted for. Protected217, Bool normalization and tvjp216 bodies remain exact.

The original fixed parser independently returned2077 functions,22721 blocks and89254 instructions. The original partitioner generated38 units; every complete unit byte and ordering is frozen here and independently matched scope's parser result. Source predictions are not compiler or numerical qualification. All actual SOURCE/cold/ELF/native/reference/pure fields remain null at generation.

The workflow runs formal SOURCE and two independent38-object/one-link builds, then the original complete120-artifact reader. All eight artifact-reader functions and low-level read/toolchain/supervision helpers remain byte-identical. Each build has39 original tool process receipts; the pair has78. No new ELF digest is prefilled. Full source,object,tool,request,log and output physical identities are checked before and after comparison.

All original resource gates remain: isolated CPython3.12 with -I -S -B;1.5GiB address-space,900 CPU seconds,64MiB file ceiling,512MiB initial free-space gate,8MiB ELF ceiling,16 HIA parameters,3 results and original stack/object/link bounds. SOURCE/partition supervision remains60s,cold1800s,and workflow timeout90 minutes.

SOURCE has28 explicit inputs and47 pre-report outputs; each cold build has69 inputs,7 generated control/tool files and120 complete native artifacts. The workflow binds33 full inputs and13 Python modules. The canonical output layout remains source/,first/,second/,pair.json; native inventory paths are relative to each cold root's native/ directory. The pair independently rechecks all current byte/mode/inode/nanosecond records and rejects shared artifact inodes.

This SOURCE/cold workflow executes neither the candidate ELF nor Torch. Original30 official observations,original44 native recipes,all17 fields and complete Owner/refusal/release predicates belong to a separate exact-current-image gate. The known119 sum-layout mismatches in final2075 remain failed historical observations; this source package does not claim their numerical resolution.
'''
    output(NEW+'/README.md',readme.encode())
    changes=[];additions=[]
    for path,raw in generated.items():
        before_path=path.replace(NEW,OLD,1) if path.startswith(NEW+'/')else'.github/workflows/typed-chain2075-metadata-v2-source-cold.yml'
        if before_path in corpus['complete_parent_formal11']:
            changes.append(dict(path=path,parent_path=before_path,**inverse(corpus['complete_parent_formal11'][before_path],raw.decode())))
        else:additions.append(dict(path=path,**pin(raw),text=raw.decode()))
        if path.endswith('.py'):compile(raw,path,'exec',dont_inherit=True,optimize=0)
    assert len(generated)==12 and len(changes)==11 and len(additions)==1
    unchanged_helpers={}
    for name in ('source.py','pair.py'):
        before=functions((prior/OLD/name).read_text());after=functions(generated[NEW+'/'+name].decode())
        same=[key for key in before if before[key]==after[key]]
        assert same==[key for key in before if key!='main']
        unchanged_helpers[name]=same
    preserved_build=[key for key in functions(original_build)if key not in ('verify_source','validate_new_build','main')]
    review=dict(schema='heptatorch.typed-chain2077.formal-cold-complete-derivation.v1',
        source=pin(candidate_raw),original2073=pin(parent_raw),metadata2075=pin(metadata_raw),
        generated_files={path:dict(**pin(raw),text=raw.decode())for path,raw in generated.items()},
        complete_inputs={path:dict(**pin((files/path).read_bytes()),text=(files/path).read_text())for path in expected if not path.endswith('.xz')},
        binary_inputs={old_build.ARCHIVE:old_build.ARCHIVE_PIN},exact33_input_manifest=expected,
        full_module_inverses=changes,complete_added_files=additions,
        complete_parent_formal11=corpus['complete_parent_formal11'],
        scope_original_source_master=corpus['scope_source_master'],
        actual_local_source_parser=pin(partition_raw),scope_parser_units_match=True,
        preserved_build_functions=preserved_build,preserved_source_pair_helpers=unchanged_helpers,
        preserved_reader_functions=list(functions(original_reader)),
        original_process_limits=old_build.PROCESS_LIMITS,original_backend_limits=old_build.BACKEND_LIMITS,
        formal_SOURCE=None,cold=None,ELF=None,native=None,reference=None,pure=None,
        product_scope='SOURCE and two independent cold builds only; no candidate or Torch execution')
    (root/'complete-review.json').write_bytes(js(review))
    rows=[dict(path=path,mode='100644',**pin(raw))for path,raw in generated.items()]
    (root/'publication-manifest.json').write_bytes(js(rows))
    (root/'plain-tree.json').write_bytes(js([dict(path=row['path'],mode=row['mode'],type='blob',sha=row['git_blob_sha1'])for row in rows]))
    result=dict(status='PASS_COMPLETE_GENERATION_AND_PYTHON_AST',source=pin(candidate_raw),
        source_functions=2077,source_blocks=22721,source_instructions=89254,
        generated_files=12,fixed_inputs=24,workflow_inputs=33,original_parser_unit_count=38,
        source_inputs=28,cold_inputs=69,scope_unit_population_and_pins_exact=True,
        helper_preservation=dict(build=len(preserved_build),source=len(unchanged_helpers['source.py']),pair=len(unchanged_helpers['pair.py']),reader=len(functions(original_reader))),
        formal_SOURCE_executed=False,cold_executed=False,candidate_executed=False)
    (root/'generation-result.json').write_bytes(js(result))
    print(json.dumps(dict(status='GENERATED',output=str(root),review=pin((root/'complete-review.json').read_bytes()),publication=len(rows)),sort_keys=True))

if __name__=='__main__':main()
