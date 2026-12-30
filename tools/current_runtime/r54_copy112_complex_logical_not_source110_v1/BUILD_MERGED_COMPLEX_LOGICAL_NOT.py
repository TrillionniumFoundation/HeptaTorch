"""Isolated complex logical_not HIA candidate; no native/SOURCE qualification.

The baseline is the complete, actually materialized 6bac copy-seven source.
Only three function bodies and their runtime/unit/manifest containers change.
"""
from pathlib import Path
import ast
import hashlib
import importlib.util
import json
import re

HERE = Path(__file__).resolve().parent
WORK = HERE.parent.parent
BASE = Path('/tmp/heptatorch-copy112-logical-not-combined-v1/candidate')
INDEX = HERE / 'original/SOURCE_INDEX.actual.json'
BUILDER = WORK / 'r54-smallint-classify-v1/ORIGINAL_BUILD.py'
RUNTIME = 'source82/tools/current_runtime/source/runtime.hepta'
UNIT = 'source82/tools/current_runtime/source/units/scan3920v1_08.hepta'
MANIFEST = 'source82/tools/current_runtime/source/manifest.json'
COMMON = 'rankn_logical_not_common_tensor'
FILL = 'rankn_logical_not_fill'
VALUE = 'rankn_logical_not_value'
FIXED_RUNTIME = {'bytes':15741307, 'sha256':'6116aff2d2919d4f368c875bf7bc49674180b0f3f283dd2e9e3ac744c2032b60'}
FIXED_INDEX = {'bytes':41792, 'sha256':'6bac3c1eaab911c690550805a45702822568c954795c2b73c5764d978505c3ad'}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return {'bytes':len(raw), 'sha256':hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        need(path.read_bytes()==raw, 'existing output differs: '+str(path))
    else:
        with path.open('xb') as f:
            f.write(raw)


def functions(raw):
    return {m[1].decode():m.group() for m in re.finditer(
        rb'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n', raw, re.M|re.S)}


def replace(raw, before, after, rows):
    before, after = before.encode(), after.encode()
    need(before!=after and raw.count(before)==1, 'unique complete replacement')
    offset = raw.index(before)
    out = raw[:offset]+after+raw[offset+len(before):]
    rows.append({'offset':offset, 'before_utf8':before.decode(),
                 'after_utf8':after.decode(), 'whole_before':pin(raw), 'whole_after':pin(out)})
    return out


def replay(raw, rows, reverse=False):
    for row in reversed(rows) if reverse else rows:
        before, after = ('after','before') if reverse else ('before','after')
        need(pin(raw)==row['whole_'+before], 'complete replay input pin')
        old, new = row[before+'_utf8'].encode(), row[after+'_utf8'].encode()
        offset = row['offset']
        need(raw[offset:offset+len(old)]==old, 'complete replay exact span')
        raw = raw[:offset]+new+raw[offset+len(old):]
        need(pin(raw)==row['whole_'+after], 'complete replay output pin')
    return raw


def derive_functions(original):
    patch = {}
    common = original[COMMON]
    edits = []
    for prefix, target, fallback in (
        ('ln', 'admit_right', 'start'),
        ('lr', 'geometry', 'legacy_admit_right'),
    ):
        args = ','.join(prefix+'_'+x for x in ('s','left','right','action'))
        before = '  branch '+prefix+'_small '+target+'('+args+') '+fallback+'('+args+')\n'
        after = '''  P_c64:u64 = const() {"value":7}
  P_c128:u64 = const() {"value":8}
  P_is_c64:bool = compare.eq(P_dtype,P_c64)
  P_is_c128:bool = compare.eq(P_dtype,P_c128)
  P_complex:bool = bool.or(P_is_c64,P_is_c128)
  P_unary_admitted:bool = bool.or(P_small,P_complex)
'''.replace('P_',prefix+'_')
        after += '  branch '+prefix+'_unary_admitted '+target+'('+args+') '+fallback+'('+args+')\n'
        common = replace(common, before, after, edits)
    need(common.split(b'block geometry',1)[1]==original[COMMON].split(b'block geometry',1)[1],
         'complete geometry/allocation/Bool/Owner/failure suffix unchanged')
    patch[COMMON] = {'before':pin(original[COMMON]), 'after':pin(common),
                     'before_utf8':original[COMMON].decode(), 'after_utf8':common.decode(), 'edits':edits}

    fill = original[FILL]
    edits = []
    before = '''  v76:u64 = call(v43,v63,v50) {"function":"typed_load"}
  v77:u64 = call(v43,v69,v50) {"function":"typed_load"}
'''
    after = '''  cx_dtype:u64 = const() {"value":8}
  cx_wide:bool = compare.eq(v49,cx_dtype)
  cx_lane:u64 = const() {"value":8}
  cx_width:u64 = select(cx_wide,cx_lane,v50)
  cx_imag:u64 = int.add.wrap(v63,cx_lane)
  cx_second:u64 = select(cx_wide,cx_imag,v69)
  v76:u64 = call(v43,v63,cx_width) {"function":"typed_load"}
  v77:u64 = call(v43,cx_second,cx_width) {"function":"typed_load"}
'''
    fill = replace(fill, before, after, edits)
    need(fill.split(b'  v79:u64',1)[1]==original[FILL].split(b'  v79:u64',1)[1],
         'complete Bool store/error/loop suffix unchanged')
    patch[FILL] = {'before':pin(original[FILL]), 'after':pin(fill),
                   'before_utf8':original[FILL].decode(), 'after_utf8':fill.decode(), 'edits':edits}

    value = original[VALUE]
    edits = []
    before = '  branch lv_small integer_zero(lv_raw) start(lv_raw,lv_other,lv_dtype,lv_action,lv_reserved,lv_index)\n'
    after = '  branch lv_small integer_zero(lv_raw) complex_check(lv_raw,lv_other,lv_dtype,lv_action,lv_reserved,lv_index)\n'
    value = replace(value, before, after, edits)
    before = 'block start(v0:u64,v1:u64,v2:u64,v3:u64,v4:u64,v5:u64)\n'
    after = '''block complex_check(cc_raw:u64,cc_other:u64,cc_dtype:u64,cc_action:u64,cc_reserved:u64,cc_index:u64)
  cc_c64:u64 = const() {"value":7}
  cc_c128:u64 = const() {"value":8}
  cc_is_c64:bool = compare.eq(cc_dtype,cc_c64)
  cc_is_c128:bool = compare.eq(cc_dtype,cc_c128)
  cc_complex:bool = bool.or(cc_is_c64,cc_is_c128)
  branch cc_complex complex_zero(cc_raw,cc_other,cc_is_c128) start(cc_raw,cc_other,cc_dtype,cc_action,cc_reserved,cc_index)
block complex_zero(cz_real:u64,cz_imag:u64,cz_wide:bool)
  cz_pair_mask:u64 = const() {"value":9223372034707292159}
  cz_lane_mask:u64 = const() {"value":9223372036854775807}
  cz_both:u64 = bit.or(cz_real,cz_imag)
  cz_word:u64 = select(cz_wide,cz_both,cz_real)
  cz_mask:u64 = select(cz_wide,cz_lane_mask,cz_pair_mask)
  cz_magnitude:u64 = bit.and(cz_word,cz_mask)
  jump integer_zero(cz_magnitude)
'''+before
    value = replace(value, before, after, edits)
    need(value.split(b'block integer_zero',1)[1].split(b'block complex_check',1)[0]
         == original[VALUE].split(b'block integer_zero',1)[1].split(b'block start',1)[0],
         'complete original integer result body unchanged')
    need(value.split(b'block start',1)[1]==original[VALUE].split(b'block start',1)[1],
         'complete original mixed-compare fallback unchanged')
    patch[VALUE] = {'before':pin(original[VALUE]), 'after':pin(value),
                    'before_utf8':original[VALUE].decode(), 'after_utf8':value.decode(), 'edits':edits}
    for name,row in patch.items():
        need(replay(original[name],row['edits'])==row['after_utf8'].encode(), 'whole function forward')
        need(replay(row['after_utf8'].encode(),row['edits'],True)==original[name], 'whole function inverse')
    return patch


def derive():
    current = (BASE/RUNTIME).read_bytes()
    need(pin(current)==FIXED_RUNTIME, 'exact actual 6bac runtime')
    index_raw = INDEX.read_bytes()
    need(pin(index_raw)==FIXED_INDEX, 'exact actual SOURCE_INDEX')
    client_raw = (BASE/'client14/heptatorch/_tensor.py').read_bytes()
    tree = ast.parse(client_raw)
    enum = [node for node in tree.body if isinstance(node,ast.ClassDef) and node.name=='DType']
    need(len(enum)==1, 'actual complete client DType declaration')
    values = {node.targets[0].id:ast.literal_eval(node.value) for node in enum[0].body
              if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)}
    need(values['complex64']==7 and values['complex128']==8, 'actual client complex dtype identities')
    put(HERE/'prepared/ACTUAL_DTYPE_IDENTITY.json',enc({'client':pin(client_raw),
        'complex64':values['complex64'],'complex128':values['complex128'],
        'complete_enum':values,'actual_source_index':FIXED_INDEX}))
    original = functions(current)
    need(len(original)==4470, 'full original function population')
    reviewed = json.loads((HERE/'original/COMPLEX_THREE_PATCH.json').read_bytes())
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
    source_files = sorted(x for x in BASE.rglob('*') if x.is_file())
    need(len(source_files)==110, 'exact complete110 baseline')
    candidate = Path('/tmp/heptatorch-copy112-complex-logical-not-source110-v1/candidate')
    for path in source_files:
        rel = path.relative_to(BASE).as_posix()
        if rel not in (RUNTIME,UNIT,MANIFEST):
            put(candidate/rel,path.read_bytes())
    file_rows = {}
    for rel in (RUNTIME,UNIT):
        old = (BASE/rel).read_bytes()
        new = old
        edits = []
        for row in patch.values():
            new = replace(new,row['before_utf8'],row['after_utf8'],edits)
        need(replay(old,edits)==new and replay(new,edits,True)==old, 'entire container positive/inverse')
        put(candidate/rel,new)
        file_rows[rel] = {'before':pin(old),'after':pin(new),'edits':edits}
    spec = importlib.util.spec_from_file_location('original64_complex_logical_not',BUILDER)
    B = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(B)
    old_m = (BASE/MANIFEST).read_bytes()
    m = json.loads(old_m)
    need(enc(m)==old_m, 'exact canonical original manifest')
    parsed = B.parse_source((candidate/RUNTIME).read_bytes())
    m['runtime']['sha256'] = file_rows[RUNTIME]['after']['sha256']
    for key in ('functions','blocks','instructions'):
        m['runtime'][key] = parsed[key]
    owners = [x for x in m['units'] if x['name']=='scan3920v1_08']
    need(len(owners)==1, 'unique unchanged owner unit')
    owners[0]['sha256'] = file_rows[UNIT]['after']['sha256']
    new_m = enc(m)
    put(candidate/MANIFEST,new_m)
    file_rows[MANIFEST] = {'before':pin(old_m),'after':pin(new_m),
                           'before_utf8':old_m.decode(),'after_utf8':new_m.decode()}
    reads = []
    def read(path,sha):
        raw = path.read_bytes()
        need(hashlib.sha256(raw).hexdigest()==sha, 'original builder full input SHA')
        reads.append({'path':str(path),**pin(raw)})
        return raw
    _,units,summary = B.check_sources(m,candidate/'source82/tools/current_runtime/source',read)
    _,old_units,old_summary = B.check_sources(json.loads(old_m),BASE/'source82/tools/current_runtime/source',read)
    need(summary['functions']==4470 and summary['units_planned']==64, 'original full population')
    need(summary['module_dependencies']==old_summary['module_dependencies'], 'complete dependency DAG unchanged')
    for (_,_,old),(_,_,new) in zip(old_units,units):
        need(old['signatures']==new['signatures'], 'all64 complete ABI/effects')
        need(old['imports']==new['imports'] and old['exports']==new['exports'], 'all64 original ordered declarations')
    final = functions((candidate/RUNTIME).read_bytes())
    preserved_copy = {}
    for name,row in copy_patch['functions'].items():
        need(final[name]==original[name]==row['after_utf8'].encode(), 'all seven full copy bodies retained')
        preserved_copy[name]={'pin':pin(final[name]),'whole_utf8':final[name].decode()}
    before_external=sum(sum(t.decode('ascii') in u['imports'] for body in u['definitions'].values() for t in B.CALL.findall(body)) for _,_,u in old_units)
    after_external=sum(sum(t.decode('ascii') in u['imports'] for body in u['definitions'].values() for t in B.CALL.findall(body)) for _,_,u in units)
    need(before_external==after_external==26562, 'whole current64 external call census')
    need((summary['functions'],summary['blocks'],summary['instructions'])==(4470,44425,211740), 'actual complete aggregate counts')
    changed = [name for name in original if original[name]!=final[name]]
    need(set(changed)=={COMMON,FILL,VALUE}, 'only three complete function changes')
    members = []
    for path in source_files:
        rel = path.relative_to(BASE).as_posix()
        old,new = path.read_bytes(),(candidate/rel).read_bytes()
        members.append({'member':rel,'before':pin(old),'after':pin(new),'changed':old!=new})
    need(sum(x['changed'] for x in members)==3, 'exactly three changed files')
    expected = {}
    def visit(value):
        if isinstance(value,dict):
            if all(k in value for k in ('path','bytes','sha256')) and '/candidate/' in value['path']:
                rel=value['path'].split('/candidate/',1)[1]
                if rel in {x['member'] for x in members}:
                    need(rel not in expected or expected[rel]=={'bytes':value['bytes'],'sha256':value['sha256']},'consistent original index member')
                    expected[rel]={'bytes':value['bytes'],'sha256':value['sha256']}
            for child in value.values():visit(child)
        elif isinstance(value,list):
            for child in value:visit(child)
    visit(json.loads(index_raw))
    need(len(expected)==110, 'all110 actual index rows resolved')
    need(all(expected[x['member']]==x['before'] for x in members), 'full110 equals actual original SOURCE_INDEX')
    put(HERE/'prepared/PATCH_WITH_WHOLE_INVERSES.json',enc({
        'schema':'r54.copy112-complex-logical-not.three-whole-functions.v1','runtime':FIXED_RUNTIME,
        'actual_source_index':FIXED_INDEX,'functions':patch,'files':file_rows,
        'copy_seven_patch':pin(copy_patch_raw),'preserved_copy_functions':preserved_copy}))
    put(HERE/'prepared/COMPLETE110_RELATION.json',enc({
        'schema':'r54.copy112-complex-logical-not.complete110.v1','members':members,
        'unchanged_members':107,'changed_members':3,'unchanged_functions':4467,
        'changed_functions':changed,'baseline':old_summary,'candidate':summary,
        'original14limits':B.LIMITS,'original_builder':pin(BUILDER.read_bytes()),
        'complete64_reads':reads,'before_external_calls':before_external,'after_external_calls':after_external,
        'preserved_copy_functions':preserved_copy,'copy_seven_patch':pin(copy_patch_raw),
        'SOURCE_qualified':False,'native_qualified':False}))
    cuts = {'alloc','rankn_make_descriptor','rankn_descriptor_valid','terror','so_storage_live',
            'private_hold','hold_release','rankn_lookup','rankn_created_result','rankn_logical_not_emit_response'}
    roots = [COMMON,FILL,VALUE,'rankn_minmax_layout','rankn_logical_not_command']
    seen,outside,todo = set(),set(),roots[:]
    while todo:
        name=todo.pop()
        if name in seen:continue
        if name in cuts or name not in original:outside.add(name);continue
        seen.add(name)
        todo.extend(re.findall(r'"function":"([^"]+)"',original[name].decode()))
    support={n:{'pin':pin(original[n]),'text':original[n].decode()} for n in sorted(seen|outside) if n in original}
    put(HERE/'prepared/SUPPORT_FUNCTIONS.json',enc({'runtime':FIXED_RUNTIME,'roots':roots,
        'interpreted':sorted(seen),'external_boundaries':sorted(outside),'functions':support}))
    result={'status':'PASS_COMPLETE110_ORIGINAL64_SOURCE_CHECKS_ONLY','source_index':FIXED_INDEX,
            'changed_functions':changed,'unchanged_functions':4467,'changed_files':3,'unchanged_files':107,
            'counts':{k:summary[k] for k in ('functions','blocks','instructions','units_planned')},
            'source_sha256':summary['source_sha256'],'interpreted_functions':len(seen),
            'external_boundaries':sorted(outside),'native_execution':False,'SOURCE_execution':False}
    put(HERE/'prepared/BUILD_ACTUAL.json',enc(result))
    print(json.dumps(result,sort_keys=True))


if __name__=='__main__':
    derive()
