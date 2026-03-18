import ipaddress
from urllib.parse import urlparse


class SSRFBlocked(Exception):
    pass


def _is_ip_literal(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def _is_private_ip(host: str) -> bool:
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return False

    return (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
    )


def validate_outbound_url(url: str, allowed_hosts: set[str]) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise SSRFBlocked("scheme_not_allowed")

    host = parsed.hostname
    if not host:
        raise SSRFBlocked("missing_host")

    if _is_ip_literal(host) and _is_private_ip(host):
        raise SSRFBlocked("private_ip_not_allowed")
    if host in {"localhost"}:
        raise SSRFBlocked("localhost_not_allowed")

    if host not in allowed_hosts:
        raise SSRFBlocked("host_not_allowlisted")

