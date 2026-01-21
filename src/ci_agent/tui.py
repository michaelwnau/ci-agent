from textual.app import App, ComposeResult
from textual.containers import Container, VerticalScroll
from textual.message import Message
from textual.reactive import reactive
from textual.screen import ModalScreen
from textual.widgets import (
    Button,
    Checkbox,
    DirectoryTree,
    Footer,
    Header,
    Input,
    Markdown,
    MarkdownViewer,
    Select,
    Static,
    TabbedContent,
    TabPane,
)

from ci_agent.call_builder import build_call
from ci_agent.google_adapter import generate_from_prompt


class DirectoryPicker(ModalScreen[str]):
    """Modal screen for selecting a directory."""

    def __init__(self, initial_path: str = "."):
        super().__init__()
        from pathlib import Path

        self.initial_path = str(Path(initial_path).resolve())

    def compose(self) -> ComposeResult:
        yield Static("Select Download Directory:", id="picker_label")
        with Container(id="picker_nav"):
            yield Input(value=self.initial_path, id="picker_path_input")
            yield Button("↑", id="go_up", classes="nav_button", tooltip="Up one level")
            yield Button("🏠", id="go_home", classes="nav_button", tooltip="Home directory")
        yield DirectoryTree(self.initial_path, id="directory_tree")
        with Container(id="picker_buttons"):
            yield Button("Select Current", id="select_picker", variant="primary")
            yield Button("Cancel", id="cancel_picker")

    def on_directory_tree_file_selected(self, event: DirectoryTree.FileSelected) -> None:
        """Called when a file is selected."""
        self.dismiss(str(event.path))

    def on_directory_tree_directory_selected(self, event: DirectoryTree.DirectorySelected) -> None:
        """Update the path input when a directory is clicked in the tree."""
        self.query_one("#picker_path_input").value = str(event.path)

    async def update_tree(self, new_path: str) -> None:
        """Update the directory tree to a new root."""
        from pathlib import Path

        path_obj = Path(new_path).resolve()
        if path_obj.exists() and path_obj.is_dir():
            tree = self.query_one("#directory_tree")
            # In Textual, replacing the tree is often the most reliable way to change root
            await tree.remove()
            self.mount(DirectoryTree(str(path_obj), id="directory_tree"), after="#picker_nav")
            self.query_one("#picker_path_input").value = str(path_obj)

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        from pathlib import Path

        if event.button.id == "cancel_picker":
            self.dismiss(None)
        elif event.button.id == "select_picker":
            path = self.query_one("#picker_path_input").value
            self.dismiss(path)
        elif event.button.id == "go_up":
            current = Path(self.query_one("#picker_path_input").value).resolve()
            await self.update_tree(str(current.parent))
        elif event.button.id == "go_home":
            await self.update_tree(str(Path.home()))

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle manual path entry."""
        if event.input.id == "picker_path_input":
            await self.update_tree(event.value)


class PathInput(Input):
    """Input that emits a message when clicked."""

    class Clicked(Message):
        """Message emitted when the input is clicked."""

        def __init__(self, input_widget: "PathInput") -> None:
            self.input_widget = input_widget
            super().__init__()

    def on_click(self) -> None:
        self.post_message(self.Clicked(self))


class CUTOUT(App):
    """A Textual app for the CI Agent."""

    CSS_PATH = "tui.css"
    TITLE = "CUTOUT - © Bornless Labs 2025. https://bornlesslabs.net/"

    BINDINGS = [
        ("d", "toggle_dark", "Toggle dark mode"),
        ("ctrl+r", "run_agent", "Run Agent"),
        ("ctrl+c", "quit", "Quit"),
    ]

    # ... (rest of class body omitted for brevity, logic remains same)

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
    reasoning: str = reactive("")
    is_running: bool = reactive(False)
    download_dir: str = reactive(".")
    report_filename: str = reactive("cutout_report.md")
    report_content: str = reactive("")

    def __init__(self):
        super().__init__()
        self.dark = False

    def compose(self) -> ComposeResult:
        # ... (Header and Main Container same until output container)
        yield Static(
            """
 ██████╗██╗   ██╗████████╗ ██████╗ ██╗   ██╗████████╗
██╔════╝██║   ██║╚══██╔══╝██╔═══██╗██║   ██║╚══██╔══╝
██║     ██║   ██║   ██║   ██║   ██║██║   ██║   ██║   
██║     ██║   ██║   ██║   ██║   ██║██║   ██║   ██║   
╚██████╗╚██████╔╝   ██║   ╚██████╔╝╚██████╔╝   ██║   
 ╚═════╝ ╚═════╝    ╚═╝    ╚═════╝  ╚═════╝    ╚═╝   
""",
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
                        ("CI_patent", "CI_patent"),
                        ("CI_spending", "CI_spending"),
                        ("CI_partner", "CI_partner"),
                        ("CI_all", "CI_all"),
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
                yield Input(placeholder="Google API Key", password=True, id="api_key_input")

                with Container(id="buttons_container"):
                    yield Button("Run Agent", id="run_button", variant="primary")
                    yield Button("Clear", id="clear_button")

            with Container(id="output_container"):
                with Container(id="download_container"):
                    # Use PathInput for directory and Input for filename
                    yield PathInput(
                        placeholder="Click to select folder...", id="download_dir_input"
                    )
                    yield Input(placeholder="Filename", id="filename_input")
                    yield Button("Download", id="download_button", variant="default")
                    yield Button("Add to Report", id="add_to_report_button")
                with TabbedContent(id="output_tabs"):
                    with TabPane("Prompt", id="prompt_tab"):
                        yield Markdown("", id="prompt_display")
                    with TabPane("Output", id="output_tab"):
                        # Replaced VerticalScroll + Markdown with MarkdownViewer
                        yield MarkdownViewer("", show_table_of_contents=True, id="output_display")
                    with TabPane("Report", id="report_tab"):
                        yield MarkdownViewer("", show_table_of_contents=True, id="report_display")

        # Footer needs to be yielded outside containers to be visible at bottom
        yield Footer()

    # ... (Keep on_mount, watch_command, on_select_changed, on_input_changed, on_checkbox_changed, on_path_input_clicked, on_button_pressed, action_download, update_prompt_display, action_run_agent)

    def on_mount(self) -> None:
        """Called when the app is mounted."""
        self.theme = "gruvbox"
        self.watch_command(self.command)
        # Initialize inputs
        self.query_one("#download_dir_input").value = self.download_dir
        self.query_one("#filename_input").value = self.report_filename

    def watch_command(self, new_command: str) -> None:
        """Dynamically show/hide input fields based on the selected command."""
        self.query_one("#entity_input").display = new_command in {
            "CI_section",
            "CI_summary",
            "CI_playbook",
            "CI_price_band",
            "CI_patent",
            "CI_spending",
            "CI_all",
        }
        self.query_one("#entities_input").display = new_command in {
            "CI_compare",
            "CI_landscape",
            "CI_matrix",
            "CI_partner",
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
        elif event.input.id == "filename_input":
            self.report_filename = event.value
        elif event.input.id == "api_key_input":
            self.api_key = event.value

    def on_checkbox_changed(self, event: Checkbox.Changed) -> None:
        """Handle checkbox changes."""
        if event.checkbox.id == "assumptions_checkbox":
            self.assumptions_ok = event.value

    def on_path_input_clicked(self, message: PathInput.Clicked) -> None:
        """Handle clicks on the path input."""

        def set_path(path: str | None) -> None:
            if path:
                # If a file was selected, get its directory
                import os

                if os.path.isfile(path):
                    path = os.path.dirname(path)
                self.download_dir = path
                self.query_one("#download_dir_input").value = path

        self.push_screen(DirectoryPicker(initial_path=self.download_dir), set_path)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "run_button":
            self.action_run_agent()
        elif event.button.id == "clear_button":
            self.action_clear()
        elif event.button.id == "download_button":
            self.action_download()
        elif event.button.id == "add_to_report_button":
            self.action_add_to_report()

    def action_download(self) -> None:
        """Download the output to a file."""
        if self.output or self.report_content:
            # Prefer saving report content if active tab is report
            active_tab = self.query_one("#output_tabs").active
            content_to_save = self.report_content if active_tab == "report_tab" else self.output
            if not content_to_save and active_tab == "report_tab":
                content_to_save = self.output

            if content_to_save:
                import os

                path = os.path.join(self.download_dir, self.report_filename)
                try:
                    with open(path, "w") as f:
                        f.write(content_to_save)
                    self.notify(f"Report downloaded to {path}")
                except Exception as e:
                    self.notify(f"Error downloading report: {e}", severity="error")
            else:
                self.notify("No content to download.", severity="warning")
        else:
            self.notify("No output to download.", severity="warning")

    def action_add_to_report(self) -> None:
        """Add the current output to the report tab."""
        if not self.output:
            self.notify("No output to add to report.", severity="warning")
            return

        if self.report_content:
            self.report_content += "\n\n---\n\n"

        # Add a header for the new section based on command
        self.report_content += f"# Output for {self.command}\n\n{self.output}"

        self.query_one("#report_display").document.update(self.report_content)
        self.notify("Added output to Report tab.")

    def update_prompt_display(self) -> None:
        """Update the prompt display with current settings."""
        details = (
            f"**Command:** {self.command}\n"
            f"**Entity:** {self.entity}\n"
            f"**Entities:** {', '.join(self.entities)}\n"
            f"**Criteria:** {', '.join(self.criteria)}\n"
            f"**Topic:** {self.topic}\n"
            f"**URLs:** {', '.join(self.urls)}\n"
            f"**Format:** {self.fmt}\n"
            f"**Tone:** {self.tone}\n"
            f"**Length Hint:** {self.length_hint}\n"
            f"**Assumptions Allowed:** {self.assumptions_ok}\n\n"
            f"---\n\n"
            f"**Generated Prompt:**\n\n"
            f"{self.prompt}"
        )
        if self.reasoning:
            details += f"\n\n---\n\n**Model Reasoning (CoT):**\n\n{self.reasoning}"

        self.query_one("#prompt_display").update(details)

    def action_run_agent(self) -> None:
        """Run the agent."""
        # Validation
        if (
            self.command in {"CI_section", "CI_summary", "CI_playbook", "CI_price_band", "CI_all"}
            and not self.entity
        ):
            self.notify(f"Command '{self.command}' requires an Entity.", severity="error")
            return

        if self.command in {"CI_compare", "CI_landscape", "CI_matrix"}:
            if not self.entities:
                self.notify(f"Command '{self.command}' requires Entities.", severity="error")
                return
            if self.command == "CI_matrix" and not self.criteria:
                self.notify(f"Command '{self.command}' requires Criteria.", severity="error")
                return

        if self.command == "CI_signals" and not self.topic:
            self.notify(f"Command '{self.command}' requires a Topic.", severity="error")
            return

        if not self.api_key:
            self.notify("Please enter a Google API Key.", severity="error")
            return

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
        self.update_prompt_display()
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
        self.reasoning = ""
        self.report_content = ""
        self.query_one("#entity_input").value = ""
        self.query_one("#entities_input").value = ""
        self.query_one("#criteria_input").value = ""
        self.query_one("#topic_input").value = ""
        self.query_one("#urls_input").value = ""
        self.query_one("#api_key_input").value = ""
        self.query_one("#download_dir_input").value = "."
        self.query_one("#filename_input").value = "cutout_report.md"
        self.download_dir = "."
        self.report_filename = "cutout_report.md"
        self.update_prompt_display()
        # MarkdownViewer does not have update, use document.update
        self.query_one("#output_display").document.update("")
        self.query_one("#report_display").document.update("")

    async def get_output(self) -> None:
        """Get the output from the agent."""
        self.is_running = True
        self.query_one("#run_button").disabled = True
        self.query_one("#output_tabs").active = "output_tab"
        # MarkdownViewer does not have update, use document.update
        self.query_one("#output_display").document.update(
            "Thinking...\n\n(This may take a few moments via the Google API)"
        )

        try:
            current_prompt = self.prompt
            if self.command == "CI_patent":
                from .patent_search_mcp import search_patents

                patent_data = await search_patents(self.entity)
                current_prompt = (
                    f"<patent_search_results>\n{patent_data}\n</patent_search_results>\n\n"
                    + current_prompt
                )

            if self.command == "CI_spending":
                from .usaspending_mcp import search_usaspending

                spending_data = await search_usaspending(self.entity)
                current_prompt = (
                    f"<spending_search_results>\n{spending_data}\n</spending_search_results>\n\n"
                    + current_prompt
                )

            if self.command == "CI_all":
                import asyncio
                from .patent_search_mcp import search_patents
                from .usaspending_mcp import search_usaspending

                # Run both searches in parallel
                patent_data, spending_data = await asyncio.gather(
                    search_patents(self.entity),
                    search_usaspending(self.entity)
                )

                current_prompt = (
                    f"<patent_search_results>\n{patent_data}\n</patent_search_results>\n"
                    f"<spending_search_results>\n{spending_data}\n</spending_search_results>\n\n"
                    + current_prompt
                )

            self.output, self.reasoning = generate_from_prompt(current_prompt, api_key=self.api_key)
            self.query_one("#output_display").document.update(self.output)
            self.update_prompt_display()
        except Exception as e:
            self.query_one("#output_display").document.update(f"An error occurred: {e}")
        finally:
            self.is_running = False
            self.query_one("#run_button").disabled = False

    def action_toggle_dark(self) -> None:
        """An action to toggle dark mode."""
        self.dark = not self.dark


if __name__ == "__main__":
    app = CUTOUT()
    app.run()
