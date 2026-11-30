#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Decrypt a Nikon firmware container into a plaintext image (header + body).

Thin wrapper: the command is implemented in `z5fw_cli.decrypt`.
"""
import sys

from z5fw_cli import main

if __name__ == '__main__':
    raise SystemExit(main('decrypt', sys.argv[1:]))
