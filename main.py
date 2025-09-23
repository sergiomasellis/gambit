def main(argv=None):
    """Small entrypoint. Use `tui` to run the Textual TUI, `uv` for FastAPI server."""
    import sys
    if argv is None:
        argv = sys.argv[1:]
    if len(argv) >= 1 and argv[0] == "tui":
        try:
            from gambit_coding_agent.tui import Gambit
            app = Gambit()
            app.run()
        except Exception as e:
            print(f"Error running TUI: {e}")
            return 1
        return 0
    elif len(argv) >= 1 and argv[0] == "uv":
        try:
            import uvicorn
        except Exception:
            print("uvicorn is not installed. Please install uvicorn to run the server.")
            return 2
        # run the ASGI app
        uvicorn.run("gambit_coding_agent.server:app", host="127.0.0.1", port=8000, reload=False)
        return 0
    elif len(argv) >= 1 and argv[0] == "headless":
        # Delegate to the CLI module so headless behavior is centralized.
        try:
            # Pass the rest of argv to the CLI
            from gambit_coding_agent import cli
            return cli.main(argv[1:])
        except Exception as e:
            print(f"Error running headless mode: {e}")
            return 1
    print("Usage: python main.py tui (for TUI) or python main.py uv (for server)")


if __name__ == "__main__":
    import sys
    raise SystemExit(main(sys.argv[1:]))
