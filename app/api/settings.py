"""Switches that are read from environment variables when the server starts."""
import os

# Deliberate defects for practice. The list is in docs/bugs/README.md.
PLANTED_BUGS = os.getenv("PLANTED_BUGS") == "1"

# Shows database tables in the browser. Never switch this on for a real system.
TESTER_TOOLS = os.getenv("TESTER_TOOLS") == "1"
