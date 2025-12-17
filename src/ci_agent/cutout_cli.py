import subprocess
import sys


def main():
    """
    This is the entry point for the `cutout-cli` command.
    It launches the Textual TUI application.
    """
    try:
        # Get the path to the current Python interpreter
        python_executable = sys.executable

        # Command to run the Textual TUI
        command = [python_executable, "-m", "src.ci_agent.tui"]

        # We use Popen to launch the TUI as a separate process.
        # This is a simple way to launch the TUI from the CLI.
        # A more sophisticated approach could involve directly importing and running the App.
        process = subprocess.Popen(command)
        process.wait()
    except FileNotFoundError:
        print("Error: The TUI application was not found.")
    except Exception as e:
        print(f"An error occurred while launching the TUI: {e}")


if __name__ == "__main__":
    main()
