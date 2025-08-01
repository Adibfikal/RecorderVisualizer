# 3D Detection Visualizer

This Python script reads JSON recording files containing 3D object detection data and creates visualizations of the detected objects' 3D coordinates over time.

## Features

- **Static 3D Plots**: Visualize all detections across selected frames
- **Animated Visualization**: Watch detections change over time
- **Data Summary**: Get statistics about the recording
- **Multiple Classes**: Different object classes are color-coded
- **Tracker IDs**: Shows object tracking information
- **Timestamp Support**: Displays human-readable timestamps

## Installation

1. Install the required dependencies:
```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install matplotlib numpy
```

## Usage

### Command Line Interface

```bash
# Basic usage - static plot with all frames
python visualize_3d_detections.py recording_20250724_004429_detection_detections.json

# Show only summary
python visualize_3d_detections.py recording_20250724_004429_detection_detections.json --mode summary

# Create animation
python visualize_3d_detections.py recording_20250724_004429_detection_detections.json --mode animate

# Static plot with specific frames
python visualize_3d_detections.py recording_20250724_004429_detection_detections.json --mode static --frames 0 10 20

# Animation with custom settings
python visualize_3d_detections.py recording_20250724_004429_detection_detections.json --mode animate --frame-step 5 --interval 200

# Save plot to file
python visualize_3d_detections.py recording_20250724_004429_detection_detections.json --save plot.png

# Save animation to file
python visualize_3d_detections.py recording_20250724_004429_detection_detections.json --mode animate --save animation.gif
```

### Interactive Example

Run the interactive example:
```bash
python example_usage.py
```

### Programmatic Usage

```python
from visualize_3d_detections import Detection3DVisualizer

# Create visualizer
visualizer = Detection3DVisualizer("your_file.json")

# Load data
visualizer.load_data()

# Print summary
visualizer.print_summary()

# Create static plot
visualizer.plot_static_3d()

# Create animation
visualizer.animate_3d(frame_step=2, interval=150)
```

## JSON File Format

The script expects JSON files with the following structure:

```json
{
  "total_frames": 539,
  "model_path": "path/to/model.pt",
  "config": {...},
  "frames": [
    {
      "frame_number": 0,
      "timestamp": 1753292669.9109826,
      "processing_time_ms": 46.89,
      "detections": [
        {
          "tracker_id": 257,
          "class_id": 0,
          "class_name": "three",
          "confidence": 0.843,
          "bbox": [x1, y1, x2, y2],
          "depth_mm": 341.36,
          "depth_m": 0.341,
          "position_3d": {
            "x": -0.015,
            "y": -0.017,
            "z": 0.341,
            "azimuth": -2.563,
            "elevation": 2.931,
            "valid": true
          }
        }
      ]
    }
  ]
}
```

## Command Line Arguments

- `json_file`: Path to the JSON detection file (required)
- `--mode`: Visualization mode (`static`, `animate`, `summary`)
- `--frames`: Specific frame numbers to visualize (for static mode)
- `--frame-step`: Frame step for animation (default: 1)
- `--interval`: Animation interval in milliseconds (default: 100)
- `--save`: Path to save the plot/animation

## Output

- **Static plots**: Show all detections as colored points in 3D space
- **Animations**: Show how detections move and change over time
- **Summary**: Displays statistics including total frames, detections, classes, and recording duration

## Tips

1. For large datasets, use `--frame-step` to skip frames in animations
2. Increase `--interval` to slow down animations
3. Use specific `--frames` to focus on interesting time periods
4. Save animations as GIF for easy sharing
5. The coordinate system follows the camera/sensor reference frame where:
   - X: Left-right (negative = left, positive = right)
   - Y: Up-down (negative = down, positive = up)  
   - Z: Depth (distance from camera)

## Troubleshooting

- **File not found**: Check the path to your JSON file
- **No valid 3D positions**: Ensure your detections have `valid: true` in position_3d
- **Empty plots**: Check if your JSON file contains detection data
- **Slow animations**: Increase `frame_step` or reduce the number of frames
