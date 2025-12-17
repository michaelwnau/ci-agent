import pytest
import os
from textual.pilot import Pilot

from ci_agent.tui import TUIApp


@pytest.fixture
async def pilot() -> Pilot:
    app = TUIApp()
    async with app.run_test() as pilot:
        yield pilot


async def test_initial_state(pilot: Pilot):
    """Test the initial state of the TUI."""
    assert pilot.app.query_one("#cutout_header").styles.display != "none"
    assert pilot.app.query_one("Header").styles.display != "none"
    assert pilot.app.query_one("Footer").styles.display != "none"


async def test_toggle_dark_mode(pilot: Pilot):
    """Test toggling dark mode."""
    initial_dark = pilot.app.dark
    await pilot.press("d")
    await pilot.pause()
    assert pilot.app.dark is not initial_dark
    await pilot.press("d")
    await pilot.pause()
    assert pilot.app.dark is initial_dark


async def test_download_button(pilot: Pilot):
    """Test the download button functionality."""
    # Set some output
    test_output = "This is a test report."
    pilot.app.output = test_output
    test_path = "test_report.md"

    # Set the download path
    await pilot.click("#download_path_input")
    for char in test_path:
        await pilot.press(char)
    await pilot.pause()

    # Click the download button
    await pilot.click("#download_button")
    await pilot.pause()

    # Check if the file was created
    assert os.path.exists(test_path)

    # Check the file content
    with open(test_path, "r") as f:
        content = f.read()
    assert content == test_output

    # Clean up the file
    os.remove(test_path)
