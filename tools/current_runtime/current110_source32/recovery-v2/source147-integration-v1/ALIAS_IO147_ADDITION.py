# Explicit current147 adapter. Every original44871-byte input reader is retained above.
CI147_OriginalAliasIO=AliasIO

class AliasIO(CI147_OriginalAliasIO):
 def __init__(self,strict,settings,settings_row,alias_raw,directory_raw,stage_manifest,stage_manifest_row):
  super().__init__(strict,settings,settings_row,alias_raw,directory_raw,stage_manifest,stage_manifest_row)
  binding=row(settings["current_location_aliases"])
  need(binding["path"]==str(Path(CI147_INPUT_ROOT)/"CURRENT_LOCATION_ALIASES.json"),"one fixed complete current147 alias document")
  raw=strict(binding["path"],binding);need(pin(raw)==ident(binding),"whole current147 location declaration")
  document=parse(raw)
  need(set(document)=={"schema","input_root","aliases","all_original1192_rows_retained","full_SOURCE_admission"}
   and document["schema"]=="heptatorch.current110.source147.explicit-current-file-aliases.v1"
   and document["input_root"]==CI147_INPUT_ROOT and document["all_original1192_rows_retained"]is True
   and document["full_SOURCE_admission"]is None,"exact additional fixed-file declaration without directory authority")
  need(type(document["aliases"])is list and len(document["aliases"])>0,"complete nonempty fixed alias population")
  names=set();actuals=set();records=[]
  for item in document["aliases"]:
   need(type(item)is dict and set(item)=={"logical","actual","whole_bytes_equal"} and item["whole_bytes_equal"]is True,"one exact complete byte alias")
   logical,actual=row(item["logical"]),row(item["actual"]);key=logical["path"]
   need(key not in names and actual["path"]not in actuals and key in self.current_files and self.current_files[key]==logical,"one already authorized complete current input")
   need(ident(logical)==ident(actual) and inside(path(actual["path"]),Path(CI147_INPUT_ROOT)) and actual["path"]!=binding["path"],"same bytes at one explicit isolated physical locator")
   need(not any(inside(path(actual["path"]),root)for root in(self.input_root,self.stage_root,*self.output_roots)),"new exact aliases do not overlap historical roots, controls or outputs")
   names.add(key);actuals.add(actual["path"]);self.current_files[key]=actual;records.append(item)
  need([x["logical"]["path"]for x in records]==sorted(names),"complete fixed alias order")
  self.ci147_location_row=binding;self.ci147_location_raw=raw;self.ci147_location_records=records
  self.ci147_query_context=None

 def final_readback(self):
  result=super().final_readback()
  need(self.strict(self.ci147_location_row["path"],self.ci147_location_row)==self.ci147_location_raw,"entire current file-alias declaration unchanged")
  for item in self.ci147_location_records:
   need(self.location(item["logical"]["path"])==item["actual"] and pin(self.read(item["logical"]["path"],item["logical"]))==ident(item["actual"]),"all exact added location relations reread through original reader")
  result["complete_current_location_binding"]=dict(document=self.ci147_location_row,aliases=copy.deepcopy(self.ci147_location_records),
   whole_original_location_and_read_callables_unchanged=True,all_original1192_rows_retained=True,no_directory_permission_added=True)
  return result

 def bind_current_query_context(self,context):
  need(type(context)is dict and "ci_previous_unified_context"in context and "ci_source_endpoint"in context and "ci_semantic_bridge_raw"in context,"complete actual SOURCE physical context")
  need(context["ci_source_endpoint"]["endpoint"]==self.settings["current_endpoint"],"same actual source147 endpoint")
  need(self.ci147_query_context is None or self.ci147_query_context is context,"one exact physical context for this reader instance")
  self.ci147_query_context=context

 def matching_source_lineage(self):
  need(self.ci147_query_context is not None,"actual complete physical context precedes Query IO qualification")
  controller=self.settings["original_query"];raw=self.read(controller["path"],controller)
  need(pin(raw)==QUERY_PIN,"whole current147 Query endpoint controller")
  Q=types.ModuleType("_source147_exact_query_endpoint_io");Q.__file__=controller["path"];exec(compile(raw,Q.__file__,"exec"),Q.__dict__)
  prior_raw=self.read(CI147_PRIOR_IO_ROW["path"],CI147_PRIOR_IO_ROW)
  prior_settings_raw=self.read(CI147_PRIOR_IO_SETTINGS_ROW["path"],CI147_PRIOR_IO_SETTINGS_ROW)
  need(pin(prior_raw)==ident(CI147_PRIOR_IO_ROW) and pin(prior_settings_raw)==ident(CI147_PRIOR_IO_SETTINGS_ROW),"both whole original IO source and settings")
  Prior=types.ModuleType("_source147_complete_prior_alias_io");Prior.__file__=CI147_PRIOR_IO_ROW["path"]
  exec(compile(prior_raw,Prior.__file__,"exec"),Prior.__dict__)
  holder=types.SimpleNamespace(settings=parse(prior_settings_raw),read=self.read)
  original=Prior.AliasIO.matching_source_lineage(holder)
  endpoint=self.settings["current_endpoint"];source_row=endpoint["source_index"];source=parse(self.read(source_row["path"],source_row))
  groups={g:{name:self.read(r["path"],r)for name,r in source[g].items()}for g,count in Q.GROUPS}
  index,origin,mapping,members=Q.endpoint(endpoint,groups,self.read,self.ci147_query_context)
  previous=self.ci147_query_context["ci_previous_unified_context"];previous_endpoint=previous["current_physical_binding"]["current_endpoint"]
  need(original["current_endpoint"]==previous_endpoint and original["whole_runtime"]==pin(previous["after"]["source82"][Q.RP]),"complete old unified IO lineage independently reexecuted")
  previous_row=parse(previous["current_physical_binding"]["source_index_raw"])["source82"][Q.RP]
  current_row=index["source82"][Q.RP]
  need(index==source and len(members)==110 and self.read(current_row["path"],current_row)==groups["source82"][Q.RP],"entire current110 Query IO endpoint")
  return dict(schema="heptatorch.current110.source147.query-io-source-lineage.v1",
   original_endpoint=previous_endpoint,original_runtime=previous_row,current_endpoint=endpoint,current_runtime=current_row,
   whole_runtime=pin(groups["source82"][Q.RP]),whole_query_controller=controller,complete_previous_unified_io_relation=original,
   canonical_profile=Q.K["canonical_profile"],complete_source_relation=Q.K["complete_source_relation"],
   all110_current_original_and_profile_members_read=True,all18_current_function_changes_and4452_unchanged_verified=True,
   all28_client_bytes_identical=True,all_original14_limits_retained=True,
   source_only=True,full_SOURCE_admission=None,model_executed=False,native_executed=False)

 def query_scope(self,module,raw,query_row,current_physical_context):
  self.bind_current_query_context(current_physical_context)
  return QueryScope(self,module,raw,query_row)
