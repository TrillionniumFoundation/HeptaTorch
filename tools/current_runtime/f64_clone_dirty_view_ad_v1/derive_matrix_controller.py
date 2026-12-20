"""Derive a new orchestration identity without changing any frozen test case."""
from pathlib import Path
import hashlib, json

G = Path(__file__).resolve().parent
D = G.parent/'compatibility776_dirty_rebase_recovery_v1'

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def main():
    original = (D/'run_frozen403.py').read_bytes()
    assert pin(original)==dict(bytes=10140,sha256='933570045aea70e3555e39c12a3499368e1d195332a9ace3a402b5ac54227a42')
    source = original.decode()
    replacements = [
        ('"""Fresh physical execution of frozen 32 new and 371 prior native cases."""',
         '"""Fresh combination: frozen 493 prior cases and 42 independent interactions."""'),
        ("    R = Path(__file__).resolve().parent\n    workspace = R.parent\n",
         "    G = Path(__file__).resolve().parent\n    workspace = G.parent\n    R = workspace / 'compatibility776_dirty_rebase_recovery_v1'\n"),
        ('    before = {}\n',
         "    N = workspace / 'HeptaTorch-root-recovery-v1/f64-clone-parent-view-v1'\n"
         "    E = workspace / 'HeptaTorch-root-recovery-v1/f64-matmul-view-ad-v1'\n"
         "    expected_pins.update({\n"
         "        G/'check_interactions.py': '8c91541493d089eaeb57a86898a967f74f87582a2651b17ca89832768daf05fb',\n"
         "        G/'frozen-interactions42.json': '11fabacd7dc07faf242d904fa78839cff3b41dd7c081ce6e010adcddf97f95c4',\n"
         "        N/'check_native.py': '26548cebc8433b9f1ed79eb425b50ee2f5a7ea19a3ec2e063104a64250ca76e2',\n"
         "        N/'check_matmul.py': 'a0b2483dd97cf755cbb36e1ceb693cbfc624cf2568e2d5432e06ee5032cb9853',\n"
         "        E/'check_native.py': 'a38682c03592a09f5c2a08ebf17503599309010ef47e6ff7c7679763ee3836e6',\n"
         "    })\n    before = {}\n"),
        ("    assert runtime == dict(bytes=11870837, sha256='9d92c0cac5bd623aec3ce4d3b829942897205ba1d8f1be5505727d394d833420')",
         "    assert runtime == dict(bytes=11882484, sha256='0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3')"),
        ("    for name, count, runner in [('lifecycle22', 22, runner22), ('f64-controls4', 4, runner4)]:\n",
         "    definitions += [\n"
         "        ('matmul18',18,base+[str(E/'check_native.py')]+with_runtime),\n"
         "        ('clone36',36,base+[str(N/'check_native.py')]+with_runtime),\n"
         "        ('clone-matmul36',36,base+[str(N/'check_matmul.py')]+with_runtime),\n"
         "        ('interactions42',42,base+[str(G/'check_interactions.py')]+with_runtime),\n"
         "    ]\n"
         "    for name, count, runner in [('lifecycle22', 22, runner22), ('f64-controls4', 4, runner4)]:\n"),
        ('fresh-dirty-rebase-v1-frozen-', 'fresh-clone-dirty-combination-v1-frozen-'),
        ('          expected_new_cases=32, expected_old_cases=371, stages=',
         '          expected_interaction_cases=42, expected_prior_cases=493, stages='),
        ("    success = unchanged and matrix_unchanged and all(row['status'] == 'PASS' for row in rows)\n",
         "    interactions_exact = (a.output/'interactions42/frozen-expected-matrix.json').read_bytes() == (G/'frozen-interactions42.json').read_bytes()\n"
         "    success = unchanged and matrix_unchanged and interactions_exact and all(row['status'] == 'PASS' for row in rows)\n"),
        ('heptatorch.version-dirty-view-rebase.fresh-physical-403.v1',
         'heptatorch.clone-dirty-view-combination.fresh-physical-535.v1'),
        ('                  expected_new_cases=32, expected_old_cases=371, expected_cases=403,\n',
         '                  expected_interaction_cases=42, expected_prior_cases=493, expected_cases=535,\n'
         '                  frozen42_matrix_exact=interactions_exact, frozen_groups=dict(C371=371,dirty32=32,E18=18,N72=72),\n'),
    ]
    for old,new in replacements:
        assert source.count(old)==1, old
        source=source.replace(old,new,1)
    current=source.encode()
    back=source
    for old,new in reversed(replacements):
        assert back.count(new)==1, new
        back=back.replace(new,old,1)
    assert back.encode()==original
    compile(current,'run_frozen535.py','exec')
    with (G/'run_frozen535.py').open('xb') as stream:
        stream.write(current)
    with (G/'runner-derivation.json').open('x') as stream:
        json.dump(dict(schema='heptatorch.clone-dirty-view.regression-controller-derivation.v1',
                       before=pin(original),after=pin(current),replacements=replacements,
                       whole_inverse=True,original_case_assertions_modified=False,
                       prior_case_count=493,new_independent_interaction_count=42),stream,sort_keys=True,indent=2)
        stream.write('\n')
    print(json.dumps(dict(status='PASS_EXACT_CONTROLLER_DERIVATION',before=pin(original),after=pin(current)),sort_keys=True))

if __name__=='__main__':
    main()
