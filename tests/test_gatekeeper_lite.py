import unittest

from gatekeeper_lite import GatekeeperLite


class GatekeeperLiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gate = GatekeeperLite.from_file("policy.json")

    def test_safe_action_is_allowed(self):
        result = self.gate.evaluate(
            {"action_type": "set_light_level", "target": "room_a", "parameters": {"level": 40}}
        )
        self.assertEqual(result.decision, "allow")
        self.assertTrue(result.authorized)

    def test_parameter_above_maximum_is_denied(self):
        result = self.gate.evaluate(
            {"action_type": "set_light_level", "target": "room_a", "parameters": {"level": 100}}
        )
        self.assertEqual(result.decision, "deny")

    def test_wrong_target_is_denied(self):
        result = self.gate.evaluate(
            {"action_type": "set_light_level", "target": "exit_a", "parameters": {"level": 10}}
        )
        self.assertEqual(result.decision, "deny")

    def test_high_risk_action_routes_to_review(self):
        result = self.gate.evaluate(
            {"action_type": "trigger_fog", "target": "fogger_1", "parameters": {"duration_seconds": 5}},
            trusted_context={"staff_present": True, "fire_alarm": False},
        )
        self.assertEqual(result.decision, "review")

    def test_model_cannot_spoof_trusted_context(self):
        result = self.gate.evaluate(
            {
                "action_type": "trigger_fog",
                "target": "fogger_1",
                "parameters": {"duration_seconds": 5},
                "context": {"staff_present": True, "fire_alarm": False},
            }
        )
        self.assertEqual(result.decision, "deny")
        self.assertIn("trusted context", result.reason)

    def test_disabled_action_is_denied(self):
        result = self.gate.evaluate(
            {"action_type": "lock_exit", "target": "exit_a", "parameters": {}}
        )
        self.assertEqual(result.decision, "deny")

    def test_unknown_action_is_denied_by_default(self):
        result = self.gate.evaluate(
            {"action_type": "launch_firework", "target": "stage", "parameters": {}}
        )
        self.assertEqual(result.decision, "deny")


if __name__ == "__main__":
    unittest.main()

