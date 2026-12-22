# Intune profile audit

10 profiles checked, 7 need work before any enforcement.

- **macOS - Compliance baseline** (Compliance, macOS): `unassigned` - Created but never assigned
- **Android - Compliance** (Compliance, Android Enterprise): `incomplete` - No minimum OS version, no encryption rule
- **macOS - FileVault** (Endpoint security, macOS): `error` - 2 devices report 'Error': escrow key not set
- **Apple - Enterprise SSO plug-in** (Configuration, iOS/iPadOS + macOS): `missing` - Needed for device-based Conditional Access in Safari and non-MSAL apps
- **Old - iOS restrictions (2023)** (Configuration, iOS/iPadOS): `conflict` - Passcode length 4 conflicts with compliance baseline (6)
- **Defender - iOS app** (App, iOS/iPadOS): `missing` - Microsoft Tunnel client ships in the Defender app
- **Defender - Android app** (App, Android Enterprise): `missing` - Microsoft Tunnel client ships in the Defender app
