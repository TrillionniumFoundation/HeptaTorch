#!/usr/bin/env python3
"""Compare full physical reports using caller-frozen, explicit path-field locations."""
import copy,hashlib,json
from pathlib import PurePosixPath

def need(ok,message):
    if not ok:raise ValueError(message)
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def canonical(value):
    need(type(value) is str and value.startswith('/') and not value.startswith('//') and value!='/' and
         PurePosixPath(value).as_posix()==value and '..' not in PurePosixPath(value).parts,
         'one canonical absolute non-root path')
    return value
def field(root,path):
    need(type(path) is tuple and path and all(type(x) in (str,int) for x in path),'literal explicit field path')
    current=root
    for key in path:
        if type(current) is dict:need(type(key) is str and key in current,'declared exact dictionary field')
        elif type(current) is list:need(type(key) is int and 0<=key<len(current),'declared exact list index')
        else:raise ValueError('declared path does not resolve through structured fields')
        current=current[key]
    return current
def replace_path(value,before,after):
    canonical(value)
    need(value==before or value.startswith(before+'/'),'declared path lies under the exact source root')
    result=after+value[len(before):]
    canonical(result)
    return result
def check_occurrences(document,before,after,key_fields,value_fields):
    def under(value,root):return type(value) is str and (value==root or value.startswith(root+'/'))
    def visit(value,path):
        if type(value) is dict:
            for name,child in value.items():
                need(type(name) is str,'string physical report field')
                need(not under(name,after),'target-root path cannot preexist in original inventory')
                if under(name,before):need(path in key_fields,'every output-root inventory key is explicitly allowlisted')
                visit(child,path+(name,))
        elif type(value) is list:
            for index,child in enumerate(value):visit(child,path+(index,))
        elif type(value) is str:
            need(not under(value,after),'target-root path cannot preexist in original field')
            if under(value,before):need(path in value_fields,'every output-root path value is explicitly allowlisted')
    visit(document,())
def transformed(document,before,after,*,key_fields,value_fields):
    canonical(before);canonical(after)
    need(before!=after and not before.startswith(after+'/') and not after.startswith(before+'/'),'two disjoint exact source roots')
    paths=tuple(key_fields)+tuple(value_fields)
    need(type(key_fields) is tuple and type(value_fields) is tuple and len(set(paths))==len(paths),'frozen unique allowlisted field paths')
    for i,a in enumerate(paths):
        for b in paths[i+1:]:need(a[:len(b)]!=b and b[:len(a)]!=a,'no overlapping allowlisted fields')
    check_occurrences(document,before,after,key_fields,value_fields)
    result=copy.deepcopy(document);changes=[]
    for path in key_fields:
        values=field(result,path);need(type(values) is dict,'declared path-key inventory')
        rebound={}
        for name,value in values.items():
            need(type(name) is str,'physical inventory string key')
            if name==before or name.startswith(before+'/'):
                new=replace_path(name,before,after)
                changes.append(dict(field=list(path),kind='key',before=name,after=new,unchanged_value=pin(encoded(value))))
            else:new=name
            need(new not in rebound,'injective physical inventory mapping without collisions')
            rebound[new]=value
        values.clear();values.update(rebound)
    for path in value_fields:
        value=field(result,path);new=replace_path(value,before,after)
        parent=field(result,path[:-1]) if len(path)>1 else result
        parent[path[-1]]=new;changes.append(dict(field=list(path),kind='value',before=value,after=new))
    need(changes,'at least one actual physical output-root mapping')
    return result,changes
def compare(original,reproduced,before,after,*,key_fields,value_fields):
    """Field tuples must be literal constants in the frozen production consumer."""
    mapped,changes=transformed(original,before,after,key_fields=key_fields,value_fields=value_fields)
    need(encoded(mapped)==encoded(reproduced),'every unlisted field and every non-path value is exactly unchanged')
    inverse,reverse=transformed(reproduced,after,before,key_fields=key_fields,value_fields=value_fields)
    need(encoded(inverse)==encoded(original),'complete original report restored byte for byte')
    forward={(tuple(x['field']),x['kind'],x['before'],x['after']) for x in changes}
    backward={(tuple(x['field']),x['kind'],x['after'],x['before']) for x in reverse}
    need(forward==backward and len(forward)==len(changes)==len(reverse),'complete bidirectional path inventory')
    return dict(schema='heptatorch.physical-source-report-root-rebinding.v1',
        original=pin(encoded(original)),reproduced=pin(encoded(reproduced)),
        original_root=before,reproduction_root=after,
        allowed_key_fields=[list(x) for x in key_fields],allowed_value_fields=[list(x) for x in value_fields],
        changes=changes,full_report_forward_equal=True,full_report_inverse_equal=True,
        all_non_path_fields_unchanged=True,all_original_bytes_modes_and_hash_values_unchanged=True,
        all_output_root_occurrences_explicitly_allowlisted=True,
        generic_string_replacement_performed=False,numerical_qualification_granted=False)

def self_test():
    before='/source/cold';after='/source/fresh'
    keys=(('physical_inputs',),);values=(('physical_partitions',0,'root'),)
    original=dict(physical_inputs={before+'/aggregate.hepta':dict(bytes=17,sha256='a'*64,mode=420),
                    '/outside/constant.py':dict(bytes=19,sha256='b'*64,mode=420)},
                  physical_partitions=[dict(root=before+'/partition',files=35)],
                  unchanged=dict(status='PASS',functions=3700,gate=32768))
    copied,_=transformed(original,before,after,key_fields=keys,value_fields=values)
    report=compare(original,copied,before,after,key_fields=keys,value_fields=values)
    controls=[]
    def reject(label,callback):
        try:callback()
        except ValueError as error:controls.append(dict(name=label,status='REJECTED',error=str(error)))
        else:raise ValueError('invalid physical report admitted: '+label)
    for label,key,new in [('modified_byte_count','bytes',18),('modified_mode','mode',384),('modified_SHA','sha256','c'*64)]:
        corrupt=copy.deepcopy(copied);corrupt['physical_inputs'][after+'/aggregate.hepta'][key]=new
        reject(label,lambda c=corrupt:compare(original,c,before,after,key_fields=keys,value_fields=values))
    corrupt=copy.deepcopy(copied);corrupt['unchanged']['gate']=65536
    reject('modified_original_capacity',lambda:compare(original,corrupt,before,after,key_fields=keys,value_fields=values))
    unexpected=copy.deepcopy(original);unexpected['unlisted_path']=before+'/unexpected'
    unexpected_new=copy.deepcopy(copied);unexpected_new['unlisted_path']=after+'/unexpected'
    reject('unlisted_path_field',lambda:compare(unexpected,unexpected_new,before,after,key_fields=keys,value_fields=values))
    unexpected_new['unlisted_path']=before+'/unexpected'
    reject('unlisted_stale_root_field',lambda:compare(unexpected,unexpected_new,before,after,key_fields=keys,value_fields=values))
    collide=copy.deepcopy(original);collide['physical_inputs'][after+'/aggregate.hepta']=dict(bytes=17,sha256='a'*64,mode=420)
    reject('inventory_collision',lambda:transformed(collide,before,after,key_fields=keys,value_fields=values))
    reject('overlapping_roots',lambda:transformed(original,before,before+'/child',key_fields=keys,value_fields=values))
    return dict(status='PASS_SYNTHETIC_MAPPING_CONTROLS_ONLY',round_trip=report,negative_controls=controls,actual_native_or_source_report_qualification=False)
if __name__=='__main__':print(json.dumps(self_test(),sort_keys=True,indent=2))
