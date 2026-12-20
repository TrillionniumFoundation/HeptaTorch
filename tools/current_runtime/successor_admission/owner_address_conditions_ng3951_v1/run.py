"""Stream frozen inputs, derive thirteen exact primitives, retain every control."""
import argparse, hashlib, importlib.util, json, re, sys, time
from pathlib import Path

def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module;spec.loader.exec_module(module);return module

def capture(path,names,expected):
    digest=hashlib.sha256();size=0;bodies={};active=None;parts=[]
    with path.open('rb')as f:
        for line in f:
            digest.update(line);size+=len(line)
            if active is None:
                match=re.match(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\(',line)
                if match and match[1].decode()in names:active=match[1].decode();parts=[line]
            else:
                parts.append(line)
                if line==b'end\n':
                    assert active not in bodies;bodies[active]=b''.join(parts);active=None;parts=[]
    assert active is None and set(bodies)==set(names)and digest.hexdigest()==expected
    return bodies,{"path":str(path),"bytes":size,"sha256":digest.hexdigest()}

def main():
    p=argparse.ArgumentParser()
    for name in('current','previous','output'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);here=Path(__file__).resolve().parent
    E=load(here/'source/address_word_derivation.py','ng_address_words');P=load(here/'source/object_address_conditions.py','ng_address_conditions')
    current,cp=capture(a.current,P.FUNCTIONS,'0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3')
    previous,pp=capture(a.previous,P.FUNCTIONS,'8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2')
    for prefix,bodies in [('current',current),('previous',previous)]:
        d=a.output/'complete-function-inputs'/prefix;d.mkdir(parents=True)
        for name,body in bodies.items():(d/(name+'.hepta')).write_bytes(body)
    started=time.monotonic();proof=P.prove(current,previous,E)
    (a.output/'proof.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
    controls=[]
    changes=[
        ('changed_data_base_multiplier','so_data_base',b'{"value":552}',b'{"value":560}'),
        ('changed_slots_word','object_address',b'{"value":16}',b'{"value":24}'),
        ('ninth_word_byte','putw',b'v9:u64 = const() {"value":8}',b'v9:u64 = const() {"value":9}'),
        ('changed_descriptor_stride','dptr',b'{"value":672}',b'{"value":680}'),
        ('wrong_little_endian_shift','so_uget',b'v23:u64 = const() {"value":8}',b'v23:u64 = const() {"value":7}'),
        ('put4_last_byte_hits_kind','put4',b'v18:u64 = const() {"value":3}',b'v18:u64 = const() {"value":40}'),
    ]
    for name,function,before,after in changes:
        assert current[function].count(before)==1
        body=current[function].replace(before,after,1);mutated=dict(current);mutated[function]=body
        try:P.derive(mutated,E)
        except (ValueError,KeyError,TypeError)as error:
            controls.append({'name':name,'function':function,'complete_mutated_source':body.decode(),'input':pin(body),'status':'EXPECTED_SEMANTIC_DERIVATION_REJECTION','error':type(error).__name__+': '+str(error),'rejected_by_source_pin_only':False})
        else:raise AssertionError(('semantic control was accepted',name))
    (a.output/'negative-controls.json').write_text(json.dumps({'cases':len(controls),'all_expected_rejections':True,'rows':controls},sort_keys=True,indent=2)+'\n')
    report={'status':proof['status'],'primitive_count':proof['primitive_count'],'source_inputs':[cp,pp],'source_modules':{str(path):pin(path.read_bytes())for path in [Path(__file__),here/'source/address_word_derivation.py',here/'source/object_address_conditions.py']},'elapsed_seconds':time.monotonic()-started,'negative_controls':len(controls),'full_source33_admission':'HOLD','all_owner_write_sites_discharged':False,'native_executed':False,'files':{str(path.relative_to(a.output)):pin(path.read_bytes())for path in a.output.rglob('*')if path.is_file()}}
    (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({key:value for key,value in report.items()if key not in('source_modules','files')},sort_keys=True))

if __name__=='__main__':main()
