                    counts = qualify_public_f64_arithmetic(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 2541 and counts["physical_replay"] is True,
                            "all independent mixed public F64 comparisons and physical replay are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete mixed public F64 byte and ownership readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_PUBLIC_F64_ARITHMETIC")
