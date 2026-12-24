                    counts = qualify_signbit(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 97 and counts["native_sessions"] == 106
                            and counts["physical_replay"] is True
                            and counts["full_installation_provenance_verified"] is True
                            and counts["complete_ci_admission"] is True
                            and counts["additional_packet_controls"] == 13
                            and counts["additional_successful_FE_transactions"] == 6
                            and counts["additional_failed_FE_transactions"] == 6
                            and counts["additional_allocation_recoveries"] == 2
                            and counts["mapping_snapshots"] == 12,
                            "all97 signbit comparisons, original full wheel provenance and physical controls are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete signbit frame and owner readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_SIGNBIT")
