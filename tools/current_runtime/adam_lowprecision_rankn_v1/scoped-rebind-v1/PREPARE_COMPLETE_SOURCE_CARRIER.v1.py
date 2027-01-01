#!/usr/bin/env python3
"""Losslessly package the complete e157 source relation and derive its exact restorer."""
import ast,base64,hashlib,json,resource,signal,time,zlib
from pathlib import Path
S=Path(__file__).resolve().parent
H=S.parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise AssertionError(m)
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole create-only write')
 need(p.read_bytes()==b,'whole output readback')
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);cpu=time.process_time();start=time.monotonic()
 source=S/'actual-source-v1/result/COMPLETE_SOURCE_RELATION.json.zlib';compressed=source.read_bytes();need(pin(compressed)==dict(bytes=403905,sha256='00e8a8464cff79596eacff762e81b3ec6e0d0684753ccc9c1fb869c192ebf2ad'),'fixed full actual relation')
 d=zlib.decompressobj();raw=d.decompress(compressed,2461884)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==dict(bytes=2461883,sha256='e7857a0b5987e6b6e7e0239bd5361518faacac98a707963225c919c80b4ef6a4'),'complete zlib EOF and exact body')
 proof=json.loads(raw);need(len(proof['all113_before'])==len(proof['all113_after'])==113 and len(proof['body_relations'])==2 and len(proof['new_bodies'])==1,'complete exact source scope')
 frozen=S/'complete-source-carrier-v1';frozen.mkdir(exist_ok=False);parts=[]
 for i,offset in enumerate(range(0,len(compressed),65536)):
  piece=compressed[offset:offset+65536];record=dict(index=i,offset=offset,base64=base64.b64encode(piece).decode(),**pin(piece));body=enc(record);name='part-%04d.json'%i;put(frozen/name,body);parts.append(dict(path=name,offset=offset,content=pin(body),decoded=pin(piece)))
 index=dict(schema='heptatorch.scoped-view-root.complete-source-carrier.v1',encoded=pin(compressed),decoded=pin(raw),parts=parts,complete_relation=True);put(frozen/'INDEX.json',enc(index));need(b''.join(base64.b64decode(json.loads((frozen/x['path']).read_bytes())['base64'],validate=True)for x in parts)==compressed,'all carrier parts full inverse')
 old_path=H/'metadata-transpose-first-refusal-v1/RESTORE_SCOPED_METADATA113.v2.py';before=old_path.read_text();need(pin(before.encode())==dict(bytes=8009,sha256='4510bf1c7fd31c08a2aab7651cbaadf8677dbc6ffb1c60b348d94ee41c07dfbd'),'fixed full parent restorer')
 edits=[
 ('Rebuild all 113 exact d42b files from fb49 and the complete nine-part source relation.','Rebuild all 113 exact e157 files from d42 and the complete seven-part source relation.'),
 ("ENCODED=(536059,'f9d860aefc9d992f48d9109ed46fe5dee6eb40bdaaa6714319d597ce12bdab49')","ENCODED=(403905,'00e8a8464cff79596eacff762e81b3ec6e0d0684753ccc9c1fb869c192ebf2ad')"),
 ("DECODED=(3513088,'978a3fc222e70a1837cb89e7f9ba8d5ff408a82cded739929563a4c037715be2')","DECODED=(2461883,'e7857a0b5987e6b6e7e0239bd5361518faacac98a707963225c919c80b4ef6a4')"),
 ("CHANGED={'scanad3845_previous_descriptor_valid','halfclone2806_global_dtype_audit','rankn_strided60014_command','adam_rankn_lowp_owner_audit_v1'}","CHANGED={'to_view_base_node','to_view_base_release'}"),
 ("ADDED={'adam_rankn_lowp_descriptor_fallback_v1','adam_rankn_lowp_dtype_fallback_v1','adam_rankn_lowp_strided_lookup_v1','adam_rankn_lowp_binding_count_v1','adam_rankn_lowp_binding_census_v1','adam_rankn_lowp_binding_leaf_v1'}","ADDED={'adam_rankn_lowp_view_private_base_v1'}"),
 ("TOUCHED={'scan3920v1_03.hepta','scan3920v1_11.hepta','f32_f64_fill_joint_partition_r40_v1_extra_1.hepta'}","TOUCHED={'scan3920v1_01.hepta','scan3920v1_04.hepta'}"),
 ("len(index['parts'])==9","len(index['parts'])==7"),
 ("proof['all4627_old_ABI_headers_unchanged']","proof['all4633_old_ABI_headers_unchanged']"),
 ("proof['all4623_other_old_bodies_unchanged']","proof['all4631_other_old_bodies_unchanged']"),
 ("proof['all_other61_units_byte_identical']","proof['all_other62_units_byte_identical']"),
 ("len(proof['body_relations'])==4 and len(proof['clone_relations'])==3","len(proof['body_relations'])==2 and len(proof['clone_relations'])==0"),
 ("check(oldentry,dict(bytes=11421,sha256='84dcaa627c5daa7f3700430dfdba9d2ec5872bb81b2e7e383df6121a422666d2'))","check(oldentry,dict(bytes=11421,sha256='a9ba5b98b48bbd8ff4a0288a349b63c9afb2fd88e4bec9d647420a5ebfe9fc73'))"),
 ("check(entry,dict(bytes=11421,sha256='a9ba5b98b48bbd8ff4a0288a349b63c9afb2fd88e4bec9d647420a5ebfe9fc73'))","check(entry,dict(bytes=11421,sha256='63cd81bd40c44fb05d85e4c8957b1ef59f4f660e3334dc606892ccf5a2006bda'))"),
 ('dict(functions=4633,blocks=45024,instructions=213059,units_planned=64)','dict(functions=4634,blocks=45030,instructions=213070,units_planned=64)'),
 ("heptatorch.scoped-metadata.exact113-restoration.v1","heptatorch.scoped-view-root.exact113-restoration.v1")]
 after=before;rows=[]
 for a,b in edits:
  need(after.count(a)==1,'unique full restorer edit');after=after.replace(a,b);rows.append(dict(before=a,after=b,occurrences=1))
 inverse=after
 for a,b in reversed(edits):need(inverse.count(b)==1,'unique reverse restorer edit');inverse=inverse.replace(b,a)
 need(inverse==before,'complete restorer inverse');ast.parse(after);put(S/'RESTORE_SCOPED_VIEW_ROOT113.v1.py',after.encode());put(S/'RESTORER_CONTROL_INVERSE.json',enc(dict(before=before,after=after,before_pin=pin(before.encode()),after_pin=pin(after.encode()),edits=rows,whole_inverse_equal=True,algorithm_changes=False)))
 need(source.read_bytes()==compressed and old_path.read_text()==before,'all original inputs unchanged');used=time.process_time()-cpu;elapsed=time.monotonic()-start;need(used<=10 and elapsed<15,'original preparation bounds')
 put(frozen/'REPORT.json',enc(dict(status='PASS_COMPLETE_RELATION_CARRIER_AND_RESTORER_DERIVATION',source=pin(compressed),decoded=pin(raw),parts=len(parts),whole_carrier_inverse=True,whole_restorer_inverse=True,restorer=pin(after.encode()),native_VM_Torch_executed=False,CPU_seconds=used,wall_seconds=elapsed,limits=dict(CPU=10,wall=15,AS=268435456))));signal.alarm(0);print(json.dumps(dict(status='PASS_COMPLETE_SOURCE_CARRIER_PREPARATION',parts=len(parts),CPU_seconds=used,wall_seconds=elapsed),sort_keys=True))
if __name__=='__main__':main()
