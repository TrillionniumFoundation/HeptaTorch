
def identical_page_stack_products(read,q,current,objects,link,native):
 need(q==PREVIOUS_PAGE_STACK,"fixed actual numeric page-stack comparison endpoint")
 watched={}
 def take(e):
  need(type(e)is dict and set(e)=={'path','bytes','sha256'},'whole previous product row')
  raw=read(e);need(pin(raw)==ident(e),'complete previous product bytes')
  need(e['path']not in watched or watched[e['path']]==e,'one previous product identity');watched[e['path']]=dict(e);return raw
 report=parse(take(q['report']));prior=parse(take(q['build']));product=parse(take(q['products']));previous_native=take(q['native'])
 need(report['schema']=='r54.page-stack.supervised-original65-build.v1'and report['status']=='PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD'and report['error']is None,'whole genuine previous page-stack build report')
 need(report['build']==q['build']and report['native']==q['native']and report['product_readback']==q['products']and report['source_index']==q['source_index'],'exact previous actual source/build/product/native provenance')
 need(report['original65_child_argv_cwd_env_runtime_observed']is True and report['all65_products_fully_read']is True and report['all65_children_completed']is True and report['previous_native_identity_inherited']is False,'complete prior runtime process and product observations')
 need(report['full_SOURCE_admission']is None and report['qualification']is None and report['native_execution']is False and report['torch_execution']is False,'previous build is not a SOURCE or numerical qualification')
 need(prior['status']=='PASS_NATIVE_BUILD_ONLY'and prior['objects_reused']is False and prior['all_inputs_unchanged']is True and prior['link_exit']==0,'complete successful original fresh65 build')
 need(prior['units']==current['units']and prior['stack']==current['stack']and prior['limits']==current['limits'],'all64 complete object declarations and complete stack/limits identical')
 for k in('compiler_sha256','linker_sha256','manifest_sha256','source_sha256','stack_inspector_sha256','functions','blocks','instructions','complete_core_bodies_matched','global_exports','module_dependencies','profile','units_planned'):
  need(prior[k]==current[k],'all complete unchanged physical build facts: '+k)
 need(len(prior['units'])==len(objects)==64 and len(prior['processes'])==len(report['children'])==65,'all original and new full populations')
 need(product['all65_original_records']==prior['processes']and product['children']==report['children']and product['native']==q['native'],'whole old product records match actual process and native records')
 root=str(Path(q['build']['path']).parent);full_rows=[]
 for i,(u,p,ob)in enumerate(zip(prior['units'],prior['processes'][:64],objects)):
  n=u['name'];need(p['name']==n,'exact prior64 unit ordering')
  src=take(dict(path=root+'/'+n+'.hepta',bytes=p['input_bytes'],sha256=p['input_sha256']))
  old_ob=take(dict(path=root+'/'+n+'.o',bytes=u['object_bytes'],sha256=u['object_sha256']))
  err=take(dict(path=root+'/'+n+'.stderr',bytes=p['stderr_bytes'],sha256=p['stderr_sha256']))
  need(not err and old_ob==ob and pin(src)['sha256']==u['source_sha256'],'whole previous and fresh object byte equality')
  need(product['units'][i]==dict(name=n,source=pin(src),object=pin(ob),stderr=pin(err)),'entire previous per-unit product record')
  full_rows.append(dict(name=n,source=pin(src),before_object=pin(old_ob),after_object=pin(ob),whole_object_byte_equal=True,stderr=pin(err)))
 need(len(product['units'])==64,'no missing or extra previous product unit')
 for i,p in enumerate(prior['processes']):
  need(p['started']is True and type(p['exit_code'])is int and p['exit_code']==0 and p['stdout_EOF']is True and p['stderr_EOF']is True and not p.get('timed_out',False)and p['stderr_bytes']==0,'all65 original exact successful terminal records')
  tool=root+'/toolchain/'+('stack-module-compiler'if i<64 else'stack-linker-session')
  need(report['children'][i]==dict(executable=tool,argv=[tool],cwd=root,env={'PATH':''}),'all65 actual original argv/cwd/environment observations')
 old_link=take(dict(path=root+'/link.request.bin',bytes=prior['processes'][-1]['input_bytes'],sha256=prior['processes'][-1]['input_sha256']))
 need(old_link==link and product['link_payload']==pin(link),'entire identical complete64 link payload')
 need(previous_native==native and pin(previous_native)==ident(q['native'])==dict(bytes=prior['native_bytes'],sha256=prior['native_sha256'])==dict(bytes=current['native_bytes'],sha256=current['native_sha256']),'every byte of the fresh unified native equals actual da4398 image')
 need(pin(native)==dict(bytes=16773120,sha256='da4398c12638f56a623281585abf013936be246b71ede9f756c9043ccace264d'),'exact independently rebuilt prior-native whole byte target')
 source=parse(take(q['source_index']))
 for g in('source82','client14','canonical_client14'):
  need(len(source[g])==(82 if g=='source82' else 14),'complete previous source/client population')
  for e in source[g].values():take(e)
 for path,e in prior['inputs'].items():take(dict(path=path,**e))
 for e in list(watched.values()):take(e)
 return dict(schema='r54.unified-page-stack.fresh65-complete-byte-relation.v1',status='PASS_FRESH65_ALL64_OBJECTS_AND_WHOLE_NATIVE_IDENTICAL',previous_report=q['report'],previous_build=q['build'],previous_source_index=q['source_index'],previous_product_readback=q['products'],previous_native=q['native'],native=pin(native),all64_products=full_rows,whole_link_byte_equal=True,whole_native_byte_equal=True,all14_limits_unchanged=True,complete_stack_equal=True,new_original65_must_execute=True,previous_execution_qualification_inherited=False,watched_inputs=watched,full_SOURCE_admission=None,original32_qualification=None,full3043_qualification=None)
