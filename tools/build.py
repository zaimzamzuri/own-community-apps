#!/usr/bin/env python3
"""Checks every app in apps/ and writes site/index.json, the catalogue that
Project OWN (Open Web Node) reads. Standard library only.

Each app is a folder: apps/NAME/app.json (what it is) and compose.yaml (how
it runs). This catches the common mistakes early; Project OWN checks every
template again on the server, with Docker's own reading of the file, before
anything runs.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = re.compile(r"^[a-z0-9][a-z0-9-]{0,40}$")
FIELDS = {"title", "description", "category", "homepage", "service", "port", "memoryMb", "diskMb", "after", "folders"}
FORBIDDEN = [r"^\s*privileged:", r"^\s*network_mode:", r"^\s*cap_add:", r"^\s*devices:", r"^\s*pid:", r"^\s*ipc:",
             r"^\s*build:", r"docker\.sock", r"^\s*-?\s*\"?/[^\s:\"]*:/", r"\[\"?/[^\"\]:]*:", r"^\s*ports:", r"^\s*userns_mode:",
             r"^\s*security_opt:", r"^\s*sysctls:", r"^\s*cgroup_parent:"]
PINNED = re.compile(r"^\s*image:\s*\S+:(?!latest\b)\S+\s*$", re.M)

errors, apps = [], []
for name in sorted(os.listdir(os.path.join(ROOT, "apps"))):
    d = os.path.join(ROOT, "apps", name)
    def bad(msg):
        errors.append("%s: %s" % (name, msg))
    if not NAME.match(name):
        bad("the folder name must be lowercase letters, digits and -")
        continue
    try:
        meta = json.load(open(os.path.join(d, "app.json"), encoding="utf-8"))
        compose = open(os.path.join(d, "compose.yaml"), encoding="utf-8").read()
    except (OSError, ValueError) as e:
        bad("app.json and compose.yaml: %s" % e)
        continue
    for k in meta:
        if k not in FIELDS:
            bad("unknown field %s in app.json" % k)
    for k in ("title", "description", "service", "port"):
        if k not in meta:
            bad("app.json needs %s" % k)
    if not (1 <= int(meta.get("port", 0)) <= 65535):
        bad("port must be the web port inside the container")
    if meta.get("homepage") and not str(meta["homepage"]).startswith("https://"):
        bad("homepage must be https://")
    if len(meta.get("description", "")) > 400 or len(meta.get("after", "")) > 400:
        bad("description and after are 400 characters at most")
    if not re.search(r"^  %s:\s*$" % re.escape(meta.get("service", "")), compose, re.M):
        bad("compose.yaml has no service %r" % meta.get("service"))
    for line in compose.splitlines():
        for pat in FORBIDDEN:
            if re.search(pat, line):
                bad("compose.yaml: %r isn't allowed (see the README)" % line.strip())
    images = re.findall(r"^\s*image:", compose, re.M)
    if not images or len(PINNED.findall(compose)) != len(images):
        bad("every image must be pinned to a version, not latest")
    meta["name"] = name
    meta["compose"] = compose
    apps.append(meta)

if errors:
    print("\n".join(errors))
    sys.exit(1)
os.makedirs(os.path.join(ROOT, "site"), exist_ok=True)
with open(os.path.join(ROOT, "site", "index.json"), "w", encoding="utf-8") as f:
    json.dump({"apps": apps}, f, indent=1, ensure_ascii=False)
print("%d apps" % len(apps))
