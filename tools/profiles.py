"""Shared lexical profiles; no network or clock dependence."""
import ipaddress
import re
from datetime import datetime
from fractions import Fraction

ID = re.compile(r"[A-Za-z0-9_-]{1,64}")
UUID = re.compile(r"[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[1-8][0-9A-Fa-f]{3}-[89ABab][0-9A-Fa-f]{3}-[0-9A-Fa-f]{12}")
NAMESPACE = re.compile(r"[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)+")
ICON = re.compile(r"[A-Za-z0-9_-]{1,100}")
WHITESPACE = "\u0009\u000a\u000b\u000c\u000d\u0020\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"
TIMESTAMP = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T(?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](?:\.[0-9]{1,3})?(?:Z|[+-](?:0[0-9]|1[0-3]):[0-5][0-9]|[+-]14:00)")
GRANDFATHERED = frozenset(("art-lojban cel-gaulish en-gb-oed i-ami i-bnn i-default "
    "i-enochian i-hak i-klingon i-lux i-mingo i-navajo i-pwn i-tao i-tay i-tsu "
    "no-bok no-nyn sgn-be-fr sgn-be-nl sgn-ch-de zh-guoyu zh-hakka zh-min zh-min-nan "
    "zh-xiang").split())
LANGUAGE = re.compile(
    r"(?:[A-Za-z]{2,3}(?:-[A-Za-z]{3}){0,3}|[A-Za-z]{4}|[A-Za-z]{5,8})"
    r"(?:-[A-Za-z]{4})?(?:-(?:[A-Za-z]{2}|[0-9]{3}))?"
    r"(?:-(?:[A-Za-z0-9]{5,8}|[0-9][A-Za-z0-9]{3}))*"
    r"(?:-[0-9A-WY-Za-wy-z](?:-[A-Za-z0-9]{2,8})+)*"
    r"(?:-x(?:-[A-Za-z0-9]{1,8})+)?"
)
URL = re.compile(r"(?i:https?)://([^/?#]+)([^?#]*)(?:\?([^#]*))?(?:#(.*))?")
PCHAR = r"[A-Za-z0-9._~!$&'()*+,;=:@%/-]*"
QUERY = r"[A-Za-z0-9._~!$&'()*+,;=:@%/?-]*"
DNS = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?")

def matches(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None

def nonblank(value):
    return isinstance(value, str) and bool(value.strip(WHITESPACE))

def timestamp(value):
    """Return exact UTC seconds without overflowing year 1/9999 at large offsets."""
    if not matches(TIMESTAMP, value) or value.endswith("-00:00"):
        raise ValueError("Invalid timestamp")
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    offset = int(dt.utcoffset().total_seconds())
    return (Fraction((dt.toordinal() - 1) * 86400 + dt.hour * 3600
                     + dt.minute * 60 + dt.second - offset)
            + Fraction(dt.microsecond, 1_000_000))

def timestamp_valid(value):
    try:
        timestamp(value)
        return True
    except (ValueError, TypeError, OverflowError):
        return False

def language_valid(value):
    if not isinstance(value, str) or not 1 <= len(value) <= 100:
        return False
    lower = value.lower()
    if lower in GRANDFATHERED:
        return True
    if re.fullmatch(r"x(?:-[a-z0-9]{1,8})+", lower):
        return True
    if not LANGUAGE.fullmatch(value):
        return False
    # Locate variants/extensions after language/extlang/script/region.
    pieces = lower.split("-")
    i = 1
    if len(pieces[0]) in (2, 3):
        count = 0
        while i < len(pieces) and len(pieces[i]) == 3 and pieces[i].isalpha() and count < 3:
            i += 1
            count += 1
    if i < len(pieces) and len(pieces[i]) == 4 and pieces[i].isalpha():
        i += 1
    if i < len(pieces) and ((len(pieces[i]) == 2 and pieces[i].isalpha())
                           or (len(pieces[i]) == 3 and pieces[i].isdigit())):
        i += 1
    variants = set()
    while i < len(pieces) and len(pieces[i]) >= 4:
        if pieces[i] in variants:
            return False
        variants.add(pieces[i])
        i += 1
    singletons = set()
    while i < len(pieces):
        singleton = pieces[i]
        if singleton == "x":
            break
        if singleton in singletons:
            return False
        singletons.add(singleton)
        i += 1
        while i < len(pieces) and len(pieces[i]) > 1:
            i += 1
    return True

def url_valid(value):
    if not isinstance(value, str) or not 1 <= len(value) <= 2048:
        return False
    if any(ord(c) < 33 or ord(c) > 126 for c in value) or "\\" in value:
        return False
    if re.search(r"%(?![0-9A-Fa-f]{2})", value):
        return False
    match = URL.fullmatch(value)
    if not match:
        return False
    authority, path, query, fragment = match.groups()
    if "@" in authority:
        return False
    if not re.fullmatch(PCHAR, path):
        return False
    if any(x is not None and not re.fullmatch(QUERY, x) for x in (query, fragment)):
        return False
    port = None
    if authority.startswith("["):
        close = authority.find("]")
        if close < 0:
            return False
        host = authority[1:close]
        if "%" in host:
            return False
        try:
            ipaddress.IPv6Address(host)
        except ValueError:
            return False
        rest = authority[close + 1:]
        if rest:
            if not rest.startswith(":"):
                return False
            port = rest[1:]
    else:
        if authority.count(":") > 1:
            return False
        host, sep, tail = authority.partition(":")
        port = tail if sep else None
        host = host.removesuffix(".")
        if not host or len(host) > 253:
            return False
        if re.fullmatch(r"[0-9.]+", host) and "." in host:
            try:
                ipaddress.IPv4Address(host)
            except ValueError:
                return False
        elif any(not DNS.fullmatch(label) for label in host.split(".")):
            return False
    if port is not None:
        if not re.fullmatch(r"[0-9]+", port) or len(port.lstrip("0")) > 5:
            return False
        if not 1 <= int(port.lstrip("0") or "0") <= 65535:
            return False
    return True
