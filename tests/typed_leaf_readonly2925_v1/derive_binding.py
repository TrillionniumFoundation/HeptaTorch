#!/usr/bin/env python3
"""Lock a newly completed2929 cold build by reversible adaptation of the full2925 reader."""
import argparse,ast,hashlib,json
from pathlib import Path
BASIS_SHA='99ac3f3e5c4bc01a08f67ae3c559cc2aacc5d9c4195e1de3509f410726955595'
RUN_SHA='3e694611d86228d7c25b837fb81ad451c84bf8961bffee56347f8b09923c6bd1'
SOURCE=dict(bytes=9679306,sha256='b22d6d47de1fbf8118c0a528d2cca87d45c5653567a37aa227332754b99193e5')
PARENT='9f9cdc6de97a79bb2a21fe39bea8eca2b719080346826ca79c9c619c8440ef06'
COMPOSER='faa83ec90d0aba353cf3d41ec0e4daa543ad43b2e69adfa2b14179da09a5c749'
BUILDER='bf6ad55105eb84ccdeba3b3b2dbed13e2504ec3ae36985eee98adeaa7b7787d8'
KERNEL='10a50ececeb14e85dd3cae1af91b2277a963cb80a1c704c1f8f87b41b031c990'
GENERATOR='78f6e3bef2fedaa251c927d71c6a8be80325a9b6a2ffd9631f10436431fe89e7'
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(path):
    path=Path(path)
    with path.open('rb')as stream:return dict(bytes=path.stat().st_size,sha256=hashlib.file_digest(stream,'sha256').hexdigest())
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):Path(path).write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def transform(original,edits):
    source=original.decode('ascii');records=[]
    for before,after,count in edits:
        if before==after:continue
        need(source.count(before)==count,'exact original source replacement: '+before)
        positions=[];start=0
        while True:
            at=source.find(before,start)
            if at<0:break
            positions.append(at);start=at+len(before)
        result=source.replace(before,after)
        inverse=result
        delta=len(after)-len(before)
        for i,at in reversed(list(enumerate(positions))):
            pos=at+i*delta
            need(inverse[pos:pos+len(after)]==after,'exact recorded reverse range')
            inverse=inverse[:pos]+before+inverse[pos+len(after):]
        need(inverse==source,'entire single-step inverse')
        records.append(dict(before=before,after=after,count=count,positions_before=positions))
        source=result
    recovered=source
    for row in reversed(records):
        delta=len(row['after'])-len(row['before'])
        for i,at in reversed(list(enumerate(row['positions_before']))):
            pos=at+i*delta
            need(recovered[pos:pos+len(row['after'])]==row['after'],'complete reverse original exact position')
            recovered=recovered[:pos]+row['before']+recovered[pos+len(row['after']):]
    need(recovered.encode('ascii')==original,'entire unmodified original reader/supervisor inverse')
    raw=source.encode('ascii');ast.parse(raw);return raw,records
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ['repository','build','output']:p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();repo=a.repository.resolve(strict=True);build=a.build.resolve(strict=True);out=a.output.absolute()
    out.mkdir(parents=True,exist_ok=False)
    basis=repo/'tests/typed_leaf_general2912_v1/binding.py';native_run=repo/'tests/typed_leaf_general_rank4_v1/run-native.py'
    need(pin(basis)['sha256']==BASIS_SHA and pin(native_run)['sha256']==RUN_SHA,'whole frozen2925 original reader and numerical supervisor')
    top=json.loads((build/'build.json').read_bytes());elf=pin(build/'native/heptatorch')
    need(top['status']=='PASS_COMPLETE_NATIVE_BUILD_ONLY'and top['schema']=='heptatorch.typed-leaf-readonly2929.build.v1'
         and top['functions']==2929 and pin(build/'aggregate.hepta')==SOURCE,'entire actually built2929 source')
    need(top['source']['sha256']==SOURCE['sha256']and top['native']['sha256']==elf['sha256']
         and top['native']['bytes']==elf['bytes']and top['parent']['sha256']==PARENT,'whole recorded actual source/native/parent identities')
    units=top['units'];processes=top['native_processes']
    need(isinstance(units,int)and units>0 and processes==units+1,'actual complete native population')
    producer=Path(top['composer']['path']).parent
    for name,sha in [('compose.py',COMPOSER),('build.py',BUILDER),('kernels.hepta',KERNEL),('generate.py',GENERATOR)]:
        need(pin(producer/name)['sha256']==sha,'whole frozen current producer '+name)
    raw=basis.read_bytes();text=raw.decode('ascii')
    edits=[
      (text.splitlines()[0]+'\n','"""Read every actual2929 artifact and complete2925/2912/2904/2895 source inverses; native identity observed from this new cold build."""\n',1),
      ('SOURCE="9f9cdc6de97a79bb2a21fe39bea8eca2b719080346826ca79c9c619c8440ef06"','SOURCE="'+SOURCE['sha256']+'"',1),
      ('SOURCE_BYTES=9657236','SOURCE_BYTES='+str(SOURCE['bytes']),1),
      ('NATIVE_BYTES=11067392','NATIVE_BYTES='+str(elf['bytes']),1),
      ('UNITS=55','UNITS='+str(units),1),('NATIVE_PROCESSES=56','NATIVE_PROCESSES='+str(processes),1),
      ('NATIVE="1f271b6f1e19c2f084739e2601dd0a0386b59d295ee94aac17f18d254f5a9d7f"','NATIVE="'+elf['sha256']+'"',1),
      ('PARENT="d902d868cd0676d6877b9cdfd6f791c38a3934be195bda9b932505112562e033"','PARENT="'+PARENT+'"',1),
      ('COMPOSER="3051fbd49a540ec8f9c24890aee074abeb493bb14b674b7b78586a6089fdfa35"','COMPOSER="'+COMPOSER+'"',1),
      ('BUILDER="1284785c2286fb1bba857174de6e3e4e0902db8cda3e131c37de923e16b7344d"','BUILDER="'+BUILDER+'"',1),
      ('KERNELS="4ee365c2a85989c8414e28d9f4678c0ecb4008677a874f71f2f790d20cb62b33"','KERNELS="'+KERNEL+'"',1),
      ('f205c4b19b8c0240c3aa03c4d36ed486cd73a68aa8ca2f3b9c7e64ae68636588',GENERATOR,1),
      ('heptatorch.typed-leaf-general2925.build.v1','heptatorch.typed-leaf-readonly2929.build.v1',1),
      ('top["functions"]==2925','top["functions"]==2929',1),
      ('complete fixed actual2925 cold identity','complete fixed actual2929 cold identity',1),
      ('top["parent"]["bytes"]==9621655','top["parent"]["bytes"]==9657236',1),
      ('whole exact frozen2912 parent','whole exact frozen2925 parent',1),
      ('leafmap2925_original_complete_artifact_reader','leafpure2929_original_complete_artifact_reader',1),
      ('reader.PROFILES["leafmap2925"]=dict(functions=2925','reader.PROFILES["leafpure2929"]=dict(functions=2929',1),
      ('prefix="hialeafmap2925"','prefix="hialeafpure2929"',1),
      ('reader.bind(root/"native","leafmap2925")','reader.bind(root/"native","leafpure2929")',1),
      ('leafmap2925_complete_parent_source_inverse','leafpure2929_complete_parent_source_inverse',1),
      ('PASS_COMPLETE_2912_2904_2895_SOURCE_INVERSES_ONLY','PASS_COMPLETE_2925_2912_2904_2895_SOURCE_INVERSES_ONLY',1),
      ('and admission["complete2904_byte_inverse"] is True','and admission["complete2912_byte_inverse"] is True\n         and admission["complete2904_byte_inverse"] is True',1),
      ('admission["changed_functions"]==["leaflayout2849_geometry","leaflayout2849_plan","leaflayout2849_decode"]','admission["changed_functions"]==["leafmap2912_geometry"]',1),
      ('admission["added_functions"]==["leafmap2912_domain","leafmap2912_swap","leafmap2912_sift","leafmap2912_sort","leafmap2912_fill","leafmap2912_unique","leafmap2912_discard","leafmap2912_build","leafmap2912_geometry","leafmap2912_decode","leafmap2912_previous_geometry","leafmap2912_previous_plan","leafmap2912_previous_decode"]','admission["added_functions"]==["leafpure2925_radices","leafpure2925_difference","leafpure2925_unique","leafpure2925_previous_geometry"]',1),
      ('all entire original2912,2904,2895 source inverses and exact modification population','all entire original2925,2912,2904,2895 source inverses and exact modification population',1),
      ('PASS_COMPLETE_TYPED_LEAF_GENERAL2925_BUILD_BINDING','PASS_COMPLETE_TYPED_LEAF_READONLY2929_BUILD_BINDING',1),
      ('functions=2925,source_sha256=SOURCE','functions=2929,source_sha256=SOURCE',1),
      ('independent_complete_2904_ancestor_byte_inverse=True,','independent_complete_2912_ancestor_byte_inverse=True,\n        independent_complete_2904_ancestor_byte_inverse=True,',1)]
    rendered,records=transform(raw,edits)
    (out/'basis-binding2925.py').write_bytes(raw);(out/'binding.py').write_bytes(rendered)
    save(out/'binding-source-inverse.json',dict(status='PASS_COMPLETE_ORIGINAL2925_READER_BYTE_INVERSE',basis=ident(raw),current=ident(rendered),edits=records,
        native_identity_observed_from_new_actual_cold_build=elf,actual_function_count=2929,actual_units=units,actual_native_processes=processes,
        complete_original_artifact_reader_outer_inputs_process_conditions_and_census_preserved=True,full_runtime_qualification_claimed=False))
    base_run=native_run.read_bytes();binding_sha=ident(rendered)['sha256']
    edits=[
      ("BINDING_SHA='"+BASIS_SHA+"'","BINDING_SHA='"+binding_sha+"'",1),
      ("BUILDER_SHA='1284785c2286fb1bba857174de6e3e4e0902db8cda3e131c37de923e16b7344d'","BUILDER_SHA='"+BUILDER+"'",1),
      ('leafmap2925_complete_build_binding','leafpure2929_complete_build_binding',1),
      ('leafmap2925_complete_capture_producer','leafpure2929_complete_capture_producer',1),
      ('PASS_ACTUAL2925_GENERAL_RANK4_COMPLETE_NATIVE_PREDICATES','PASS_ACTUAL2929_GENERAL_RANK4_COMPLETE_NATIVE_PREDICATES',1)]
    run,records=transform(base_run,edits);(out/'basis-run-native2925.py').write_bytes(base_run);(out/'run-native.py').write_bytes(run)
    save(out/'native-source-inverse.json',dict(status='PASS_COMPLETE_ORIGINAL2925_NATIVE_SUPERVISOR_BYTE_INVERSE',basis=ident(base_run),current=ident(run),edits=records,
        all_original_numerical_Version_physical_Storage_Owner_retained_release_assertions_unchanged=True,
        original_fixture_unchanged=True,original_helpers_unchanged=True,original_timeout900_unchanged=True))
    need(basis.read_bytes()==raw and native_run.read_bytes()==base_run,'all original source bytes unchanged')
    print(json.dumps(dict(status='PASS_COMPLETE_REVERSIBLE2929_READER_AND_NATIVE_SUPERVISOR_DERIVATION_ONLY',binding=pin(out/'binding.py'),native_supervisor=pin(out/'run-native.py'),observed_native=elf,functions=2929,units=units,native_processes=processes)),flush=True)
if __name__=='__main__':main()
