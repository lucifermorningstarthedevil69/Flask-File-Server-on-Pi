# Automating the equipment to check damage to conductor by using Raspberry Pi , Camera Module and IR Reflective sensors

Materials Required:
1. Raspberry Pi 4 B (1GB ram)
2. 5MP Raspberry Pi Camera Module with camera flex cable
3. 20x4 LCD I2C Display
4. IR Reflective Sensor (TCRT 5000) x 2 unit
5. Tactile Push Button x 2 unit
6. Micro SD card (32 GB)
7. Breadboard
8. Buzzer Active
9. Jumper Wires ( Male to Male, Male to Female , Female to Female)
10. 5V 3A USB Type C DC Adapter
11. Micro HDMI to HDMI cable





# File Upload and Gallery Application

This is a simple Flask web application that allows users to upload files (images, videos, and text) and browse them in a gallery format. Files are automatically organized into folders based on the date and time of upload (in IST).

## Features

*   **File Upload**: Supports uploading images, videos, and text files.
*   **Automatic Organization**: Files are stored in a directory structure based on the upload date and time (`uploads/YYYY-MM-DD/HH`).
*   **Timezone Aware**: All timestamps are handled in Indian Standard Time (IST).
*   **Gallery View**: Browse uploads by date and hour.
*   **Interactive UI**:
    *   Click filenames to open the full file in a new tab.
    *   Hover over image and video filenames to see a quick thumbnail preview.
*   **File Deletion**: Easily delete unwanted files.

## Getting Started

Follow these instructions to get a local copy up and running.

### Prerequisites

*   Python 3.x installed and available in your terminal's PATH.

### Installation & Setup

1.  **Clone the repository (or download the source code).**

2.  **Navigate to the project directory in your terminal.**

3.  **Create and Activate the Virtual Environment**

    A virtual environment is a self-contained directory that holds a specific version of Python and all the necessary packages for a project. This keeps your project dependencies isolated from other projects.

    **A. Create the Virtual Environment**

    *   **On macOS and Linux:**
        ```bash
        python3 -m venv .venv
        ```
    *   **On Windows:**
        ```bash
        python -m venv .venv
        ```
    This command creates a `.venv` directory in your project folder.

    **B. Activate the Virtual Environment**

    Before installing dependencies, you must activate the virtual environment.

    *   **On macOS and Linux:**
        ```bash
        source .venv/bin/activate
        ```
    *   **On Windows (Command Prompt):**
        ```cmd
        .venv\Scripts\activate.bat
        ```
    *   **On Windows (PowerShell):**
        ```powershell
        .venv\Scripts\Activate.ps1
        ```
    Once activated, your terminal prompt will usually change to show `(.venv)` at the beginning.

4.  **Install the Dependencies**

    With the virtual environment active, install the required packages from `requirements.txt`:
    ```bash
    pip install -r requirements.txt
    ```

## Running the Application

1.  **Ensure your virtual environment is still activated.**

2.  **Run the Flask development server:**
    ```bash
    flask --app test run -p 8080
    ```

3.  **Open your web browser** and navigate to `http://localhost:8080` to use the application.

## Project Structure

```
.
├── static/
│   └── style.css      # CSS for styling the web pages
├── templates/
│   ├── files.html     # Template to display files in a specific hour
│   ├── hours.html     # Template to display hour folders for a specific date
│   └── index.html     # Main template to display date folders
├── uploads/           # Directory where all uploaded files are stored
├── .venv/             # Python virtual environment (after creation)
├── devserver.sh       # Script for running the dev server
├── requirements.txt   # Project dependencies
└── test.py            # Main Flask application file
```
