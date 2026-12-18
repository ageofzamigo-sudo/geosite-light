#!/usr/bin/env python3
"""Build a compact geosite.dat.

Base: an existing geosite.dat (protobuf GeoSiteList), taken as-is.
Additions: categories.txt (one `name=url` per line, {TAG} = latest upstream
runetfreedom tag). Each addition is downloaded, parsed, and appended to the
base file as a new GeoSite entry.

Writes:
  geosite.dat            - merged protobuf GeoSiteList (v2ray/Xray/sing-box/mihomo)
  geosite.dat.sha256sum  - sha256 of the built file
  BUILD_TAG              - provenance (base + upstream tag)

Pure standard library, deterministic output.
"""
import hashlib
import io
import json
import subprocess
import sys
import time

BASE_DAT = "https://cdn.jsdelivr.net/gh/SpeedeMiner/Geosite-ru-light@release/geosite_RU.dat"
UPSTREAM = "https://api.github.com/repos/runetfreedom/russia-blocked-geosite/releases/latest"


def fetch(url: str, retries: int = 4, delay: int = 15) -> bytes:
    """Download a URL; retry on transient failures (rate limits, 5xx)."""
    for attempt in range(1, retries + 1):
        try:
            r = subprocess.run(
                ["curl", "-fsSL", "--max-time", "600", "--retry", "3", "--retry-delay", "10",
                 "--user-agent", "geosite-light-builder", url],
                capture_output=True, check=True,
            )
            return r.stdout
        except subprocess.CalledProcessError as e:
            if attempt == retries:
                raise
            print("fetch failed (attempt %d/%d, exit %d): %s" % (attempt, retries, e.returncode, url))
            time.sleep(delay * attempt)


def enc_varint(n: int) -> bytes:
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def field(wire: int, num: int, payload=b"") -> bytes:
    tag = enc_varint((num << 3) | wire)
    if wire == 2:
        return tag + enc_varint(len(payload)) + payload
    if wire == 0:
        return tag + enc_varint(payload)
    raise ValueError("wire %d" % wire)


# Domain.Type enum of v2ray routercommon
TYPE_MAP = {"keyword": 0, "plain": 0, "regex": 1, "regexp": 1, "domain": 2, "full": 3}


def parse_list(data: bytes):
    """Parse a domain list into (type, value) rules."""
    rules = []
    seen = set()
    text = data.decode("utf-8", "replace")
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith(("#", "//", "!")):
            continue
        t = 2  # default: root domain
        rest = line
        low = line.lower()
        for prefix in ("full:", "domain:", "keyword:", "regexp:", "regex:"):
            if low.startswith(prefix):
                t = TYPE_MAP[prefix[:-1]]
                rest = line[len(prefix):]
                break
        if " @" in rest:  # trailing attributes - not needed for plain lists
            rest = rest.split(" @", 1)[0]
        rest = rest.strip()
        if t != 1:
            rest = rest.lower()
        if not rest:
            continue
        key = (t, rest)
        if key in seen:
            continue
        seen.add(key)
        rules.append(key)
    return rules


def build_entry(name: str, rules) -> bytes:
    """Build one GeoSite entry (field 1 of GeoSiteList) as raw bytes."""
    gs = bytearray()
    gs += field(2, 1, name.encode())  # GeoSite.country_code
    for t, value in rules:
        d = bytearray()
        if t:
            d += field(0, 1, t)
        d += field(2, 2, value.encode())
        gs += field(2, 2, bytes(d))  # GeoSite.domain[]
    return field(2, 1, bytes(gs))    # GeoSiteList.entry


def main():
    # Resolve upstream tag (for {TAG} substitution in categories.txt)
    tag = json.loads(fetch(UPSTREAM))["tag_name"]
    print("upstream tag: %s" % tag)

    base = fetch(BASE_DAT)
    print("base: %d bytes <- %s" % (len(base), BASE_DAT))

    out = bytearray(base)
    total = 0
    for raw in open("categories.txt", encoding="utf-8"):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        name, url = line.split("=", 1)
        url = url.replace("{TAG}", tag)
        # Xray/Happ core uppercases the geosite: tag before lookup
        # (rule_parser.go: code = strings.ToUpper(code)), and all
        # categories in the base file are stored uppercase.
        name = name.strip().upper()
        print("fetch %s <- %s" % (name, url))
        rules = parse_list(fetch(url))
        entry = build_entry(name, rules)
        out += entry
        total += len(rules)
        print("%-24s %8d rules" % (name, len(rules)))

    data = bytes(out)
    sha = hashlib.sha256(data).hexdigest()
    with open("geosite.dat", "wb") as f:
        f.write(data)
    with open("geosite.dat.sha256sum", "w") as f:
        f.write("%s  geosite.dat\n" % sha)
    with open("BUILD_TAG", "w") as f:
        f.write("base=%s\nupstream_tag=%s\n" % (BASE_DAT, tag))
    print("geosite.dat: %d bytes (+%d added rules)" % (len(data), total))
    print("sha256: %s" % sha)


if __name__ == "__main__":
    sys.exit(main())
