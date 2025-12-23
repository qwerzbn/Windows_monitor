# File Monitor & Screen Recorder

A comprehensive Windows monitoring system that tracks file operations and records screen activity with an intuitive web interface.

## Features

- **Real-time File Monitoring**: Track file creation, modification, and upload events
- **Screen Recording**: High-quality screen capture with configurable FPS
- **Upload Detection**: Automatically detect and log file upload activities
- **Web Interface**: Modern, responsive UI for managing recordings
- **Event Analysis**: Extract and analyze key events from monitoring logs
- **Manual Control**: Start and stop recordings anytime via web interface

## Quick Start

### Prerequisites

- Python 3.8+
- FFmpeg installed and in system PATH
- Windows OS (tested on Windows 10/11)

### Installation

#### Using Conda (Recommended)

1. Clone the repository:
```bash
git clone https://github.com/yourusername/win_monitor.git
cd win_monitor
```

2. Create and activate the Conda environment:
```bash
conda env create -f environment.yml
conda activate win_monitor
```

#### Using pip

1. Clone the repository:
```bash
git clone https://github.com/yourusername/win_monitor.git
cd win_monitor
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install FFmpeg:
   - Download from [ffmpeg.org](https://ffmpeg.org/download.html)
   - Add to system PATH
   - Verify: `ffmpeg -version`

### Usage

#### Web Interface (Recommended)

1. Start the web server:
```bash
python web_server.py
```

2. Open browser to `http://localhost:5000`

3. Click "Start Recording" to begin monitoring and recording

4. Click "Stop Recording" when done

5. View recordings and events in the Sessions page

#### Command Line

Monitor files only:
```bash
python main.py
```

Record with monitoring:
```bash
python start_recording.py -d 60 --fps 10
```

## Configuration

### Monitor Config (`config.json`)

```json
{
  "watch_directories": ["C:\\Users\\YourName\\Downloads"],
  "file_extensions": [".jpg", ".png", ".pdf", ".docx"],
  "ignore_patterns": ["*.tmp", "~*"]
}
```

### Recording Config (`config_recording.json`)

```json
{
  "default_fps": 10,
  "default_duration": 60,
  "video_quality": "medium"
}
```

## Project Structure

```
win_monitor/
├── core/              # Core monitoring modules
│   ├── monitor.py     # File event handler
│   ├── screen_recorder.py  # Screen recording
│   ├── upload_detector.py  # Upload detection
│   └── ...
├── web/               # Web interface
│   ├── static/        # CSS, JS files
│   └── *.html         # HTML templates
├── main.py            # File monitor entry
├── start_recording.py # Recording entry
├── web_server.py      # Web server
└── config.json        # Configuration
```

## Output Structure

Each recording session creates:

```
output/session_YYYYMMDD_HHMMSS/
├── video/
│   └── recording_*.mp4          # Screen recording
├── logs/
│   └── monitor_*.json           # Raw event logs
└── key_events/
    ├── key_events_*.json        # Extracted events
    └── summary_*.json           # Event statistics
```

## Advanced Features

### Upload Detection

The system automatically detects file uploads by:
- Monitoring window titles for upload indicators
- Tracking file dialog interactions
- Analyzing file operation patterns

### Event Filtering

Filter events by:
- Application name
- File type
- Time range
- Search keywords

### API Endpoints

- `POST /api/recording/start` - Start recording
- `POST /api/recording/stop` - Stop recording
- `GET /api/recording/status` - Get status
- `GET /api/sessions` - List sessions
- `GET /api/sessions/{id}` - Get session details

## Development

### Running Tests

```bash
python -m pytest tests/
```

### Code Structure

- `core/`: Core functionality modules
- `web/`: Frontend HTML/CSS/JS
- `web_server.py`: Flask backend

## Troubleshooting

### FFmpeg not found
Ensure FFmpeg is installed and added to PATH. Test with `ffmpeg -version`.

### Recording fails to start
Check that no other application is using the screen capture device.

### Video file corrupted
Ensure you wait for the recording process to complete before closing.

## License

MIT License - See LICENSE file for details

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

## Acknowledgments

- FFmpeg for video encoding
- Flask for web framework
- Watchdog for file system monitoring

## Contact

For issues and questions, please use the GitHub issues page.
