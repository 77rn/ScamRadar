
import ipaddress
import re
from urllib.parse import urlsplit, urlunsplit


class URLValidationError(ValueError):
    pass


def normalize_url(url: str) -> tuple[str, str]:
    if not url or url != url.strip():
        raise URLValidationError("URL cannot be empty or contain surrounding spaces.")

    if any(ord(char) < 32 or ord(char) == 127 for char in url):
        raise URLValidationError("URL contains invalid control characters.")

    try:
        parsed = urlsplit(url)

        if parsed.scheme.lower() not in ("http", "https"):
            raise URLValidationError("Only HTTP and HTTPS URLs are supported.")

        if not parsed.netloc or not parsed.hostname:
            raise URLValidationError("Invalid URL: hostname is missing.")

        if parsed.username is not None or parsed.password is not None:
            raise URLValidationError("URLs containing credentials are not allowed.")

        hostname = parsed.hostname.rstrip(".").lower()

        # Validate IP addresses and reject non-public addresses.
        try:
            ip = ipaddress.ip_address(hostname)
        except ValueError:
            ip = None

        if ip is not None:
            if not ip.is_global:
                raise URLValidationError(
                    "Private or non-public IP addresses are not allowed."
                )
            domain = hostname
        else:
            try:
                domain = hostname.encode("idna").decode("ascii")
            except UnicodeError:
                raise URLValidationError("Invalid domain name.")

            if len(domain) > 253:
                raise URLValidationError("Domain name is too long.")

            labels = domain.split(".")

            if len(labels) < 2 or any(
                not re.fullmatch(
                    r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?",
                    label
                )
                for label in labels
            ):
                raise URLValidationError("Invalid domain name.")

        port = parsed.port

        if port is not None and not (1 <= port <= 65535):
            raise URLValidationError("Invalid port.")

        # Rebuild the URL using the normalized hostname.
        display_host = f"[{domain}]" if ":" in domain else domain
        netloc = display_host

        if port is not None and not (
            (parsed.scheme.lower() == "http" and port == 80)
            or (parsed.scheme.lower() == "https" and port == 443)
        ):
            netloc += f":{port}"

        normalized = urlunsplit((
            parsed.scheme.lower(),
            netloc,
            parsed.path or "/",
            parsed.query,
            ""  # Fragments are not sent to the server.
        ))

        return normalized, domain

    except URLValidationError:
        raise
    except ValueError:
        raise URLValidationError("Invalid URL format.")
