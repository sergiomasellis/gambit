@echo off
REM Lightweight cmd shim to run the gambit CLI from the project
REM Usage: gambit.cmd -m "message"
python -m gambit_coding_agent.cli %*
