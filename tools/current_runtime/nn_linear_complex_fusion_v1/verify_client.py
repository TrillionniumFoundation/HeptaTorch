"""Check the three complete Linear AST replacements and the actual client."""
import argparse, ast, hashlib, json, os, sys
from pathlib import Path

NAMES=('_linear_uniform','_linear_parameter','Linear')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def nodes(raw):
    return {n.name:n for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for key in ('before','after','tested','profile','output'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    a.output.mkdir(parents=True,exist_ok=False)
    before=(a.before/'nn.py').read_text();after=(a.after/'nn.py').read_text();tested=(a.tested/'nn.py').read_text()
    old=nodes(before);new=nodes(after);live=nodes(tested)
    assert old.keys()==new.keys()
    changed=[n for n in old if ast.dump(old[n],include_attributes=False)!=ast.dump(new[n],include_attributes=False)]
    assert changed==list(NAMES)
    edits=[];current=before
    for name in NAMES:
        x=ast.get_source_segment(before,old[name]);y=ast.get_source_segment(after,new[name])
        assert current.count(x)==1;current=current.replace(x,y,1);edits.append({'name':name,'before':x,'after':y})
        assert ast.dump(new[name],include_attributes=False)==ast.dump(live[name],include_attributes=False)
        assert ast.get_source_segment(tested,live[name])==y
    assert current==after
    for row in reversed(edits):
        assert current.count(row['after'])==1;current=current.replace(row['after'],row['before'],1)
    assert current==before
    old_files={p.name:p.read_bytes() for p in a.before.glob('*.py')};new_files={p.name:p.read_bytes() for p in a.after.glob('*.py')}
    assert old_files.keys()==new_files.keys() and len(old_files)==11
    assert all(old_files[n]==new_files[n] for n in old_files if n!='nn.py')
    actual={p.name:pin(p.read_bytes()) for p in a.tested.glob('*.py')};profile=json.loads(a.profile.read_bytes())
    assert actual==profile['bindings'] and len(actual)==11
    assert (a.tested/'_functional.py').read_bytes()==new_files['_functional.py']
    report={'status':'PASS_EXACT_THREE_LINEAR_AST_COMPOSITION','changes':edits,'whole_before_after_inverse':True,
            'unchanged_original_AST_nodes':len(old)-3,'other_original_modules_byte_unchanged':10,
            'tested_client':actual,'only_Linear_three_ASTs_are_activation_changes':True,
            'tested_unrelated_Module_shape_and_Sequential_updates_preserved':True,'new_native_execution':False}
    with (a.output/'report.json').open('x') as f:json.dump(report,f,sort_keys=True,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
    print(json.dumps({'status':report['status'],'changed_ASTs':list(NAMES),'client_modules':11}))
if __name__=='__main__':main()
