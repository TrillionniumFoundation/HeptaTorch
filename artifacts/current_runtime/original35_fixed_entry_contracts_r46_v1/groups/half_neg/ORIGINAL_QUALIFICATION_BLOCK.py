                    counts = qualify_half_neg(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 371 and counts["physical_replay"] is True
                            and counts["semantic_unary_control_successors"]["new_explicit_numerical_successors"] == 10
                            and counts["semantic_unary_control_successors"]["original_control_slots"] == 46
                            and counts["semantic_unary_control_successors"]["previous_explicit_relu_successors"] == 2
                            and counts["semantic_unary_control_successors"]["physical_replay"] is True,
                            "all independent Half negation comparisons and physical replay are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete Half negation byte and ownership readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_HALF_NEG")
