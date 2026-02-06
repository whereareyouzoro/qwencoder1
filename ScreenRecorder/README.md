# Premium Screen Recorder for Windows

A feature-rich screen recording application built specifically for Windows with premium functionality similar to commercial screen recorders.

## Features

- **High-quality recording**: Customizable resolution and frame rate (up to 60 FPS)
- **Multiple recording modes**:
  - Fullscreen recording
  - Region selection
  - Specific window recording
- **Audio capture**:
  - System audio recording
  - Microphone recording
  - Combined audio tracks
- **Real-time preview**: Live preview of recording area
- **Recording timer**: Visual countdown of recording duration
- **Hotkey support**: Customizable keyboard shortcuts
- **Watermark overlay**: Customizable text watermarks
- **Mouse cursor highlighting**: Visual indicator for cursor position
- **Click highlighting**: Visual feedback for mouse clicks
- **Video compression**: Optimized output with H.264 encoding
- **Advanced settings**: Comprehensive configuration options

## Installation

1. Clone or download this repository
2. Install dependencies using pip:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python src/main.py
```

## Usage

1. Select your desired recording mode (Fullscreen, Region, or Window)
2. Configure audio settings (system audio, microphone, or both)
3. Enable advanced features like watermarks or cursor highlighting
4. Click "Start Recording" to begin
5. Use "Stop Recording" to finish and save the video

## Requirements

- Windows OS (7 or later)
- Python 3.7 or higher
- At least 4GB RAM recommended for high-resolution recording
- Sufficient disk space for video files

## Dependencies

- PyQt5: For GUI components
- OpenCV: For video processing
- PyAutoGUI: For screen capturing
- NumPy: For image processing
- SoundDevice: For audio capture
- Pillow: For image manipulation
- PyWin32: For Windows-specific functionality

## License

This project is licensed under the MIT License - see the LICENSE file for details.