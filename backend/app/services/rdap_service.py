
import ipaddress

import httpx


RDAP_BASE_URL = "https://rdap.org/domain/"


def lookup_domain(domain: str) -> dict:
    # RDAP domain lookups are not applicable to IP addresses.
    try:
        ipaddress.ip_address(domain)
        return {
            "status": "skipped_ip",
            "message": "RDAP domain lookup is not applicable to IP addresses."
        }
    except ValueError:
        pass

    try:
        response = httpx.get(
            f"{RDAP_BASE_URL}{domain}",
            timeout=10.0,
            follow_redirects=True,
            headers={"Accept": "application/rdap+json"}
        )

        if response.status_code == 404:
            return {
                "status": "not_found",
                "message": "No RDAP registration record was found."
            }

        response.raise_for_status()
        data = response.json()

        events = {}
        for event in data.get("events", []):
            action = event.get("eventAction")
            date = event.get("eventDate")

            if action and date:
                events[action] = date

        nameservers = [
            item.get("ldhName")
            for item in data.get("nameservers", [])
            if item.get("ldhName")
        ]

        registrar = None

        for entity in data.get("entities", []):
            if "registrar" in entity.get("roles", []):
                registrar = entity.get("vcardArray")
                break

        return {
            "status": "found",
            "domain_name": data.get("ldhName"),
            "handle": data.get("handle"),
            "registrar": registrar,
            "registration_events": events,
            "nameservers": nameservers,
            "domain_status": data.get("status", [])
        }

    except httpx.TimeoutException:
        return {
            "status": "unavailable",
            "message": "RDAP request timed out."
        }

    except httpx.HTTPStatusError as exc:
        return {
            "status": "unavailable",
            "message": f"RDAP returned HTTP {exc.response.status_code}."
        }

    except (httpx.RequestError, ValueError):
        return {
            "status": "unavailable",
            "message": "Could not retrieve or parse RDAP information."
        }
