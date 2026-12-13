"""Compatibility entrypoint for the packaged audit."""

import sys

from engineering_mcp_audit.audit import audit, main

__all__ = ["audit", "main"]

if __name__ == "__main__":
    sys.exit(main())
