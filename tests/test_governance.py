import unittest
from sovereign_identity.privilege_graph import PrivilegeCalculator
from sovereign_identity.resolver import FuzzyResolver
import pandas as pd

class TestIdentityGovernance(unittest.TestCase):
    
    def test_transitive_privilege_calculator(self):
        # Configure nested relationships: Eng_Local -> DevOps_Admin -> Domain Admins
        group_edges = [
            ("Engineering_Local", "DevOps_Admin"),
            ("DevOps_Admin", "Domain Admins")
        ]
        calc = PrivilegeCalculator(group_edges)
        
        # Engineering_Local transitively inherits Domain Admin permissions
        self.assertEqual(calc.get_effective_privilege("Engineering_Local"), "High")
        # Domain Admins is directly High
        self.assertEqual(calc.get_effective_privilege("Domain Admins"), "High")
        # Regular Domain Users are Low
        self.assertEqual(calc.get_effective_privilege("Domain Users"), "Low")

    def test_fuzzy_resolver_mappings(self):
        # Verify the fuzzy name resolution works correctly for nicknames
        df_identities = pd.DataFrame([{
            "person_id": "EMP-1005", "first_name": "Robert", "last_name": "Smith",
            "email": "bob.smith1005@company.com", "department": "Sales"
        }])
        df_ad = pd.DataFrame([{
            "sAMAccountName": "rsmith1005", "status": "Active", "primary_group": "Domain Users"
        }])
        df_okta = pd.DataFrame([{
            "associated_email": "bob.smith1005@company.com", "status": "Active"
        }])
        df_aws = pd.DataFrame([{
            "username": "robert.smith1005@aws", "status": "Active", "attached_policies": "ReadOnly"
        }])
        
        resolved = FuzzyResolver.resolve(df_identities, df_ad, df_okta, df_aws)
        self.assertFalse(resolved.empty)
        self.assertEqual(resolved.iloc[0]["ad_username"], "rsmith1005")
        self.assertEqual(resolved.iloc[0]["aws_username"], "robert.smith1005@aws")

if __name__ == "__main__":
    unittest.main()