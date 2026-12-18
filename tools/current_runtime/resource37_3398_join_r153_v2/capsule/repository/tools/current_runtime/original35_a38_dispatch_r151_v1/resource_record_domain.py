"""Preserve two original resource obligations under explicit complete domains.

The new Hold tag 4 is outside the unchanged original Owner verifiers.  Their
entire predicates still run; a separate full-row certificate records the exact
observed Hold domain.  This source proof does not grant numerical qualification
or assert unobserved intermediate-state equivalence.
"""
import ast
import hashlib
import json
from pathlib import Path
import re
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
U64_MAX = (1 << 64) - 1
SOURCE = '8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d'
CANONICAL = 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
GUARD = '573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6'
OBLIGATIONS = '4fa8028bec733a72ac2857dce326e25d6d378aafd1045c2504bb5828553cf2bb'
PINS = {
 'so_audit_records': ('aeb9860337e6bcc0d2a282183d63a07a2650b8170212c1cdc1eb0a800681abfe', '7b8169a2338aa0ea8cf0d3767f843ab787c8ac124713b2feac1eb9ffcb78700c'),
 'typed_descriptor': ('1fe646c294a60fc6f38fe5b9ccb494daec75363f228fd5fff1f0dcddaef57d83', '04cfe7f40cf76c7370c5cbab816341b354bf955195affcd56bbebd517c1a25c5'),
 'so_uget': ('41ea0dd28fa72487c072b7d43035518a434917acd03543ab613723c4903904cf', '41ea0dd28fa72487c072b7d43035518a434917acd03543ab613723c4903904cf'),
}
OWNER_PINS = {
 'r4': 'e54509ceba0ef3bf171f5fc1018665dc97e56eeccec0cba1e8c14f9a7ed81501',
 'r3': '4bf58b2fbccdf1e9f670c0cef854e110c72d1a1c03453e55121e10f2048a6d1f',
}

def need(value, message):
    if not value:
        raise ValueError('complete original resource record domain: ' + message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def functions(raw):
    need(type(raw) is bytes, 'whole aggregate bytes')
    matches = list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\(.*?^end\n', raw, re.M | re.S))
    result = {m[1].decode():m[0] for m in matches}
    need(len(matches) == len(result), 'all unique complete HIA bodies')
    return result

def blocks(body):
    matches = list(re.finditer(rb'^block ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\)\n', body, re.M))
    need(matches and body.endswith(b'end\n'), 'complete function blocks')
    result = {m[1].decode():body[m.start():matches[i+1].start() if i+1<len(matches) else len(body)-4]
              for i,m in enumerate(matches)}
    need(len(result) == len(matches), 'unique full block names')
    return result

def source_paths():
    return [Path(__file__).resolve(), HERE / 'bounded_guard.py']

def guard():
    p = HERE / 'bounded_guard.py'
    raw = p.read_bytes()
    need(sha(raw) == GUARD, 'entire frozen unsigned guard implementation')
    m = types.ModuleType('resource_record_full_original_guard')
    m.__file__ = str(p)
    sys.modules[m.__name__] = m
    exec(compile(raw, str(p), 'exec', dont_inherit=True, optimize=0), m.__dict__)
    need(p.read_bytes() == raw, 'whole guard remains unchanged')
    return m

def serial(value, g):
    if isinstance(value, g.Symbol):
        return dict(symbol=value.name, offset=value.offset, minimum=value.minimum, maximum=value.maximum)
    if isinstance(value, (tuple, list)):
        return [serial(x, g) for x in value]
    if isinstance(value, dict):
        return {k:serial(v, g) for k,v in value.items()}
    return value

def rename(body, before, after):
    prefix = ('fn ' + before + '(').encode()
    need(body.startswith(prefix) and body.count(prefix) == 1, 'one complete original alias header')
    return ('fn ' + after + '(').encode() + body[len(prefix):]

def record_inverse(actual, old):
    a, b = actual['so_audit_records'], old['so_audit_records']
    ab, bb = blocks(a), blocks(b)
    added = {'rankn_ordinary_hold', 'rankn_geometry_record'}
    need(set(ab) == set(bb) | added and {n for n in bb if ab[n] != bb[n]} == {'b58'},
         'the entire record scanner changes only the explicit Hold tag block')
    recovered = a
    for name in ab:
        if name in added:
            need(recovered.count(ab[name]) == 1, 'unique entire added block')
            recovered = recovered.replace(ab[name], b'', 1)
    need(recovered.count(ab['b58']) == 1, 'unique entire original branch')
    recovered = recovered.replace(ab['b58'], bb['b58'], 1)
    need(recovered == b, 'whole 16099-byte original record scanner inverse')
    need(actual['so_uget'] == old['so_uget'], 'the complete read primitive is identical')
    return dict(actual_bytes=len(a), actual_sha256=sha(a), original_bytes=len(b), original_sha256=sha(b),
                complete_function_inverse_exact=True, changed_complete_blocks=['b58'], added_complete_blocks=sorted(added),
                unchanged_complete_blocks={n:sha(bb[n]) for n in bb if n != 'b58'},
                original_reader_sha256=sha(old['so_uget']))

def cut_continuations(body):
    original = body
    rows = []
    for name in ('b59', 'b60'):
        old = blocks(body)[name]
        header = old.splitlines(keepends=True)[0]
        match = re.fullmatch(rb'block ' + name.encode() + rb'\(([^\n]*)\)\n', header)
        need(match is not None, 'the complete retained continuation header')
        args = b','.join(part.split(b':')[0] for part in match[1].split(b','))
        delegate = 'original_record_continuation_' + name
        new = header + b'  result_record:u64 = call(' + args + b') {"function":"' + delegate.encode() + b'"}\n  ret(result_record)\n'
        need(body.count(old) == 1, 'one complete retained continuation')
        body = body.replace(old, new, 1)
        rows.append((old, new))
    inverse = body
    for old,new in reversed(rows):
        need(inverse.count(new) == 1, 'one exact proof cutpoint')
        inverse = inverse.replace(new,old,1)
    need(inverse == original, 'all proof-only cuts reverse to the unmodified whole production function')
    return body, dict(whole_original_production_inverse=True, production_source_modified=False,
        production_sha256=sha(original), proof_only_sha256=sha(body),
        continuations=[dict(original_sha256=sha(o),proof_cut_sha256=sha(n)) for o,n in rows])

def record_paths(actual, old, g):
    """Semantic core; mutation controls deliberately call it without outer pins."""
    ac, ap = cut_continuations(actual['so_audit_records'])
    oc, op = cut_continuations(old['so_audit_records'])
    s, kind, index, row = (g.Symbol('state'), g.Symbol('kind'), g.Symbol('slot'), g.Symbol('row-address'))
    ret = g.Symbol('entire-original-continuation-return')
    reports = []
    for lo,hi,label,target in ((0,3,'all original Hold dtype tags','b59'), (5,U64_MAX,'all other invalid unsigned tags','b60')):
        tag = g.Symbol('actual-Hold-word32', minimum=lo, maximum=hi)
        def read(args):
            need(args == (s, g.add(row, 32)), 'only the original whole Hold word at row+32 is read')
            return tag
        expected = (s,kind,index,row) + ((True,) if target == 'b60' else ())
        def done(args):
            need(args == expected, 'every original continuation argument including refusal boolean retains identity')
            return ret
        results = []
        for body in (ac, oc):
            vm = g.GuardVM({'so_audit_records':body}, readers={'so_uget':read},
                delegates={'original_record_continuation_'+target:done}, max_steps=40)
            value = vm.run('so_audit_records', (s,kind,index,row), entry='b58')
            need(value == ret, 'the complete original continuation return identity')
            need([x['function'] for x in vm.calls] == ['so_uget','original_record_continuation_'+target],
                 'one unchanged read and one unchanged continuation; no new helper, write or allocation')
            results.append(vm)
        need(results[0].calls == results[1].calls, 'whole read and continuation call order and arguments agree')
        reports.append(dict(domain=label, tag_interval=[lo,hi], actual=results[0].evidence(), canonical=results[1].evidence(),
                            calls_and_return_identical=True))
    return dict(partitions=reports, actual_cut=ap, canonical_cut=op,
                omitted_unsigned_tag=4, omitted_tag_not_claimed_equivalent=True,
                opaque_addresses_cover_full_unsigned_word=True, numerical_execution_performed=False)

def typed_paths(actual, old, g):
    alias = actual['f64ad_previous_typed_descriptor']
    need(rename(alias,'f64ad_previous_typed_descriptor','typed_descriptor') == old['typed_descriptor'],
         'the entire original 697-byte typed constructor wrapper is retained')
    state,rank,shape,own = (g.Symbol('state'),g.Symbol('rank'),g.Symbol('shape-address'),g.Symbol('ownership'))
    dtype = g.Symbol('original-dtype',minimum=0,maximum=3)
    returned = g.Symbol('entire-original-constructor-return')
    reports=[]
    for lo,hi in ((0,0),(1,1),(2,U64_MAX)):
        req = g.Symbol('requires-word',minimum=lo,maximum=hi)
        arguments = (state,rank,shape,req,own,dtype)
        def legacy(args):
            need(args == arguments, 'all six original constructor arguments retain order and full identity')
            return returned
        vm = g.GuardVM(actual, delegates={'f64ad_previous_typed_descriptor':legacy},max_steps=32)
        value = vm.run('typed_descriptor',arguments)
        need(value == returned and len(vm.calls) == 1 and vm.calls[0]['function']=='f64ad_previous_typed_descriptor',
             'exactly one original wrapper with no new write, allocation or error path')
        need(not any(block in {'f64','allocate','enable','zero','bad'} for _,block in vm.path),
             'all new F64-autograd branches excluded by the complete original dtype domain')
        reports.append(dict(requires_interval=[lo,hi],dtype_interval=[0,3],complete_path=vm.evidence(),
                            arguments=serial(arguments,g),return_identity=serial(returned,g)))
    return dict(actual_body_sha256=sha(actual['typed_descriptor']), original_body_sha256=sha(old['typed_descriptor']),
                alias_sha256=sha(alias),entire_original_alias_inverse=True,all_unsigned_requires_words_covered=True,
                rank_shape_ownership_and_return_cover_full_unsigned_word=True,complete_partitions=reports)

def owner_domain_origins(readers):
    need(type(readers) is dict and set(readers)==set(OWNER_PINS),'both complete original Owner verifiers')
    proof={}
    for group,raw in readers.items():
        need(type(raw) is bytes and sha(raw)==OWNER_PINS[group], 'whole original Owner verifier: '+group)
        text=raw.decode();nodes=[n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name=='verify_snapshot']
        need(len(nodes)==1,'one complete original verifier')
        body=ast.get_source_segment(text,nodes[0])
        tags='0, 1, 2, 3' if group=='r4' else '0, 1, 2'
        assertion='need(row[3] in (0, 1) and row[4] in ('+tags+') and not any(row[5:])\n                     and (row[3] == 0 or row[4] == 0), "Hold-dtype-fields", token=rid)'
        need(body.count(assertion)==1,'the original full-live-Hold predicate supplies the excluded tag4 premise')
        proof[group]=dict(whole_reader_bytes=len(raw),whole_reader_sha256=sha(raw),
                         complete_verify_snapshot_sha256=sha(body.encode()),literal_original_predicate=assertion,
                         original_allowed_hold_tags=list(range(4 if group=='r4' else 3)))
    return proof

def certify_snapshot(snapshot):
    """Full Hold-row certificate after the unchanged original decode+verify."""
    need(type(snapshot) is dict and snapshot.get('source_sha256')==SOURCE,
         'the complete original decoder snapshot for the exact actual source')
    length=snapshot['length'];digest=snapshot['full_sha256'];tables=snapshot['tables'];header=snapshot['header']
    need(type(length) is int and length>=0 and type(digest) is str and re.fullmatch(r'[0-9a-f]{64}',digest),
         'whole original raw Owner identity')
    result=dict(schema='heptatorch.original7.complete-Hold-record-domain.v1',
                original_owner_full_sha256=digest,original_owner_bytes=length,
                original_complete_decode_and_verify_required=True,original_assertions_modified=False)
    if not length:
        need(snapshot['pointer']==0 and not tables and not snapshot['nodes'] and digest==sha(b'')
             and header['slots']==0 and header['next']==1,'complete original empty Owner')
        return dict(result,rows_examined=0,complete_hold_rows_sha256=sha(b''),live_hold_rows=[],dead_rows=0,
                    excluded_geometry_tag4_observed=False)
    slots=header['slots'];rows=tables['6'];need(type(slots) is int and 0<slots<=65536 and len(rows)==slots,'every physical Hold slot')
    live=[];dead=0;whole=hashlib.sha256()
    for slot,row in enumerate(rows,1):
        need(type(row) is list and len(row)==8 and all(type(x) is int and 0<=x<=U64_MAX for x in row),
             'every complete 64-byte Hold row')
        whole.update(struct.pack('<8Q',*row))
        need(row[0]<=0xffffffff and row[1] in (0,1),'original Hold row generation and live flag')
        if not row[1]:
            need(not any(row[2:]),'complete original dead Hold payload')
            dead+=1;continue
        need(row[0]>0 and row[3] in (0,1) and row[4] in (0,1,2,3) and not any(row[5:])
             and (row[3]==0 or row[4]==0),'the unchanged original live-Hold predicate including all trailing fields')
        live.append(dict(slot=slot,token=(row[0]<<32)|(6<<24)|slot,words=list(row),private=row[3],dtype_tag=row[4]))
    return dict(result,rows_examined=slots,complete_hold_rows_sha256=whole.hexdigest(),live_hold_rows=live,dead_rows=dead,
                excluded_geometry_tag4_observed=False)

def prove(actual_source, canonical_source, obligations_raw, owner_readers):
    need(sha(actual_source)==SOURCE and sha(canonical_source)==CANONICAL and sha(obligations_raw)==OBLIGATIONS,
         'whole fixed actual source, canonical800 source and original37 obligation document')
    actual,old=functions(actual_source),functions(canonical_source)
    need(len(actual)==3398 and len(old)==800,'all complete actual and original functions')
    obligations=json.loads(obligations_raw)['functions'];need(len(obligations)==37,'all original37 obligation entries')
    for name,(a,b) in PINS.items():
        need(sha(actual[name])==a and sha(old[name])==b,'whole required actual/canonical body: '+name)
    for name in ('so_audit_records','typed_descriptor'):
        need(obligations[name]==sha(old[name]),'the actual original declared source obligation: '+name)
    before={str(p):p.read_bytes() for p in source_paths()};g=guard()
    record=dict(inverse=record_inverse(actual,old),complete_prefix_partitions=record_paths(actual,old,g),
                original_owner_domain_origins=owner_domain_origins(owner_readers))
    typed=typed_paths(actual,old,g)
    need(all(p.read_bytes()==before[str(p)] for p in source_paths()),'all complete proof dependencies unchanged')
    rows={name:dict(name=name,original_sha256=obligations[name],actual_sha256=sha(actual[name]),actual_bytes=len(actual[name]),
                   conditional_dtype_domain=[0,1,2,3],historical_body_substituted_for_actual_body=False,
                   relation=record if name=='so_audit_records' else typed)
          for name in ('so_audit_records','typed_descriptor')}
    return dict(schema='heptatorch.actual2831.original7-record-and-constructor-domain.v1',
        status='PASS_COMPLETE_SOURCE_DOMAIN_ONLY',source_sha256=SOURCE,canonical_source_sha256=CANONICAL,
        original_obligations=37,obligations=rows,complete_record_scanner_proof=record,complete_constructor_proof=typed,
        all_observed_original_owners_require_full_hold_certificate=True,
        unobserved_intermediate_state_equivalence_claimed=False,
        native_execution_performed=False,Torch_execution_performed=False,original7_qualified=False,
        full_original35_qualified=False,original_numerical_or_Owner_assertions_changed=False)


# Explicit actual3397 Half/BFloat outer-wrapper admission; entire parent above remains unchanged.
_R152_original_source_paths = source_paths
_R152_original_typed_paths = typed_paths
PINS = dict(PINS)
PINS['typed_descriptor'] = ('95efe6a0948606c84fb22b5a4da6a30b029715b48d79ae46ed18dadf06e65807', PINS['typed_descriptor'][1])

def source_paths():
    return [*_R152_original_source_paths(), HERE / 'typed_descriptor_successor.py']

def typed_paths(actual, old, g):
    path = HERE / 'typed_descriptor_successor.py'
    raw = path.read_bytes()
    need(sha(raw) == '5817f78f1b63faa5570f3404f4f00ba03f6b9e8672ae42c7cce297f31968e47d', 'whole actual typed descriptor successor source')
    module = types.ModuleType('resource_record_actual3397_typed_successor_r152')
    module.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    result = module.prove(actual, old, g, _R152_original_typed_paths)
    need(path.read_bytes() == raw, 'whole typed descriptor successor remained unchanged')
    return result
