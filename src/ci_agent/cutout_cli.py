

def main():
    """
    This is the entry point for the `cutout-cli` command.
    It launches the Textual TUI application.
    """
    from ci_agent.tui import CUTOUT
    
    app = CUTOUT()
    app.run()


if __name__ == "__main__":
    main()
