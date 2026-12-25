# Runbook 1: LDAPS will not connect (Error 81)

**Use when:** an app or `ldp.exe` cannot connect to a domain controller on port 636.
**Tested in:** P6, on `iamlab-dc01` with a certificate from the lab CA `IAMLAB-Root-CA`.

## What I saw

| | |
|---|---|
| Healthy | `ldp.exe` connected to `iamlab-dc01.iamlab.local` on port 636 with SSL. It reported "Host supports SSL, SSL cipher strength = 256 bits" and "Established connection", then returned the RootDSE (`p6-02`) |
| Broken | `ldp.exe` showed **Error 81**. In the drill, a wrong server name and an untrusted root CA both gave the same error. Only the untrusted-root case has a screenshot |
| What told them apart | A **Schannel event 36882** in the System log of the machine running `ldp.exe`: "certificate received from the remote server was issued by an untrusted certificate authority" (`p6-03`) |

## Steps

1. **Check the name you connect with.** Use the exact name in the certificate, here the DC's full name `iamlab-dc01.iamlab.local`. An IP address or a short name will not match.
2. **Check the port answers.** `Test-NetConnection iamlab-dc01.iamlab.local -Port 636` tests only that the port is open. It says nothing about the certificate.
3. **Read the client's System log.** Event Viewer → Windows Logs → System, filter source **Schannel**. Event **36882** means the client does not trust the CA that issued the DC's certificate. No 36882 points to the name or the port instead (this reading comes from my drill and is not proven in general).
4. **Check the certificate on the DC.** In the CA console, Issued Certificates should list a certificate from the **Domain Controller** template (`p6-01`). Its expiry date matters (mine expires 25 Dec 2027).
5. **Fix.**
   - Untrusted root: import the CA's root certificate into **Trusted Root Certification Authorities** on the **client**, or distribute it by Group Policy. Do not change the DC.
   - Wrong name: connect with the name in the certificate, or reissue the certificate with the right name.
6. **Verify.** `ldp.exe` connects on 636 with SSL and returns the RootDSE.

## Prevent

- Enable certificate autoenrollment for domain controllers and watch the certificate expiry date.
- Distribute the CA root to every client that uses LDAPS.
