import numpy as np
import pandas as pd

class IdentitySimulator:
    def __init__(self, num_identities=500):
        self.num_identities = num_identities
        np.random.seed(42)  
        
    def generate_datasets(self, custom_injections=None):
        first_names = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda", "William", "Elizabeth", "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica", "Thomas", "Sarah", "Charles", "Karen"]
        last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin"]
        departments = ["Engineering", "HR", "Sales", "Finance", "IT Infrastructure", "Cloud SecOps", "Marketing"]
        
        identities = []
        for i in range(self.num_identities):
            fn = np.random.choice(first_names)
            ln = np.random.choice(last_names)
            person_id = f"EMP-{1000 + i}"
            idx = 1000 + i
            
            okta_fn = fn
            if fn == "Robert" and np.random.rand() < 0.7:
                okta_fn = "Bob"
            elif fn == "William" and np.random.rand() < 0.7:
                okta_fn = "Bill"
            elif fn == "Patricia" and np.random.rand() < 0.7:
                okta_fn = "Patty"
                
            email = f"{okta_fn.lower()}.{ln.lower()}{idx}@company.com"
            ad_user = f"{fn[0].lower()}{ln.lower()}{idx}"
            aws_user = f"{fn.lower()}.{ln.lower()}{idx}@aws"
            dept = np.random.choice(departments)
            
            identities.append({
                "person_id": person_id,
                "first_name": fn,
                "last_name": ln,
                "email": email,
                "ad_username": ad_user,
                "aws_username": aws_user,
                "department": dept,
                "ad_status": "Active",
                "okta_status": "Active",
                "aws_status": "Active",
                "ad_group": "Domain Users",
                "aws_role": "ReadOnly",
                "token_age": np.random.randint(1, 90),
                "token_has_unauth_write": False,
                "recent_role_changes": 0,
                "concurrent_access": False,
                "authorized_exception": False,
                "is_risky": 0,
                "anomaly_type": "NORMAL"
            })
            
        indices = list(range(self.num_identities))
        np.random.shuffle(indices)
        
        orphaned_idx = indices[:60]           
        overpriv_idx = indices[60:110]        
        escalation_idx = indices[110:140]     
        token_abuse_idx = indices[140:160]    
        legit_high_idx = indices[160:250]     
        normal_idx = indices[250:]            
        
        for idx in orphaned_idx:
            identities[idx]["ad_status"] = "Disabled"
            identities[idx]["okta_status"] = "Active"
            identities[idx]["aws_status"] = "Active"
            identities[idx]["is_risky"] = 1
            identities[idx]["anomaly_type"] = "ORPHANED_CROSS_PLATFORM"
            
        for idx in overpriv_idx:
            if identities[idx]["department"] in ["IT Infrastructure", "Cloud SecOps"]:
                identities[idx]["department"] = "Sales"  
            identities[idx]["ad_group"] = "Domain Admins"
            identities[idx]["aws_role"] = "AdministratorAccess"
            identities[idx]["is_risky"] = 1
            identities[idx]["anomaly_type"] = "OVER_PRIVILEGED"
            
        for idx in escalation_idx:
            identities[idx]["ad_group"] = "Engineering_Local"
            identities[idx]["aws_role"] = "AdministratorAccess"
            identities[idx]["recent_role_changes"] = 4
            identities[idx]["concurrent_access"] = True
            identities[idx]["is_risky"] = 1
            identities[idx]["anomaly_type"] = "PRIVILEGE_ESCALATION"
            
        for idx in token_abuse_idx:
            identities[idx]["token_age"] = 410
            identities[idx]["token_has_unauth_write"] = True
            identities[idx]["is_risky"] = 1
            identities[idx]["anomaly_type"] = "TOKEN_ABUSE"
            
        for idx in legit_high_idx:
            identities[idx]["department"] = "Cloud SecOps"
            identities[idx]["ad_group"] = "Domain Admins"
            identities[idx]["aws_role"] = "AdministratorAccess"
            identities[idx]["authorized_exception"] = True
            identities[idx]["is_risky"] = 0
            identities[idx]["anomaly_type"] = "NORMAL"
            
        for idx in normal_idx:
            if identities[idx]["department"] in ["IT Infrastructure", "Cloud SecOps"]:
                identities[idx]["ad_group"] = "IT_Operators"
                identities[idx]["aws_role"] = "PowerUser"
                
        for i in orphaned_idx[:4]:
            identities[i]["okta_status"] = "Suspended" 
            identities[i]["aws_status"] = "Disabled"
            
        for i in normal_idx[:12]:
            identities[i]["token_age"] = 390
            identities[i]["token_has_unauth_write"] = True
            
        if custom_injections:
            for custom in custom_injections:
                identities.append(custom)
            
        df_identities = pd.DataFrame([{
            "person_id": x["person_id"], "first_name": x["first_name"], "last_name": x["last_name"],
            "email": x["email"], "department": x["department"]
        } for x in identities])
        
        df_ad = pd.DataFrame([{
            "sAMAccountName": x["ad_username"], "status": x["ad_status"],
            "primary_group": x["ad_group"], "displayName": f"{x['first_name']} {x['last_name']}"
        } for x in identities])
        
        df_okta = pd.DataFrame([{
            "login": x["email"], "status": x["okta_status"], "associated_email": x["email"]
        } for x in identities])
        
        df_aws = pd.DataFrame([{
            "arn": f"arn:aws:iam::123456789012:user/{x['aws_username']}", "status": x["aws_status"],
            "attached_policies": x["aws_role"], "username": x["aws_username"]
        } for x in identities])
        
        df_tokens = pd.DataFrame([{
            "owner_email": x["email"], "token_id": f"tok-{1000 + i}",
            "age_days": x["token_age"], "unauthorized_write_detected": x["token_has_unauth_write"]
        } for i, x in enumerate(identities)])
        
        df_events = pd.DataFrame([{
            "person_id": x["person_id"], "recent_role_changes": x["recent_role_changes"],
            "concurrent_access_10m": x["concurrent_access"], "authorized_exception": x["authorized_exception"]
        } for x in identities])
        
        group_edges = [
            ("Engineering_Local", "DevOps_Admin"),
            ("DevOps_Admin", "Domain Admins"),
            ("IT_Operators", "Domain Admins")
        ]
        
        ground_truth_map = {x["person_id"]: (x["is_risky"], x["anomaly_type"]) for x in identities}
        
        return df_identities, df_ad, df_okta, df_aws, df_tokens, df_events, group_edges, ground_truth_map