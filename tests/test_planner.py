import unittest
from network_lab.planner import PlanError, plan_subnets

class PlannerTests(unittest.TestCase):
    def test_largest_first_allocation_and_original_output_order(self):
        result = plan_subnets("10.40.0.0/24", [
            {"name": "USERS", "hosts": 100},
            {"name": "SERVERS", "hosts": 24},
            {"name": "GUESTS", "hosts": 40},
        ])
        by_name = {item["name"]: item for item in result}
        self.assertEqual(by_name["USERS"]["network"], "10.40.0.0/25")
        self.assertEqual(by_name["GUESTS"]["network"], "10.40.0.128/26")
        self.assertEqual(by_name["SERVERS"]["network"], "10.40.0.192/27")
        self.assertEqual([x["name"] for x in result], ["USERS", "SERVERS", "GUESTS"])

    def test_gateway_capacity_and_spare_hosts(self):
        item = plan_subnets("10.1.0.0/24", [{"name": "USERS", "hosts": 50}])[0]
        self.assertEqual(item["gateway"], "10.1.0.1")
        self.assertEqual(item["usable_hosts"], 62)
        self.assertEqual(item["spare_hosts"], 12)

    def test_rejects_invalid_parent_duplicate_names_and_boolean_host_counts(self):
        cases = [
            ("10.1.0.1/24", [{"name": "USERS", "hosts": 10}]),
            ("2001:db8::/64", [{"name": "USERS", "hosts": 10}]),
            ("10.1.0.0/24", [{"name": "USERS", "hosts": 10}, {"name": "users", "hosts": 20}]),
            ("10.1.0.0/24", [{"name": "USERS", "hosts": True}]),
            ("10.1.0.0/24", [{"name": "USERS", "hosts": 10, "vlan": 10}]),
        ]
        for parent, specs in cases:
            with self.subTest(parent=parent, specs=specs), self.assertRaises(PlanError):
                plan_subnets(parent, specs)

    def test_rejects_parent_exhaustion(self):
        with self.assertRaises(PlanError):
            plan_subnets("192.0.2.0/30", [{"name": "USERS", "hosts": 10}])

if __name__ == "__main__":
    unittest.main()
