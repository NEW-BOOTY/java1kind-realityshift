import unittest
from realityshift.engine import compare_reports, run_scenario, run_lab

class EngineTests(unittest.TestCase):
    def test_defective_mismatch_and_corrected_match(self):
        self.assertEqual(run_scenario("empty-field","defective")["gap"]["verdict"],"BEHAVIORAL_MISMATCH")
        self.assertEqual(run_scenario("empty-field","corrected")["gap"]["verdict"],"VERIFIED_MATCH")
    def test_hash_is_present(self):
        r=run_scenario("unicode-name","corrected")
        self.assertEqual(len(r["evidence_sha256"]),64)
        self.assertIn("python",r["environment"])
        self.assertIn("platform",r["environment"])
    def test_unknown_scenario_rejected(self):
        with self.assertRaises(ValueError): run_scenario("../../etc/passwd")
    def test_impossible_inputs_use_explicit_case_assertions(self):
        result=run_lab("impossible-inputs","corrected",seed=19)
        self.assertEqual(result["scenarios_executed"],6)
        self.assertTrue(all(r["gap"]["verdict"]=="VERIFIED_MATCH" for r in result["results"]))
        self.assertEqual(result["results"][-1]["input_case"],"special")
    def test_seed_is_bounded(self):
        with self.assertRaises(ValueError): run_lab("impossible-inputs","corrected",seed=2**40)
    def test_report_comparison_does_not_execute_code(self):
        a=run_scenario("empty-field","defective"); b=run_scenario("empty-field","corrected")
        result=compare_reports({"results":[a]},{"results":[b]})
        self.assertEqual(result["mode"],"time-traveler")
        self.assertEqual(result["results"][0]["gap"]["verdict"],"BEHAVIORAL_MISMATCH")
        self.assertEqual(result["execution_of_repository_code"],"UNSUPPORTED")
    def test_boss_battle_is_bounded(self):
        r=run_lab("boss-battle","corrected")
        self.assertEqual(r["scenarios_executed"],4)
