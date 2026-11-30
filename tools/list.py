#!/usr/bin/env python3
"""Prints the apps as a GitHub Actions output line, for CI's matrix."""
import json
import os

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
print("apps=" + json.dumps(sorted(os.listdir(os.path.join(root, "apps")))))
