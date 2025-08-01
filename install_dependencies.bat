@echo off
echo Installing required Python packages for 3D Detection Visualizer...
echo.

pip install matplotlib numpy

echo.
echo Installation complete!
echo.
echo You can now run the visualizer using:
echo   python visualize_3d_detections.py recording_20250724_004429_detection_detections.json
echo.
echo Or run the interactive example:
echo   python example_usage.py
echo.
pause
