# 02 Credential expiry register

As of 20 Dec 2026. Days left are counted from that date.

| App | Credential | Ends | Days left | Action |
|---|---|---|---|---|
| ConnectSyncProvisioning_DC01 | Certificate | 3 Aug 2026 | expired about 139 days ago | Renew or remove |
| P3-Expiring-Test | Secret (P3-Expiring-v2) | 18 Jun 2027 | 180 | Rotated on 20 Dec 2026: new secret added, old secret deleted |
| iam-lab-automation | Certificate | 4 Mar 2027 | 74 | Set a reminder for Feb 2027 |
| FrappeHR-Uploader | Secret | 6 Mar 2027 | 76 | Rotate in Feb 2027 |
| sailpoint-lab-connector | Secret | 13 Jun 2027 | 175 | Remove with the registration |

Rule: every credential gets a rotation reminder at least 30 days before it ends. Credential values are never recorded here.
