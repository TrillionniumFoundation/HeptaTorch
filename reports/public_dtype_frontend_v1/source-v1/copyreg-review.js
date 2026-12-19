function reviewPublicDtypeCopyregAlternative(input,U){
"use strict";
const checks=[],spans=[];
function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Error(label);}
const expected={
"cpython-copyreg":[7614,"c8eda41f05c6bf95a4da4726a530409d2485ae060b8d019b3a8034389a15d3e9"],
"cpython-pickle":[64901,"865b5788a1e35433f89d047187a514057e15ddc2a301b06b5f85da62b4259c04"],
"cpython-pickle-c":[232545,"ca3f858e548fe7121fe70d114cefc7d058152acdf8f9f2e4b567ecae8103bb18"],
"cpython-copy":[8412,"cbd25547933176fcf6bb05c2adc9f4796d15ac20b9b82dcf890daea7203daeab"],
"cpython-typeobject":[324685,"d2a2c030bdd0f65a63fbc37228a21614cc3a990725f52361570a24b48bfe2902"],
"dtype-adapter":[15150,"8ba4c73f6c9fbbc6b4cccff6e9e2f49c7042990acf210e3f828899357d7f830a"],
"dtype-bridge":[16699,"3697d53b0e36a8ef8a6d54afbe0ddd09f07f369e1ac0d8a2d87f7f767d3b9d2e"],
"dtype-owner-tests":[10104,"2c67ef3bc680120b55ae7cb9288693b3b2c8b1003640dc94cf6263906ebc5b6d"],
"dtype-observations":[9080,"27c2490a6a78baf91c7d897efa0aecc4cb104eb370e02ff3f90884ba3bbda8fb"],
"dtype-surface":[10050,"31401b08564a4ad496208ce58a00b563a52bd573442f7b3383ff44dff343ecae"],
"dtype-capture":[12213,"89f8fec50145f2368c1ed5c42097dcde566cdcfde558f06691e99591b0e4c99c"],
"public-values":[12122,"b68b65a14aaab2ceb6a6d9f5c1c634c21cbd577426756f3d1dc6ed2498bd7b04"],
"public-observe":[10823,"098013691025b0098aa774dd2828f58a9338cffae6e1cb8df3d7874ed1073382"]
};
need(input.schema==="heptatorch.public-dtype-frontend.copyreg-source-input.v1","exact review input schema");
need(input.source_only===true&&input.production_unchanged===true,"finite source review only with unchanged production");
need(JSON.stringify(Object.keys(input.complete_sources))===JSON.stringify(Object.keys(expected)),"all thirteen complete source files in fixed order");
const S={};
for(const[key,[bytes,sha256]]of Object.entries(expected)){
const item=input.complete_sources[key],id=U.identity(item.raw);
need(id.bytes===bytes&&id.sha256===sha256,key+" entire fixed source identity");
need(item.identity.bytes===bytes&&item.identity.sha256===sha256,key+" recorded identity");
if(key.startsWith("cpython-"))need(item.origin.repository==="python/cpython"&&item.origin.ref==="v3.12.3"&&item.actual_runner_exact_microversion_verified===false,key+" primary tagged source; no actual runner microversion claim");
S[key]=item.raw;
}
function has(key,needle,label){need(S[key].includes(needle),label||key+" contains "+needle);}
function exactSpan(key,start,end,label){
const raw=S[key],a=raw.indexOf(start),b=raw.indexOf(end,a+start.length);
need(a>=0&&raw.indexOf(start,a+1)<0&&b>a,label+" unique complete source boundaries");
const body=raw.slice(a,b);const item={label,source:key,start:a,end:b,identity:U.identity(body),body};spans.push(item);return body;
}
has("cpython-copyreg","dispatch_table = {}","copyreg global dispatch is an ordinary dictionary");
const registration=exactSpan("cpython-copyreg","def pickle(ob_type, pickle_function, constructor_ob=None):","\ndef constructor(object):","complete copyreg.pickle registration");
need(registration.includes("dispatch_table[ob_type] = pickle_function"),"registration strongly retains the exact class as ordinary dictionary key");
has("cpython-pickle-c","st->dispatch_table = PyObject_GetAttrString(copyreg, \"dispatch_table\");","native pickler retains original global dispatch dictionary");
has("cpython-pickle-c","if (!PyDict_CheckExact(st->dispatch_table))","native global copyreg table must be an exact dict");
has("cpython-pickle-c","PyDict_GetItemWithError(st->dispatch_table,","native pickler performs direct dictionary lookup by actual type");
const adapter=exactSpan("dtype-adapter","static PyObject *\ncreate_objects(PyObject *adapter, PyObject *backend)","\nstatic PyObject *\ncanonical_values","complete per-load original native context/type creation");
need(adapter.includes("PyObject *context = PyModule_Create(&context_definition);")&&adapter.includes("state->backend = Py_NewRef(backend);")&&adapter.includes("state->dtype_type = PyType_FromModuleAndSpec(context, &dtype_specification, NULL);"),"each original load creates its own module-associated heap type and retained backend");
need(adapter.includes("state->values = PyTuple_New(47);")&&adapter.includes("PyTuple_SetItem(state->values")&&adapter.includes("PyModule_AddObjectRef(context, \"dtype\", state->dtype_type)"),"original private context retains complete 47 singleton tuple and type");
has("cpython-typeobject","res->ht_module = Py_XNewRef(module);","CPython module-associated heap type owns the native context");
has("cpython-typeobject","return _PyType_FromMetaclass_impl(NULL, module, spec, bases, 1);","PyType_FromModuleAndSpec uses the module-owning heap type construction");
has("dtype-adapter","Py_VISIT(state->backend);\n    Py_VISIT(state->dtype_type);\n    Py_VISIT(state->values);","original context traverses the complete backend/type/tuple cycle");
has("dtype-adapter","Py_CLEAR(state->values);\n    Py_CLEAR(state->dtype_type);\n    Py_CLEAR(state->backend);","original context collector clears the complete ownership cycle");
has("dtype-adapter","Py_VISIT(Py_TYPE(self));","each original dtype instance traverses its heap type");
has("dtype-bridge","namespace._native = native","same original context retains the actual native handle");
const lifetime=exactSpan("dtype-owner-tests","def surviving_owner(mode, directory, bridge, options, codec):","\ndef lifetimes(directory, bridge, options, codec):","complete original four-mode surviving-owner execution");
need(lifetime.includes('("instance", "type", "descriptor", "bound-method")'),"all four original surviving-owner modes present");
need(lifetime.includes("del namespace")&&lifetime.includes("del owner\n    last_collection = gc_complete()"),"original complete test drops namespace then final external owner");
need(lifetime.includes("need(context_ref() is None and native_ref() is None,"),"original assertion requires final context and native handle collection");
need(lifetime.includes('close["actual_dlopen_calls"] == close["actual_dlclose_calls"] == 1'),"original assertion requires exactly one final native close");
need(lifetime.includes('need(not lines, "no real native mapping remains after all graph owners are released")'),"original assertion requires all actual library mappings released");
const reduction=exactSpan("dtype-adapter","static PyObject *\ndtype_reduce(PyObject *self, PyObject *ignored)","\nstatic PyObject *\ndtype_repr","complete unchanged native dtype reduction");
need(reduction.includes("return native_text(state, 1, 0, 1, ((DTypeObject *)self)->scalar, 16, 0);"),"original reducer returns the native canonical name string");
has("dtype-adapter",'"torch.dtype", sizeof(DTypeObject), 0,',"original heap type module/name is torch.dtype");
has("dtype-adapter","Py_TPFLAGS_IMMUTABLETYPE | Py_TPFLAGS_DISALLOW_INSTANTIATION","original native dtype is immutable and cannot be directly instantiated");
has("dtype-surface",'module="torch", name="dtype", qualname="dtype", repr="<class \'torch.dtype\'>")',"original complete surface fixes type module/name/repr");
has("dtype-observations",'for kind in ("reduce", "copy", "deepcopy", "truth",',"original controls include direct reduce/copy/deepcopy");
has("cpython-copy","from copyreg import dispatch_table","stdlib copy shares global copyreg dispatch");
has("cpython-copy","reductor = dispatch_table.get(cls)","stdlib copy consults copyreg before original reduction");
need((S["cpython-copy"].match(/reductor = dispatch_table\.get\(cls\)/g)||[]).length===2,"both shallow and deep copy use global copyreg dispatch");
has("dtype-observations","global_torch_installation_or_pickle_executed=False","old complete observation explicitly excludes actual pickle");
has("dtype-capture","global_torch_installation_or_pickle_qualified=False","old complete native capture explicitly excludes global pickle qualification");
has("dtype-surface",'result["global_torch_installation_or_pickle_executed"] is False',"old reader requires that original pickle was not executed");
const save=exactSpan("cpython-pickle-c","static int\nsave(PickleState *st, PicklerObject *self, PyObject *obj, int pers_save)","\nstatic int\ndump(PickleState","complete native pickler save dispatch");
const typeDispatch=save.indexOf("if (type == &PyType_Type)"),registry=save.indexOf("PyDict_GetItemWithError(st->dispatch_table"),strGlobal=save.indexOf("if (PyUnicode_Check(reduce_value))");
need(typeDispatch>=0&&registry>typeDispatch,"native ordinary type-object dispatch precedes copyreg");
need(save.slice(typeDispatch,registry).includes("status = save_type(st, self, obj);"),"ordinary heap-type object uses native save_type rather than registering its instance class");
need(strGlobal>registry&&save.slice(strGlobal).includes("status = save_global(st, self, obj, reduce_value);"),"native original string reduction uses global module lookup");
const typeSave=exactSpan("cpython-pickle-c","static int\nsave_type(PickleState *state, PicklerObject *self, PyObject *obj)","\nstatic int\nsave_pers","complete native type-object save");
need(typeSave.includes("return save_global(state, self, obj, NULL);"),"non-special original dtype type resolves as a global");
const globalSave=exactSpan("cpython-pickle-c","static int\nsave_global(PickleState *st, PicklerObject *self, PyObject *obj,","\nstatic int\nsave_singleton_type","complete native global saving");
need(globalSave.includes("module = PyImport_Import(module_name);")&&globalSave.includes("if (cls != obj)"),"native global encoding imports original module and requires exact same object");
has("cpython-pickle",'module_name = getattr(obj, \'__module__\', None)',"pure reference pickler uses original object's module");
has("cpython-pickle","dispatch[type] = save_type","pure reference pickler also dispatches ordinary type objects before copyreg");
has("cpython-pickle","if obj2 is not obj:","pure reference global saving requires original object identity");
has("public-values",'native_owner_not_cached_globally=True',"public entry keeps native owner graph free of a global cache");
has("public-values",'namespace._heptatorch_profile_token = _TOKEN',"public scope accepts only its own loaded namespace");
has("public-values",'previous is _MISSING or previous is namespace',"public scope refuses replacement of unrelated Torch");
has("public-values",'threading.current_thread() is threading.main_thread()',"public scope limited to explicit main-thread use");
has("public-values",'sys.modules["torch"] = namespace',"current explicit scope maps the exact original namespace");
has("public-values",'sys.modules.pop("torch", None)',"current scope restores original absence");
has("public-values",'sys.modules["torch"] = previous',"current scope restores previous identical entry");
need(!S["public-values"].includes("import copyreg"),"current production has no global copyreg registration");
has("public-observe","actual_value_protocol_pairs=342, actual_type_protocol_pairs=6","fresh CI includes all added value and type protocol roundtrips");
has("public-observe","custom_reducers_registered=False","fresh CI explicitly retains original reducers");
has("public-observe","reference_pickle_byte_parity_claimed=False","fresh CI does not invent original byte-format qualification");
return {
schema:"heptatorch.public-dtype-frontend.copyreg-source-review.v1",
status:"COMPLETE_SOURCE_REVIEW_KEEP_EXPLICIT_CONTEXT_NO_PRODUCTION_CHANGE",
checks:checks.length,complete_checks:checks,
complete_input_identities:Object.fromEntries(Object.entries(expected).map(([k,[bytes,sha256]])=>[k,{bytes,sha256}])),
complete_source_spans:spans,
findings:[
{id:"per_load_heap_type",kind:"SOURCE_FACT",detail:"The dtype is a Hepta-specific per-load heap type; its visible name is torch.dtype. Its associated context owns the native backend and complete singleton tuple."},
{id:"global_registration_lifetime",kind:"SOURCE_DERIVED_INFERENCE",detail:"Unconditionally registering each such type in the ordinary copyreg.dispatch_table adds a global strong path to type, context, backend and native handle. The unchanged original final-owner assertions require both context_ref() and native_ref() to become None and require the sole handle to close. This alternative conflicts with those assertions until registration is explicitly removed; the inference is not a newly executed failure."},
{id:"scope_or_lifetime_redesign",kind:"SOURCE_DERIVED_INFERENCE",detail:"Temporary registration would still require an explicit bounded lifetime scope. A persistent canonical heptatorch constant resolver would introduce a new long-lived namespace/identity lifetime contract, and several live per-load namespaces cannot be selected by dtype name alone. No such redesign is implemented here."},
{id:"type_object_gap",kind:"SOURCE_FACT_AND_INFERENCE",detail:"Registering the dtype instance class affects value pickling, not pickling the type object itself. Both examined CPython paths handle ordinary type objects before the copyreg dispatch; the exact original torch.dtype type remains resolved through its declared global module."},
{id:"copy_surface",kind:"SOURCE_FACT",detail:"The same global dispatch is consulted by stdlib copy.copy and copy.deepcopy, which are in the unchanged original complete control population. A new reducer therefore affects more than pickle.dumps."},
{id:"old_pickle_boundary",kind:"SOURCE_FACT",detail:"The old complete observer and reader explicitly mark global Torch installation and actual pickle as unexecuted/unqualified. No original literal pickle byte compatibility proof was received. The reason to retain the current context is the preserved ownership/type contract, not an invented byte-parity requirement."},
{id:"current_scope",kind:"SOURCE_FACT",detail:"Current production leaves the native type/table/reduction unchanged and exposes an explicit main-thread context that accepts only its own live namespace, refuses foreign Torch, and restores previous absence/identity. All new roundtrips and original lifecycle controls remain pending the new real CI."}
],
decision:"Do not replace the frozen current entry with unconditional global copyreg. Preserve its explicit context and exact original ownership/regression predicates. A future independent opt-in serialization API may use a per-pickler reducer/explicit runtime resolver after defining its format, type-object and lifetime contract.",
cpython_source_ref:"python/cpython@v3.12.3",
actual_runner_microversion_or_binary_not_verified:true,
actual_Python_executed:false,actual_copyreg_experiment_executed:false,actual_native_executed:false,production_files_changed:false,
full_frontend_qualified:false
};
}