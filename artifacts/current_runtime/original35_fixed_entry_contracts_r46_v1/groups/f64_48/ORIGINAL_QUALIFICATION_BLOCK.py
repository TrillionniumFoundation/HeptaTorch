                    source = fixtures.f64_48()
                    proof = qualify_f64_48(report, ROOT, build, build_sha, directory,
                        source["source"], source["root"], inputs, execution)
                    counts = save_physical_qualification(name, proof, build_sha, directory, inputs)
