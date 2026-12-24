                    counts = qualify_half_addsub(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 1006 and counts["physical_replay"] is True,
                            "all independent Half addition/subtraction comparisons and physical replay are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete Half addition/subtraction byte and ownership readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_HALF_ADDSUB")
