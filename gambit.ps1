# Lightweight PowerShell shim to run the gambit CLI from the project
# Usage: .\gambit.ps1 -m "message"  OR  .\gambit.ps1 --message "message"
# This script forwards all args to `python -m gambit_coding_agent.cli` using
# the active Python interpreter.

python -m gambit_coding_agent.cli @args
