# New Year Fireworks V2

Complete original Python implementation recreating the supplied portrait video's visual sequence more closely. It is not the original creator's hidden source code or a pixel-identical rendering. The editor panel transcribes the snippet shown in the video; the actual working animation is implemented entirely in `happy_new_year.py`. No custom `fireworks` library or NumPy installation is needed.

## Changes from version 1

- 478 x 850 portrait composition matching the source video's aspect ratio.
- Clock tower, dotted skyline and water at the source frame's positions.
- Fine golden trails, colored satellite shells and small white secondary bursts.
- Irregular glitter particles forming an italic greeting and large gold year.
- Falling silver trails and fragmented, animated water reflections.
- Animated code editor with typing, line numbers, scrolling and a progress bar.
- Approximately 16.63-second sequence with an ending fade and automatic replay.

This recreation is silent. No soundtrack or original video is bundled. It uses system fonts, so small typography differences can occur across computers. The on-screen reference snippet is a visual element, not executable code or a dependency.

## Run on Windows

1. Extract the entire ZIP with **Extract All**. Open the `New_Year_Fireworks_V2` folder containing this README and the Python file.
2. Click File Explorer's address bar, type `powershell`, and press Enter.
3. Check Python with `python --version`. Python 3.11 through 3.15 is supported by the pinned dependency. If Python is missing, install from https://www.python.org/downloads/windows/ with **Add Python to PATH**, then reopen the terminal.
4. Run these commands, one at a time:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe happy_new_year.py
```

If `python` is not recognized but `py` works, use `py -m venv .venv` for the first command. No environment activation or PowerShell execution-policy changes are needed. Internet is only required for the initial dependency installation.

To run again, open PowerShell in the same folder and repeat only the third command.

## Controls

- **Space**: replay from the beginning.
- **P**: pause or resume.
- **Esc** or window close: quit.
- **S**: save `fireworks_screenshot.png` in the current folder.

## Options

```powershell
# Smaller window for a laptop display
.\.venv\Scripts\python.exe happy_new_year.py --scale 0.8

# Larger window
.\.venv\Scripts\python.exe happy_new_year.py --scale 1.25

# Customize the greeting and year
.\.venv\Scripts\python.exe happy_new_year.py --year 2028 --message "Happy New Year"

# Play once and exit
.\.venv\Scripts\python.exe happy_new_year.py --once

# Reduce CPU usage
.\.venv\Scripts\python.exe happy_new_year.py --fps 30
```

The program renders an animation window, not an MP4. There are no external image files, API keys, downloads during playback, or hidden code modules.

## Troubleshooting

- **No module named pygame**: install with the exact `.venv` Python command above, then run using that same interpreter. `pygame-ce` is the package name; `pygame` is its Python import.
- **File not found**: run `dir` and confirm you are in the extracted folder containing `happy_new_year.py` and `requirements.txt`.
- **Window is taller than your screen**: add `--scale 0.8`.
- **Slow animation**: use `--fps 30`; close other busy apps. The timeline remains based on elapsed time.
- **Dependency install fails**: use 64-bit Python 3.11-3.15; update pip with `.\.venv\Scripts\python.exe -m pip install --upgrade pip` and retry.
- Run in a local desktop terminal rather than a browser-only notebook such as Colab.

## Developer verification

```powershell
.\.venv\Scripts\python.exe happy_new_year.py --headless --once --fps 30 --snapshot-dir snapshots
```

This renders the sequence without a visible window and saves checkpoint PNGs. Use `--frames N` to stop after a fixed number of frames. All animation geometry is generated locally with a fixed random seed.
