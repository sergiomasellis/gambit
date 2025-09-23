"""Textual TUI for the coding agent."""

import asyncio

from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Input, Markdown, Static
from rich.text import Text
from rich.markup import escape
from textual.containers import VerticalScroll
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
    #chat-view {
        dock: top;
    }
    Markdown {
        padding: 1;
    }
    """

    def compose(self) -> ComposeResult:
        yield Header()
        yield VerticalScroll(id="chat-view")
        yield Input(placeholder="Enter your query...", id="input")
        # yield Footer()

    def on_mount(self) -> None:
        # chat view will contain successive Markdown widgets
        self.chat_view = self.query_one("#chat-view")
        self.input_widget = self.query_one("#input", Input)
        # seed the chat view with a welcome message
        self.chat_view.mount(Markdown("# Coding Agent TUI\n\nCoding Agent TUI started. Type your query and press Enter."))
        try:
            self.agent = CodingAgent(logger=self.log_status_message)
            self.chat_view.mount(Markdown("**Agent initialized successfully.**"))
            # self.markdown_widget.update("Agent initialized successfully.")
        except Exception as e:
            self.chat_view.mount(Markdown(f"**Error initializing agent:** {e}"))
            # self.markdown_widget.update(f"Error initializing agent: {e}")

    def log_status_message(self, message: str) -> None:
        """Log a status message to the TUI."""
        # Ensure UI updates happen on the main thread since tools may call
        # this logger from background threads.
        # Escape the message to avoid user-supplied markup being interpreted
        # and render it with Rich markup so [dim] is applied as a style.
        safe_msg = Text.from_markup(f"[dim]{escape(message)}[/dim]")
        widget = Static(safe_msg)
        try:
            # mount a slim status line in the chat view from other threads
            self.call_from_thread(self.chat_view.mount, widget)
        except Exception:
            # Fallback: attempt direct mount
            try:
                self.chat_view.mount(widget)
            except Exception:
                pass

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle user input without blocking the UI.

        The agent.run call is potentially blocking. Run it in a thread so the
        Textual event loop remains responsive. Tools will call the logger
        provided to the agent which is now thread-safe via call_from_thread.
        """
        query = event.value
        if not query:
            return

        # Echo the user's query immediately in the chat view
        await self.chat_view.mount(Markdown(f"**> {query}**"))

        # Show a short-lived generating indicator so the user knows work is
        # in progress. Tool messages will also be displayed via the logger.
        await self.chat_view.mount(Markdown("*Generating...*"))

        # Run the agent in a thread to avoid blocking the UI.
        async def _run_agent() -> None:
            try:
                response = await asyncio.to_thread(self.agent.run, query)
                # Response handling happens on the main thread (we're back
                # in the event loop after awaiting to_thread) so it's safe to
                # mount the response as markdown in the chat view.
                await self.chat_view.mount(Markdown(response))
            except Exception as e:
                await self.chat_view.mount(Markdown(f"**Error running agent:** {e}"))
            finally:
                # Clear input so the user can type the next query.
                self.input_widget.value = ""

        # Fire-and-forget the background task; Textual will keep running.
        asyncio.create_task(_run_agent())