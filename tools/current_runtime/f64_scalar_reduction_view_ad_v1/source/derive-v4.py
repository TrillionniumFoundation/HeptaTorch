from pathlib import Path
import hashlib
import json

W = Path(__file__).resolve().parent
out = W / 'source-v4'
out.mkdir(exist_ok=False)
old = (W / 'source-v3/generate.py').read_text()
extra = (W / 'augment-v4.py').read_text()
text = old.replace('\ndef main():\n', '\n' + extra + '\n\ndef main():\n', 1)
text = text.replace("('f64permview_relation_v1', make_relation)", "('f64permview_relation_v1', make_relation_v4)")
text = text.replace("('f64mixed3128_linear_step', make_linear_step)", "('f64mixed3128_linear_step', make_linear_step_v4)")
text = text.replace("        ('f64mixed3128_linear_step', make_linear_step_v4),\n", "        ('f64mixed3128_linear_step', make_linear_step_v4),\n        ('rankn_views_admit', make_shape_admit_v4),\n        ('rankn_shape_views_descriptor', make_shape_descriptor_v4),\n")
text = text.replace("        ('f64scalarview_broadcast_v1', make_broadcast(), 'scan3920v1_18'),\n", "        ('f64scalarview_broadcast_v1', make_broadcast(), 'scan3920v1_18'),\n        ('f64scalarview_shape_source_v1', make_shape_source_v4(), 'scan3920v1_05'),\n")
(out / 'generate.py').write_text(text)
m = (W / 'source-v3/materialize.py').read_text()
m = m.replace('nine exact scalar-view bodies and three helpers', 'eleven exact scalar-view bodies and four helpers')
m = m.replace("delta['added_functions'] == 3", "delta['added_functions'] == 4")
m = m.replace('assert len(additions) == 3', 'assert len(additions) == 4')
m = m.replace("'f64ad_chain_check', 'f64mixed3128_linear_step']", "'f64ad_chain_check', 'f64mixed3128_linear_step', 'rankn_views_admit', 'rankn_shape_views_descriptor']")
m = m.replace("['scan3920v1_03', 'scan3920v1_04', 'scan3920v1_18']", "['scan3920v1_03', 'scan3920v1_04', 'scan3920v1_05', 'scan3920v1_08', 'scan3920v1_11', 'scan3920v1_18']")
(out / 'materialize.py').write_text(m)
sha = lambda b: hashlib.sha256(b).hexdigest()
sources = [W/'source-v3/generate.py', W/'source-v3/materialize.py', W/'augment-v4.py', Path(__file__)]
report = dict(schema='heptatorch.scalar-view.successor-derivation.v4',
    basis_source='6c5e734a3821ffae4b55b0b5e94e83e355785accb488b55415232ec007ca1ba1',
    frozen_failed_source='e0af7864e58c2b6c80b8e26a63976c37f20a4140432f163b24d90004b362af09',
    failure_job='1a294c9e447-d253-6e7', failure='unit18 compiler exit2; no new ELF',
    changes=11, additions=4,
    sources={str(p):dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for p in sources},
    generated={p.name:dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for p in out.glob('*.py')},
    scope='bounded scalar root and count=1 immediate-parent view chains; existing limits unchanged',
    native_executed=False, source33_qualified=False, default_qualified=False)
(out/'derivation.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps(report['generated'],sort_keys=True))
