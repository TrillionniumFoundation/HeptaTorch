"""Derive the reviewed complex patch on the actual six-file copy source."""
from pathlib import Path
import ast
import hashlib
import json
import runpy

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / 'logical-not-complex-v2'
COPY = HERE.parent.parent / 'precision-copy112-source110-v1'


def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())


def enc(x):
    return (json.dumps(x, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()


def put(p, b):
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        assert p.read_bytes() == b, str(p)
    else:
        with p.open('xb') as f:
            f.write(b)


def main():
    original = (OLD/'BUILD_COMPLEX_LOGICAL_NOT.py').read_bytes()
    assert pin(original) == dict(bytes=14526, sha256='c03c3ff999e023ed6c07e23393c94910511974e643dc565e0c88882c2a0c001f')
    index_raw = (HERE/'original/SOURCE_INDEX.actual.json').read_bytes()
    report_raw = (HERE/'original/SOURCE_REPORT.actual.json').read_bytes()
    assert pin(index_raw) == dict(bytes=41792, sha256='6bac3c1eaab911c690550805a45702822568c954795c2b73c5764d978505c3ad')
    assert pin(report_raw) == dict(bytes=441929, sha256='e9ed3e351a30405762278cb100cded8cb53a177531074b01c4c6f728434d2200')
    index, report = json.loads(index_raw), json.loads(report_raw)
    copy_raw = (COPY/'prepared/PATCH_WITH_WHOLE_INVERSES.json').read_bytes()
    assert pin(copy_raw) == dict(bytes=503568, sha256='c6ed583a153facb0ad09a68b15c1f3266bebaf703b7e962d533f1dca4181e1cc')
    put(HERE/'original/COPY_SEVEN_PATCH.json', copy_raw)
    put(HERE/'original/COMPLEX_THREE_PATCH.json', (OLD/'prepared/PATCH_WITH_WHOLE_INVERSES.json').read_bytes())
    for name in ['ORIGIN_SOURCE_INDEX.json', 'MEMBER_PATH_MAP.json', 'COMPLETE110_SOURCE_RELATION.json', 'COMPOSITION_INDEX.json']:
        raw = (COPY/'prepared/expected'/name).read_bytes()
        assert pin(raw) == {k:report['output_rows'][name][k] for k in ('bytes','sha256')}
        put(HERE/'original'/name, raw)
    current = original
    edits = []

    def edit(before, after):
        nonlocal current
        before, after = before.encode(), after.encode()
        assert before != after and current.count(before) == 1
        at = current.index(before)
        new = current[:at]+after+current[at+len(before):]
        edits.append(dict(offset=at, before_utf8=before.decode(), after_utf8=after.decode(),
                          whole_before=pin(current), whole_after=pin(new)))
        current = new

    edit('The baseline is the complete, actually materialized f7ec logical_not source.',
         'The baseline is the complete, actually materialized 6bac copy-seven source.')
    edit("BASE = WORK / 'precision-logical-not-v1/candidate'", "BASE = Path('/tmp/heptatorch-copy112-logical-not-combined-v1/candidate')")
    edit("INDEX = HERE.parent / 'logical-not-machine-next-v2/original/SOURCE_INDEX.actual.json'", "INDEX = HERE / 'original/SOURCE_INDEX.actual.json'")
    edit("FIXED_RUNTIME = {'bytes':15712899, 'sha256':'a03de6d65f226e790a4113b30f35af6ecbdc0085291753e63b80b2b7ef43e2c1'}", "FIXED_RUNTIME = {'bytes':15741307, 'sha256':'6116aff2d2919d4f368c875bf7bc49674180b0f3f283dd2e9e3ac744c2032b60'}")
    edit("FIXED_INDEX = {'bytes':41254, 'sha256':'f7ecf1f932293354c7e696b9d2376f19e3755b8dac9ef84bd9dd467f8c79540e'}", "FIXED_INDEX = {'bytes':41792, 'sha256':'6bac3c1eaab911c690550805a45702822568c954795c2b73c5764d978505c3ad'}")
    edit("need(pin(current)==FIXED_RUNTIME, 'exact actual f7ec runtime')", "need(pin(current)==FIXED_RUNTIME, 'exact actual 6bac runtime')")
    edit("    patch = derive_functions(original)\n", """    reviewed = json.loads((HERE/'original/COMPLEX_THREE_PATCH.json').read_bytes())
    copy_patch_raw = (HERE/'original/COPY_SEVEN_PATCH.json').read_bytes()
    need(pin(copy_patch_raw)=={'bytes':503568,'sha256':'c6ed583a153facb0ad09a68b15c1f3266bebaf703b7e962d533f1dca4181e1cc'}, 'entire seven-function source relation')
    copy_patch = json.loads(copy_patch_raw)
    need(set(reviewed['functions'])=={COMMON,FILL,VALUE}, 'exact reviewed complex function population')
    for name, row in reviewed['functions'].items():
        need(original[name]==row['before_utf8'].encode(), 'current three before bodies equal reviewed endpoints')
    need(len(copy_patch['functions'])==7 and not (set(copy_patch['functions']) & set(reviewed['functions'])), 'disjoint exact seven and three function scopes')
    for name, row in copy_patch['functions'].items():
        need(original[name]==row['after_utf8'].encode() and pin(original[name])==row['after'], 'complete seven actual copy after bodies')
    patch = derive_functions(original)
    need(patch==reviewed['functions'], 'the exact reviewed three-function derivation')
""")
    edit("candidate = Path('/tmp/heptatorch-logical-not-complex-v2/candidate')", "candidate = Path('/tmp/heptatorch-copy112-complex-logical-not-source110-v1/candidate')")
    edit("    changed = [name for name in original if original[name]!=final[name]]\n", """    preserved_copy = {}
    for name,row in copy_patch['functions'].items():
        need(final[name]==original[name]==row['after_utf8'].encode(), 'all seven full copy bodies retained')
        preserved_copy[name]={'pin':pin(final[name]),'whole_utf8':final[name].decode()}
    before_external=sum(sum(t.decode('ascii') in u['imports'] for body in u['definitions'].values() for t in B.CALL.findall(body)) for _,_,u in old_units)
    after_external=sum(sum(t.decode('ascii') in u['imports'] for body in u['definitions'].values() for t in B.CALL.findall(body)) for _,_,u in units)
    need(before_external==after_external==26562, 'whole current64 external call census')
    need((summary['functions'],summary['blocks'],summary['instructions'])==(4470,44425,211740), 'actual complete aggregate counts')
    changed = [name for name in original if original[name]!=final[name]]
""")
    edit("'schema':'r54.logical-not-complex.three-whole-functions.v1','runtime':FIXED_RUNTIME,", "'schema':'r54.copy112-complex-logical-not.three-whole-functions.v1','runtime':FIXED_RUNTIME,")
    edit("'actual_source_index':FIXED_INDEX,'functions':patch,'files':file_rows", "'actual_source_index':FIXED_INDEX,'functions':patch,'files':file_rows,\n        'copy_seven_patch':pin(copy_patch_raw),'preserved_copy_functions':preserved_copy")
    edit("'schema':'r54.logical-not-complex.complete110.v1','members':members,", "'schema':'r54.copy112-complex-logical-not.complete110.v1','members':members,")
    edit("'complete64_reads':reads,'SOURCE_qualified':False,'native_qualified':False", "'complete64_reads':reads,'before_external_calls':before_external,'after_external_calls':after_external,\n        'preserved_copy_functions':preserved_copy,'copy_seven_patch':pin(copy_patch_raw),\n        'SOURCE_qualified':False,'native_qualified':False")
    ast.parse(current)
    reverse = current
    for e in reversed(edits):
        assert pin(reverse) == e['whole_after']
        at = e['offset']; a = e['before_utf8'].encode(); b = e['after_utf8'].encode()
        assert reverse[at:at+len(b)] == b
        reverse = reverse[:at]+a+reverse[at+len(b):]
        assert pin(reverse) == e['whole_before']
    assert reverse == original
    old_ast, new_ast = ast.parse(original), ast.parse(current)
    old_fn = next(n for n in old_ast.body if isinstance(n,ast.FunctionDef) and n.name=='derive_functions')
    new_fn = next(n for n in new_ast.body if isinstance(n,ast.FunctionDef) and n.name=='derive_functions')
    assert ast.get_source_segment(original.decode(), old_fn) == ast.get_source_segment(current.decode(), new_fn)
    put(HERE/'BUILD_MERGED_COMPLEX_LOGICAL_NOT.py', current)
    put(HERE/'prepared/GENERATOR_WHOLE_INVERSE.json', enc(dict(schema='r54.copy112-complex-logical-not.generator-whole-inverse.v1', before=dict(**pin(original),whole_utf8=original.decode()), after=dict(**pin(current),whole_utf8=current.decode()), edits=edits)))
    print(json.dumps(dict(status='PASS_GENERATOR_WHOLE_INVERSE_ONLY',steps=len(edits),generator=pin(current))))
    runpy.run_path(str(HERE/'BUILD_MERGED_COMPLEX_LOGICAL_NOT.py'), run_name='__main__')


if __name__ == '__main__':
    main()
