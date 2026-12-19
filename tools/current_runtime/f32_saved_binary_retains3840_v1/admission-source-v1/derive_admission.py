from pathlib import Path
import ast,hashlib,json
R=Path(__file__).resolve().parent/'package'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
before=(R/'basis3838/admission.py').read_bytes();value=before.decode();edits=[]
def change(a,b,count=1):
 global value
 assert value.count(a)==count,(a,value.count(a));value=value.replace(a,b);edits.append(dict(before=a,after=b,count=count))
def constant(name,new):
 node=next(n for n in ast.parse(value).body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id==name)
 change(ast.get_source_segment(value,node),name+'='+repr(new))
constant('SOURCE',dict(bytes=12592828,sha256='215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1'))
constant('ORIGINAL_PROJECTED',dict(bytes=11444465,sha256='ac296d1d2162fa5fbeeac6e87131fb6dc715ec60005d7041dcab693e976ccb85'))
constant('PROJECTED',dict(bytes=11451849,sha256='0fc12058621914abdf06f49b52e096a0fdb0469acef7939e972ed1580e577414'))
constant('PROJECTION_LOCK',dict(bytes=2889,sha256='9fa5a8e17cfb2dbc16c69b5a5354537758c07702511d574f44b90dd0ffedc9c0'))
constant('NATIVE',dict(bytes=13381632,sha256='8d7b99003ef84ed707a7e529b42e990a609d1ea36e3e3b25d786b0ad4e275aac'))
constant('SOURCE_EVIDENCE',pin((R/'source_evidence.py').read_bytes()))
constant('CONTROLLERS',{p.name:pin(p.read_bytes())for p in sorted((R/'runtime/native-package').iterdir())})
change('source_root/"joint3838/aggregate.hepta"','source_root/"grafted/aggregate.hepta"',value.count('source_root/"joint3838/aggregate.hepta"'))
start=value.index(' package_checker=module(HERE/"source_check.py"');stop=value.index(' basis_record=json.loads(',start)
prelude=''' package_checker=module(HERE/"source_check.py","saved3840_complete_admission_source_check");package_info=package_checker.validate()
 for name,want in package_info["files"].items():R(HERE/name,want)
 binding_raw=R(build_root.parent/"portable-admission-inputs.json");binding=json.loads(binding_raw)
 if source_package is None:source_package=Path(binding["roots"]["source_package"]).resolve(strict=True)
 E=module(HERE/"source_evidence.py","saved3840_complete_source_capacity_reader",SOURCE_EVIDENCE)
 roots=E.context(binding,source_root,build_root,basis,source_package)
 def ordinary_callback(path):
  mode=stat.S_IMODE(Path(path).lstat().st_mode);need(mode in(0o644,0o500),"original ordinary/executable callback modes");return R(Path(path),mode=mode)
 parent_admission_source=roots["previous_admission_package"]/"admission.py"
 need(R(parent_admission_source,dict(bytes=38911,sha256="d759c182d7fe47d7e920d2bbf407c34f1edce8848443477761d6fd2a8fdd4821"))==R(HERE/"basis3838/admission.py"),"entire frozen3838 parent reader at actual source path")
 L=module(parent_admission_source,"saved3840_complete_original3838_reader")
 legacy=L.admit(roots["previous_source_root"],roots["previous_build_root"],basis,ordinary_callback,source_package=roots["previous_source_package"])
 gc.collect()
 need(legacy["source"]==E.PREVIOUS and legacy["native"]==L.NATIVE and legacy["units"]==31 and legacy["products_per_side"]==66 and legacy["processes"]==64 and legacy["original_limits"]==LIMITS,"entire actual3838 source and paired admission")
 legacy_raw=R(roots["previous_admission_report"],E.PREVIOUS_ADMISSION)
 need(E.encode(dict(legacy,audit=dict(process_attempts=0,Torch_import_attempts=0)))==legacy_raw,"entire original standalone3838 actual report")
 source_request=json.loads(R(roots["source_request"],binding["reports"]["source_request"]))
 E.validate_source_request(source_request,source_root,roots["runtime_package"],roots)
 parent_source_package=roots["runtime_package"]
 projection_root=roots["projection_package"].resolve(strict=True);canonical_path=roots["canonical"].resolve(strict=True);preflight_path=roots["preflight"]
 G,g_functions=explicit_functions(R(projection_root/"basis-joint-compose.py",COMPOSER).decode(),projection_root,R)
 need(g_functions==legacy["frozen_source_functions"],"all eight unchanged complete original source verifier functions")
 D=module(projection_root/"basis-build-portable.py","saved3840_original_dense",dict(bytes=18770,sha256="46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"))
 C=module(projection_root/"basis-source-checker.py","saved3840_original_grammar");S=module(projection_root/"basis-ssa-slot-checker.py","saved3840_original_ssa")
 evidence=E.admit(source_root,source_package,projection_root,preflight_path,basis,canonical_path,ordinary_callback,binding=binding,previous=legacy,math=(G,g_functions,D,C,S))
 evidence_raw=E.encode(evidence);gc.collect()
 candidate=R(source_root/"grafted/aggregate.hepta",SOURCE);current_checks=evidence["source_checks"]
 source_projections=dict(source=SOURCE,previous=E.PREVIOUS,parent=E.PARENT,both_component_projections_whole_equal=evidence["whole_component_and_parent_inverses"],whole_parent_source_inverse=True,original_parent_projections=legacy["source_projections"])
 metadata_inverse=legacy["original_metadata_composer_inverse"];step_effect_inverse=legacy["original_step_effect_inverse"];fixed_semantics=legacy["original_fixed_Torch_AST_semantics"];ad_controls=legacy["original_AD_controls"];joint_controls=legacy["joint_controls"]
'''
change(value[start:stop],prelude)
change('HERE/"basis3837/basis-lock.json"','HERE/"basis3838/basis3837/basis-lock.json"')
for a,b in [('heptatorch.joint3838.native-builder-source.v1','heptatorch.joint3840.native-builder-source.v1'),('heptatorch.joint3838-retain800.paired-native.v1','heptatorch.joint3840-retain800.paired-native.v1'),('heptatorch.joint3838-retain800.complete-read-only-portable-native-admission.v1','heptatorch.joint3840-retain800.complete-read-only-portable-native-admission.v1'),('retained["candidate_functions"]==3634','retained["candidate_functions"]==3636'),('summary["complete_core_bodies_matched"]==3634','summary["complete_core_bodies_matched"]==3636'),('capacity["external_call_sites"]==31568','capacity["external_call_sites"]==31609'),('external_call_sites=31568','external_call_sites=31609'),('complete3838_source_capacity_evidence=evidence','complete3840_source_capacity_evidence=evidence')]:change(a,b)
after=value.encode();inverse=after
for e in reversed(edits):
 a=e['after'].encode();b=e['before'].encode();assert inverse.count(a)==e['count'],(e['before'][:100],inverse.count(a),e['count']);inverse=inverse.replace(a,b)
assert inverse==before
ast.parse(value)
(R/'admission.py').write_bytes(after)
(R/'admission-inverse.json').write_text(json.dumps(dict(schema='heptatorch.saved3840.complete-admission-whole-inverse.v1',original=pin(before),derived=pin(after),changes=edits,whole_forward_reverse_equal=True,all_original_native_object_stack_linker_process_source_and_limits_preserved=True),sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status='PASS_DERIVED_FULL_ADMISSION_WHOLE_INVERSE',source=pin(after),edits=len(edits))))
