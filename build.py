#!/usr/bin/env python3
"""Build a compact geosite.dat from category list files.

Reads categories.txt (one `name=url` per line, {TAG} = latest upstream
runetfreedom tag), downloads the lists, and writes:
  geosite.dat            - protobuf GeoSiteList (v2ray/Xray/sing-box/mihomo format)
  geosite.dat.sha256sum  - sha256 of the built file
  BUILD_TAG              - upstream tag the lists were taken from

Pure standard library, deterministic output.
"""
import hashlib
import io
import json
import subprocess
import sys

UPSTREAM = "https://api.github.com/repos/runetfreedom/russia-blocked-geosite/releases/latest"


def fetch(url: str) -> bytes:
    r = subprocess.run(
        ["curl", "-fsSL", "--max-time", "600", "--user-agent", "geosite-light-builder", url],
        capture_output=True, check=True,
    )
    return r.stdout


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


def build_dat(categories) -> bytes:
    buf = bytearray()
    total = 0
    for name, rules in categories:
        gs = bytearray()
        gs += field(2, 1, name.encode())  # GeoSite.country_code
        for t, value in rules:
            d = bytearray()
            if t:
                d += field(0, 1, t)
            d += field(2, 2, value.encode())
            gs += field(2, 2, bytes(d))  # GeoSite.domain[]
        buf += field(2, 1, bytes(gs))    # GeoSiteList.entry
        total += len(rules)
        print("%-24s %8d rules" % (name, len(rules)))
    print("total: %d categories, %d rules" % (len(categories), total))
    return bytes(buf)


def main():
    tag = json.loads(fetch(UPSTREAM))["tag_name"]
    print("upstream tag: %s" % tag)

    cats = []
    for raw in open("categories.txt", encoding="utf-8"):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        name, url = line.split("=", 1)
        url = url.replace("{TAG}", tag)
        print("fetch %s <- %s" % (name, url))
        data = fetch(url)
        cats.append((name.strip(), parse_list(io.BytesIO(data).read())))

    out = build_dat(cats)
    sha = hashlib.sha256(out).hexdigest()
    with open("geosite.dat", "wb") as f:
        f.write(out)
    with open("geosite.dat.sha256sum", "w") as f:
        f.write("%s  geosite.dat\n" % sha)
    with open("BUILD_TAG", "w") as f:
        f.write(tag + "\n")
    print("geosite.dat: %d bytes" % len(out))
    print("sha256: %s" % sha)


if __name__ == "__main__":
    sys.exit(main())
