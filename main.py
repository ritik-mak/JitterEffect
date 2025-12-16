#!/usr/bin/env python3
"""
Main entry point for the Effect-01 video rendering application.

This module serves as the main entry point and simply delegates to the cli module.
For command-line argument parsing and application logic, see cli.py.
For core rendering logic, see main_logic.py.
"""

from __future__ import annotations

# Import and run the CLI main function
from src.cli import main

if __name__ == "__main__":
    main()
