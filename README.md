# Scanner App Setup Guide

This guide explains how to set up the environment and run the Scanner App on macOS and Ubuntu.

## 1. Install Tkinter

The application uses `tkinter` for the GUI. This is part of the Python Standard Library but sometimes requires a separate system-level installation.

### macOS
Tkinter is often included with Python on macOS. If you installed Python via Homebrew, you might need to install it explicitly:

```bash
brew install python-tk
```

### Ubuntu / Debian
On Linux, you usually need to install the package via `apt`:

```bash
sudo apt-get update
sudo apt-get install python3-tk
```

## 2. Set Up Virtual Environment (Optional)

Since this script only uses the standard library, a virtual environment isn't strictly necessary, but it's good practice.

1.  **Create the virtual environment:**
    ```bash
    python3 -m venv venv
    ```

2.  **Activate the virtual environment:**
    *   **macOS / Linux:**
        ```bash
        source venv/bin/activate
        ```

3.  **Verify Python path (optional):**
    ```bash
    which python
    # Should point to .../venv/bin/python
    ```

## 3. Run the Application

1.  **Make the script executable (if not already):**
    ```bash
    chmod +x scanner_gui.py
    ```

2.  **Run the script:**
    ```bash
    ./scanner_gui.py
    ```
    Or via python directly:
    ```bash
    python3 scanner_gui.py
    ```

## Troubleshooting

*   **ModuleNotFoundError: No module named '_tkinter'**: This means Tkinter is not installed on your system. Please follow the "Install Tkinter" steps above.
