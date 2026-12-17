
import hashlib
import hmac
import ipaddress
import secrets
import socket

from urllib.parse import urlsplit


def generate_webhook_secret():
    """
    Generate a cryptographically secure random secret.
    """

    return secrets.token_urlsafe(32)


def validate_public_webhook_url(url):
    """
    Validate that a webhook URL uses HTTPS and points
    to a publicly routable IP address.
    """

    parsed = urlsplit(url)

    # Check HTTPS
    if parsed.scheme.lower() != "https":
        raise ValueError("Webhook URL must use HTTPS.")

    # Check hostname
    hostname = parsed.hostname

    if not hostname:
        raise ValueError("Webhook URL must contain a valid hostname.")

    # Reject embedded credentials
    if parsed.username or parsed.password:
        raise ValueError("Credentials are not allowed in webhook URLs.")

    # Reject localhost
    if hostname.lower() == "localhost" or hostname.lower().endswith(".local"):
        raise ValueError("Local webhook destinations are not allowed.")

    # Resolve hostname to IP addresses
    try:
        addresses = socket.getaddrinfo(
            hostname,
            None,
            type=socket.SOCK_STREAM
        )
    except socket.gaierror:
        raise ValueError("Webhook hostname could not be resolved.")

    # Reject private and reserved IP addresses
    for address in addresses:
        ip = ipaddress.ip_address(address[4][0])

        if not ip.is_global:
            raise ValueError(
                "Private or reserved IP addresses are not allowed."
            )

    return True


def generate_signature(secret, timestamp, body):
    """
    Generate an HMAC-SHA256 signature for a webhook request.

    The receiving application can independently calculate
    the signature and compare it with the received signature.
    """

    message = timestamp.encode("utf-8") + b"." + body

    signature = hmac.new(
        secret.encode("utf-8"),
        message,
        hashlib.sha256
    ).hexdigest()

    return f"sha256={signature}"


def verify_signature(secret, timestamp, body, received_signature):
    """
    Verify the HMAC-SHA256 signature.
    """

    expected_signature = generate_signature(
        secret,
        timestamp,
        body
    )

    return hmac.compare_digest(
        expected_signature,
        received_signature
    )
