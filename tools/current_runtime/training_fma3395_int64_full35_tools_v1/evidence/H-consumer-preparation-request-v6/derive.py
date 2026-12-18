import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
P = ROOT / 'repository/tools/current_runtime/training_fma3395_int64_full35_tools_v1'
E = P / 'evidence/H-consumer-preparation-request-v6'
E.mkdir(parents=True, exist_ok=True)
base = (ROOT / 'basis-controller-v5.py').read_bytes()
assert hashlib.sha256(base).hexdigest() == 'b3b3c8c93cde639024c9579298c830ba82b40f88f073bfd78b660cae92b1d7d5'
req = json.loads((ROOT / 'basis-request-v5.json').read_bytes())
payload = json.loads(req['stdin'])
text = base.decode()
edits = []

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))

def enc(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def change(label, before, after):
    global text
    assert text.count(before) == 1 and before != after
    text = text.replace(before, after, 1)
    edits.append(dict(label=label, before=before, after=after, count=1))

change('new independent preparation output',
       'OUT=Path("/tmp/HeptaTorch-I64-full35-consumer-preparation-v5")',
       'OUT=Path("/tmp/HeptaTorch-I64-full35-consumer-preparation-v6")')
change('new complete prepared tree, prior v5 untouched',
       'PREPARED=Path("/tmp/HeptaTorch-I64-full35-consumer-prepared-v5")',
       'PREPARED=Path("/tmp/HeptaTorch-I64-full35-consumer-prepared-v6")')
change('distinct explicit request schema',
       'payload["schema"]=="heptatorch.actual3395fma-I64.complete-original206-consumer-request.v5"',
       'payload["schema"]=="heptatorch.actual3395fma-I64.complete-original206-consumer-request.v6"')
files = {}
for path in sorted(P.iterdir()):
    if path.is_file():
        raw = path.read_bytes()
        relative = path.relative_to(ROOT / 'repository').as_posix()
        files[relative] = dict(**pin(raw), mode=0o644, content=raw.decode())
common = ROOT / 'repository/tools/current_runtime/generator131_full35_tools_v1/common.py'
files[common.relative_to(ROOT / 'repository').as_posix()] = dict(**pin(common.read_bytes()), mode=0o644, content=common.read_text())
payload['TOOLS_sources'] = files
payload['schema'] = 'heptatorch.actual3395fma-I64.complete-original206-consumer-request.v6'
payload['profile_arguments'] = [x.replace('/tmp/HeptaTorch-I64-full35-consumer-preparation-v5/',
                                        '/tmp/HeptaTorch-I64-full35-consumer-preparation-v6/')
                                for x in payload['profile_arguments']]
names = sorted(files)
install = '''        report["complete_I64_FE_sources"]=FE_copies;save()
        TOOL_sources=payload["TOOLS_sources"]
        need(sorted(TOOL_sources)==%r,"complete original tool source adaptation closure")
        tool_copies={}
        for relative,want in sorted(TOOL_sources.items()):
            rel=Path(relative);need(not rel.is_absolute() and ".." not in rel.parts and want["mode"]==0o644,"declared relative tool source and mode")
            raw=want["content"].encode();need(pin(raw)=={k:want[k] for k in ("bytes","sha256")},"entire original tool source bytes")
            path=ROOT/rel;row=write(path,raw,existing=True);inputs[str(path)]=row;tool_copies[relative]=row
            if relative.endswith(".py"):compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
        report["complete_original_Generator_tool_sources"]=tool_copies;save()
''' % names
change('preserve all previous sources and add the closed original tool adapter',
       '        report["complete_I64_FE_sources"]=FE_copies;save()\n', install)
lock = sha((P / 'source-lock.json').read_bytes())
stage = '''        tool_package=ROOT/"tools/current_runtime/training_fma3395_int64_full35_tools_v1"
        stage("complete-original-Generator-tool-source",[sys.executable,"-I","-S","-B",str(tool_package/"check_source.py"),
              "--expected-source-lock-sha256",%r,"--output",str(OUT/"Generator-source-proof")],60)
        for name in ("prepare_execution.py","check_source.py"):
            stage("help-original-Generator-"+name[:-3],[sys.executable,"-I","-S","-B",str(tool_package/name),"--help"],30)
        cold_entry=ROOT/CURRENT_PACKAGE/"profile.py"
''' % lock
change('full source proof before unchanged cold/preparation stages',
       '        cold_entry=ROOT/CURRENT_PACKAGE/"profile.py"\n', stage)
change('whole prepared-source successor with complete appended206 ledger',
       'stage("prepare-original206",[sys.executable,"-I","-S","-B",str(FE_package/"prepare_execution.py"),',
       'stage("prepare-original206",[sys.executable,"-I","-S","-B",str(tool_package/"prepare_execution.py"),')
change('record the original tool proof while retaining every old gate',
       '        report.update(preparation=row);save()\n',
       '        need(p["complete_independent_generator_tool_source_inverse"]["every_original_case_control_and_comparison_preserved"] is True,"full original tool observer proof remains mandatory")\n'
       '        report.update(preparation=row,complete_original_Generator_tool_observer_inverse=p["complete_independent_generator_tool_source_inverse"]);save()\n')
current = text.encode()
reverse = text
for row in reversed(edits):
    assert reverse.count(row['after']) == 1
    reverse = reverse.replace(row['after'], row['before'], 1)
assert reverse.encode() == base
old_defs = {n.name: ast.get_source_segment(base.decode(), n) for n in ast.parse(base).body if isinstance(n, ast.FunctionDef)}
new_defs = {n.name: ast.get_source_segment(text, n) for n in ast.parse(current).body if isinstance(n, ast.FunctionDef)}
assert old_defs.keys() == new_defs.keys()
assert [name for name in old_defs if old_defs[name] != new_defs[name]] == ['main']
old_stage = [n for n in ast.walk(ast.parse(base)) if isinstance(n, ast.FunctionDef) and n.name == 'stage']
new_stage = [n for n in ast.walk(ast.parse(current)) if isinstance(n, ast.FunctionDef) and n.name == 'stage']
assert len(old_stage) == len(new_stage) == 1
assert ast.get_source_segment(base.decode(), old_stage[0]) == ast.get_source_segment(text, new_stage[0])
compile(current, 'controller-v6.py', 'exec', dont_inherit=True, optimize=0)
req['args'][4] = text
req['stdin'] = enc(payload).decode()
req['idempotency_key'] = 'heptatorch-I64-full35-complete-consumer-preparation-v6-20261216'
assert len(req['stdin'].encode()) < 1 << 20
assert (req['timeout_seconds'], req['memory_max_bytes'], req['cpu_quota_percent'], req['nice']) == (5700, 3221225472, 200, 10)
proof = dict(schema='heptatorch.full35-I64-original-tools.controller-whole-inverse.v1',
             original=pin(base), derived=pin(current), edits=edits, whole_file_inverse_exact=True,
             all_original_top_level_helpers_unchanged=True, complete_original_nested_stage_unchanged=True,
             original_resource_and_timeout_predicates_unchanged=True, original_V5_outputs_unmodified=True,
             all_original_failed_and_unknown_history_unchanged=True, source_only=True)
for name, raw in [('basis-controller-v5.py', base), ('controller.py', current),
                  ('source-payload.json', enc(payload)), ('request.json', enc(req)),
                  ('whole-original-controller-inverse.json', enc(proof)),
                  ('derive.py', Path(__file__).read_bytes())]:
    (E / name).write_bytes(raw)
print(json.dumps(dict(source_files=len(files), stdin_bytes=len(req['stdin'].encode()), controller=pin(current),
                     request=pin(enc(req)), inverse_edits=len(edits)), sort_keys=True))
