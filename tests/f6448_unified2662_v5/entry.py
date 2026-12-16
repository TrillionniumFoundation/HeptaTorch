"""Run the whole original48 gate on exact2662; retain the complete historical source-only inverse."""
import contextlib,hashlib,importlib,json,os,shutil,stat,sys,tempfile,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import admission,derive,new4,reference_read,view_parent,arithmetic_parent,physical_aliases,wide_parent,v4_source
need,identity,encoded=derive.need,derive.identity,derive.encoded
CURRENT_SOURCE,CURRENT_IMAGE=admission.SOURCE,admission.IMAGE
ROOT=Path('/data/heptatorch-26f138-f6448-unified2662-v5')
CONFIG=ROOT/'preflight/admission-config.json'
REPOSITORY=Path('/home/qian-qi/heptatorch-1b03-f6448-current2019-src-v5/repository')
FROZEN=Path('/home/qian-qi/heptatorch-1b03-f6448-frozen-source-review-v1/original110')
def stable(path,pin=None):
    p=Path(path);before=p.lstat();need(stat.S_ISREG(before.st_mode) and not p.is_symlink(),'ordinary complete source input')
    raw=p.read_bytes();after=p.stat();fields=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
    need(all(getattr(before,k)==getattr(after,k) for k in fields) and len(raw)==before.st_size,'complete stable source bytes')
    need(pin is None or identity(raw)['sha256']==pin,'entire fixed source identity: '+str(p));return raw
def module(path,name,pin=None,raw=None,scope=None):
    path=Path(path).resolve(strict=True);actual=stable(path,pin) if raw is None else raw
    value=types.ModuleType(name);value.__file__=str(path);value.__dict__.update(scope or {});sys.modules[name]=value
    exec(compile(actual,str(path),'exec',dont_inherit=True,optimize=0),value.__dict__);return value
def configure_scratch():
    scratch=ROOT/'scratch-source-replay';need(scratch.is_dir() and not scratch.is_symlink() and shutil.disk_usage(scratch).free>=2*(1<<30),'own available /data source replay scratch')
    os.environ['TMPDIR']=str(scratch);tempfile.tempdir=str(scratch)
def prepared():
    configure_scratch();view_parent.replay_source(HERE);arithmetic_parent.replay_predecessor(HERE);wide_parent.replay_predecessor(HERE);v4_source.replay_predecessor(HERE);physical_aliases.initialize();profile=admission.Profile(CONFIG);need(profile.repository==REPOSITORY,'explicit original gate repository remains read-only')
    cooked,proof=derive.derive();need(cooked['admission']==stable(HERE/'admission.py'),'whole current admission inverse')
    for name,raw in cooked.items():profile.retain(name+'.py',raw)
    profile.retain('whole-source-inverse.json',encoded(proof));return profile,cooked,proof
def bind_fe(successor,inputs):
    path=REPOSITORY/'tests/current_runtime_f64_arithmetic_fe_owner.py';raw=inputs.bind(path,'e8dca3371ac3e9a841e0ca3fcea2f096c4f1e9a101828844adcedb2c51954937')
    original=successor.fe_owner;need(Path(original.__file__).resolve()==path and original.SOURCE=='aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
        and original.IMAGE=='083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5','entire unchanged original FE owner helper namespace')
    previous=original.verify_fe_promotion_tombstone;namespace=dict(previous.__globals__,SOURCE=CURRENT_SOURCE,IMAGE=CURRENT_IMAGE)
    function=types.FunctionType(previous.__code__,namespace,previous.__name__,previous.__defaults__,previous.__closure__);function.__kwdefaults__=previous.__kwdefaults__
    need(function.__code__ is previous.__code__ and function.__closure__==previous.__closure__,'whole original FE84-word/eight-table predicate code retained')
    selected=types.ModuleType('f6448_current2662_original_FE_owner');selected.__dict__.update(original.__dict__,SOURCE=CURRENT_SOURCE,IMAGE=CURRENT_IMAGE,verify_fe_promotion_tombstone=function);successor.fe_owner=selected
    return dict(original_helper=identity(raw),actual_source_sha256=CURRENT_SOURCE,actual_native_sha256=CURRENT_IMAGE,whole_original_FE_predicate_code_unchanged=True,complete_current320_product_admission_precedes_binding=True)
def actual_type(base,profile,bridge,cooked,proof):
    # This exact predecessor factory includes the full2019->800->...->736->719
    # source inversion. Its old image is never passed to a native transport.
    legacy_main=base.__mro__[1].current_main
    actual_main=types.FunctionType(legacy_main.__code__,dict(legacy_main.__globals__,CURRENT_SOURCE=CURRENT_SOURCE,CURRENT_IMAGE=CURRENT_IMAGE),
        legacy_main.__name__,legacy_main.__defaults__,legacy_main.__closure__);actual_main.__kwdefaults__=legacy_main.__kwdefaults__
    need(actual_main.__code__ is legacy_main.__code__ and actual_main.__closure__==legacy_main.__closure__,'whole original800 main adapter code and closure unchanged')
    class Actual(base):
        def __init__(self,*args):super().__init__(*args);self.actual_reference=reference_read.Reader(profile)
        def bind_package(self,inputs):
            digest=super().bind_package(inputs);profile.bind_producers(inputs.bind);physical_aliases.bind(inputs)
            inputs.bind(Path(sys.executable).resolve(strict=True))
            return digest
        def candidate_admission(self,directory,inputs):
            need(Path(directory).resolve(strict=True)==REPOSITORY,'original gate source repository, separate from the actual runtime build')
            historical=super().candidate_admission(directory,inputs)
            need(historical['source_sha256']=='0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6'
                and historical['functions']==2019 and historical['native_executed'] is False and historical['Torch_executed'] is False
                and historical['historical800_source_only_admission']['functions']==800,'all complete original source-only inversion stages executed in their original namespaces')
            _,_,fresh=self.actual_reference.custody('original33',inputs)
            self.repository,self.profile=REPOSITORY,profile
            return dict(schema='heptatorch.original48.unified2662.explicit-source-admission.v1',source_sha256=CURRENT_SOURCE,native_sha256=CURRENT_IMAGE,
                functions=2662,units=51,gate_repository=str(REPOSITORY),actual_runtime_source=str(profile.build_directory/'runtime.hepta'),
                complete_current_paired_source_and_build=profile.complete,complete_historical2019_source_only_admission=historical,
                current_complete_source_inverse=proof,fresh_original33_reference_custody=fresh,
                original800_15unit_73input_cold_gate_not_relabelled=True,original719_reference_namespace_preserved=True,
                current_derived_owner_scope=dict(functions=2662,profile_count_guards=2,additional_exact_leaf_domain_predicates=1,
                    every_other_full_Owner_predicate_retained=True),original87_recipe_unchanged=True,original33_and12_and2OOM_functions_unchanged=True,
                numerical_expected_values_modified=False,old_numeric_or_native_PASS_transferred=False,native_executed=False,Torch_executed=False)
        def cold_admission(self,directory,image_sha,build_sha,inputs):
            need(self.profile is profile and image_sha==CURRENT_IMAGE and Path(directory).resolve(strict=True)==profile.build_directory,'actual complete current-image admission follows original source inversion')
            bound={}
            def bind(path,pin=None):
                raw=inputs.bind(path,pin);bound[str(Path(path).absolute())]=inputs.rows[str(Path(path).absolute())];return raw
            built=profile.admit_build(directory,bind,build_sha);self.actual_built=built
            need(profile.complete['complete_files_rechecked']==1891 and profile.complete['complete_reports_rechecked']==9
                and profile.complete['counts']==dict(native_products=320,native_processes=104,coordinator_processes=4),'all actual twenty source stages and both full2662 builds')
            return dict(schema='heptatorch.original48.unified2662.complete-cold-admission.v1',status='PASS_BUILD_ADMISSION_ONLY',source_sha256=CURRENT_SOURCE,native_sha256=CURRENT_IMAGE,
                build_sha256=build_sha,functions=2662,units=51,physical_inputs=len(bound),files=bound,complete_build_binding=profile.complete,
                all_actual320_native_products_and104_native_build_processes_rechecked=True,all_external_build_inputs_and_complete_ancestry_rechecked=True,
                original73_input_historical_cold_gate_not_relabelled=True,runtime_qualification_inferred=False,native_executed_by_admission=False,Torch_executed_by_admission=False)
        def make_owner(self,candidate,image_sha,inputs):
            need(Path(candidate).resolve(strict=True)==REPOSITORY and image_sha==CURRENT_IMAGE and self.profile is profile,'only the actual admitted current Owner namespace')
            path=Path(profile.config['executed_derivations']['owner2662.py']['path']);raw=inputs.bind(path,identity(cooked['owner2662'])['sha256'])
            need(raw==cooked['owner2662'] and inputs.bind(bridge.HERE/'owner736.py',bridge.OWNER)==stable(HERE/'basis-owner.py'),'whole exact original Owner and explicit three-edit derivation')
            owner=module(path,'f6448_complete_current2662_owner',raw=raw,scope=dict(EXACT_F64_LEAF_ROLE=lambda snapshot,index:False))
            need(owner.F64_SOURCE_SHA256==bridge.SOURCE and owner.SOURCE is None and owner.IMAGE is None,'unbound complete original Owner namespace')
            owner.F64_SOURCE_SHA256=CURRENT_SOURCE;owner.bind_profile(CURRENT_SOURCE,CURRENT_IMAGE,2662);return owner
        def reference(self,path,expected,inputs,plan,producer_manifest):
            return self.actual_reference.original33(path,expected,inputs,plan,producer_manifest,self.run)
        def current_main(self):return actual_main(self)
    return Actual
def current_controls_type(base,profile,cooked,legacy_support,reference_context,view_binding):
    class Current(base):
        def bind_package(self,inputs):
            digest=super().bind_package(inputs);self._current_view_done=False;return digest
        def candidate_admission(self,directory,inputs):
            value=super().candidate_admission(directory,inputs)
            value.update(shared_modern2541_actual_reference_context=inputs._f6448_modern2541_context,shared_fresh405_actual_reference_context=inputs._f6448_fresh405_context,
                exact_immutable_reference_aliases=physical_aliases.initialize(),complete_immediate_predecessor_source_inverse=arithmetic_parent.replay_predecessor(HERE),complete_v3_source_inverse=wide_parent.replay_predecessor(HERE),complete_v4_source_inverse=v4_source.replay_predecessor(HERE))
            self._current_source_proof=value;return value
        def cold_admission(self,directory,image_sha,build_sha,inputs):
            value=super().cold_admission(directory,image_sha,build_sha,inputs)
            need(not self._current_view_done and Path(view_binding['build']).resolve(strict=True)==profile.build_directory
                and view_binding['build_sha']==build_sha,'one exact current build for every legacy successor')
            fe=bind_fe(self.public_f64_arithmetic_successor,inputs)
            observed,context_proof=view_parent.read(view_binding['root'],view_binding['execution'],legacy_support.StrictInputs(inputs),HERE)
            need(context_proof['all_scoped_module_objects_restored'] and observed['strict_reference_qualified'] is True,'whole original actual188 strict reference in its unchanged actual producer context')
            package=importlib.import_module('f64_view');path=Path(profile.config['executed_derivations']['legacy_successors.py']['path'])
            legacy=module(path,'f64_view.legacy_successors',raw=cooked['legacy_successors'],scope=dict(__package__='f64_view',EXACT_NEW4_LABELS=new4.LABELS));package.legacy_successors=legacy
            view=legacy.Successor(observed,self.actual_built,inputs,path)
            view.proof.update(actual_build_sha256=build_sha,reference_directory=str(Path(view_binding['root']).resolve(strict=True)),reference_execution=str(Path(view_binding['execution']).resolve(strict=True)))
            self.public_f64_view_successor=view;prior=legacy.EntryOverlay(self.public_f64_arithmetic_successor,view)
            fresh=self.actual_reference.new3(inputs);current=new4.Successor(prior,fresh,HERE/'new4.py');self.public_f64_arithmetic_successor=current
            active=types.ModuleType('f6448_current2662_complete87_controls');active.__dict__.update(self.current_controls.__dict__)
            active.entry_controls=current.wrap_entry(self.current_controls.entry_controls);sys.modules['controls']=active;self._current_view_done=True
            self._current_source_proof.update(current_FE_owner_identity=fe,public_f64_view_successor=view.proof,
                actual_view_reference_context=context_proof,original24_arithmetic_and2_view_proofs_are_predecessor_scoped=True,
                explicit_new4_successor=current.proof,retained_refusals=57,actual_numeric_successors=25,actual_view_successors=2,actual_alias_successors=2,
                native_AD_structure_controls=1,AD_factory_Torch_compatibility_claimed=False,unchanged_other_refusal_expectations=55,
                other84_expected_statuses_unchanged=False,view_binding_completed_after_current_cold_admission=True)
            return value
    return Current
@contextlib.contextmanager
def current_reader(repository,reader_directory,wide_neg=None,public_f64_arithmetic=None,public_f64_view=None):
    need(Path(repository).resolve(strict=True)==REPOSITORY and Path(reader_directory).resolve(strict=True)==FROZEN
        and wide_neg is not None and public_f64_arithmetic is not None and public_f64_view is not None,'exact unchanged source reader and all shared reference identities')
    profile,cooked,proof=prepared();sys.path.insert(0,str(REPOSITORY/'tests'))
    legacy_factory=importlib.import_module('common2019_dtype_fixture_adapter_v2.factory')
    legacy_support=importlib.import_module('common2019_f64_fixture_v1.adapter')
    reference_context=importlib.import_module('common2019_f64_fixture_v1.reference_context')
    need(stable(Path(legacy_factory.__file__),'4cf42fe672b739257caf11d11a0ae1afddf7f4f1b34255d5bdf58b62a31ffc1b')==stable(HERE/'basis-legacy-factory.py')
        and stable(Path(legacy_support.__file__),'4ede3f6402766a9869a818042c0b9ce9a4e5cf02540332b13f81513070368f78')==stable(HERE/'basis-legacy-adapter.py'),'whole original source-only factory and reference constructor adapter bytes')
    original_entry=module(FROZEN/'current48.py','original736_complete_entry','32196771085c4dbf24751ce9fa3b052a35655bd9c7cddb392d019174ffa50a44')
    bridge=module(FROZEN/'bridge.py','original736_complete_bridge',original_entry.BRIDGE)
    with reference_context.current_imports(REPOSITORY) as imports:
        original_type=legacy_factory.current_adapter_type(original_entry.adapter_type(bridge),bridge,REPOSITORY,tuple(HERE.rglob('*.py')),'f64')
        selected=actual_type(original_type,profile,bridge,cooked,proof)
        for kind,filename,derived,reference in (
            ('neg','current_runtime_f64_neg_successor.py','neg_reference.py',wide_neg),
            ('arithmetic','current_runtime_f64_arithmetic_successor.py','arithmetic_reference.py',public_f64_arithmetic)):
            path=REPOSITORY/'tests'/filename;raw=stable(path);expected,constructor_proof=legacy_support.derive.derive(raw,kind)
            actual_path=REPOSITORY/'tests/common2019_f64_fixture_v1'/derived;need(stable(actual_path)==expected,'whole original constructor-only reference-context inverse')
            original=module(path,'f6448_exact_original_'+kind);adapted=module(actual_path,'f6448_exact_actual_reference_'+kind)
            if kind=='neg':adapted=wide_parent.bind_constructor(adapted)
            if kind=='arithmetic':adapted=arithmetic_parent.bind_constructor(adapted)
            selected=legacy_support.constructor_adapter(original,adapted,selected,REPOSITORY,FROZEN,reference)
        selected=current_controls_type(selected,profile,cooked,legacy_support,reference_context,public_f64_view)
        with bridge.original_modules() as (old,run,startup):yield selected(old,run,startup)
    need(imports['all_scoped_module_objects_restored'],'all actual reference and native module objects restored')
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'all original isolated predicates enabled')
    fixture=module(REPOSITORY/'tests/current_runtime_f64_fixtures.py','entire_original_f6448_main','16fc0df715400049a09cd38a00122d1f0eeb40c2a0fa5b74467dc281100d61b9')
    run=types.FunctionType(fixture.main.__code__,dict(fixture.main.__globals__,current_reader=current_reader),fixture.main.__name__,fixture.main.__defaults__,fixture.main.__closure__);run.__kwdefaults__=fixture.main.__kwdefaults__
    need(run.__code__ is fixture.main.__code__,'whole original48 CLI main code unchanged');return run()
if __name__=='__main__':raise SystemExit(main())
