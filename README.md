Here is the rewritten and reformatted documentation for your video rendering tool.

-----

# Rhythm-Aligned Video Rendering Tool

This dynamic and flexible video rendering tool excels at generating visual effects that align perfectly with the rhythm of the audio. Enhanced with both a Command-Line Interface (CLI) and a Graphical User Interface (GUI), it caters to a wide range of user workflows, from casual use to automated batch processing.

## Table of Contents

1.   [Quick Start](#quick-start)
2.   [Installation](#installation)
3.   [Application Usage](#application-usage)
4.   [Project Structure](#project-structure)
5.   [Processing Workflow](#processing-workflow)

-----

## Quick Start

You can initiate the application immediately using one of the two methods below.

### Option A: GUI (Graphical User Interface)

*Best for ease of use without command line involvement.*

Run the following command from the project root directory:

```bash
python Effect-01/gui_launcher.py
```

*Action:* Utilize the graphical interface to select files and adjust parameters visually.

### Option B: CLI (Command-Line Interface)

*Best for automation and precise control.*

**Basic Execution:**

```bash
python Effect-01/main.py -i "video.mp4" -o "output.mp4"
```

**Advanced Execution with Custom Parameters:**

```bash
python Effect-01/main.py \
  -i "video.mp4" \
  -o "output.mp4" \
  --pts-per-beat 25 \
  --min-size 30 \
  --max-size 80
```

-----

## Installation

### Prerequisites

  * **Python:** Version 3.7 or later.
  * **PIP:** The Python package installer.

### Step 1: Establish a Virtual Environment (Recommended)

It is highly recommended to run this tool within an isolated environment.

**Create the environment:**

```bash
python -m venv venv
```

**Activate the environment:**

  * **Windows:**
    ```bash
    .\venv\Scripts\activate
    ```
  * **macOS / Linux:**
    ```bash
    source venv/bin/activate
    ```

### Step 2: Install Dependencies

Install the required libraries using the provided requirements file:

```bash
pip install -r Effect-01/requirements.txt
```

**Key Libraries Installed:**

  * **moviepy:** Video manipulation and editing.
  * **opencv-python:** Computer vision capabilities.
  * **librosa:** Advanced audio analysis toolkit.
  * **numpy:** Numerical computation.
  * **tkinter:** Standard Python GUI framework.

-----

## Application Usage

### 1\. Graphical User Interface (GUI)

To launch the interface:

```bash
python Effect-01/gui_launcher.py
```

**Key Features:**

  * **Simple File Selection:** Intuitive dialogs for input/output.
  * **Real-time Controls:** Adjustable sliders and spinners for parameter tuning.
  * **Live Feedback:** Status panel displaying activity logs and progress.
  * **Error Handling:** Input verification with clear error prompts.
  * **Non-blocking:** The interface remains responsive during rendering.

**Procedure:**

1.  Click **Browse** to select the input video file.
2.  Adjust the effect settings (size, jitter, density) as needed.
3.  Click **Browse** to define the output file location.
4.  Click **Run Effect Renderer**.
5.  Monitor the process in the status panel.

### 2\. Command-Line Interface (CLI)

To view all available commands and help text:

```bash
python Effect-01/main.py --help
```

**Configuration Options:**

| Option | Long Flag | Type | Description |
| :--- | :--- | :--- | :--- |
| **-i** | `--input` | Text | Path to the target input video. |
| **-o** | `--output` | Text | Path for the resulting output video. |
| | `--fps` | Float | Output frames per second (Default: mirrors source). |
| | `--life-frames` | Int | Duration (in frames) that a point persists. |
| | `--pts-per-beat` | Int | Maximum points generated per musical beat. |
| | `--ambient-rate` | Float | Rate of random ambient points per second. |
| | `--jitter-px` | Float | Amount of positional jitter per frame. |
| | `--min-size` | Int | Minimum dimension of shapes (pixels). |
| | `--max-size` | Int | Maximum dimension of shapes (pixels). |
| | `--neighbor-links` | Int | Number of edges/connections per point. |
| | `--orb-fast-threshold` | Int | Threshold for the ORB feature detector. |
| | `--bell-width` | Float | Width of the size distribution curve. |
| | `--seed` | Int | Seed for random number generation (reproducibility). |
| | `--log-level` | Text | Logging verbosity (DEBUG, INFO, WARNING, ERROR). |

-----

## Project Structure

The project is organized into modular components to separate logic, interface, and data.

```text
Effect-01/
├── Entry Constructs
│   ├── main.py                  # Primary access point (CLI/GUI handling)
│   └── gui_launcher.py          # Launcher specifically for the GUI
│
├── Core Mechanics
│   ├── main_logic.py            # Principal rendering engine
│   ├── cli.py                   # Command-line interface logic
│   └── gui.py                   # Graphical user interface logic
│
├── Core Components
│   ├── audio_utils.py           # Audio processing & beat detection
│   ├── data_models.py           # Data structures (TrackedPoint, Square)
│   ├── utility_functions.py     # Math utilities (sampling, calculations)
│   └── video_operations.py      # Frame processing & I/O integration
│
├── Documentation Resources
│   ├── README.md                # Primary project overview
│   ├── GUI_DOCUMENTATION.md     # Specific instructions for GUI usage
│   ├── QUICK_REFERENCE.md       # Parameter cheat-sheet
│   └── REFACTORING_*.md         # Development and maintenance logs
│
├── Reference Data
│   └── sample_data/             # Sample video content for testing
│
└── Configurations
    └── requirements.txt         # Dependency list
```

-----

## Processing Workflow

The application follows a linear pipeline to transform the raw video into the final rhythm-aligned output.

1.  **Input Ingestion:**

      * Load source video file.

2.  **Audio Analysis:**

      * Extract audio track.
      * Perform beat detection algorithms.
      * Cache audio data for final merging.

3.  **Frame Processing:**

      * **Feature Detection:** Identify visual features in the frame.
      * **Generation:** Create visual points synced to the identified rhythm.
      * **Tracking:** Follow points across frames.
      * **Rendering:** Draw geometric shapes (boxes/lines) and attach labels.

4.  **Final Assembly:**

      * Merge processed video frames with the original audio track.
      * Encode and save the final output file.
