                    counts = qualify_typed_index_select(report, ROOT, build, build_sha, directory, inputs)
                    original_bool = report["results"][-1]["result"]
                    require(original_bool["original_request_bytes"] == 240
                            and original_bool["original_request_sha256"] ==
                                "db7d6cb9b3ccd954b154bc41191960ac18c8e1732ed5e686e089ab5af1a37198",
                            "the original523 Bool three-command request is retained byte for byte")
                    require(counts["cases"] == 866 and counts["native_sessions"] == 869
                            and counts["physical_replay"] is True
                            and counts["full_installation_provenance_verified"] is True
                            and counts["production_oracle_qualified"] is True
                            and counts["complete_ci_admission"] is True
                            and counts["native_executed_by_qualifier"] is False
                            and counts["Torch_executed_by_qualifier"] is False
                            and counts["host_expected_values_computed"] is False
                            and counts["original_f32_ad_function_preserved"] is True
                            and counts["additional_protocol_controls"] == 78
                            and counts["additional_allocation_recoveries"] == 2
                            and counts["original_bool_packet_numerical_successors"] == 1
                            and counts["actual_autograd_cases"] == 5
                            and counts["mapping_snapshots"] == 26,
                            "all866 index_select comparisons, strict Torch provenance, AD and resource controls are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete index_select frame and owner readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_TYPED_INDEX_SELECT")
