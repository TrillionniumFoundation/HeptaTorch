#!/usr/bin/env python3
"""Exact2350 successor contract for ten named original Half47 control positions.

The original151-refusal result remains OPEN. This entry retains the 239 request
recipe and the complete prior88 arithmetic successors, while explicitly proving
two sqrt, four noAD view, two detach and two data-alias successes.
"""
import ast,importlib,importlib.util,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
OLD_ENTRY=HERE.parent/"triangle_write_views_original_half47_v1/entry.py"
OLD_ENTRY_SHA="500b8da58b5eee1c63bdce22355d906145fecc3dcf1f6226a58b32cf61f01e56"
spec=importlib.util.spec_from_file_location("half47_preserved_original2350_entry",OLD_ENTRY)
old=importlib.util.module_from_spec(spec);sys.modules[spec.name]=old;spec.loader.exec_module(old)
base,image=old.base,old.image
base.read(OLD_ENTRY,OLD_ENTRY_SHA)
IMAGE_PATH=old.IMAGE_PATH
PINS=old.PINS
TEN_PACKAGE="common2019_half47_successors_v2"
TEN_SOURCE="527ddc4920f08636e179905e6807476b9eb18def50c8668131bdbdb1f4f7f8f0"
OVERLAY_SOURCE="8069efa34b4fac960d5c5407c9b3a2fe74a91c7186a422778210e4ebf9da0a6d"
REFERENCE_READER="43f297bb9a1dc661bbbaea551660b5f9d8bf8786b784b7d650d7d22f501bfd02"
KIND="explicit2350-original239-141refusals-88arithmetic-10named-successors"
def planned(repository):return old.planned(repository)
def pin(path):return base.identity(base.read(path))
def dump(path,value):
    with Path(path).open("xb") as stream:stream.write(image.json_bytes(value))
def derive_successors(raw):
    base.need(base.sha(raw)==TEN_SOURCE,"whole original independently specified ten-control observer")
    edits=[
      (b"0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6",image.SOURCE.encode(),1,"exact observed2350 source identity"),
      (b"babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c",image.IMAGE.encode(),1,"exact observed2350 native identity"),
      (b"heptatorch.half47.current2019.ten-successors.v1",b"heptatorch.half47.exact2350.ten-successors.v1",1,"distinct successor qualification scope")]
    body,proof=base.edited(raw,edits,allowed_functions={"CurrentTen"})
    def methods(value):
        cls=next(n for n in ast.parse(value).body if isinstance(n,ast.ClassDef) and n.name=="CurrentTen")
        return {n.name:ast.dump(n,include_attributes=False) for n in cls.body if isinstance(n,ast.FunctionDef)}
    a,b=methods(raw),methods(body)
    base.need(a.keys()==b.keys() and {n for n in a if a[n]!=b[n]}=={"__init__"},"all actual numerical, Owner, lifecycle and noAD methods unchanged")
    proof["all_observation_and_lifecycle_methods_unchanged"]=sorted(n for n in a if a[n]==b[n])
    return body,proof
def derive_overlay(raw):
    base.need(base.sha(raw)==OVERLAY_SOURCE,"whole original ten-position wrapper composition")
    return base.edited(raw,[(b"ROOT=Path(__file__).resolve().parents[2]",b"ROOT=EXACT_ORIGINAL_REPOSITORY",1,
        "explicit original arithmetic producer root; complete original SHA and prior-code-file check retained")],
        allowed_functions=set())
def derive_reader(raw):
    parent,parent_proof=old.derive_reader(raw)
    edits=[
      (b"details['actual_refusals']==151",b"details['actual_refusals']==141",1,"ten explicit new successes"),
      (b"and details['original_entry_requests']==len(driver.operations)==239,",
       b"and details['actual_successful_sqrt']==2 and details['actual_successful_views']==4\n"
       b"                    and details['actual_successful_FE_views']==2\n"
       b"                    and details['actual_successful_detach']==2 and details['actual_successful_data_alias']==2\n"
       b"                    and details['actual_alias_version_probes']==4\n"
       b"                    and details['current_ten_successor']==adapter.current_ten.proof\n"
       b"                    and details['original_entry_requests']==len(driver.operations)==239,",1,"complete exact ten successor count/proof join"),
      (b"all original239 requests:151 refusals and22/2/40/2/22 exact arithmetic successors",
       b"all original239 requests:141 refusals,22/2/40/2/22 prior arithmetic and2sqrt/4view/4alias successors",1,"explicit versioned entry contract label"),
      (b"retained_refusals=151,accepted_multiplication_successors=22,",
       b"retained_refusals=141,accepted_sqrt_successors=2,accepted_view_successors=4,accepted_FE_view_successors=2,accepted_detach_successors=2,accepted_data_alias_successors=2,actual_alias_version_probes=4,accepted_multiplication_successors=22,",1,"report the new explicit partition")]
    body,proof=base.edited(parent,edits,allowed_functions={"qualify_half47"})
    proof["comparison_or_expected_value_edits"]=[row["reason"] for row in proof["edits"]]
    proof["explicit_new_contract_not_original151_qualification"]=True
    return body,dict(parent=parent_proof,explicit_successor_partition=proof,
        original151_refusal_contract_preserved_in_separate_OPEN_result=True,
        original_numeric_boundary_and_resource_functions_unchanged=True,
        complete239_request_population_unchanged=True,old_pure_PASS_transferred=False)
FE_SCOPE_SHA="36d25fd8c8762ef7726c63bba3b1466e69781ce9d5650ecb8d22962768815c34"
FE_HELPER_SHA="650cd15ff37432c8ee317e89a5bcda22b9e3073fdbf1794a352833e76345da35"
FE_OWNER_SHA="6723a7991039ae474409dbb7e482e2490af9a4d9e71117d7e5eff776fd7ed54c"
def derive_fe_scope(raw):
    base.need(base.sha(raw)==FE_SCOPE_SHA,"whole original49-obligation FE applicability proof")
    before=b'    context=json.loads(inputs.bind(repository/"tests/common2019_dtype_fixture_adapter_v1/context.json"))\n    build=Path(context["build_directory"]).resolve(strict=True)\n    m=load(repository/"tests/common2019_sum_f32_v1/source_binding.py",\n        "650cd15ff37432c8ee317e89a5bcda22b9e3073fdbf1794a352833e76345da35",inputs,"half_FE_whole_source_parser")\n'
    after=b'    need(repository==EXACT_CONTEXT.repository,"same actual complete2350 repository")\n    build=EXACT_CONTEXT.profile.build_directory\n    m=EXACT_SOURCE_HELPER\n'
    edits=[
      (b"0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6",image.SOURCE.encode(),1,"complete2350 FE source"),
      (b"babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c",image.IMAGE.encode(),1,"complete2350 FE image"),
      (before,after,1,"already strict-admitted actual image and whole fixed parser"),
      (b"baseline,relation=m.restore_canonical(current,inputs.bind)",b"baseline,relation=EXACT_CONTEXT.profile.restore_800(current,inputs.bind)",1,"entire exact2350-to800 inverse"),
      (b"_,new=m.functions(current,2019)",b"_,new=m.functions(current,2350)",1,"whole actual2350 source census"),
      (b"heptatorch.current2019.half-FE.finite-source-applicability.v1",b"heptatorch.exact2350.half-FE.finite-source-applicability.v1",1,"separate current finite FE proof"),
      (b'    need(changed=={"retained_publish_original","retained_row_release_original","to_view_base_release"},\n         "exactly three complete changed obligations")',
       b'    family_extension=EXACT_FAMILY_SCOPE.source_obligations(new,old,m)\n'
       b'    need(changed=={"retained_publish_original","retained_row_release_original","to_view_base_release"}|set(family_extension["changed_wrappers"]),\n'
       b'         "all six complete changed obligations, three exact family-zero selected original bodies")',1,"three additional actual UA-family routers plus whole original selected-body inverses"),
      (b'        exact_publisher_whole_inverse=True,ordinary_public_counts=[0,1],',
       b'        exact_publisher_whole_inverse=True,ordinary_public_counts=[0,1],\n'
       b'        family_zero_selected_original_functions=family_extension,\n'
       b'        actual_family_zero_complete_raw_replay_required=True,',1,"conditional source applicability requires fresh whole captured family replay")]
    body,proof=base.edited(raw,edits,allowed_functions={"prove"})
    proof["all49_original_function_and_call_obligations_retained"]=True
    proof["all_three_changed_body_exact_inverses_unchanged"]=True
    proof["three_additional_family_router_obligations_require_actual_family_zero_replay"]=True
    proof["actual_linked_support_unit_whole_byte_checks_unchanged"]=True
    proof["old_source_domain_saved_scanner_invoked"]=False
    return body,proof
def derive_fe_owner(raw):
    base.need(base.sha(raw)==FE_OWNER_SHA,"entire original all84words/all8tables FE endpoint observer")
    return base.edited(raw,[
      (old.OLD_SOURCE.encode(),image.SOURCE.encode(),1,"exact actual FE Owner source"),
      (old.OLD_IMAGE.encode(),image.IMAGE.encode(),1,"exact actual FE Owner image")],allowed_functions=set())
def plans(repository,reference_repository):
    repository=Path(repository).resolve(strict=True);ref=Path(reference_repository).resolve(strict=True)
    sources=[(ref/"tests"/TEN_PACKAGE/"successors.py","successors.py",derive_successors),
             (ref/"tests"/TEN_PACKAGE/"overlay.py","overlay.py",derive_overlay),
             (repository/"tests/current_runtime_half_readback.py","readback.py",derive_reader),
             (HERE/"frozen/fe_source2019.py","fe-scope.py",derive_fe_scope),
             (repository/"tests/current_runtime_half_fe_owner.py","fe-owner.py",derive_fe_owner)]
    result={}
    for path,name,derive in sources:
        body,proof=derive(base.read(path));result[name]=body;result[name+".inverse.json"]=image.json_bytes(proof)
    return result
def extend_config(config,output,reference_cohort,reference_repository,original_open_report):
    ref=Path(reference_repository).resolve(strict=True);report_path=Path(reference_cohort).resolve(strict=True)
    report=json.loads(base.read(report_path))
    base.need(report["status"]=="PASS_ALL_TEN_FRESH_SUCCESSOR_REFERENCES_AND_COMPLETE_PRIVATE_CUSTODY"
        and report["complete_cases"]==10 and report["failures"]==[]
        and report["sources_before"]==report["sources_after"]
        and report["private_environment_whole_before_after_equal"] is True
        and report["original_reference_producers_modified"] is False
        and report["original_reference_readers_modified"] is False,"all complete fresh actual ten-control observations")
    item=report["cohorts"][TEN_PACKAGE]
    base.need(item["complete_cases"]==10 and item["status"]=="PASS_COMPLETE_FRESH_REFERENCE_AND_UNCHANGED_READER"
        and report["repository"]==str(ref),"same complete actual reference source repository")
    for path,expected in report["sources_before"].items():
        base.need(pin(Path(path))==expected,"whole actual reference producer unchanged")
    base.need(pin(Path(item["reference"])/"report.json")==item["report"],"complete actual reference report still equal")
    outputs=plans(config["original_repository"],ref);directory=Path(output)/"ten-derivations";directory.mkdir()
    physical={}
    for name,raw in outputs.items():
        path=directory/name
        with path.open("xb") as stream:stream.write(raw)
        physical[name]=dict(path=str(path),**base.identity(raw))
    original_path=Path(original_open_report).resolve(strict=True)
    original=json.loads(base.read(original_path))
    base.need(original["status"]=="OPEN_ORIGINAL_HALF47_WITH_UNCHANGED_ASSERTIONS"
        and original["source_sha256"]==image.SOURCE and original["native_sha256"]==image.IMAGE
        and original["native_executed"] is True and original["full_original_population_attempted"] is True
        and original["original_numerical_owner_refusal_assertions_changed"] is False
        and original["original_complete_pure_passed"] is False,"complete separately retained original47 OPEN execution")
    producers=config["producers"]
    for path in [OLD_ENTRY,Path(__file__).resolve(),HERE/"reference_cohort.py",HERE/"frozen/fe_source2019.py",
                 HERE/"frozen/source_binding2019.py",HERE/"family_scope.py",report_path,original_path,
                 *[p for p in (ref/"tests"/TEN_PACKAGE).rglob("*") if p.is_file()]]:
        producers[str(path.resolve(strict=True))]=pin(path)
    copies=Path(output)/"ten-producers";copies.mkdir()
    copied={}
    for number,(path,expected) in enumerate(sorted(producers.items())):
        target=copies/("%04d-%s"%(number,Path(path).name));raw=base.read(path,expected["sha256"])
        with target.open("xb") as stream:stream.write(raw)
        base.need(pin(target)==expected,"whole additional producer snapshot")
        copied[path]=dict(path=str(target),**pin(target))
    config["ten_producer_copies"]=copied
    config["half47_successor_contract"]=KIND
    config["ten_successor"]=dict(reference_repository=str(ref),reference_cohort=dict(path=str(report_path),**pin(report_path)),
        reference_directory=item["reference"],reference_execution=item["execution"],executed_derivations=physical,
        current_entry_path=str(HERE/"entry.py"),reference_cases=10,
        original_OPEN_result=dict(path=str(original_path),**pin(original_path)))
def install(config_path):
    context=old.install(config_path)
    base.need(context.config.get("half47_successor_contract")==KIND,"explicit new contract; old151-refusal result is not relabeled")
    cfg=context.config["ten_successor"];ref=Path(cfg["reference_repository"]).resolve(strict=True)
    report_path=Path(cfg["reference_cohort"]["path"]).resolve(strict=True)
    base.need(pin(report_path)=={k:cfg["reference_cohort"][k] for k in ("bytes","sha256")},"whole fresh ten-reference cohort")
    old_result=cfg["original_OPEN_result"]
    base.need(pin(old_result["path"])=={k:old_result[k] for k in ("bytes","sha256")},"old complete OPEN record unchanged")
    for original,copy in context.config["ten_producer_copies"].items():
        base.need(pin(copy["path"])==pin(original)=={k:copy[k] for k in ("bytes","sha256")},"whole explicit source copy binding")
    outputs=plans(context.repository,ref);paths={}
    for name,raw in outputs.items():
        bound=cfg["executed_derivations"][name];path=Path(bound["path"]).resolve(strict=True)
        base.need(base.identity(raw)=={k:bound[k] for k in ("bytes","sha256")} and base.read(path)==raw,
            "entire physical successor derivation "+name)
        paths[name]=path
    saved=list(sys.path)
    try:
        sys.path.insert(0,str(ref/"tests"))
        reader=importlib.import_module(TEN_PACKAGE+".reference_reader")
        base.need(Path(reader.__file__).resolve()==ref/"tests"/TEN_PACKAGE/"reference_reader.py"
            and base.sha(base.read(reader.__file__))==REFERENCE_READER,"whole unchanged actual ten reference reader")
        ten=base.module(outputs["successors.py"],paths["successors.py"],"half47_exact2350_current_ten")
        overlay=base.module(outputs["overlay.py"],paths["overlay.py"],"half47_exact2350_ten_overlay",
            {"EXACT_ORIGINAL_REPOSITORY":context.repository})
    finally:sys.path[:]=saved
    def actual_reference(repository,inputs):
        base.need(Path(repository).resolve(strict=True)==ref,"same exact fresh reference source")
        return reader.read_reference(ref,inputs,Path(cfg["reference_directory"]),Path(cfg["reference_execution"]))
    ten.read_reference=actual_reference
    helper_path=HERE/"frozen/source_binding2019.py"
    source_helper=base.module(base.read(helper_path,FE_HELPER_SHA),helper_path,"half47_whole_original_FE_parser")
    family_path=HERE/"family_scope.py"
    family_scope=base.module(base.read(family_path),family_path,"half47_exact2350_complete_family_scope")
    fe_scope=base.module(outputs["fe-scope.py"],paths["fe-scope.py"],"half47_exact2350_FE_source_scope",
        {"EXACT_CONTEXT":context,"EXACT_SOURCE_HELPER":source_helper,"EXACT_FAMILY_SCOPE":family_scope})
    prior_bridge=context.wrapper.current_bridge
    def bridge(*args,**kwargs):
        adapted=prior_bridge(*args,**kwargs);prior=adapted.Adapter
        class Adapter(prior):
            def bind_package(self,inputs):
                digest=super().bind_package(inputs)
                context.bind(inputs)
                for path in paths.values():inputs.bind(path)
                base.need(hasattr(self,"half_div_successor"),"complete unchanged four arithmetic predecessor layers")
                actual_fe=fe_scope.prove(context.repository,inputs)
                logical_fe,fe_inverse=fe_scope.current_owner(context.repository,inputs,self.half_addsub_successor.fe_owner)
                base.need(fe_inverse["adapted_sha256"]==base.sha(outputs["fe-owner.py"]),
                    "same whole FE identity derivation as original complete proof")
                physical_fe=base.module(outputs["fe-owner.py"],paths["fe-owner.py"],"half47_exact2350_physical_FE_owner")
                a,b=logical_fe.verify_fe_promotion_tombstone,physical_fe.verify_fe_promotion_tombstone
                base.need(a.__code__.co_code==b.__code__.co_code and a.__code__.co_consts==b.__code__.co_consts,
                    "actual physical complete FE predicate equals the original proof derivation")
                self.half_addsub_successor.fe_owner=physical_fe
                self.half_addsub_successor.proof.update(exact2350_FE_application=actual_fe,
                    exact2350_FE_identity_derivation=fe_inverse,historical800_FE_source_witness_is_not_current_executable=True)
                self.current_ten=ten.CurrentTen(ref,inputs)
                self.half_div_successor=overlay.Overlay(self.half_div_successor,self.current_ten)
                return digest
            def candidate_admission(self,directory,inputs):
                result=super().candidate_admission(directory,inputs)
                result.update(explicit2350_ten_original_control_successors=self.current_ten.proof,
                    original239_request_bytes_and_recipe_unchanged=True,retained_original_refusals=141,
                    prior_actual_arithmetic_successors=88,extra_sqrt_successors=2,extra_noAD_view_successors=4,
                    extra_detach_successors=2,extra_data_alias_successors=2,actual_alias_version_probes=4,
                    original151_refusal_GATE_remains_OPEN=True)
                return result
        adapted.Adapter=Adapter
        return adapted
    context.wrapper.current_bridge=bridge
    context.entry_path=HERE/"entry.py"
    base.need(str(context.entry_path)==cfg["current_entry_path"],"same explicit successor entry")
    def pure_reader():
        return base.module(outputs["readback.py"],paths["readback.py"],"half47_exact2350_explicit_ten_pure",{"EXACT_ADAPTER":context})
    context.reader=pure_reader
    context.fe_family=family_scope
    context.ten_outputs=outputs;context.ten_paths=paths
    context.ten_source_proof=json.loads(outputs["readback.py.inverse.json"])
    return context
def main():
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"all original and explicit successor assertions enabled")
    argv=list(sys.argv);base.need(argv.count("--admission-config")==1,"one explicit successor configuration")
    at=argv.index("--admission-config");context=install(argv[at+1])
    sys.argv=argv[:at]+argv[at+2:]
    try:return context.wrapper.main()
    finally:sys.argv=argv
if __name__=="__main__":raise SystemExit(main())
