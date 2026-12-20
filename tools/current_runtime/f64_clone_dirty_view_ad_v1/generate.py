"""Compose the disjoint N and dirty-view increments while preserving leaf-only rebasing."""
from pathlib import Path
import hashlib, json, re

G = Path(__file__).resolve().parent
ROOT = G.parent
W = ROOT / 'HeptaTorch-root-recovery-v1'
D = ROOT / 'compatibility776_dirty_rebase_recovery_v1'
N = W / 'f64-clone-parent-view-v1'
E = W / 'f64-matmul-view-ad-v1'
NP = Path('/run/heptatorch-root-source-recovery2-v1/prepared-clone-v1')
CP = Path('/run/heptatorch-compat-dirty-recovery-v1/parent-C-prepared-v1')
INPUTS = {}

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path, wanted=None):
    raw = path.read_bytes()
    identity = pin(raw)
    if wanted is not None:
        assert identity == wanted, str(path)
    assert str(path) not in INPUTS or INPUTS[str(path)] == identity
    INPUTS[str(path)] = identity
    return raw

def write(path, value):
    raw = value if isinstance(value, bytes) else (json.dumps(value, sort_keys=True, indent=2)+'\n').encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    assert path.read_bytes() == raw

def load_delta(directory):
    spec = json.loads(read(directory/'source-change.json'))
    edits = []
    for row in spec['edits']:
        old = read(directory/row['original_file'], row['original'])
        new = read(directory/row['replacement_file'], row['replacement'])
        edits.append((row['function'], old, new))
    helpers = [(row['function'], read(directory/row['path'], row['identity'])) for row in spec.get('new_functions', [])]
    return spec, edits, helpers

def edit(raw, changes, reverse=False):
    for name, old, new in reversed(changes) if reverse else changes:
        before, after = (new, old) if reverse else (old, new)
        assert raw.count(before) == 1, name
        raw = raw.replace(before, after, 1)
    return raw

def main():
    output = G/'delta-v1'
    output.mkdir(exist_ok=False)
    nreport = json.loads(read(NP/'source-report.json'))
    assert nreport['status'] == 'PASS_COMPLETE_SOURCE_INVERSES_AND_31_UNIT_ADMISSION'
    assert nreport['source'] == dict(bytes=11867580, sha256='4a264ffe57512b1ed960bf41d02cb860533e55406af6f2e1f528ee10862427d5')
    assert nreport['full_source'] == dict(bytes=13008559, sha256='72eb61974f3faedb46dafff42483b2eb7466944ae5cb5df7c677a7160842faa8')
    dspec, dchanges, dhelpers = load_delta(D/'delta-v2-recovered')
    nspec, nchanges, nhelpers = load_delta(N/'delta-v1')
    espec, echanges, ehelpers = load_delta(E/'delta-v2')
    assert len(dchanges)==8 and len(dhelpers)==1 and len(nchanges)==6 and len(nhelpers)==1
    assert len(echanges)==3 and not ehelpers
    assert not ({r[0] for r in dchanges} & ({r[0] for r in nchanges} | {r[0] for r in echanges}))
    old_helper = dhelpers[0][1]
    needle = b'block base(rs:mutbuf,rn:u64,rp:u64)\n'
    replacement = b'''block base(gs:mutbuf,gn:u64,gp:u64)
  lvg1:u64 = call(gs,gp) {"function":"f64leafviewad_previous_leaf_valid_v1"}
  lvg2:u64 = const() {"value":1}
  lvg3:bool = compare.eq(lvg1,lvg2)
  branch lvg3 base_source(gs,gn,gp) no()
block base_source(rs:mutbuf,rn:u64,rp:u64)
'''
    assert old_helper.count(needle)==1 and b'lvg1' not in old_helper
    helper = old_helper.replace(needle, replacement, 1)
    assert helper.replace(replacement, needle, 1) == old_helper
    old_source = read(N/'delta-v1/inverses/f64permview_source_v1.old.hepta')
    new_source = read(N/'delta-v1/inverses/f64permview_source_v1.new.hepta')
    old_call = b'"function":"f64leafviewad_previous_leaf_valid_v1"'
    new_call = b'"function":"f64cloneview_parent_v1"'
    assert old_source.count(old_call)==1 and old_source.replace(old_call,new_call,1)==new_source
    assert dict(nhelpers)['f64cloneview_parent_v1'].count(old_call)==1
    write(output/'helper-inverse/f64dirtyview_candidate_v1.previous.hepta', old_helper)
    write(output/'helpers/f64dirtyview_candidate_v1.hepta', helper)
    spec = json.loads(json.dumps(dspec))
    spec['schema'] = 'heptatorch.clone-dirty-view-combination.delta.v1'
    spec['previous'] = nreport['source']
    spec['new_functions'][0]['identity'] = pin(helper)
    spec['source_rules']['full_old_leaf_predicate_explicit_before_N_source'] = True
    spec['source_rules']['ordinary_clone_views_keep_N_behavior'] = True
    for row, (name, old, new) in zip(spec['edits'], dchanges):
        assert row['function']==name
        write(output/row['original_file'], old)
        write(output/row['replacement_file'], new)
    compositions = []
    for filename, identity in [('runtime.hepta', nreport['source']), ('full-aggregate.hepta', nreport['full_source'])]:
        native_parent = read(NP/filename, identity)
        base_c = read(CP/filename)
        expected_c = dict(bytes=11856163,sha256='926250861e2ee4ec96d0abd0ec469e83229fd713c7d088dd06599d9ce015f4b8') if filename=='runtime.hepta' else dict(bytes=12997142,sha256='d1caba58814172741d56c96c827c67a840384fe3e3ce3e68a91db5b553c0f55e')
        assert pin(base_c)==expected_c
        clone_tail = b''.join(body for name,body in nhelpers)
        reconstructed_n = edit(edit(base_c, echanges), nchanges) + clone_tail
        assert reconstructed_n == native_parent
        current = edit(native_parent, dchanges) + helper
        reordered = edit(edit(edit(base_c, dchanges), echanges), nchanges) + clone_tail + helper
        assert current == reordered
        assert current.endswith(helper)
        inverse_n = edit(current[:-len(helper)], dchanges, reverse=True)
        assert inverse_n == native_parent and inverse_n.endswith(clone_tail)
        inverse_c = edit(edit(inverse_n[:-len(clone_tail)], nchanges, reverse=True), echanges, reverse=True)
        assert inverse_c == base_c
        count = len(re.findall(rb'^fn ', current, re.M))
        assert count == (3747 if filename=='runtime.hepta' else 3951)
        compositions.append(dict(file=filename, parent=pin(native_parent), base_C=pin(base_c), current=pin(current),
                                 functions=count, complete_parent_inverse=True, complete_C_inverse=True,
                                 complete_disjoint_change_order_equal=True))
    write(output/'source-change.json', spec)
    prior = read(D/'prepare.py', dict(bytes=10024,sha256='71787415d7eaa5b60f50dd9268bab85a5fbe30c5035c14eb9ff3175393a6c771'))
    replacements = [
        ('926250861e2ee4ec96d0abd0ec469e83229fd713c7d088dd06599d9ce015f4b8',nreport['source']['sha256']),
        ('d1caba58814172741d56c96c827c67a840384fe3e3ce3e68a91db5b553c0f55e',nreport['full_source']['sha256']),
        ('f64_version_dirty_view_rebase_native_v1','f64_clone_dirty_view_combination_native_v1'),
        ('heptatorch.f64-version-dirty-view-rebase.source.v1','heptatorch.f64-clone-dirty-view-combination.source.v1')]
    prepared = prior
    for old,new in replacements:
        assert prepared.count(old.encode())==1
        prepared = prepared.replace(old.encode(),new.encode(),1)
    back = prepared
    for old,new in reversed(replacements):
        assert back.count(new.encode())==1
        back = back.replace(new.encode(),old.encode(),1)
    assert back==prior
    write(G/'prepare.py', prepared)
    write(G/'prepare-derivation.json', dict(before=pin(prior),after=pin(prepared),replacements=replacements,whole_inverse=True,all_admission_predicates_and_limits_unchanged=True))
    assert all(pin(Path(path).read_bytes())==identity for path,identity in INPUTS.items())
    report = dict(schema='heptatorch.clone-dirty-view-combination.source-composition.v1',
                  status='PASS_WHOLE_SOURCE_COMPOSITION_AND_INVERSES', compositions=compositions,
                  previous_helper=pin(old_helper), new_helper=pin(helper), helper_change=dict(before=needle.decode(),after=replacement.decode()),
                  explicit_old_leaf_predicate=True, old_N_source_difference_exactly_one_callee=True,
                  changed_existing_N_functions=8, added_N_functions=1, whole_function_relocation_requests=spec['whole_function_relocation_requests'],
                  inputs=INPUTS, all_inputs_unchanged=True, native_executed=False,
                  prior_physical_qualification_transferred=False, limits_relaxed=False)
    write(G/'composition-report.json', report)
    print(json.dumps({k:v for k,v in report.items() if k not in ('inputs','helper_change')},sort_keys=True),flush=True)

if __name__ == '__main__':
    main()
