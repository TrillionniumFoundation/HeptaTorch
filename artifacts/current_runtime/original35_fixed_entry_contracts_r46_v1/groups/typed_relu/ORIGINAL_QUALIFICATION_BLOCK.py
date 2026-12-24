                    counts = qualify_typed_relu(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 776 and counts["physical_replay"] is True
                            and counts["protocol_controls"] == 90
                            and counts["actual_allocation_refusals"] == counts["identical_request_recoveries"] == 4,
                            "all776 independent ReLU comparisons and four real allocation recoveries are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete ReLU byte and ownership readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_TYPED_RELU")
