# Which road to the hosted servers?

The servers sit on a private network at a hosting provider (fictional range `10.20.0.0/24`).
Every Intune-managed device must reach them. Three Microsoft-friendly options, checked on Microsoft Learn on 22 Dec 2026:

| | A. Microsoft Tunnel + IKEv2 (built here) | B. Microsoft Entra Private Access | C. Third-party VPN (WireGuard, IPsec appliance) |
|---|---|---|---|
| Platforms | Tunnel: iOS/iPadOS, Android Enterprise (not dedicated). IKEv2 profiles for macOS and Windows | Global Secure Access client for Windows, macOS, iOS, Android | Depends on vendor app |
| Server side | Tunnel Gateway in Docker on an Ubuntu 22.04/24.04 VM (TCP+UDP 443 in) + strongSwan for IKEv2 | Private network connector on a **Windows Server** VM, outbound only | Vendor appliance or VM |
| Extra licence | None beyond Intune Plan 1 (Tunnel). IKEv2 needs a certificate source (own CA or Intune Cloud PKI add-on) | Entra Private Access (or Entra Suite) per user | Vendor licence |
| Conditional Access on the network path | Tunnel uses Entra sign-in; device compliance enforced at M365 sign-in | Native: CA on private apps, per-app segmentation | Only if the vendor integrates with Entra |
| Watch out | Tunnel and Global Secure Access can't run on the same device. iOS per-app VPN isn't supported for IKEv2 | Needs a Windows Server licence at the host; iOS client comes via the Defender app; not on userless iPads | Key distribution, another admin console |

**Recommendation for a small mixed fleet:** start with A (no extra per-user licence, Linux VM fits a Linux hosting
provider). Re-evaluate B when the company wants per-app segmentation or drops the IKEv2 server.
