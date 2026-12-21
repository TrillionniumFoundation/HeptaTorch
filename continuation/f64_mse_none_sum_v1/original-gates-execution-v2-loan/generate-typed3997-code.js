function generateTyped3997Code(input,bodies,H){
  const oldName="public_tensor_cumsum_typed_training3991_v1",newName="public_tensor_cumsum_typed_training3997_v1",outputs=[],derivations=[];
  function need(ok,m){if(!ok)throw Error(m);}
  function derive(name,changes){
    const path="tests/"+oldName+"/"+name+".py",p=input.production_files[path],before=bodies[p.blob_sha];need(typeof before==="string","complete parent source "+name);
    const id=H.identity(before);need(id.blob_sha===p.blob_sha&&id.bytes===p.bytes&&id.sha256===p.sha256,"whole parent pin "+name);
    let raw=before;const edits=[];
    for(const c of changes){const n=raw.split(c.before).length-1;need(n===(c.occurrences??1),"literal edit cardinality "+name+" "+c.label+" got "+n);raw=raw.split(c.before).join(c.after);edits.push({...c,occurrences:n});}
    let reverse=raw;for(const c of [...edits].reverse()){need(reverse.split(c.after).length-1===c.occurrences,"inverse cardinality "+name+" "+c.label);reverse=reverse.split(c.after).join(c.before);}need(reverse===before,"whole parent inverse "+name);
    const after={path:"tests/"+newName+"/"+name+".py",...H.identity(raw),complete_utf8:raw};
    outputs.push(after);derivations.push({name,before:{path,...p,complete_utf8:before},after,literal_edits:edits,whole_forward:true,whole_inverse:true});
  }
  derive("common",[
    {label:"new finite contract path",before:oldName,after:newName},
    {label:"new exact SOURCE schema",before:"heptatorch.cumsum-typed3991.gate-source-contract.v1",after:"heptatorch.cumsum-typed3997.gate-source-contract.v1"}
  ]);
  const roots=`
def installation_roots(C,producer,installation):
    """Resolve the two original installation roles before any active-contract admission."""
    source_root=Path(installation["source_root"])
    native_root=Path(installation["native_source_repository"])
    C.need(source_root.is_absolute() and native_root.is_absolute()
        and source_root==producer
        and source_root.resolve(strict=True)==source_root
        and native_root.resolve(strict=True)==native_root,
        "exact immutable source_root and canonical active native_source_repository")
    return source_root,native_root

`;
  derive("image",[
    {label:"new current3997 schemas, exact population and labels",before:"3991",after:"3997",occurrences:10},
    {label:"actual installation two-root helper",before:"def load(C,env,path,sha,installation):\n",after:roots+"def load(C,env,path,sha,installation):\n"},
    {label:"bind both complete installation repository roles",before:'    package=Path(I["package_root"])\n',after:'    source_repo,native_repo=installation_roots(C,repo,I)\n    package=Path(I["package_root"])\n'},
    {label:"active native read uses installed active root",before:'C.relative(repo,binding["native_contract"]["path"])',after:'C.relative(native_repo,binding["native_contract"]["path"])'},
    {label:"actual admission uses installed active root",before:'A.admit(Path(I["native_gate"]),repo,active_identity,candidate,template_contract=template)',after:'A.admit(Path(I["native_gate"]),native_repo,active_identity,candidate,template_contract=template)'},
    {label:"complete image retains both distinct roles",before:'        active_native_contract_raw=active_raw,\n',after:'        active_native_contract_raw=active_raw,\n        source_root=source_repo,native_source_repository=native_repo,\n'},
    {label:"recheck exact active repository",before:'C.relative(env["producer"],\n            image["binding"]["native_contract"]["path"])',after:'C.relative(image["native_source_repository"],\n            image["binding"]["native_contract"]["path"])'},
    {label:"repeat actual admission on active root",before:'image["admit"].admit(Path(I["native_gate"]),env["producer"],',after:'image["admit"].admit(Path(I["native_gate"]),image["native_source_repository"],'}
  ]);
  derive("run",[
    {label:"defer exact repository comparison until installation roles verified",before:'    C.need(a.repository.absolute().resolve(strict=True)==C.ROOT,"canonical exact repository")\n    # This pure admission occurs before creation of a process intent or any child execution.\n',after:'    # This pure admission occurs before creation of a process intent or any child execution.\n'},
    {label:"explicit active CLI equals verified installed role before any process",before:'    image=M["image"].load(C,env,a.image_binding,a.image_binding_sha256,a.installation)\n',after:'    image=M["image"].load(C,env,a.image_binding,a.image_binding_sha256,a.installation)\n    C.need(a.repository.absolute().resolve(strict=True)==a.repository.absolute()\n        ==image["native_source_repository"],"canonical exact installed active native repository")\n'}
  ]);
  derive("worker",[
    {label:"defer worker repository equality until exact installation load",before:'    C.need(a.repository.absolute().resolve(strict=True)==env["producer"],"canonical fixed repository")\n    modules=C.dependencies(env);image=modules["image"].load(\n',after:'    modules=C.dependencies(env);image=modules["image"].load(\n'},
    {label:"native or reference worker binds same actual installed native root",before:'        C,env,a.image_binding,a.image_binding_sha256,a.installation)\n',after:'        C,env,a.image_binding,a.image_binding_sha256,a.installation)\n    C.need(a.repository.absolute().resolve(strict=True)==a.repository.absolute()\n        ==image["native_source_repository"],"canonical exact installed active native repository")\n'}
  ]);
  const controls=`
def repository_role_controls(C,image):
    """NON_NATIVE: invoke the actual role selector; no admission, child or image read."""
    checks=[]
    def passed(name,ok):
        C.need(ok,name)
        checks.append(dict(name=name,passed=True,domain="NON_NATIVE",scope="repository-roles"))
    def reject(name,value):
        try:
            image.installation_roots(C,C.ROOT,value)
        except (ValueError,TypeError,KeyError,OSError):
            checks.append(dict(name=name,passed=True,rejected=True,domain="NON_NATIVE",scope="repository-roles"))
        else:
            raise ValueError("repository role refusal did not occur: "+name)
    source=C.ROOT
    active=C.ROOT/"tests"
    value=dict(source_root=str(source),native_source_repository=str(active))
    actual=image.installation_roots(C,source,value)
    passed("actual-selector-preserves-two-existing-canonical-roles",actual==(source,active) and source!=active)
    reject("source-root-cannot-be-substituted-with-active",dict(value,source_root=str(active)))
    reject("relative-active-root-refused",dict(value,native_source_repository="."))
    reject("noncanonical-active-parent-refused",dict(value,native_source_repository=str(active/"..")))
    reject("missing-native-role-refused",dict(source_root=str(source)))
    return checks

`;
  derive("source_controls",[
    {label:"current3997 profiles and exact-selector controls",before:"3991",after:"3997",occurrences:9},
    {label:"current3997 explicit NON_NATIVE profile",before:"main3908-unified-f64-mse-mean-native-v1",after:"main3908-unified-f64-mse-reduction-loan-native-v1"},
    {label:"distinct immutable fake source root",before:'        package=Path("/NON_NATIVE/package");repo=Path("/NON_NATIVE/repository")\n',after:'        package=Path("/NON_NATIVE/package");repo=Path("/NON_NATIVE/repository")\n        source_repo=Path("/NON_NATIVE/immutable-source")\n'},
    {label:"immutable template storage uses source role",before:'            put(repo/pins[name]["path"],raw)\n',after:'            put(source_repo/pins[name]["path"],raw)\n'},
    {label:"fake source read never reads active tree",before:'            return inputs.read(repo/pin["path"],pin)\n',after:'            return inputs.read(source_repo/pin["path"],pin)\n'},
    {label:"retained two fake repository roles",before:'            package=package,repo=repo,read_source=read_source,reads=reads,source_reads=source_reads,\n',after:'            package=package,repo=repo,source_repo=source_repo,read_source=read_source,reads=reads,source_reads=source_reads,\n'},
    {label:"exact recheck image active role",before:'            candidate_source=f["candidate"],installed_profile=p,\n',after:'            candidate_source=f["candidate"],installed_profile=p,\n            source_root=f["source_repo"],native_source_repository=f["repo"],\n'},
    {label:"fake env producer stays immutable",before:'"producer":f["repo"]',after:'"producer":f["source_repo"]',occurrences:4},
    {label:"bounded actual role-selector controls",before:'    checks.extend(current_declaration_controls(C,I,config))\n',after:'    checks.extend(current_declaration_controls(C,I,config))\n    checks.extend(repository_role_controls(C,I))\n'},
    {label:"actual role selector control definitions",before:'def current_declaration_controls(C,image,config):\n',after:controls+'def current_declaration_controls(C,image,config):\n'},
    {label:"retain old3963 and add strict predecessor3991 schema refusal",before:'        ("old3963-binding-schema",lambda v:v.update(schema="heptatorch.cumsum-typed.exact-image-binding.v1")),\n',after:'        ("old3963-binding-schema",lambda v:v.update(schema="heptatorch.cumsum-typed.exact-image-binding.v1")),\n        ("old3991-binding-schema",lambda v:v.update(schema="heptatorch.cumsum-typed3991.exact-image-binding.v1")),\n'}
  ]);
  return {schema:"heptatorch.typed3997.actual-source-adapter-generator.v1",source_only:true,actual_CPython:false,actual_native:false,actual_Torch:false,production:outputs,complete_derivations:derivations,preserved_populations:input.population,preserved_combined_population:input.combined_population,preserved_binary_population:input.additional_binary_population,preserved_limits:input.original_limits,preserved_timeouts:input.timeouts};
}