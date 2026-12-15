#!/usr/bin/env python3
"""Freeze a complete command-body census of the inspected main entry families."""
import argparse, ast, hashlib, json, re
from pathlib import Path
FUNCTION = re.compile(r'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n', re.M)
MAIN = '0fbcdd8246794b6fac5c4ac77bce7baaa0b5e64d'
WIRE = 60001
MAGIC = int.from_bytes(b'HTAD6001', 'little')
def pin(t):
    b=t.encode(); return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def functions(t):
    rows=list(FUNCTION.finditer(t)); out={m[1]:m[0] for m in rows}; assert len(out)==len(rows); return out
def constant(t,name):
    a=[n for n in ast.parse(t).body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id==name for x in n.targets)]
    assert len(a)==1,name
    v=ast.literal_eval(a[0].value); return v.decode() if isinstance(v,bytes) else v
def rename(body,name):
    assert body.startswith('fn command('); return body.replace('fn command(','fn '+name+'(',1)
def inspect(data,parent):
    assert data['main']==MAIN and data['old_main']=='d6c2eb25df7d05956ed127cee01b6a3c83f56da2'
    old=data['old_census']; assert old['main']==data['old_main']
    current=data['current_inputs']; before=data['old_inputs']; prefix='tools/current_runtime/'
    changes=[p for p in before if before[p]!=current[p]]
    assert changes==[prefix+'unified_autograd_v1/build.py']
    for p,t in before.items(): assert pin(t)==old['full_source_inputs'][p]
    guard=current[prefix+'repeat_empty_guard_v1/compose.py']
    assert constant(guard,'NAME')=='rankn_repeat226_shape'
    assert 'only repeat shape helper changed' in guard and 'complete parent byte inverse' in guard
    assert 'run("repeat-guard2191"' in current[changes[0]]
    base={n:r['text'] for n,r in old['complete_command_routing_population'].items()}
    family={n:r['text'] for n,r in old['family_classification_population'].items()}
    for n,r in old['complete_command_routing_population'].items(): assert pin(r['text'])=={k:r[k] for k in ('bytes','sha256','git_blob_sha1')}
    assert len(base)==217 and len(family)==3
    gates=functions(current[prefix+'unified_autograd_v1/gateways.hepta'])
    assert all(gates[n]==b for n,b in family.items())
    sgd=dict(base)
    sgd['tsgd229_previous_command']=rename(base['command'],'tsgd229_previous_command')
    sgd.update({n:b for n,b in functions(current[prefix+'typed_sgd229_v1/kernels.hepta']).items() if 'command' in n})
    sgd['command']=constant(current[prefix+'typed_sgd229_v1/compose.py'],'ROUTER')
    assert len(sgd)==219
    all_routes={('unified2191/'+n):b for n,b in base.items()}
    all_routes.update({('typed_sgd229/'+n):b for n,b in sgd.items()})
    all_routes.update({('unified-family/'+n):b for n,b in family.items()})
    authored={}
    for p,t in current.items():
        if p.endswith('.hepta'):
            for n,b in functions(t).items():
                if 'command' in n or 'emit' in n: authored[p+'::'+n]=b
        elif p.endswith('.py'):
            for n in ast.parse(t).body:
                if isinstance(n,ast.Assign):
                    try: v=ast.literal_eval(n.value)
                    except (ValueError,TypeError): continue
                    if isinstance(v,bytes): v=v.decode()
                    if isinstance(v,str) and 'fn ' in v:
                        for fn,b in functions(v).items():
                            if 'command' in fn: authored[p+'::'+fn]=b
    all_routes.update(authored)
    registry=json.loads(current['tools/protocol_extensions_v1/registry.json'])
    assert registry['scope']==[225,226,227,228,229] and registry['unlisted_opcodes_allocated'] is False
    assert next(e for e in registry['extensions'] if e['opcode']==228)['handler']=='rankn_roll228_command'
    assert next(e for e in registry['extensions'] if e['opcode']==229)['handler']=='tsgd229_command'
    for e in registry['extensions']:
        r=e['router']; body=constant(current[r['path']],r['python_constant']) if 'python_constant' in r else functions(current[r['path']])[r['function']]
        assert {k:pin(body)[k] for k in ('bytes','sha256')}==r['body']
        assert '{"value":'+str(e['opcode'])+'}' in body
    assert not any(re.search(r'\{"value"\s*:\s*'+str(WIRE)+r'\}',b) for b in all_routes.values())
    assert not any('saved_adleaf60001_' in t for t in current.values())
    assert not re.search(r'\{"value"\s*:\s*'+str(WIRE)+r'\}',parent)
    assert not re.search(r'\{"value"\s*:\s*'+str(MAGIC)+r'\}',parent)
    assert 'saved_adleaf60001_' not in parent
    dual=current[prefix+'dual_autograd_v1/compose.py']
    assert constant(dual,'ALIASES')['tb220_previous_command']=='command'
    dualroll=current[prefix+'dual_roll_v1/compose.py']
    assert constant(dualroll,'FALLBACK')=='rankn_roll228_previous_command'
    assert 'every other2154 parent body remains byte-identical' in dualroll
    assert current[prefix+'rankn_roll_v1/command.hepta'] in all_routes.values()
    return dict(schema='heptatorch.saved-adleaf60001.main-command-census.v1',status='PASS_FIXED_MAIN_COMMAND_SOURCE_CENSUS',main=MAIN,
        current_inputs={p:pin(t) for p,t in current.items()},old_census=pin(json.dumps(old,indent=2)+'\n'),
        old_constructor_full_texts_verified=len(before),unchanged_command_constructor_files=len(before)-1,
        unified2191_complete_command_bodies=len(base),typed_sgd229_complete_command_bodies=len(sgd),family_bodies=len(family),
        authored_current_command_and_response_bodies=len(authored),all_route_entries={n:dict(**pin(b),text=b) for n,b in all_routes.items()},
        main_registry=pin(current['tools/protocol_extensions_v1/registry.json']),main_registered=[225,226,227,228,229],
        original228_conflicts_with_roll=True,selected_wire=WIRE,selected_magic=MAGIC,selected_namespace='saved_adleaf60001_',
        parent=pin(parent),parent_selected_wire_occurrences=[],parent_selected_magic_occurrences=[],
        scope='Complete inherited unified2191 and SGD229 command/family bodies, plus every authored command/response body and command literal in the fixed current roll/dual/SGD construction inputs. Numerical main kernels are not rebuilt or qualified by this census.',
        future_main_uninspected=True,main_native_not_executed=True,old228_not_replayed=True)
def main():
    a=argparse.ArgumentParser();a.add_argument('--inputs',type=Path,required=True);a.add_argument('--parent',type=Path,required=True);a.add_argument('--output',type=Path,required=True);x=a.parse_args()
    raw=x.inputs.read_text();parent=x.parent.read_text(); result=inspect(json.loads(raw),parent);result['complete_input_capsule']=pin(raw)
    with x.output.open('x') as f: f.write(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','main','unified2191_complete_command_bodies','typed_sgd229_complete_command_bodies','authored_current_command_and_response_bodies','selected_wire')}))
if __name__=='__main__': main()
