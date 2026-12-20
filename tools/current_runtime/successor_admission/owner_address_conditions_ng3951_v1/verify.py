"""Replay every complete primitive equation and semantic rejection from originals."""
import argparse,hashlib,importlib.util,json,stat,sys,time
from pathlib import Path

def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module;spec.loader.exec_module(module);return module

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    base=Path(__file__).resolve().parent;lock_raw=(base/'source-lock.json').read_bytes();lock=json.loads(lock_raw)
    for row in lock['files']:
        path=base/row['path'];assert pin(path.read_bytes())=={k:row[k]for k in('bytes','sha256')}
        assert stat.S_IMODE(path.stat().st_mode)==row['mode']
    a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic()
    E=load(base/'source/address_word_derivation.py','independent_address_words')
    P=load(base/'source/object_address_conditions.py','independent_address_conditions')
    inputs={prefix:{name:(base/'actual/complete-function-inputs'/prefix/(name+'.hepta')).read_bytes()for name in P.FUNCTIONS}for prefix in('current','previous')}
    proof=P.prove(inputs['current'],inputs['previous'],E);raw=(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode()
    assert raw==(base/'actual/proof.json').read_bytes(),'complete independent proof byte equality'
    (a.output/'proof.json').write_bytes(raw)
    actual=json.loads((base/'actual/negative-controls.json').read_bytes());results=[]
    for row in actual['rows']:
        changed=row['complete_mutated_source'].encode();assert pin(changed)==row['input']
        bodies=dict(inputs['current']);bodies[row['function']]=changed
        try:P.derive(bodies,E)
        except (ValueError,KeyError,TypeError)as error:
            assert type(error).__name__+': '+str(error)==row['error'];results.append(row)
        else:raise AssertionError(('semantic rejection did not reproduce',row['name']))
    controls={'cases':len(results),'all_expected_rejections':True,'rows':results}
    negative=(json.dumps(controls,sort_keys=True,indent=2)+'\n').encode()
    assert negative==(base/'actual/negative-controls.json').read_bytes()
    (a.output/'negative-controls.json').write_bytes(negative)
    for row in lock['files']:assert pin((base/row['path']).read_bytes())=={k:row[k]for k in('bytes','sha256')}
    report={'status':'PASS_INDEPENDENT_COMPLETE_PRIMITIVE_EQUATIONS','source_lock':pin(lock_raw),'files_verified':len(lock['files']),'whole_proof_byte_equal':True,'whole_negative_control_byte_equal':True,'primitive_count':len(P.FUNCTIONS),'semantic_controls':len(results),'inputs_unchanged':True,'elapsed_seconds':time.monotonic()-started,'full_source33_admission':'HOLD','all_owner_write_sites_discharged':False,'native_executed':False,'files':{'proof.json':pin(raw),'negative-controls.json':pin(negative)}}
    (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True))

if __name__=='__main__':main()
