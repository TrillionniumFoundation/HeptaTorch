"""Derive one HIA admission change and retain complete prior source gates."""
from pathlib import Path
import ast, hashlib, json

ROOT=Path(__file__).resolve().parent
PARENT=Path('/tmp/HeptaTorch-scan3924-rank5-view-audit-H-v3')
NEW=Path('/tmp/HeptaTorch-scan3924-tracked-leaf-H-v4b')
DIAG=ROOT/'descriptor-candidate-v1'
SCHEMA='heptatorch.scan3924.tracked-leaf-source.v4'
STATUS='PASS_COMPLETE_PARENT_AND_TRACKED_LEAF_SOURCE_ONLY'
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def encode(value):return(json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as stream:stream.write(data)
    path.chmod(0o644)
def function(source,name):
    node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)and n.name==name)
    lines=source.splitlines(keepends=True)
    return ''.join(lines[node.lineno-1:node.end_lineno])
def main():
    source=NEW/'source';source.mkdir(parents=True,exist_ok=False)
    before=(DIAG/'before.hepta').read_bytes();after=(DIAG/'after.hepta').read_bytes()
    full=(PARENT/'generated/aggregate.hepta').read_bytes()
    assert pin(full)==dict(bytes=12854503,sha256='41a6dbef4b37d58df498b299510cc48de7046b121919da03e83208aa45092398')
    assert full.count(before)==1
    changed=full.replace(before,after,1)
    assert pin(changed)==dict(bytes=12854820,sha256='64f3cdb5d211eb9e3f3b4fe9ebb543a0d2fdc05e50e674fdc906985bf37f75d5')
    branch_before='branch gradient_ok view_done(gradient_valid) previous(gradient_s,gradient_node)'
    branch_after='branch gradient_ok view_done(gradient_valid) tracked_leaf(gradient_s,gradient_node)'
    block_before='block view_done(view_result:u64)'
    block_after='''block tracked_leaf(tracked_s:mutbuf,tracked_node:u64)
  tracked_valid:u64 = call(tracked_s,tracked_node) {"function":"scanad3845_chain"}
  tracked_one:u64 = const() {"value":1}
  tracked_ok:bool = compare.eq(tracked_valid,tracked_one)
  branch tracked_ok view_done(tracked_valid) previous(tracked_s,tracked_node)
block view_done(view_result:u64)'''
    patch_edits=[dict(before=a,after=b,count=1)for a,b in[(branch_before,branch_after),(block_before,block_after)]]
    reconstructed=before
    for e in patch_edits:
        assert reconstructed.count(e['before'].encode())==1
        reconstructed=reconstructed.replace(e['before'].encode(),e['after'].encode(),1)
    assert reconstructed==after
    save(source/'before.hepta',before);save(source/'after.hepta',after)
    save(source/'inverse.json',encode(dict(schema='heptatorch.scan3924.tracked-leaf-body-inverse.v4',function='rankn_descriptor_valid',before=pin(before),after=pin(after),edits=patch_edits,whole_original_inverse=True,no_new_imports=True)))
    parent=(PARENT/'source/check.py').read_bytes()
    assert pin(parent)==dict(bytes=18690,sha256='446421f454e40e48250c88cf20f526c2235f9bf90443bd72d40e6ed6684939d0')
    save(source/'parent-check.py',parent)
    checker=parent.decode();edits=[]
    def edit(old,new,count=1):
        nonlocal checker
        assert checker.count(old)==count,(old,checker.count(old),count)
        checker=checker.replace(old,new,count);edits.append(dict(before=old,after=new,count=count))
    verify_patch='''def verify_patch(before, after, proof):
    need(proof['function'] == NAME and pin(before) == proof['before'] and pin(after) == proof['after'], 'whole exact descriptor admission bodies')
    need(len(proof['edits']) == 2 and proof['no_new_imports'], 'one strict tracked-leaf branch without new imports')
    current = before
    for edit in proof['edits']:
        old, new = edit['before'].encode(), edit['after'].encode()
        need(current.count(old) == edit['count'] == 1, 'one counted exact descriptor insertion')
        current = current.replace(old, new, 1)
    need(current == after, 'complete current descriptor body derivation')
    for edit in reversed(proof['edits']):
        old, new = edit['before'].encode(), edit['after'].encode()
        need(current.count(new) == 1, 'one counted exact descriptor inverse')
        current = current.replace(new, old, 1)
    need(current == before, 'entire original descriptor body restored')
    need(proof['edits'][0]['before'] == 'branch gradient_ok view_done(gradient_valid) previous(gradient_s,gradient_node)' and proof['edits'][0]['after'] == 'branch gradient_ok view_done(gradient_valid) tracked_leaf(gradient_s,gradient_node)', 'original gradient gate retained before strict tracked-leaf gate')
    need(proof['edits'][1]['before'] == 'block view_done(view_result:u64)', 'only one new control-flow block')
    added = proof['edits'][1]['after'].encode()
    need(added.count(b'"function":"scanad3845_chain"') == 1 and b'branch tracked_ok view_done(tracked_valid) previous(tracked_s,tracked_node)' in added, 'existing complete scan chain and unchanged legacy fallback')
    old_calls = re.findall(rb'"function":"([^"\\n]+)"', before)
    new_calls = re.findall(rb'"function":"([^"\\n]+)"', after)
    need(set(old_calls) == set(new_calls) and len(new_calls) == len(old_calls) + 1, 'one existing predicate call and no new dependency')
'''
    edit(function(checker,'verify_patch'),verify_patch.rstrip('\n'))
    derive_unit='''def derive_unit(raw, before, after, D):
    need(raw.count(before) == 1, 'one complete original descriptor definition in its original unit')
    result = raw.replace(before, after, 1)
    need(result.replace(after, before, 1) == raw, 'whole original unit inverse')
    a, b = D.parse_source(raw, unit=True), D.parse_source(result, unit=True)
    need(list(a['definitions']) == list(b['definitions']) and a['exports'] == b['exports'], 'every function position and export unchanged')
    need(a['imports'] == b['imports'] and len(a['signatures']) == len(b['signatures']) == 256, 'all original imports and full signature budget unchanged')
    need([n for n in a['definitions'] if a['definitions'][n] != b['definitions'][n]] == [NAME], 'one changed complete function')
    return result
'''
    edit(function(checker,'derive_unit'),derive_unit.rstrip('\n'))
    pairs=[
      ('Admit the rank-five F64 view audit repair through the entire original source chain.','Admit strict dense tracked leaves through the entire original source chain.'),
      ("PARENT=Path('/tmp/HeptaTorch-scan3924-f64-audit-tail-H-v2')",'PARENT=Path('+repr(str(PARENT))+')'),
      ("NAME='to_view_audit'","NAME='rankn_descriptor_valid'"),
      ("FULL_BEFORE=dict(bytes=12853780,sha256='66b338e13b467b3e63d344766a882036166f8936adbb925a4eb8e60c926ff863')","FULL_BEFORE=dict(bytes=12854503,sha256='41a6dbef4b37d58df498b299510cc48de7046b121919da03e83208aa45092398')"),
      ("PROJECTED_BEFORE=dict(bytes=11712801,sha256='b9c10233f38dcdc5ecff2f7f7e70978937e1d748e7b1cebcf2a5bb70119a0e34')","PROJECTED_BEFORE=dict(bytes=11713524,sha256='23776d1aed3f3e5a8c8a5bb0cbb8581ea094578223a7179ede0e8ba0a13753b4')"),
      ("MANIFEST_BEFORE=dict(bytes=5578,sha256='bbe08b35bb66c1f6700bbe245d42a2201723bba48b48ef1d4bc4efddb8f90b30')","MANIFEST_BEFORE=dict(bytes=5561,sha256='97fe19f86ff8e63661e2d8106ef2c390c6a069bffa246f372535e2be489fa47f')"),
      ("FULL_AFTER=dict(bytes=12854503,sha256='41a6dbef4b37d58df498b299510cc48de7046b121919da03e83208aa45092398')","FULL_AFTER=dict(bytes=12854820,sha256='64f3cdb5d211eb9e3f3b4fe9ebb543a0d2fdc05e50e674fdc906985bf37f75d5')"),
      ("dict(bytes=10204, sha256='8b74018ffdfc516326ff311925fdc76eb37424e5456a4e160bd1e5b8bbe4ef88')","dict(bytes=10213, sha256='98e681ad1b20a186b3b9198b7a5964394d2af12a9b4161053ff4119703b1ea21')"),
      ("dict(bytes=23704, sha256='c498541d57b6a755f11a2a8277aacdae0d83a13f16900f8c488bd82f33661a28')","dict(bytes=18690, sha256='446421f454e40e48250c88cf20f526c2235f9bf90443bd72d40e6ed6684939d0')"),
      ("'5e5d70a49db446fd579ec2180e98910bbeba78adc38d8442dc607bc7341e6c90'","'7e44093f03ce7d253741c33fb624da7ab22c6bf090cd5fed58a1015f2869ed39'"),
      ("dict(bytes=1711, sha256='7e44093f03ce7d253741c33fb624da7ab22c6bf090cd5fed58a1015f2869ed39')","dict(bytes=1174, sha256='7e44093f03ce7d253741c33fb624da7ab22c6bf090cd5fed58a1015f2869ed39')"),
      ("parent_gate['status'] == 'PASS_COMPLETE_PARENT_AND_SINGLE_AUDIT_TAIL_SOURCE_ONLY'","parent_gate['status'] == 'PASS_COMPLETE_PARENT_AND_RANK5_VIEW_AUDIT_SOURCE_ONLY'"),
      ("parent_gate['unit_count'] == 31 and parent_gate['external_calls'] == 31897 and parent_gate['original31_function_relocation_count'] == 1 and parent_gate['moved_function_body_unchanged'] and parent_gate['complete_source_and_projected_inverses'] and parent_gate['complete_original_parent_gate_executed']","parent_gate['unit_count'] == 31 and parent_gate['external_calls'] == 31898 and parent_gate['additional_function_relocations'] == 0 and parent_gate['all_other_function_positions_order_and_bytes_preserved'] and parent_gate['complete_source_and_projected_inverses'] and parent_gate['complete_original_parent_gate_executed'] and parent_gate['changed_functions'] == ['to_view_audit']"),
      ("output.stem + '-parent-v2.json'","output.stem + '-parent-v3.json'"),
      ("'scan3924_rank5_f64_view_audit_v3'","'scan3924_dense_tracked_leaf_v4'"),
      ("added_import_units=['scan3920v1_03']","added_import_units=[]"),
    ]
    for old,new in pairs:
        count=2 if old.startswith("'5e5d70")else 1
        edit(old,new,count)
    edit("row['name'] == 'scan3920v1_03'","row['name'] == 'scan3920v1_04'",2)
    edit("changed_units=['scan3920v1_03']","changed_units=['scan3920v1_04']")
    edit("heptatorch.scan3924.rank5-view-audit-source.v3",SCHEMA,2)
    edit("status='PASS_COMPLETE_PARENT_AND_RANK5_VIEW_AUDIT_SOURCE_ONLY'","status='"+STATUS+"'")
    verify_checker='''def verify_checker():
    before = read(HERE / 'parent-check.py')
    need(before == read(PARENT / 'source/check.py'), 'entire actual parent source checker')
    after = read(HERE / 'check.py')
    proof = json.loads(read(HERE / 'checker-inverse.json'))
    need(pin(before) == proof['before'] and pin(after) == proof['after'], 'entire source checker identities')
    current = before
    for edit in proof['edits']:
        old, new = edit['before'].encode(), edit['after'].encode()
        need(current.count(old) == edit['count'], 'exact counted source checker derivation')
        current = current.replace(old, new, edit['count'])
    need(current == after, 'entire source checker derivation')
    for edit in reversed(proof['edits']):
        old, new = edit['before'].encode(), edit['after'].encode()
        need(current.count(new) == edit['count'], 'exact counted source checker inverse')
        current = current.replace(new, old, edit['count'])
    need(current == before, 'entire original source checker restored')

'''
    edit('def closed(expected):',verify_checker+'def closed(expected):')
    edit('    lock = closed(args.source_lock_sha256)\n','    lock = closed(args.source_lock_sha256)\n    verify_checker()\n')
    inverse=checker
    for e in reversed(edits):
        assert inverse.count(e['after'])==e['count'],e['after']
        inverse=inverse.replace(e['after'],e['before'],e['count'])
    assert inverse.encode()==parent
    ast.parse(checker);save(source/'check.py',checker.encode())
    save(source/'checker-inverse.json',encode(dict(before=pin(parent),after=pin(checker.encode()),edits=edits,whole_original_inverse=True)))
    original_builder=(PARENT/'source/build-paired.py').read_bytes()
    assert pin(original_builder)==dict(bytes=10213,sha256='98e681ad1b20a186b3b9198b7a5964394d2af12a9b4161053ff4119703b1ea21')
    save(source/'parent-build-paired.py',original_builder)
    builder=original_builder.decode();builder_edits=[]
    pairs=[
      ('Build the complete rank-five view audit successor twice with unchanged native validation.','Build the dense tracked-leaf successor twice with unchanged native validation.'),
      ('heptatorch.scan3924.rank5-view-audit-source.v3',SCHEMA),
      ('dict(bytes=12854503,sha256="41a6dbef4b37d58df498b299510cc48de7046b121919da03e83208aa45092398")','dict(bytes=12854820,sha256="64f3cdb5d211eb9e3f3b4fe9ebb543a0d2fdc05e50e674fdc906985bf37f75d5")'),
      ('parent_manifest_sha256="bbe08b35bb66c1f6700bbe245d42a2201723bba48b48ef1d4bc4efddb8f90b30"','parent_manifest_sha256="97fe19f86ff8e63661e2d8106ef2c390c6a069bffa246f372535e2be489fa47f"'),
      ('gate["status"]=="PASS_COMPLETE_PARENT_AND_RANK5_VIEW_AUDIT_SOURCE_ONLY"','gate["status"]=="'+STATUS+'"'),
      ('gate["changed_functions"]==["to_view_audit"]','gate["changed_functions"]==["rankn_descriptor_valid"]'),
    ]
    for old,new in pairs:
        assert builder.count(old)==1;builder=builder.replace(old,new,1);builder_edits.append(dict(before=old,after=new,count=1))
    inverse=builder
    for e in reversed(builder_edits):
        assert inverse.count(e['after'])==1;inverse=inverse.replace(e['after'],e['before'],1)
    assert inverse.encode()==original_builder
    ast.parse(builder);save(source/'build-paired.py',builder.encode())
    save(source/'build-paired-inverse.json',encode(dict(schema='heptatorch.scan3924.tracked-leaf-paired-builder-inverse.v4',before=pin(original_builder),after=pin(builder.encode()),edits=builder_edits,whole_original_inverse=True)))
    index=encode(dict(schema=SCHEMA,files={p.name:pin(p.read_bytes())for p in sorted(source.iterdir())}))
    save(source/'source-index.json',index)
    save(ROOT/'tracked-leaf-v4b-source-transport.json',encode(dict(root=str(NEW),source_index=pin(index),files={p.name:p.read_text()for p in sorted(source.iterdir())})))
    print(json.dumps(dict(root=str(NEW),source_index=pin(index),files=len(list(source.iterdir())),new_full=pin(changed)),sort_keys=True))
if __name__=='__main__':main()
