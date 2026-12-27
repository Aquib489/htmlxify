#!/usr/bin/env python3
"""
Compatibility shim - the real CLI lives in htmlxify/cli.py
Usage: htmlxify input.htmlxify [output-dir]
"""

from htmlxify.cli import main

if __name__ == '__main__':
    main()
