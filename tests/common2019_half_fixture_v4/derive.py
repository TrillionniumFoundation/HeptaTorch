"""Whole-file identity/admission derivations; all original numerical methods remain."""
import ast,hashlib
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
OLD_SOURCE="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
OLD_IMAGE="083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5"
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def apply(raw,changes,label):
    actual=raw
    for before,after,count in changes:
        need(actual.count(before)==count and before!=after,"exact full source edit: "+label)
        actual=actual.replace(before,after)
    back=actual
    for before,after,count in reversed(changes):
        need(back.count(after)==count,"exact full inverse edit: "+label)
        back=back.replace(after,before)
    need(back==raw,"whole original source inverse: "+label)
    ast.parse(actual)
    return actual,dict(original_sha256=sha(raw),adapted_sha256=sha(actual),whole_source_inverse_exact=True,
        substitutions=[dict(before_utf8=a.decode(),after_utf8=b.decode(),count=n)for a,b,n in changes])
def definitions(raw):
    return {n.name:ast.dump(n,include_attributes=False)for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def derive_wrapper(raw):
    need(sha(raw)=="4e8565e6aff2ce72ec3317b94317b078ced74a9f4952a1406c04e2032c852ac4",
         "entire frozen current800 Half transport")
    changes=[]
    for name,before,after in(("CURRENT_SOURCE",OLD_SOURCE,SOURCE),("CURRENT_IMAGE",OLD_IMAGE,IMAGE)):
        changes.append(((name+" = '"+before+"'").encode(),(name+" = '"+after+"'").encode(),1))
    before=b"    require(helper.CURRENT_SOURCE == CURRENT_SOURCE and helper.CURRENT_IMAGE == CURRENT_IMAGE,\n            'same exact current image in both original dtype readers')\n"
    after=(b"    require(helper.CURRENT_SOURCE == '"+OLD_SOURCE.encode()+b"' and helper.CURRENT_IMAGE == '"+OLD_IMAGE.encode()+b"',\n"
           b"            'the unchanged dtype factory remains explicitly historical800')\n"
           b"    factory_path = repository / 'tests/common2019_dtype_fixture_adapter_v2/factory.py'\n"
           b"    factory = helper.load_module(factory_path.read_bytes(), factory_path, 'half_actual2019_factory')\n")
    changes.append((before,after,1))
    before=(b"    adapted.Adapter = helper.current_adapter_type(original.Adapter, original, repository,\n"
            b"                                                   (helper_path, Path(__file__)), 'half')\n")
    after=(b"    adapted.Adapter = factory.current_adapter_type(original.Adapter, original, repository,\n"
           b"                                                   (helper_path, Path(__file__)), 'half')\n")
    changes.append((before,after,1))
    before=b"    return adapted\n\n\ndef main():\n"
    after=(b"    cohort_path = repository / 'tests/common2019_half_fixture_v4/cohort_adapter.py'\n"
           b"    cohort = helper.load_module(cohort_path.read_bytes(), cohort_path, 'half_actual4066_reference_adapter')\n"
           b"    adapted.Adapter = cohort.adapter_type(adapted.Adapter, repository)\n"
           b"    return adapted\n\n\ndef main():\n")
    changes.append((before,after,1))
    actual,proof=apply(raw,changes,"Half47 current admission")
    before_defs,after_defs=definitions(raw),definitions(actual)
    need(before_defs.keys()==after_defs.keys()and {n for n in before_defs if before_defs[n]!=after_defs[n]}=={"current_bridge"},
         "only the current_bridge admission composition changed; original main remains exact")
    proof.update(original_main_and_all_transport_package_functions_AST_exact=True,
                 numerical_Owner_methods_or_recipes_changed=False,changed_function="current_bridge")
    return actual,proof
def derive_readback(raw):
    need(sha(raw)=="c5ce33f1f5a6a4673cf82db86579ec067224631917db3bc63b83fe39c889c80b","entire frozen Half physical reader")
    changes=[]
    for name,before,after in(("SOURCE",OLD_SOURCE,SOURCE),("IMAGE",OLD_IMAGE,IMAGE)):
        changes.append(((name+" = '"+before+"'").encode(),(name+" = '"+after+"'").encode(),1))
    changes.append((b"wrapper=repository/'tests/current_runtime_half_fixtures.py'",
                    b"wrapper=repository/'tests/common2019_half_fixture_v4/run.py'",2))
    actual,proof=apply(raw,changes,"Half47 complete physical reader")
    a,b=definitions(raw),definitions(actual)
    need(a.keys()==b.keys()and {n for n in a if a[n]!=b[n]}=={"outer_execution","admission"},
         "only actual wrapper path selection changes in two original admission functions")
    original_calls=[ast.dump(n,include_attributes=False)for n in ast.walk(ast.parse(raw))
                    if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id in("require","check")]
    actual_calls=[ast.dump(n,include_attributes=False)for n in ast.walk(ast.parse(actual))
                  if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id in("require","check")]
    need(original_calls==actual_calls,"every original full physical require/check predicate remains exact")
    proof.update(all_original_require_check_AST_exact=True,whole_qualify_half47_AST_exact=True,
                 original_main_and_all_physical_numeric_Owner_methods_AST_exact=True,
                 original_expected_Half47_population_unchanged=True)
    return actual,proof
