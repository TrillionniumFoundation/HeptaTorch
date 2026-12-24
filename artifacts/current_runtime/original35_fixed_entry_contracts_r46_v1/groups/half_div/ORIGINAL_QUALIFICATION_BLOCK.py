                    counts = qualify_half_div(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 1196 and counts["physical_replay"] is True,
                            "all independent Half true division comparisons and physical replay are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete Half true division byte and ownership readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_HALF_DIV")
