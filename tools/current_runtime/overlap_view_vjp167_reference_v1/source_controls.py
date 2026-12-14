#!/usr/bin/env python3
"""Bounded source admission controls, never numerical or model qualification."""
from pathlib import Path
import ast, copy, json, sys
import overlap_vjp167_admission as ad

def observer_origin(root):
    root=Path(root)
    old=(root/'before167/observer.py').read_bytes()
    legacy=(root/'before166/reference_observer.py').read_bytes()
    legacy_proof=json.loads((root/'before167/observer-derivation.json').read_bytes())
    ad.inverse(legacy,old,legacy_proof)
    new=(root/'observer.py').read_bytes()
    proof=json.loads((root/'observer-derivation.json').read_bytes())
    ad.inverse(old,new,proof)
    oldf=ad.function_bodies(old);newf=ad.function_bodies(new)
    names=['need','pin','snapshot','images','relations','release_all','observe_one']
    ad.need(proof['unchanged_functions']==names and set(newf)==set(names)|{'make_tensor'},
            'the successor adds no new observation helper')
    ad.need(all(oldf[n]==newf[n] for n in names),'seven whole observation and release functions unchanged')
    old_make=oldf['make_tensor']
    expected=old_make.replace(b'dtype={5:torch.float16,6:torch.bfloat16}',
        b'dtype={0:torch.float32,4:torch.float64,5:torch.float16,6:torch.bfloat16}',1)
    ad.need(old_make.count(b'dtype={5:torch.float16,6:torch.bfloat16}')==1 and
            newf['make_tensor']==expected, 'only the four-dtype construction map changes')
    basis=(root/'history/fill163-observer.py').read_bytes()
    ad.need(newf['snapshot']==ad.function_bodies(basis)['snapshot'],
            'whole original fixed151e2 seventeen-field snapshot')
    node=ast.parse(newf['snapshot']).body[0]
    returned=[n for n in ast.walk(node) if isinstance(n,ast.Return)]
    ad.need(len(returned)==1 and isinstance(returned[0].value,ast.Call) and
            {k.arg for k in returned[0].value.keywords}==ad.SNAPSHOT_KEYS,
            'all seventeen snapshot fields remain explicit')
    tree=ast.parse(new)
    ad.need(not any(isinstance(n,(ast.Import,ast.ImportFrom)) and
            ((isinstance(n,ast.Import) and any(x.name.split('.')[0]=='torch' for x in n.names)) or
             (isinstance(n,ast.ImportFrom) and (n.module or '').split('.')[0]=='torch'))
            for n in ast.walk(tree)), 'the observation library does not import Torch')
    ad.need('REFERENCE_READY' not in new.decode(), 'explicit successor, no hidden READY override')
    ad.need(isinstance(tree.body[-1],ast.If) and
            isinstance(tree.body[-1].body[0],ast.Raise), 'direct observer entry remains closed')
    return dict(whole_observer_inverse=True,unchanged_functions=names,snapshot_fields=17,
        snapshot=ad.identity(newf['snapshot']),direct_observer_entry_closed=True)

def fixed_recipes(root,c):
    root=Path(root)
    mod=ad.load(root/'recipes.py','overlap_vjp167_source_recipes',c['local_inputs']['recipes.py'])
    rows=mod.rows()
    raw=b''.join(ad.encode(row,compact=True) for row in rows)
    expected=(root/'recipes48.jsonl').read_bytes()
    ad.need(raw==expected and ad.identity(raw)==c['recipes'],'whole fixed48 canonical input bytes')
    ad.need(len(rows)==48 and [x['index'] for x in rows]==list(range(48)), 'all original recipe indices')
    counts={label:sum(x['implementation_domain']==label for x in rows)
            for label in ('supported','unsupported')}
    ad.need(counts=={'supported':36,'unsupported':12}, 'domain labels never filter Torch observations')
    ad.need({x['base']['dtype'] for x in rows}=={0,4,5,6} and
            all(x['forward_reference_credit'] is False for x in rows), 'four typed backward domains')
    # Preserve Python integers. The singleton-stride fixtures contain 2**63-1.
    ad.need(max(s for row in rows for g in ('base','view','seed') for s in row[g]['strides'])==2**63-1,
            'full-width signed maximum stride remains exact')
    ad.need(all(x['reference_operation']=='torch.autograd.grad(view, base, seed, retain_graph=True, create_graph=False)[0]'
            for x in rows), 'all recipes request independent backward')
    return dict(fixed_cases=48,implementation_labels=counts,recipes=ad.identity(raw),
        model_executed=False,Torch_executed=False,maximum_recipe_stride=2**63-1)

def run(root,c):
    origin=observer_origin(root);recipes=fixed_recipes(root,c)
    rejected=[]
    def refuse(name,call):
        try:call()
        except (ValueError,KeyError,TypeError,AssertionError):rejected.append(name)
        else:raise AssertionError('control did not refuse: '+name)
    changes=[('wrong-source-schema','schema','wrong'),('wrong-upstream','upstream_commit','0'*40),
        ('lost-recipe','reference_cases',47),('invented-reference-result','actual_reference',{}),
        ('invented-native-result','actual_native',{}),('lost-custody-check', 'custody',
         dict(c['custody'],original_eleven_checks=10))]
    for name,key,value in changes:
        changed=copy.deepcopy(c);changed[key]=value
        refuse(name,lambda changed=changed:ad.contract(changed))
    cycle=copy.deepcopy(c);cycle['local_inputs']['reference-contract.json']=next(iter(c['local_inputs'].values()))
    refuse('contract-self-SHA-cycle',lambda:ad.contract(cycle))
    unbound=dict(schema=ad.ACTIVATION,status='UNBOUND',source_contract={})
    refuse('unbound-Oracle-activation',lambda:ad.activation(unbound,{}))
    before=(Path(root)/'before167/observer.py').read_bytes()
    after=(Path(root)/'observer.py').read_bytes()
    inverse=json.loads((Path(root)/'observer-derivation.json').read_bytes())
    refuse('changed-observer-byte',lambda:ad.inverse(before,after+b'\n',inverse))
    ad.need(len(rejected)==9 and len(set(rejected))==9, 'nine exact source/activation refusals')
    ad.need('torch' not in sys.modules,'source controls never import Torch')
    return dict(schema='heptatorch.overlap-vjp167.reference-source-controls.v1',
        status='PASS_SOURCE_ADMISSION_ONLY',origin=origin,recipes=recipes,
        rejected=rejected,rejection_count=len(rejected),
        fixed48_HIA_model_replayed=False,new_Torch_reference_executed=False,
        original_numerical_predicates_weakened=False)
