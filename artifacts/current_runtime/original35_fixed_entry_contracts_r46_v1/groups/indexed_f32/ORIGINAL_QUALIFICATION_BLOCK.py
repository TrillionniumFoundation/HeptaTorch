                    counts = qualify_indexed_f32(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 331 and counts["native_sessions"] == 334
                            and counts["frames"] == 9938 and counts["assertions"] == 37094
                            and counts["owner_snapshots"] == 2918 and counts["mapping_snapshots"] == 30
                            and counts["physical_replay"] is True
                            and counts["full_installation_provenance_verified"] is True
                            and counts["production_oracle_qualified"] is True
                            and counts["complete_ci_admission"] is True
                            and counts["native_executed_by_qualifier"] is False
                            and counts["Torch_executed_by_qualifier"] is False
                            and counts["host_expected_values_computed"] is False
                            and counts["original_backward_functions_unchanged"] is True
                            and counts["original_requires_grad_dispatch_preserved"] is True
                            and counts["additional_protocol_controls"] == 56
                            and counts["additional_successful_FE_transactions"] == 3
                            and counts["additional_failed_FE_transactions"] == 12
                            and counts["additional_allocation_recoveries"] == 3
                            and counts["actual_autograd_cases"] == 193,
                            "all331 indexed F32 comparisons, strict provenance, original AD and physical resource controls are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete indexed F32 frame and owner readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_INDEXED_F32")
