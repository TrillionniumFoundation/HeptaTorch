"""Complete unedited original logical147 aggregate qualifier."""
import ast,builtins,hashlib,json,symtable
from pathlib import Path
from common2019_original35_v1.binding import SOURCE,IMAGE,require
ROOT=Path(__file__).resolve().parents[2]
SOURCE_SHA='ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618'
def qualify_logical(report, build_sha, directory, inputs):
    require(report['schema'] == 'heptatorch.logical-reductions.qualification.v1'
            and report['status'] == 'PASS' and report['actual_build_sha256'] == build_sha
            and report['source_sha256'] == SOURCE and report['native_sha256'] == IMAGE,
            'logical reductions must qualify the same complete current build')
    require(report['cases'] == 147 and report['packet_controls'] == 18
            and report['allocation_controls'] == 2 and report['native_children'] == 150
            and report['native_executed'] is True and report['torch_executed'] is False
            and report['all_native_EOF'] is True and report['all_inputs_unchanged'] is True,
            'all logical cases, packet controls, real allocation failures and children are required')
    runner = report['runner']
    require(runner['started'] is True and runner['exit_code'] == 0
            and runner['stdout_EOF'] is True and runner['stderr_EOF'] is True
            and runner['stderr_bytes'] == 0 and not runner.get('timed_out')
            and not runner.get('forced_cleanup'), 'complete actual logical runner process')
    raw = inputs.bind(directory / 'native/report.json', report['native_report_sha256'])
    native = json.loads(raw)
    require(native['status'] == 'PASS' and native['cases'] == native['expected_cases'] == 147
            and len(native['rows']) == 147 and all(row['status'] == 'PASS' for row in native['rows'])
            and native['native_sha256'] == IMAGE and native['source_sha256'] == SOURCE,
            'all actual native logical comparisons')
    reference = inputs.bind(directory / 'reference.json', report['reference_sha256'])
    require(json.loads(reference)['status'] == 'OBSERVED' and report['full_pytorch_rewrite_complete'] is False
            and report['schema_closure'] is False, 'independent logical reference and finite scope')
    return dict(cases=147, frames=report['frames'], assertions=report['total_checks'],
                native_sessions=150, packet_controls=18, allocation_controls=2)

def verify_original_qualifier():
    source=(ROOT/"tests/qualify_current_runtime.py").read_text()
    assert hashlib.sha256(source.encode()).hexdigest()==SOURCE_SHA
    own=Path(__file__).read_text()
    a=[n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=="qualify_logical"]
    b=[n for n in ast.parse(own).body if isinstance(n,ast.FunctionDef) and n.name=="qualify_logical"]
    assert len(a)==len(b)==1 and ast.get_source_segment(source,a[0])==ast.get_source_segment(own,b[0])
    assert ast.dump(a[0],include_attributes=False)==ast.dump(b[0],include_attributes=False)
    table=symtable.symtable(own,str(Path(__file__)),"exec")
    scope=next(t for t in table.get_children() if t.get_name()=="qualify_logical")
    external={s.get_name() for s in scope.get_symbols() if s.is_global() and s.is_referenced()}
    assert all(name in globals() or hasattr(builtins,name) for name in external),external
    return dict(status="PASS_WHOLE_ORIGINAL_LOGICAL147_AGGREGATE_QUALIFIER_SOURCE",source_sha256=SOURCE_SHA,
                original_global_dependencies_resolved=sorted(external))
