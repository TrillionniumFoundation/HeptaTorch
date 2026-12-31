#!/usr/bin/env python3
"""Create the independent full112 external-owner byte comparison successor."""
import argparse,copy,hashlib,json,os,resource,runpy,signal,time
from pathlib import Path
TARGET='native_f32_graph_external_owner_r46_v1'
RT='source82/tools/current_runtime/source/runtime.hepta'
U='source82/tools/current_runtime/source/units/scan3920v1_27.hepta'
MF='source82/tools/current_runtime/source/manifest.json'
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def stable(p):
 need(p.is_file()and not p.is_symlink(),'ordinary input '+str(p));a=p.stat();b=p.read_bytes();c=p.stat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns,c.st_ctime_ns),'stable input');return b
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--parent',type=Path,required=True);ap.add_argument('--candidate',type=Path,required=True);ap.add_argument('--expected-parent',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));os.nice(19);signal.alarm(90);start=time.monotonic()
 iraw=stable(a.expected_parent);need(pin(iraw)==dict(bytes=32557,sha256='e0ffdafbda5da3dd804b043bad5b7f97bb0f2618f37939d6619ec4f0f90e7747'),'whole fixed parent112 inventory');inventory=json.loads(iraw);before={}
 for row in inventory['files']:
  b=stable(a.parent/row['path']);need(pin(b)=={k:row[k]for k in ('bytes','sha256')}and git(b)==row['git_blob_sha'],'complete fixed parent '+row['path']);before[row['path']]=b
 need(len(before)==112,'all112 original files');p=json.loads(before['PROFILE.json']);need(len(p['files'])==110 and p['source_origin_index']is None and p['expected_native_sha256']is None and p['runtime_qualified']is False,'parent qualification pending')
 for path,want in p['files'].items():need(pin(before[path])==want,'all110 profile inputs')
 builder=before[p['builder']['path']];need(pin(builder)==dict(bytes=18797,sha256='e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c'),'whole unchanged active builder')
 M=runpy.run_path(str(a.parent/p['builder']['path']),run_name='_original_builder');need(M['LIMITS']==p['original14_limits'],'all14 original limits')
 old=stable(a.candidate/'BEFORE.hepta');new=stable(a.candidate/'CANDIDATE.hepta');relation_raw=stable(a.candidate/'COMPLETE_SOURCE_RELATION.json')
 need(pin(old)==dict(bytes=13750,sha256='ece5b2455037730992eb4599031d0ffb0fce0cb0d83ab2a205e0778cbe6022f6')and pin(new)==dict(bytes=18334,sha256='6263999d0df973a273c397e07d836f139eb514b821144f76840915b74095b6cd'),'complete old/new body')
 need(pin(relation_raw)==dict(bytes=40793,sha256='0fc89bbf138db8a9a77d79a7cf46128a03a3ed1f06141a5d3a3e8e173bf127c2'),'original complete four-edit inverse')
 after=dict(before);relations=[]
 for path in (RT,U):
  b=before[path];need(b.count(old)==1 and b.count(new)==0,'one fixed original body');offset=b.index(old);out=b.replace(old,new);need(out.count(new)==1 and out.replace(new,old)==b,'whole source forward and inverse')
  after[path]=out;relations.append(dict(path=path,before=pin(b),after=pin(out),offset=offset,old_body=pin(old),new_body=pin(new),whole_forward_inverse_equal=True))
 rb=M['parse_source'](before[RT]);ra=M['parse_source'](after[RT]);ub=M['parse_source'](before[U],unit=True);ua=M['parse_source'](after[U],unit=True)
 need(rb['signatures']==ra['signatures']and len(ra['definitions'])==4483,'all4483 runtime signatures')
 need([x for x in rb['definitions']if rb['definitions'][x]!=ra['definitions'][x]]==[TARGET],'only one whole runtime body changed')
 need(ub['signatures']==ua['signatures']and ub['exports']==ua['exports']and ub['imports']==ua['imports'],'all254 physical signatures and imports/exports')
 need([x for x in ub['definitions']if ub['definitions'][x]!=ua['definitions'][x]]==[TARGET],'only one physical definition changes')
 manifest=json.loads(before[MF]);manifest['name']='current110-external-owner-byte-compare-v1';manifest['runtime']['sha256']=pin(after[RT])['sha256']
 for key in ('functions','blocks','instructions'):manifest['runtime'][key]=ra[key]
 entries=[e for e in manifest['units']if e['name']=='scan3920v1_27'];need(len(entries)==1,'one provider');entries[0]['sha256']=pin(after[U])['sha256'];after[MF]=enc(manifest)
 p2=copy.deepcopy(p);p2['name']=manifest['name']
 for path in (RT,U,MF):p2['files'][path]=pin(after[path])
 p2['source_counts']={k:ra[k]for k in ('functions','blocks','instructions')};p2['source_counts']['units_planned']=64
 p2['source_derivation']=dict(schema='heptatorch.external-owner.ordered-byte-comparison-source-successor.v1',parent_profile=pin(before['PROFILE.json']),parent_inventory=pin(iraw),changed_original_functions=[TARGET],new_functions=[],complete_relation=pin(relation_raw),whole_runtime_inverse_exact=True,original14_limits_unchanged=True,native_qualification=None)
 after['PROFILE.json']=enc(p2);need(set(k for k in before if before[k]!=after[k])=={RT,U,MF,'PROFILE.json'},'exact four changed logical files')
 need(p2['original14_limits']==p['original14_limits']and p2['original_supervised_gate']==p['original_supervised_gate']and p2['original_tool_calls']==p['original_tool_calls'],'original qualification limits unchanged')
 out=a.output.resolve();need(not out.exists(),'fresh successor output');out.mkdir(parents=True);package=out/'package';package.mkdir();written=[]
 for path,b in after.items():
  dest=package/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);need(stable(dest)==b,'whole successor write');written.append(dict(path=path,**pin(b),git_blob_sha=git(b),changed=before[path]!=b))
 for path,want in p2['files'].items():need(pin(stable(package/path))==want,'whole successor110 binding')
 _,units,summary=M['check_sources'](manifest,package/Path(MF).parent,M['read_file'])
 need({k:summary[k]for k in ('functions','blocks','instructions','units_planned')}==p2['source_counts'],'complete actual original source gate')
 physical=[];aggregate_calls=0
 for entry,raw,parsed in units:
  calls=M['CALL'].findall(raw);imported=sum(target.decode()in parsed['imports']for target in calls);aggregate_calls+=len(calls)
  physical.append(dict(name=entry['name'],source=pin(raw),signatures=len(parsed['signatures']),definitions=len(parsed['definitions']),blocks=parsed['blocks'],instructions=parsed['instructions'],calls=len(calls),imported_call_occurrences=imported))
 need(len(physical)==64 and sum(x['definitions']for x in physical)==4513,'complete64 physical definitions')
 for path,b in before.items():need(stable(a.parent/path)==b,'whole parent unchanged at finish')
 inv=dict(schema='heptatorch.external-owner.complete112-successor-inverse.v1',parent_inventory=pin(iraw),source_relations=relations,whole_function_relation=json.loads(relation_raw),metadata=[dict(path=path,before_utf8=before[path].decode(),after_utf8=after[path].decode(),before=pin(before[path]),after=pin(after[path]))for path in (MF,'PROFILE.json')],all_other108_files_unchanged=True,all4483_runtime_ABI_unchanged=True,all254_unit27_ABI_unchanged=True,whole_inverse_reconstructs_all112_parent_bytes=True)
 report=dict(schema='heptatorch.external-owner.complete112-source-successor.v1',status='PASS_COMPLETE112_AND_ORIGINAL_SOURCE_GATE',elapsed_seconds=time.monotonic()-start,parent_profile=pin(before['PROFILE.json']),successor_profile=pin(after['PROFILE.json']),runtime_before=pin(before[RT]),runtime_after=pin(after[RT]),all14_original_limits=M['LIMITS'],full_original_source_summary=summary,physical64=physical,aggregate_runtime_calls=len(M['CALL'].findall(after[RT])),physical_all_calls=aggregate_calls,physical_imported_call_occurrences=sum(x['imported_call_occurrences']for x in physical),whole_function_changed=TARGET,all4482_other_runtime_bodies_unchanged=True,all108_other_files_unchanged=True,model_qualification_transferred=False,native_executed=False,runtime_qualified=False,source_origin_index=None,expected_native_sha256=None,files=written)
 (out/'COMPLETE_INVERSE.json').write_bytes(enc(inv));(out/'EXPECTED_SUCCESSOR112.json').write_bytes(enc(dict(schema='heptatorch.external-owner.complete112-successor-bindings.v1',files=written)));(out/'REPORT.json').write_bytes(enc(report));signal.alarm(0);print(json.dumps({k:v for k,v in report.items()if k not in ('physical64','files','full_original_source_summary')},sort_keys=True))
if __name__=='__main__':main()
