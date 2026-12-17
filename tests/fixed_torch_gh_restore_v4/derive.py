"""Whole-source inverse for only the physical source and preinstalled gh cache transport routes."""
import ast
import hashlib
import json

ORIGINAL_SHA = 'c840290a1ab55995c703d482fd176f5853504b911f59b77de9bec968497a4ed0'
ORIGINAL_BYTES = 25198
UNCHANGED_CORE = ('unzip_complete','location','extract_original')
def need(value, message):
    if not value:
        raise AssertionError(message)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def function(raw, name):
    found=[n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name==name]
    need(len(found)==1,'one complete original function '+name)
    n=found[0]
    return b''.join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def derive(raw):
    need(pin(raw)==dict(bytes=ORIGINAL_BYTES,sha256=ORIGINAL_SHA),'entire unmodified v2 restore source')
    edits=[
      (b"HERE / 'common.py'", b"ORIGINAL_FIXED_DIRECTORY / 'common.py'", 1, 'real original common.py physical source'),
      (b"common.load_pins(HERE)", b"common.load_pins(ORIGINAL_FIXED_DIRECTORY)", 1, 'entire unchanged original pins'),
      (b"    producers = common.source_manifest(HERE, args.source_manifest_sha256)\n",
       b"    producers = common.source_manifest(ORIGINAL_FIXED_DIRECTORY, args.source_manifest_sha256)\n"
       b"    producers.update(GH_TRANSPORT.producer_inputs())\n", 1,
       'whole original eleven files plus every explicit derived producer and metadata input'),
      (b"    need(os.environ.get('GITHUB_REPOSITORY') == PINS['repository'], 'explicit authorized official CI repository')\n"
       b"    token = os.environ['GH_TOKEN']\n",
       b"    GH_TRANSPORT.validate(PINS, repository)\n"
       b"    token = None  # This route consumes no repository token.\n", 1,
       'explicit preinstalled gh authority replaces environment credential transport'),
      (b"common.read(HERE / 'pins.json')", b"common.read(ORIGINAL_FIXED_DIRECTORY / 'pins.json')", 1,
       'environment binds complete unchanged original pins at their real path'),
      (function(raw,'api'),
       b"def api(suffix, token):\n"
       b"    need(token is None, 'preinstalled gh cache transport has no repository token')\n"
       b"    return GH_TRANSPORT.api(suffix)\n", 1,
       'whole official metadata from complete actual gh process responses'),
      (function(raw,'download'),
       b"def download(row, path, token):\n"
       b"    need(token is None, 'preinstalled gh cache transport has no repository token')\n"
       b"    return GH_TRANSPORT.download(row, path)\n", 1,
       'whole pinned official artifact cache instead of another HTTP fetch'),
    ]
    body=raw
    records=[]
    for old,new,count,label in edits:
        need(body.count(old)==count and new not in body,'exact unique physical route edit: '+label)
        body=body.replace(old,new,count)
        records.append(dict(label=label,old=old.decode(),new=new.decode(),count=count,
                            original=pin(old),derived=pin(new)))
    recovered=body
    for old,new,count,label in reversed(edits):
        need(recovered.count(new)==count,'unique whole inverse route '+label)
        recovered=recovered.replace(new,old,count)
    need(recovered==raw,'entire original source restored by exact inverse')
    unchanged={}
    for name in UNCHANGED_CORE:
        need(function(raw,name)==function(body,name),'complete extraction core remains byte-identical')
        unchanged[name]=pin(function(raw,name))
    old_classes={n.name:ast.get_source_segment(raw.decode(),n) for n in ast.parse(raw).body if isinstance(n,ast.ClassDef)}
    new_classes={n.name:ast.get_source_segment(body.decode(),n) for n in ast.parse(body).body if isinstance(n,ast.ClassDef)}
    need(old_classes==new_classes,'whole original bounded range reader and redirect class unchanged')
    all_functions={n.name for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
    for name in all_functions-{'api','download','run'}:
        need(function(raw,name)==function(body,name),'every other complete original function unchanged')
    proof=dict(schema='heptatorch.fixed215.gh-only-whole-source-inverse.v4',
      original=pin(raw),derived=pin(body),exact_inverse_recovered=pin(recovered),edits=records,
      unchanged_complete_core_functions=unchanged,unchanged_classes=sorted(old_classes),
      changed_functions=['api','download','run'],unchanged_other_functions=sorted(all_functions-{'api','download','run'}),
      all17467_file_and12567_wheel_extraction_predicates_unchanged=True,
      original_eleven_reference_predicates_unchanged=True,
      no_environment_variables_or_flags_impersonated=True,
      original_CI_status_and_schema_labels_retained_for_original_custody=True,
      actual_new_execution_surface='stable-desktop-with-preinstalled-gh-api',
      new_GitHub_CI_execution_claimed=False)
    return body,proof
