from pathlib import Path
import ast,hashlib,json
ROOT=Path('/tmp/heptatorch-class-index-ce-v3');OLD=ROOT/'native-v4';NEW=ROOT/'native-v5'
NEW.mkdir(exist_ok=False)
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(name,raw):
 if isinstance(raw,bytes):(NEW/name).write_bytes(raw);return
 if not isinstance(raw,str):raw=json.dumps(raw,sort_keys=True,indent=2)+chr(10)
 (NEW/name).write_text(raw)
for p in OLD.iterdir():
 if p.name!='source-index.json':save(p.name,p.read_bytes())
def derive(name,basis,rules,inverse_name):
 old=(OLD/name).read_text();new=old;edits=[]
 for before,after,count in rules:
  assert new.count(before)==count,(name,before,new.count(before),count)
  new=new.replace(before,after);edits.append(dict(before=before,after=after,count=count))
 back=new
 for e in edits[::-1]:
  assert back.count(e['after'])==e['count'];back=back.replace(e['after'],e['before'])
 assert back==old
 save(basis,old);save(name,new);save(inverse_name,dict(schema='heptatorch.class-index-ce.deterministic-watched-order-whole-inverse.v5',original=pin(old),derived=pin(new),edits=edits,whole_original_inverse=True,all_original_numeric_cases_fields_and_Owner_checks_unchanged=True,all_original_requests_still_issued=True))
derive('driver.py','basis-driver-v4.py',[('for name in watched:','for name in sorted(watched):',3)],'driver-inverse-v5.json')
new_check='''    inverse(files["basis-driver-v4.py"],files["driver.py"],json.loads(files["driver-inverse-v5.json"]),1)
    inverse(files["basis-source-check-v4.py"],files["source_check.py"],json.loads(files["source-check-inverse-v5.json"]),4)
    original_driver=files["basis-driver-v4.py"].decode();current_driver=files["driver.py"].decode()
    need(original_driver.count("for name in watched:")==3 and current_driver==original_driver.replace("for name in watched:","for name in sorted(watched):"),"only all three original watched-set iterations receive deterministic ordering")
    old_functions,new_functions=functions(files["basis-driver-v4.py"]),functions(files["driver.py"])
    need(set(old_functions)==set(new_functions) and {name for name in old_functions if old_functions[name]!=new_functions[name]}=={"observe"},"all other original driver functions remain whole-byte identical")
    loop_count=0
    for node in ast.walk(ast.parse(files["driver.py"])):
        if isinstance(node,ast.For) and isinstance(node.iter,ast.Call) and isinstance(node.iter.func,ast.Name) and node.iter.func.id=="sorted" and len(node.iter.args)==1 and isinstance(node.iter.args[0],ast.Name) and node.iter.args[0].id=="watched" and not node.iter.keywords:loop_count+=1
    need(loop_count==3,"exactly all three original watched iterations sort the same complete set")
'''
derive('source_check.py','basis-source-check-v4.py',[
 ('inverse(files["basis-driver-v2.py"],files["driver.py"],json.loads(files["driver-inverse-v3.json"]),3)','inverse(files["basis-driver-v2.py"],files["basis-driver-v4.py"],json.loads(files["driver-inverse-v3.json"]),3)',1),
 ('inverse(files["basis-source-check-v3.py"],files["source_check.py"],json.loads(files["source-check-inverse-v4.json"]),4)','inverse(files["basis-source-check-v3.py"],files["basis-source-check-v4.py"],json.loads(files["source-check-inverse-v4.json"]),4)',1),
 ('    import importlib.util\n',new_check+'    import importlib.util\n',1),
 ('        graph_retention_controls=graph_controls,\n','        graph_retention_controls=graph_controls,deterministic_original_watched_iterations=3,whole_original_driver_inverse=True,\n',1)
], 'source-check-inverse-v5.json')
files={p.name:p.read_bytes() for p in NEW.iterdir() if p.name!='source-index.json'}
for n,b in files.items():
 if n.endswith('.py'):ast.parse(b)
save('source-index.json',dict(schema='heptatorch.class-index-ce.complete-native-source-index.v2',files={n:pin(b) for n,b in sorted(files.items())}))
print(json.dumps(dict(files=len(files)+1,driver=pin(files['driver.py']),source_check=pin(files['source_check.py']),all_original_driver_bytes_restorable=True)))
