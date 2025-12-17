from textual.app import App, ComposeResult
from textual.containers import Container, VerticalScroll
from textual.widgets import (
    Header,
    Footer,
    Static,
    Select,
    Input,
    Checkbox,
    Button,
    TabbedContent,
    TabPane,
    Markdown,
)
from textual.reactive import reactive

from ci_agent.call_builder import build_call
from ci_agent.google_adapter import generate_from_prompt


class TUIApp(App):
    """A Textual app for the CI Agent."""

    CSS_PATH = "tui.css"

    BINDINGS = [
        ("d", "toggle_dark", "Toggle dark mode"),
        ("ctrl+r", "run_agent", "Run Agent"),
        ("ctrl+c", "quit", "Quit"),
    ]

    # --- Reactive attributes for state management ---
    command: str = reactive("CI_landscape")
    entity: str = reactive("")
    entities: list[str] = reactive([])
    criteria: list[str] = reactive([])
    topic: str = reactive("")
    urls: list[str] = reactive([])
    fmt: str = reactive("markdown")
    tone: str = reactive("analyst")
    length_hint: str = reactive("standard")
    assumptions_ok: bool = reactive(True)
    api_key: str = reactive("")
    prompt: str = reactive("")
    output: str = reactive("")
    is_running: bool = reactive(False)

    def __init__(self):
        super().__init__()
        self.dark = False

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Static(
            """██████╗██╗   ██╗████████╗ ██████╗ ██╗   ██╗████████╗
██╔════╝██║   ██║╚══██╔══╝██╔═══██╗██║   ██║╚══██╔══╝
██║     ██║   ██║   ██║   ██║   ██║██║   ██║   ██║   
██║     ██║   ██║   ██║   ██║   ██║██║   ██║   ██║   
╚██████╗╚██████╔╝   ██║   ╚██████╔╝╚██████╔╝   ██║   
 ╚═════╝ ╚═════╝    ╚═╝    ╚═════╝  ╚═════╝    ╚═╝   """,
            id="cutout_header",
        )
        yield Header()

        with Container(id="main_container"):
            with VerticalScroll(id="config_pane"):
                yield Static("Command", classes="label")
                yield Select(
                    [
                        ("CI_section", "CI_section"),
                        ("CI_summary", "CI_summary"),
                        ("CI_compare", "CI_compare"),
                        ("CI_landscape", "CI_landscape"),
                        ("CI_matrix", "CI_matrix"),
                        ("CI_signals", "CI_signals"),
                        ("CI_playbook", "CI_playbook"),
                        ("CI_price_band", "CI_price_band"),
                    ],
                    value="CI_landscape",
                    id="command_select",
                )

                yield Static("Inputs", classes="label")
                yield Input(placeholder="Entity", id="entity_input", classes="hidden")
                yield Input(
                    placeholder="Entities (comma-separated)",
                    id="entities_input",
                    classes="hidden",
                )
                yield Input(
                    placeholder="Criteria (comma-separated)",
                    id="criteria_input",
                    classes="hidden",
                )
                yield Input(placeholder="Topic", id="topic_input", classes="hidden")
                yield Input(
                    placeholder="Research URLs (comma-separated, max 3)",
                    id="urls_input",
                )

                yield Static("Configuration", classes="label")
                yield Select(
                    [
                        ("markdown", "markdown"),
                        ("json", "json"),
                        ("text", "text"),
                    ],
                    value="markdown",
                    id="format_select",
                )
                yield Select(
                    [
                        ("analyst", "analyst"),
                        ("neutral", "neutral"),
                        ("exec", "exec"),
                    ],
                    value="analyst",
                    id="tone_select",
                )
                yield Select(
                    [
                        ("short", "short"),
                        ("standard", "standard"),
                        ("extended", "extended"),
                    ],
                    value="standard",
                    id="length_hint_select",
                )
                yield Checkbox("Allow assumptions", value=True, id="assumptions_checkbox")

                yield Static("API Key", classes="label")
                yield Input(
                    placeholder="Google API Key", password=True, id="api_key_input"
                )

                with Container(id="buttons_container"):
                    yield Button("Run Agent", id="run_button", variant="primary")
                    yield Button("Clear", id="clear_button")

            with Container(id="output_container"):
                with Container(id="download_container"):
                    yield Input(placeholder="Download path...", id="download_path_input")
                    yield Button("Download", id="download_button", variant="default")
                with TabbedContent(id="output_tabs"):
                    with TabPane("Prompt", id="prompt_tab"):
                        yield Markdown("", id="prompt_display")
                    with TabPane("Output", id="output_tab"):
                        with VerticalScroll(id="output_scroll"):
                            yield Markdown("", id="output_display")

        yield Footer()

    def on_mount(self) -> None:
        """Called when the app is mounted."""
        self.watch_command(self.command)

    def watch_command(self, new_command: str) -> None:
        """Dynamically show/hide input fields based on the selected command."""
        self.query_one("#entity_input").display = new_command in {
            "CI_section",
            "CI_summary",
            "CI_playbook",
            "CI_price_band",
        }
        self.query_one("#entities_input").display = new_command in {
            "CI_compare",
            "CI_landscape",
            "CI_matrix",
        }
        self.query_one("#criteria_input").display = new_command == "CI_matrix"
        self.query_one("#topic_input").display = new_command == "CI_signals"

    def on_select_changed(self, event: Select.Changed) -> None:
        """Handle select changes."""
        if event.select.id == "command_select":
            self.command = event.value
        elif event.select.id == "format_select":
            self.fmt = event.value
        elif event.select.id == "tone_select":
            self.tone = event.value
        elif event.select.id == "length_hint_select":
            self.length_hint = event.value

    def on_input_changed(self, event: Input.Changed) -> None:
        """Handle input changes."""
        if event.input.id == "entity_input":
            self.entity = event.value
        elif event.input.id == "entities_input":
            self.entities = [e.strip() for e in event.value.split(",")]
        elif event.input.id == "criteria_input":
            self.criteria = [c.strip() for c in event.value.split(",")]
        elif event.input.id == "topic_input":
            self.topic = event.value
        elif event.input.id == "urls_input":
            self.urls = [u.strip() for u in event.value.split(",")]
        elif event.input.id == "api_key_input":
            self.api_key = event.value
        elif event.input.id == "download_path_input":
            self.download_path = event.value

    def on_checkbox_changed(self, event: Checkbox.Changed) -> None:
        """Handle checkbox changes."""
        if event.checkbox.id == "assumptions_checkbox":
            self.assumptions_ok = event.value

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "run_button":
            self.action_run_agent()
        elif event.button.id == "clear_button":
            self.action_clear()
        elif event.button.id == "download_button":
            self.action_download()

    def action_download(self) -> None:
        """Download the output to a file."""
        if self.output:
            path = self.query_one("#download_path_input").value or "cutout_report.md"
            try:
                with open(path, "w") as f:
                    f.write(self.output)
                self.notify(f"Report downloaded to {path}")
            except Exception as e:
                self.notify(f"Error downloading report: {e}", severity="error")
        else:
            self.notify("No output to download.", severity="warning")

    def action_run_agent(self) -> None:
        """Run the agent."""
        self.prompt = build_call(
            self.command,
            entities=self.entities,
            entity=self.entity,
            criteria=self.criteria,
            topic=self.topic,
            urls=self.urls[:3] if self.urls and len(self.urls) > 3 else self.urls,
            fmt=self.fmt,
            length_hint=self.length_hint,
            tone=self.tone,
            assumptions_ok=self.assumptions_ok,
        )
        self.query_one("#prompt_display").update(self.prompt)
        self.query_one("#output_tabs").active = "prompt_tab"
        self.run_worker(self.get_output)

    def action_clear(self) -> None:
        """Clear all inputs and outputs."""
        self.command = "CI_landscape"
        self.entity = ""
        self.entities = []
        self.criteria = []
        self.topic = ""
        self.urls = []
        self.fmt = "markdown"
        self.tone = "analyst"
        self.length_hint = "standard"
        self.assumptions_ok = True
        self.api_key = ""
        self.prompt = ""
        self.output = ""
        self.query_one("#entity_input").value = ""
        self.query_one("#entities_input").value = ""
        self.query_one("#criteria_input").value = ""
        self.query_one("#topic_input").value = ""
        self.query_one("#urls_input").value = ""
        self.query_one("#api_key_input").value = ""
        self.query_one("#download_path_input").value = ""
        self.query_one("#prompt_display").update("")
        self.query_one("#output_display").update("")

    async def get_output(self) -> None:
        """Get the output from the agent."""
        self.is_running = True
        self.query_one("#run_button").disabled = True
        self.query_one("#output_display").update("Running agent...")
        try:
            self.output = generate_from_prompt(self.prompt, api_key=self.api_key)
            self.query_one("#output_display").update(self.output)
            self.query_one("#output_tabs").active = "output_tab"
        except Exception as e:
            self.query_one("#output_display").update(f"An error occurred: {e}")
        finally:
            self.is_running = False
            self.query_one("#run_button").disabled = False

    def action_toggle_dark(self) -> None:
        """An action to toggle dark mode."""
        self.dark = not self.dark


if __name__ == "__main__":
    app = TUIApp()
    app.run()
