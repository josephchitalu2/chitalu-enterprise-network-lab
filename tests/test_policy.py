import unittest
from network_lab.policy import PolicyError, evaluate_packet

class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.rules = [
            {"id": "block-guests", "source": "GUESTS", "destination": "*", "protocol": "any", "action": "deny"},
            {"id": "allow-web", "source": "USERS", "destination": "APP", "protocol": "tcp", "port": 443, "action": "allow"},
        ]

    def test_first_match_is_explained(self):
        result = evaluate_packet(self.rules, source="USERS", destination="APP", protocol="tcp", port=443)
        self.assertEqual(result["decision"], "ALLOW")
        self.assertEqual(result["matched_rule"], "allow-web")

    def test_explicit_deny_and_default_deny(self):
        blocked = evaluate_packet(self.rules, source="GUESTS", destination="DB", protocol="tcp", port=5432)
        unmatched = evaluate_packet(self.rules, source="USERS", destination="DB", protocol="tcp", port=5432)
        self.assertEqual(blocked["decision"], "DENY")
        self.assertEqual(blocked["matched_rule"], "block-guests")
        self.assertEqual(unmatched["decision"], "DENY")
        self.assertIsNone(unmatched["matched_rule"])

    def test_first_match_order_is_significant(self):
        rules = [{"id": "allow-all", "source": "*", "destination": "*", "protocol": "any", "action": "allow"}] + self.rules
        result = evaluate_packet(rules, source="GUESTS", destination="APP", protocol="tcp", port=443)
        self.assertEqual(result["matched_rule"], "allow-all")


    def test_rejects_non_string_protocol_and_action(self):
        bad_protocol = [{"id": "bad", "source": "*", "destination": "*", "protocol": [], "action": "deny"}]
        bad_action = [{"id": "bad", "source": "*", "destination": "*", "protocol": "tcp", "action": []}]
        for rules in (bad_protocol, bad_action):
            with self.subTest(rules=rules), self.assertRaises(PolicyError):
                evaluate_packet(rules, source="A", destination="B", protocol="tcp", port=443)

    def test_rejects_duplicate_ids_and_boolean_ports(self):
        with self.assertRaises(PolicyError):
            evaluate_packet([self.rules[0], self.rules[0]], source="GUESTS", destination="DB", protocol="tcp", port=1)
        with self.assertRaises(PolicyError):
            evaluate_packet([{"id": "bad", "source": "*", "destination": "*", "protocol": "tcp", "port": True, "action": "allow"}], source="A", destination="B", protocol="tcp", port=443)

if __name__ == "__main__":
    unittest.main()
