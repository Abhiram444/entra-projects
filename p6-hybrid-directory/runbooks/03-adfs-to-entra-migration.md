# Runbook 3: Move an app from AD FS to Entra single sign-on

**Use when:** a SAML app signs users in through AD FS and should use Entra instead.
**Tested in:** P6, with the RSA test service provider `sptest.iamshowcase.com`.
**Scope:** the Entra app was built and a user signed in. The real cutover (switching the app's identity provider) was **not** done, because the test service provider accepts assertions from any identity provider.

## Steps

1. **Write down what the app expects from AD FS.** On the AD FS server, list the trust and its rules:
   `Get-AdfsRelyingPartyTrust` shows the trusts, including the **Identifier**, the **access control policy** and the **issuance rules**. Mine: Identifier `IAMShowcase`, policy "Permit everyone", rules `UPN` and `UPN to NameID` (`p6-17`, `p6-18`).
2. **Get the app's own values.** Take the entity ID and the Assertion Consumer Service URL from the app's metadata. Mine: `IAMShowcase` and `https://sptest.iamshowcase.com/acs`.
3. **Create the app in Entra.** Enterprise apps → New application → Create your own application → **Integrate any other application (Non-gallery)** (`p6-21`).
4. **Set SAML.** Single sign-on → SAML → Basic SAML Configuration: add the Identifier and the Reply URL (`p6-22`).
5. **Match the NameID.** AD FS sent the UPN as Name ID. Entra's default **Unique User Identifier** is `user.userprincipalname`, so nothing needed changing. In production, compare every claim the app uses.
6. **Assign users.** Users and groups → add the users or a group (`p6-23`).
7. **Test in a clean browser.** Open a new private window, go to `myapps.microsoft.com`, sign in as the assigned user and click the app tile. The app showed "Hello P6 User3" and a NameID equal to the user's UPN (`p6-24`).
8. **Cut over (not done here).** Change the app's identity provider settings to Entra's sign-in URL, issuer and signing certificate. Pilot with one group first. Keep the AD FS trust until the pilot is proven, then disable it.

## Mistakes I made and what they taught

| What happened | Lesson |
|---|---|
| Claim rule 2 (`UPN to NameID`) was missing after I built the trust, because I had not saved it. Both rules show in `p6-18` after I saved | Save each rule, then read the rule list back |
| `samltest.id` was unreachable, so the test could not start | Keep a second test service provider ready |
| After I signed in to My Apps as P6 User3, the test app still showed the admin account | The app keeps its own session. This most likely came from an earlier admin test. A new private window fixed it. Always test in a clean window |
| An admin session reached the app while only P6 User3 was assigned | I did not check **Assignment required**. Set it to Yes, then test with an unassigned user (P5 tested this denial for a different app) |

## Certificates

AD FS had one token-signing certificate, Primary, valid to 25 Dec 2027 (`p6-19`). Entra's SAML signing certificate for this app showed an expiry of 25 Dec 2029 (`p6-22`). Whoever owns the app must update the new certificate in the app **before** the old one expires.
