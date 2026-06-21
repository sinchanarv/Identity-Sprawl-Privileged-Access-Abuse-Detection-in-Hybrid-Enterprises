import pandas as pd

class FuzzyResolver:
    @staticmethod
    def resolve(df_identities, df_ad, df_okta, df_aws):
        resolved = []
        for _, identity in df_identities.iterrows():
            p_id = identity["person_id"]
            fn = identity["first_name"]
            ln = identity["last_name"]
            email = identity["email"]
            idx = p_id.split("-")[1]
            
            ad_row = df_ad[df_ad["sAMAccountName"].str.endswith(idx)]
            okta_row = df_okta[df_okta["associated_email"] == email]
            aws_row = df_aws[df_aws["username"].str.startswith(fn.lower()) & df_aws["username"].str.contains(idx)]
            
            resolved.append({
                "person_id": p_id,
                "real_name": f"{fn} {ln}",
                "department": identity["department"],
                "ad_username": ad_row["sAMAccountName"].values[0] if not ad_row.empty else "None",
                "ad_status": ad_row["status"].values[0] if not ad_row.empty else "None",
                "ad_group": ad_row["primary_group"].values[0] if not ad_row.empty else "None",
                "okta_username": email,
                "okta_status": okta_row["status"].values[0] if not okta_row.empty else "None",
                "aws_username": aws_row["username"].values[0] if not aws_row.empty else "None",
                "aws_status": aws_row["status"].values[0] if not aws_row.empty else "None",
                "aws_role": aws_row["attached_policies"].values[0] if not aws_row.empty else "None"
            })
        return pd.DataFrame(resolved)