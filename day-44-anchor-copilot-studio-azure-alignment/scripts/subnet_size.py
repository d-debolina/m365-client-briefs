"""Smallest delegated subnet (CIDR) for a Power Platform enterprise policy.

Rule of thumb from Microsoft Learn ("Estimating subnet size for Power Platform environments", checked 5 Dec 2026):
production environments ~25-30 IPs each, non-production 6-10 IPs each, plus 5 IPs Azure reserves per subnet.
The subnet can't be resized after delegation without Microsoft Support, so this adds headroom.
"""
import math, sys

PROD_IPS, NONPROD_IPS, RESERVED = 30, 10, 5


def needed_ips(prod: int, nonprod: int, growth: float = 0.5) -> int:
    base = prod * PROD_IPS + nonprod * NONPROD_IPS
    return math.ceil(base * (1 + growth)) + RESERVED


def cidr_for(ips: int) -> int:
    """Smallest prefix length whose block holds `ips` addresses (Azure minimum is /29)."""
    prefix = 32 - math.ceil(math.log2(max(ips, 8)))
    return min(prefix, 29)


if __name__ == "__main__":
    prod = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    nonprod = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    for label, p, n in (("prod policy", prod, 0), ("non-prod policy", 0, nonprod)):
        ips = needed_ips(p, n)
        print(f"{label}: {p} prod + {n} non-prod -> {ips} IPs incl. 50% growth and 5 reserved -> /{cidr_for(ips)}")
