"""Textual TUI for the coding agent."""

from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Input, Log
from textual.containers import Vertical
from .agent import CodingAgent


class CodingAgentApp(App):
    """TUI for interacting with the coding agent."""

    CSS = """
    Screen {
        layout: vertical;
    }
    #input {
        dock: bottom;
        height: 3;
    }
    #log {
        dock: bottom;
    }
    """

    def compose(self) -> ComposeResult:
        yield Header()
        yield Vertical(
            Log(id="log"),
            Input(placeholder="Enter your query...", id="input")
        )
        yield Footer()

    def on_mount(self) -> None:
        self.log_widget = self.query_one("#log", Log)
        self.input_widget = self.query_one("#input", Input)
        self.log_widget.write_line("Coding Agent TUI started. Type your query and press Enter.")
        try:
            self.agent = CodingAgent(logger=self.log_status_message)
            self.log_widget.write_line("Agent initialized successfully.")
        except Exception as e:
            self.log_widget.write_line(f"Error initializing agent: {e}")

    def log_status_message(self, message: str) -> None:
        """Log a status message to the TUI."""
        self.log_widget.write_line(f"[dim]{message}[/dim]")

    def on_input_submitted(self, event: Input.Submitted) -> None:
        query = event.value
        if query:
            self.log_widget.write_line(f"> {query}")
            response = self.agent.run(query)
            self.log_widget.write_line(response)
            self.input_widget.value = ""