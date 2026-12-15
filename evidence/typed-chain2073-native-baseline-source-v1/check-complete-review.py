#!/usr/bin/env python3
"""Reproduce complete source pins, exact inverses and workflow generation; no product run."""
import argparse, ast, hashlib, json, pathlib, subprocess, sys, tempfile

def need(ok, message):
    if not ok: raise AssertionError(message)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def functions(text):
    return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
    parser=argparse.ArgumentParser();parser.add_argument('review',type=pathlib.Path);parser.add_argument('--output',type=pathlib.Path,required=True)
    parser.add_argument('--binary-archive',type=pathlib.Path)
    args=parser.parse_args();review=json.loads(args.review.read_bytes())
    files=review['files'];pins=review['pins'];need(set(files)==set(pins),'all complete source files explicitly pinned')
    python=[]
    for name,text in files.items():
        raw=text.encode();need(pin(raw)==pins[name],('complete current source',name))
        if name.endswith('.py'):
            ast.parse(raw,filename=name);compile(raw,name,'exec',dont_inherit=True,optimize=0);python.append(name)
    need(len(files)==65 and len(python)==37,'all65 complete UTF8 source files,37 Python')
    binary=review['unchanged_binary_input'];need(binary['path']=='evidence/combined2044-native-v1/combined2044-complete.tar.xz'
        and binary['identity']['bytes']==6960672,'one unchanged whole archived tool input; not a regenerated source')
    p='tools/ci/typed_view_chain218_v1/';n='tools/ci/typed_chain2073_native_ci_v1/'
    old=review['original26'];need(len(old)==26 and sum(name.startswith(p)for name in files)==26,'exact parent/current26 source population')
    changed=[name for name in old if old[name]!=files[p+name]]
    need(changed==['native/replay.py','source-manifest.json'],'only corrected reader and its manifest')
    inverse=review['replay_correction'];before=old['native/replay.py'];after=files[p+'native/replay.py']
    need(before==inverse['before_text'] and after==inverse['after_text'],'both complete reader endpoints')
    value=before
    for edit in inverse['edits']:
        need(value.count(edit['before'])==1,'unique whole old frame-loop edit');value=value.replace(edit['before'],edit['after'])
    need(value==after,'whole forward reader derivation')
    for edit in reversed(inverse['edits']):
        need(value.count(edit['after'])==1,'unique whole reverse frame-loop edit');value=value.replace(edit['after'],edit['before'])
    need(value==before,'whole original reader inverse')
    bf,af=functions(before),functions(after)
    need(set(bf)==set(af) and [key for key in bf if bf[key]!=af[key]]==['read_all'],'all other complete reader functions/classes unchanged')
    # Verify the nested target never stores the outer recipe and the existing call still uses it.
    body=next(node for node in ast.parse(after).body if isinstance(node,ast.FunctionDef)and node.name=='read_all')
    stores=[]
    for node in ast.walk(body):
        if isinstance(node,ast.For):stores.append({x.id for x in ast.walk(node.target)if isinstance(x,ast.Name)})
    need({'index','request','response','frame_row','tr'} in stores
         and {'index','request','response','row','tr'} not in stores,'actual Python AST frame scope preserves recipe')
    need("folder,row,kind," in after and "refs.get(row['case_id'])" in after,'original case executor and actual reference lookup preserved')
    m=old['source-manifest.json']
    for edit in inverse['manifest_identity_edits']:
        need(m.count(edit['before'])==1,'only original reader identity scalar');m=m.replace(edit['before'],edit['after'])
    need(m==files[p+'source-manifest.json'],'original manifest ordering and all bytes except three reader scalars')
    manifest=json.loads(m)
    need(len(manifest['files'])==25,'manifest itself is outside own digest')
    for name,wanted in manifest['files'].items():need(pin(files[p+name].encode())==wanted,('complete gate manifest',name))
    need(all(old[name]==files[p+name]for name in old if name not in changed),'all24 other complete gate sources unchanged')
    plan=json.loads(files[p+'reference/fixed-inputs.json'])
    need(len(plan['cases'])==30 and sum(row['domain']=='candidate-supported-finite'for row in plan['cases'])==26
         and sum(row['domain']=='candidate-domain-refusal'for row in plan['cases'])==4,'exact original30 population')
    template=json.loads(files[p+'execution-binding-template.json'])
    slot_names=['source_actual','source_root','cold_actual','cold_root','qualification_manifest','artifact_inventory','elf','reference_actual','reference_root','build_report','build_manifest','cold_report']
    need(template['state']=='UNBOUND' and all(template[key]is None for key in slot_names),'all12 original execution slots remain null in source')
    lock=json.loads(files[n+'source-lock.json']);need(len(lock['files'])==64,'all64 explicit CI source inputs')
    combined=dict(pins);combined[binary['path']]=binary['identity']
    need(set(lock['files'])==set(combined)-{'.github/workflows/typed-chain2073-native-baseline.yml',n+'source-lock.json'},'noncircular whole declared input population')
    for name,wanted in lock['files'].items():need(combined[name]==wanted,('full source lock input',name))
    source=lock['source'];need(source==template['source'] and source['bytes']==6508671
         and source['sha256']=='1f25e2e588c9d136295ef92b8051f201d18e145d171c9d0596e6c45286fdd00c','frozen actual2073 candidate')
    need(lock['elf']==dict(bytes=7974912,sha256='d6d59384428b26864395ffec4bc3fb6c4ceaaf33277b4b76b150b3597580e1eb',git_blob_sha1='fd9d8bc8ca4bba620d2168faebf2836a90a127d9'),'actual original2073 cold ELF, not a new predicted image')
    derivation=review['workflow_derivation'];workflow=files['.github/workflows/typed-chain2073-native-baseline.yml']
    need(derivation['after_workflow']==workflow,'whole workflow endpoint')
    need(pin(derivation['cold_parent_workflow'].encode())==dict(bytes=15612,sha256='d1e7c7faa694b3641751289879bf3d050e5026a36af83631f74c79daeb048dd4',git_blob_sha1='f47aaa869924f3c1b1b527c4ed40ddb362a9b971'),'actual complete original cold workflow')
    need(pin(derivation['reference_parent_workflow'].encode())==dict(bytes=12507,sha256='b4277dfc20001383bb1c3902fae8b73e4fb2f05c3e0a41f902d1fdb12df638ee',git_blob_sha1='cc193a58c2053967b88568c4d4e89c254e0ed794'),'actual complete original reference workflow')
    need(len(derivation['inherited_stage_whole_inverses'])==5,'all three cold and two reference whole inherited stages')
    for row in derivation['inherited_stage_whole_inverses']:
        parent='typed-view-chain218-reference-ci'if row['role']in('official-installation','original30-collector')else'typed-chain2073-source-cold-ci'
        need(row['after'].replace('typed-chain2073-native-baseline-ci',parent)==row['before'] and row['after']in workflow,'whole original execution stage namespace-only inverse')
    need('workflow_dispatch:'not in workflow and 'branches: [codex/hia-native-20261210-closure]'in workflow,'finite exact push trigger, no dispatch')
    need('continue-on-error: true'not in workflow[:workflow.index('      - name: Upload complete raw evidence')],'native failure cannot be ignored')
    need("steps.native.outcome == 'success'"in workflow and "steps.binding.outcome == 'success'"in workflow,'pure requires actual native success; after survives native failure')
    # Independently rebuild the final workflow, source lock and README from full exact parent inputs.
    with tempfile.TemporaryDirectory(prefix='hepta2073-ci-static-')as tmp:
        root=pathlib.Path(tmp);repo=root/'integration-v2/files';repo.mkdir(parents=True)
        skipped={'.github/workflows/typed-chain2073-native-baseline.yml',n+'source-lock.json',n+'README.md'}
        for name,text in files.items():
            if name in skipped:continue
            path=repo/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text)
        # The generator needs only the binary's already-verified identity; use its exact bytes supplied separately.
        binary_path=args.binary_archive or pathlib.Path(review['binary_local_reproduction_path'])
        raw=binary_path.read_bytes();need(pin(raw)==binary['identity'],'whole original binary archive for exact generator reproduction')
        target=repo/binary['path'];target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
        (root/'cold2073-workflow.yml').write_text(derivation['cold_parent_workflow'])
        (root/'reference30-workflow-exact.yml').write_text(derivation['reference_parent_workflow'])
        script=root/'generate_integration_workflow_v2.py';script.write_text(review['generator'])
        actual=subprocess.run([sys.executable,'-I','-S','-B',str(script)],capture_output=True,timeout=60)
        need(actual.returncode==0,('full original generator execution',actual.stderr.decode()))
        for name in skipped:need((repo/name).read_bytes()==files[name].encode(),('complete regenerated output',name))
        need(json.loads((root/'integration-v2/workflow-derivation.json').read_bytes())==derivation,'whole generated derivation result')
    result=dict(status='PASS_COMPLETE2073_BASELINE_CI_SOURCE_AND_REGENERATION_ONLY',
        complete_UTF8_sources=65,unchanged_full_binary_inputs=1,locked_inputs=64,Python_modules=37,
        original_gate_sources=26,unchanged_gate_sources=24,modified_reader_functions=1,
        original_manifest_scalar_edits=3,exact_whole_stage_inverses=5,
        reference_rows=30,supported_lifetimes=26,independent_domain_refusals=4,native_controls=14,planned_children=44,
        source=source,actual_cold_ELF=lock['elf'],new_CI_executed=False,strict17_qualified=False,
        full30_reference_rerun=False,product_source_modified=False)
    with args.output.open('x')as stream:stream.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result,sort_keys=True))

if __name__=='__main__':main()
