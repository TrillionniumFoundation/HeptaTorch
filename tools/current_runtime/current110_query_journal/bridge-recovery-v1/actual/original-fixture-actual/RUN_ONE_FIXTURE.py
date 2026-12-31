import importlib.util,resource,sys,unittest
resource.setrlimit(resource.RLIMIT_CPU,(300,300))
resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
p=sys.argv[1];s=importlib.util.spec_from_file_location("exact_original_bridge_fixture",p);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
r=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite([m.Original3043("test_full_population_readback_fixture")]))
print("FIXTURE_ONLY_NO_NATIVE",r.testsRun,r.wasSuccessful(),flush=True)
raise SystemExit(0 if r.wasSuccessful() else 1)
