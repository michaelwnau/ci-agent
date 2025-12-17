# CI Agent Textual TUI - Planning Document

This document outlines the plan to recreate the CI Agent application with a Textual TUI.

## 1. Core Functionality

The Textual application will replicate the core functionality of the existing Streamlit application. This includes:

-   **Agent Commands:** Support for all existing commands:
    -   `CI_section`
    -   `CI_summary`
    -   `CI_compare`
    -   `CI_landscape`
    -   `CI_matrix`
    -   `CI_signals`
    -   `CI_playbook`
    -   `CI_price_band`
-   **Inputs:** Allow users to provide:
    -   Entities (single or multiple)
    -   Criteria
    -   Topic
    -   Research URLs
-   **Configuration:** Allow users to configure:
    -   Output Format (markdown, json, text)
    -   Tone (analyst, neutral, exec)
    -   Length Hint (short, standard, extended)
    -   Allow Assumptions (boolean)
-   **Backend:**
    -   Utilize the existing `build_call` function.
    -   Use the Google Gemini API.
    -   Provide a mechanism for the user to enter their Google API key (BYOK).

## 2. TUI Layout and Components

The TUI will be designed to be intuitive and efficient for keyboard-based operation. The main layout will be a three-paned layout:

-   **Header:** Displays the application title ("CUTOUT - Competitive Intelligence Agent").
-   **Footer:** Provides key bindings and status information.
-   **Main Content Area:** A three-paned layout using `Container` widgets.
    1.  **Configuration Pane (Left):** A scrollable sidebar for setting up the agent request.
    2.  **Prompt & Output Pane (Right):** A tabbed pane to switch between the generated prompt and the agent's output.

### Component Breakdown:

-   **Configuration Pane (`VerticalScroll`):**
    -   `Static` headers for different sections (e.g., "Command", "Inputs", "Configuration").
    -   `Select` widget for the **Command**.
    -   `Input` widgets for **Entity/Entities**, **Criteria**, **Topic**, and **URLs**. These will be dynamically shown/hidden based on the selected command. A `Rule` will be used to visually separate the sections.
    -   `Select` widgets for **Format**, **Tone**, and **Length Hint**.
    -   `Checkbox` for **Allow Assumptions**.
    -   `Input` for the Google API key (e.g., `Input(password=True)`).
    -   `Button` widgets for "Run Agent" and "Clear".
-   **Prompt & Output Pane (`TabbedContent`):**
    -   **Prompt Tab (`TabPane("Prompt")`):**
        -   A `Markdown` widget to display the generated prompt.
    -   **Output Tab (`TabPane("Output")`):**
        -   A `Markdown` widget for markdown-formatted text, or a `Pretty` widget for JSON.
-   **Footer (`Footer` widget):**
    -   Display key bindings for common actions (e.g., `Ctrl+R` to run, `Ctrl+C` to quit, `Tab` to navigate).

## 3. State Management

The application state will be managed within the `TUIApp` class using reactive attributes.

-   `command: str = reactive("CI_landscape")`
-   `entity: str = reactive("")`
-   `entities: list[str] = reactive([])`
-   `criteria: list[str] = reactive([])`
-   `topic: str = reactive("")`
-   `urls: list[str] = reactive([])`
-   `format: str = reactive("markdown")`
-   `tone: str = reactive("analyst")`
-   `length_hint: str = reactive("standard")`
-   `assumptions_ok: bool = reactive(True)`
-   `api_key: str = reactive("")`
-   `prompt: str = reactive("")`
-   `output: str = reactive("")`
-   `is_running: bool = reactive(False)`

Watching for changes in these reactive attributes will allow the UI to update automatically. For example, watching for changes in the `command` attribute will trigger the showing/hiding of the relevant input fields.

## 4. Implementation Plan

The implementation will be broken down into the following steps:

1.  **Build the Static Layout:**
    -   Implement the main layout with the Header, Footer, and the three panes using `Container` and `TabbedContent` widgets.

2.  **Implement the Configuration Pane:**
    -   Add all the necessary widgets (Selects, Inputs, Checkbox, Buttons) to the left pane.
    -   Implement the dynamic showing/hiding of input fields based on the selected command by watching the `command` reactive attribute.

3.  **Implement State Management:**
    -   Add the reactive attributes listed in the "State Management" section to the `TUIApp` class.
    -   Bind the widgets in the configuration pane to these reactive attributes. For example, the `Input` for the entity will update the `entity` reactive attribute.

4.  **Integrate Backend Logic:**
    -   Import `build_call` and `generate_from_prompt` from the `google_adapter`.
    -   When the "Run Agent" button is pressed:
        a. Set `is_running = True` to show a `LoadingIndicator`.
        b. Gather all the inputs from the reactive attributes.
        c. Call `build_call` to generate the prompt and update the `prompt` reactive attribute.
        d. Switch to the "Prompt" tab.
        e. Execute `generate_from_prompt` in a worker thread.
        f. When the result is ready, update the `output` reactive attribute and switch to the "Output" tab.
        g. Set `is_running = False` to hide the `LoadingIndicator`.

5.  **Implement "Clear" functionality:**
    -   When the "Clear" button is pressed, reset all the reactive attributes to their default values.

6.  **Add Download Functionality:**
    -   Add a "Download" button to the Output pane.
    -   When pressed, open a file dialog to save the output to a file.

7.  **Error Handling:**
    -   Implement error handling for API calls and other potential issues.
    -   Display error messages in a `Label` widget or a toast notification.

8.  **Refine and Polish:**
    -   Improve styling and layout using CSS.
    -   Add more key bindings for improved usability.
    -   Write comprehensive unit tests for the TUI application.

## 5. File Structure
```

This updated plan provides a more detailed roadmap for implementing the TUI.