"""Whole3844-to3840 source projection for the unchanged original84/36 consumers."""
from pathlib import Path
import hashlib,importlib.util
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=12608599,sha256='7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb')
PARENT=dict(bytes=12592828,sha256='215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1')
PRODUCER=dict(bytes=6274,sha256='3b95d9a0515c725e7a2d3edfc3514d730c72829a6d38d90fd544781017670c77')
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def verify_projection(current,previous):
 need(pin(current)==SOURCE and pin(previous)==PARENT,'whole exact3844 and Saved3840 source identities')
 path=HERE/'basis-cumprod-derive.py';raw=path.read_bytes();need(pin(raw)==PRODUCER,'complete unchanged pure component producer')
 spec=importlib.util.spec_from_file_location('whole_frozen_cumprod3844_producer',path);D=importlib.util.module_from_spec(spec);spec.loader.exec_module(D)
 reproduced,old,new,edits=D.derived(previous)
 need(reproduced==current and len(old)==3840 and len(new)==3844,'complete original component producer reexecuted')
 changed={name for name in old if old[name]!=new[name]};added=set(new)-set(old)
 need(changed=={'u1524_rankn_i64_cumprod_tensor'}and added=={'publiccumprod3844_previous_tensor','publiccumprod3844_float_tensor','publiccumprod3844_float_fill','publiccumprod3844_float_lane'},'exact one changed and four additional full bodies')
 need(all(old[n]==new[n]for n in old if n not in changed),'all3839 other original full bodies remain byte-identical')
 prefix=b'fn publiccumprod3844_previous_tensor(';old_prefix=b'fn u1524_rankn_i64_cumprod_tensor('
 need(new['publiccumprod3844_previous_tensor'].count(prefix)==1 and new['publiccumprod3844_previous_tensor'].replace(prefix,old_prefix,1)==old['u1524_rankn_i64_cumprod_tensor'],'complete original integer implementation retained under one declaration inverse')
 suffix=b''.join(new[n]for n in('publiccumprod3844_previous_tensor','publiccumprod3844_float_tensor','publiccumprod3844_float_fill','publiccumprod3844_float_lane'))
 need(current.endswith(suffix),'whole four-body component suffix')
 restored=current[:-len(suffix)].replace(new['u1524_rankn_i64_cumprod_tensor'],old['u1524_rankn_i64_cumprod_tensor'],1)
 need(restored==previous,'entire original3840 source byte-for-byte restored')
 need(path.read_bytes()==raw,'unchanged complete component source')
 return dict(status='PASS_COMPLETE3844_TO3840_SOURCE_PROJECTION_ONLY',source=SOURCE,parent=PARENT,producer=PRODUCER,functions=3844,unchanged_functions=3839,changed=sorted(changed),added=sorted(added),whole_forward_equal=True,whole_reverse_equal=True,whole_original_integer_body_equal=True,whole_component_inverses=edits,complete_native_admission_required=True,numeric_qualification_transferred=False,native_executed=False,Torch_executed=False)
