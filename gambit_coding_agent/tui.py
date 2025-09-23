"""Textual TUI for the coding agent."""

import asyncio
import os
from .slash_commands import get as get_slash_command

from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Input, Markdown, Static
try:
    # Suggester API changed across textual versions. Prefer the newer
    # SuggestFromList helper which accepts a simple iterable of strings.
    from textual.suggester import Suggester, SuggestFromList
except Exception:
    Suggester = None  # type: ignore
    SuggestFromList = None  # type: ignore
from rich.text import Text
from rich.markup import escape
from textual.containers import VerticalScroll
from .agent import CodingAgent
from .slash_commands import list_commands as list_slash_commands
from .slash_commands import EXIT_SENTINEL


class Gambit(App):
    """TUI for interacting with the coding agent."""

    CSS = """
    Screen {
        layout: vertical;
    }
    #chat-view {
        height: 1fr;
    }
    #input {
        /* Keep the input a fixed small height; do not dock so Footer
           remains below it when using vertical layout. */
        height: 3;
        /* small gap below the input so Footer isn't flush against it */
        margin-bottom: 1;
    }
    Markdown {
        padding: 1;
    }
    """
    # Intro text style can be overridden with the GAMBIT_INTRO_COLOR env var
    INTRO_STYLE = os.environ.get("GAMBIT_INTRO_COLOR", "bold pink")

    def compose(self) -> ComposeResult:
        yield Header()
        yield VerticalScroll(id="chat-view")
        yield Input(placeholder="Enter your query...", id="input")
        yield Footer()

    def on_mount(self) -> None:
        # chat view will contain successive Markdown widgets
        self.chat_view = self.query_one("#chat-view")
        self.input_widget = self.query_one("#input", Input)
        # footer widget where we'll show short status messages (lookup defensively)
        try:
            self.footer_widget = self.query_one(Footer)
        except Exception:
            self.footer_widget = None
        # seed the chat view with a welcome message (ASCII art box + banner)
        ascii_art = r"""
    ╭──────────────────────────╮
    │ ❖ Welcome to Gambit      │
    ╰──────────────────────────╯

     $$$$$$\                          $$\       $$\   $$\     
    $$  __$$\                         $$ |      \__|  $$ |    
    $$ /  \__| $$$$$$\  $$$$$$\$$$$\  $$$$$$$\  $$\ $$$$$$\   
    $$ |$$$$\  \____$$\ $$  _$$  _$$\ $$  __$$\ $$ |\_$$  _|  
    $$ |\_$$ | $$$$$$$ |$$ / $$ / $$ |$$ |  $$ |$$ |  $$ |    
    $$ |  $$ |$$  __$$ |$$ | $$ | $$ |$$ |  $$ |$$ |  $$ |$$\ 
    \$$$$$$  |\$$$$$$$ |$$ | $$ | $$ |$$$$$$$  |$$ |  \$$$$ |
    \______/  \_______|\__| \__| \__|\_______/ \__|   \____/ 
                                                          
                                                          
"""
        # Use a Rich Text renderable with a style so the whole block gets colored.
        styled = Text(ascii_art, style=self.INTRO_STYLE)
        # Mount the welcome banner using the helper so we scroll to the bottom.
        try:
            self._thread_mount(Static(styled))
        except Exception:
            # Fallback to direct mount if helper fails.
            try:
                self.chat_view.mount(Static(styled))
            except Exception:
                pass
        # Initialize the agent and report a short status in the Footer if available.
        try:
            self.agent = CodingAgent(logger=self.log_status_message)
        except Exception as e:
            # Initialization failed: show error in the chat view and footer if possible.
            try:
                self._thread_mount(Markdown(f"**Error initializing agent:** {e}"))
            except Exception:
                try:
                    self.chat_view.mount(Markdown(f"**Error initializing agent:** {e}"))
                except Exception:
                    pass
            try:
                if self.footer_widget is not None:
                    self.footer_status = Static(Text(f"Error initializing agent: {e}", style="bold red"), id="footer-status")
                    self.footer_widget.mount(self.footer_status)
            except Exception:
                # If footer updates fail, ignore silently.
                self.footer_status = None
        else:
            # Success: show a concise message in the footer (don't add to chat view)
            try:
                if self.footer_widget is not None:
                    self.footer_status = Static(Text("Agent initialized successfully.", style="bold"), id="footer-status")
                    self.footer_widget.mount(self.footer_status)
            except Exception:
                # If mounting or updating the footer isn't supported, don't mount to chat view.
                self.footer_status = None

        # Attach a Suggester to the input if available. Suggestions include
        # known slash commands and files in the current directory.
        try:
            # If the newer SuggestFromList helper is available, use it to
            # provide a simple list of string completions (slash commands
            # like "/init" and files in the cwd). This works with
            # Textual versions where Suggester is an abstract base class.
            if SuggestFromList is not None:
                items: list[str] = []
                for name in list_slash_commands():
                    items.append(f"/{name}")

                try:
                    for fname in sorted(os.listdir(os.getcwd())):
                        items.append(fname)
                except Exception:
                    pass

                suggester = SuggestFromList(items, case_sensitive=False)
                try:
                    # Preferred: set the suggester attribute directly.
                    self.input_widget.suggester = suggester
                except Exception:
                    # Older Textual versions may expose a different setter.
                    try:
                        self.input_widget.set_suggester(suggester)  # type: ignore
                    except Exception:
                        pass
        except Exception:
            # Don't let suggester setup break the app.
            pass

        # Try to focus the input so the user can start typing immediately.
        try:
            # Preferred API: App.set_focus
            self.set_focus(self.input_widget)
        except Exception:
            try:
                # If Input.focus is a coroutine, schedule it.
                maybe = self.input_widget.focus()
                if asyncio.iscoroutine(maybe):
                    asyncio.create_task(maybe)
            except Exception:
                # Best-effort only; ignore focus failures.
                pass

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
            self.call_from_thread(self._thread_mount, widget)
        except Exception:
            # Fallback: attempt direct mount and scroll
            try:
                maybe = self.chat_view.mount(widget)
                # If mount returned a coroutine, schedule it
                if asyncio.iscoroutine(maybe):
                    asyncio.create_task(maybe)
                # best-effort scroll
                try:
                    self.chat_view.scroll_end(animate=False)
                except Exception:
                    try:
                        self.chat_view.scroll_end()
                    except Exception:
                        pass
            except Exception:
                pass

    def _thread_mount(self, widget) -> None:
        """Mount a widget from a background thread and attempt to scroll to bottom.

        This is safe to call via call_from_thread.
        """
        try:
            mount_result = self.chat_view.mount(widget)
            # If mount returns a coroutine (newer Textual), run it on the loop.
            if asyncio.iscoroutine(mount_result):
                asyncio.get_event_loop().create_task(mount_result)
        except Exception:
            return
        # best-effort scroll variants
        try:
            self.chat_view.scroll_end(animate=False)
        except Exception:
            try:
                self.chat_view.scroll_end()
            except Exception:
                try:
                    self.chat_view.scroll_to_end()
                except Exception:
                    try:
                        self.chat_view.scroll_y = 1.0
                    except Exception:
                        pass

    async def _mount_and_scroll(self, widget) -> None:
        """Async-safe mount helper that awaits mount when supported and scrolls to bottom."""
        try:
            maybe = self.chat_view.mount(widget)
            if asyncio.iscoroutine(maybe):
                await maybe
        except Exception:
            return
        # best-effort scroll
        try:
            self.chat_view.scroll_end(animate=False)
        except Exception:
            try:
                self.chat_view.scroll_end()
            except Exception:
                try:
                    self.chat_view.scroll_to_end()
                except Exception:
                    try:
                        self.chat_view.scroll_y = 1.0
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
        # Support a small set of special slash-commands; /init runs the
        # bundled prompt against the current working directory and writes
        # the agent's output to AGENTS.md in the cwd.
        # Slash commands start with a leading '/'. They are looked up in the
        # registry so new commands can be added without editing the TUI.
        stripped = query.strip()
        if stripped.startswith("/"):
            await self._mount_and_scroll(Markdown(f"**> {query}**"))
            cmd, *rest = stripped[1:].split(maxsplit=1)
            arg_text = rest[0] if rest else ""
            handler = get_slash_command(cmd)
            if handler is None:
                await self._mount_and_scroll(Markdown(f"**Unknown slash command: /{cmd}**"))
                self.input_widget.value = ""
                return

            await self._mount_and_scroll(Markdown("*Running command...*"))

            async def _run_slash() -> None:
                try:
                    result = await asyncio.to_thread(handler, self.agent, os.getcwd(), arg_text, self.log_status_message)
                    # If the handler returned the EXIT_SENTINEL, perform a
                    # graceful shutdown of the app.
                    if result == EXIT_SENTINEL:
                        # show a short final message then exit on the main loop
                        try:
                            await self._mount_and_scroll(Markdown("*Exiting...*"))
                        except Exception:
                            pass
                        try:
                            # App.exit() will stop the Textual app cleanly.
                            self.exit()
                        except Exception:
                            # As a fallback, stop the asyncio loop.
                            try:
                                loop = asyncio.get_event_loop()
                                loop.stop()
                            except Exception:
                                pass
                        return
                    await self._mount_and_scroll(Markdown(result))
                except Exception as e:
                    await self._mount_and_scroll(Markdown(f"**Error running /{cmd}:** {e}"))
                finally:
                    self.input_widget.value = ""

            asyncio.create_task(_run_slash())
            return

        # Echo the user's query immediately in the chat view
        await self._mount_and_scroll(Markdown(f"**> {query}**"))

        # Show a short-lived generating indicator so the user knows work is
        # in progress. Tool messages will also be displayed via the logger.
        await self._mount_and_scroll(Markdown("*Generating...*"))

        # Run the agent in a thread to avoid blocking the UI.
        async def _run_agent() -> None:
            try:
                response = await asyncio.to_thread(self.agent.run, query)
                # Response handling happens on the main thread (we're back
                # in the event loop after awaiting to_thread) so it's safe to
                # mount the response as markdown in the chat view.
                await self._mount_and_scroll(Markdown(response))
            except Exception as e:
                await self._mount_and_scroll(Markdown(f"**Error running agent:** {e}"))
            finally:
                # Clear input so the user can type the next query.
                self.input_widget.value = ""

        # Fire-and-forget the background task; Textual will keep running.
        asyncio.create_task(_run_agent())