def _exact_public_qualification_assertions(actual,previous,SPEC):
 def without_location_and_time(v):
  v=json.loads(enc(v));assert type(v.pop('elapsed_seconds'))in(int,float)
  assert len(v['explicit_profile_relocations'])==4
  for item in v['explicit_profile_relocations']:
   assert item['changed_only_bindings_and_four_product_paths']and item['all_module_bytes_and_policies_unchanged']
   old=item.pop('relocated_profile');assert set(old)=={'bytes','sha256'}and type(old['bytes'])is int and len(old['sha256'])==64
  return v
 assert without_location_and_time(actual)==without_location_and_time(previous)
 assert actual['status']=='PASS_COMPLETE_SILU_INPLACE_3272_OBSERVERS_AND_4272_PRIOR_WIRES_SOURCE_INVERSE_TWO_COLD'
 assert(actual['observer_cases'],actual['observer_frames'],actual['prior_wire_sessions'],actual['prior_wire_frames'])==(3272,336160,4272,472868)
 assert(actual['source_functions'],actual['changed_old_functions'],actual['added_functions'],actual['unchanged_old_functions'])==(3857,10,10,3837)
 assert(actual['parent_source_units_exact_inverse'],actual['current_source_units'],actual['cold_objects_each'],actual['cold_processes_each'])==(31,32,32,33)
 assert actual['all14_limits_unchanged']and actual['all_restored_and_archive_current_bytes_nine_fields_unchanged']and actual['restored_identities_distinct_from_historical']
 assert(actual['complete136_mode_triplets'],actual['native_refusals_restored'])==(514,2)
 assert all(actual[k]is False for k in('Torch_executed','native_executed','compiler_executed','default_changed','source33','original35','full_pytorch_rewrite_complete'))
 assert actual['observer_groups']==SPEC['observer_groups']and actual['prior_wire_groups']==SPEC['prior_wire_groups']
 assert actual['preserved_historical_failed_comparisons']==SPEC['preserved_historical_failed_comparisons']
