# SovereignIdentity Data Dictionary

This document outlines the data schemas ingested by the SovereignIdentity Risk Governance Engine.

### 1. Unified Identity Registry (`df_identities`)
*Represents the authoritative HR source of truth for physical personnel.*
- `person_id` (String, Primary Key): Unique identifier of the employee (e.g., `EMP-1001`).
- `first_name` (String): Legal first name of the employee.
- `last_name` (String): Legal last name of the employee.
- `email` (String): Official corporate email address.
- `department` (String): Employee's assigned cost center / business unit.

### 2. Active Directory Database (`df_ad`)
*Represents the local network directory snapshots.*
- `sAMAccountName` (String, Foreign Key): System shortname used for local domain authentication.
- `status` (String): Operational state of the directory profile (`Active` or `Disabled`).
- `primary_group` (String): Directly assigned Active Directory group.
- `displayName` (String): Formatted full name.

### 3. Okta Identity Provider Directory (`df_okta`)
*Represents single sign-on (SSO) active sessions.*
- `login` (String, Primary Key): The user's active login identifier.
- `status` (String): Single sign-on state (`Active` or `Suspended`).
- `associated_email` (String): Connected corporate email address.

### 4. AWS Identity & Access Management Database (`df_aws`)
*Represents cloud identity infrastructure roles.*
- `arn` (String, Primary Key): Amazon Resource Name assigned to the cloud identity.
- `status` (String): Cloud access state (`Active` or `Disabled`).
- `attached_policies` (String): Highly privileged policies attached to this role.
- `username` (String): Resolved AWS username.

### 5. API Entitlement & Token Logs (`df_tokens`)
*Tracks machine-to-machine integrations and long-lived session keys.*
- `owner_email` (String, Foreign Key): Corporate email of the token creator.
- `token_id` (String): Unique key fingerprint.
- `age_days` (Integer): Total days elapsed since the last rotation event.
- `unauthorized_write_detected` (Boolean): Flag indicating if write actions occurred on read-only endpoints.

### 6. Event Auditing Database (`df_events`)
*Tracks platform events and approved access registry states.*
- `person_id` (String, Foreign Key): Linked HR identity key.
- `recent_role_changes` (Integer): Total group modifications in the past 7 days.
- `concurrent_access_10m` (Boolean): Multi-platform logons detected within a 10-minute window.
- `authorized_exception` (Boolean): Flag indicating if a temporary access exception is logged in the compliance registry.