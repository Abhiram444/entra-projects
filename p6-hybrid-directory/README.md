# P6: Hybrid Directory: LDAPS, Entra Connect and ADFS (Microsoft Entra)

Run the pieces that most companies still have next to Entra: **LDAPS** on a domain controller, **Entra Connect** sync from Active Directory, and an **ADFS** app that is then moved to **Entra single sign-on**.

> **Status: planned. Not started (scheduled for 27 to 30 Dec 2026).** This README is filled in as each stage is done. Everything will be marked **tested** (I did it and have a screenshot) or **proposed for production** (not tested).

Environment: dedicated test tenant `iam-lab` and the Windows Server VM from P5.

---

## 1. The problem

Most companies are hybrid: users and apps live in Active Directory and in Entra at the same time. Hybrid failures are about certificates, sync and federation, and they stop sign-ins for everyone.

| Risk | What this project will do about it |
|---|---|
| Apps read the directory over plain LDAP | **LDAPS** with a certificate on the domain controller |
| Wrong name or untrusted root breaks LDAPS | **Break-it drill**: name mismatch and untrusted root, then fix |
| Sync errors leave users out of Entra | **Entra Connect** sync of a test OU and a sync error drill |
| Unclear sign-in method choice | Compare **password hash sync, pass-through authentication and federation** |
| ADFS signing certificate expires and sign-in stops | **Certificate expiry drill** and recovery |
| Apps stuck on ADFS | Move one ADFS app to **Entra single sign-on** |

## 2. Key terms

| Term | Meaning |
|---|---|
| **LDAPS** | LDAP over TLS. The directory proves its identity with a certificate |
| **AD CS** | Active Directory Certificate Services, the lab certificate authority |
| **Entra Connect** | The agent that syncs users and groups from Active Directory to Entra |
| **Password hash sync** | A hash of the password hash is synced to Entra, which checks sign-ins itself |
| **Pass-through authentication** | Entra passes the sign-in check to an on-premises agent |
| **ADFS** | Active Directory Federation Services: a federation server that issues SAML tokens to apps |
| **Relying party trust** | The ADFS record of an app that it issues tokens to |

## 3. Architecture (planned, not yet built)

```mermaid
flowchart LR
  A["1. Lab CA and<br/>domain controller<br/>certificate"] --> B["2. LDAPS test<br/>and break-it drill"]
  B --> C["3. Entra Connect<br/>sync of a test OU"]
  C --> D["4. ADFS trust for<br/>a test SAML app"]
  D --> E["5. Signing certificate<br/>expiry drill"]
  E --> F["6. Move the app<br/>to Entra SSO"]
  F --> G["7. Runbooks"]

  classDef planned fill:#f3f6fb,stroke:#8a8886,stroke-dasharray:4 3,color:#3b4a5c;
  class A,B,C,D,E,F,G planned;
```

Dashed boxes are **planned**. They turn solid green here when tested.

## 4. Plan and progress

| Part | What | Status | Evidence |
|---|---|---|---|
| 1 | Lab CA, domain controller certificate, LDAPS test, name mismatch and untrusted root drill | Not started | |
| 2 | Entra Connect sync of a test OU, sync error drill, compare sign-in methods | Not started | |
| 3 | ADFS trust for a test SAML app, signing certificate expiry drill and recovery | Not started | |
| 4 | Move the ADFS app to Entra SSO; three runbooks (LDAPS, Entra Connect sync, ADFS migration) | Not started | |

## 5. What was tested

Nothing yet.

## 6. Needs licensing

Entra Connect and ADFS need no extra Entra licence. Features that use sync, such as hybrid sign-in options, depend on the tenant's licence. To be confirmed during the build.

## 7. Proposed for production (not tested)

To be written after the build.

## 8. Evidence

See `evidence/`. Screenshots are redacted: no tenant IDs, IP addresses, emails or tokens.
