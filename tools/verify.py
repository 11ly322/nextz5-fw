#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Read-only verification of a Nikon firmware container or a plaintext body.

Thin wrapper: the command is implemented in `z5fw_cli.verify`.
"""
import sys

from z5fw_cli import main

if __name__ == '__main__':
    raise SystemExit(main('verify', sys.argv[1:]))
