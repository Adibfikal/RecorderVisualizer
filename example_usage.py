"""
Example usage of the 3D Detection Visualizer

This script demonstrates different ways to visualize the 3D detection data.
"""

import os
from visualize_3d_detections import Detection3DVisualizer

def main():
    # Path to your JSON file
    json_file = "recording_20250724_004429_detection_detections.json"
    
    if not os.path.exists(json_file):
        print(f"Error: {json_file} not found!")
        return
    
    # Create visualizer instance
    visualizer = Detection3DVisualizer(json_file)
    
    # Load the data
    if not visualizer.load_data():
        return
    
    # Print summary of the data
    print("=== Data Summary ===")
    visualizer.print_summary()
    
    print("\n" + "="*50)
    print("Choose visualization option:")
    print("1. Static plot (all frames)")
    print("2. Static plot (first 10 frames)")
    print("3. Animated visualization")
    print("4. Just summary")
    
    choice = input("Enter your choice (1-4): ").strip()
    
    if choice == "1":
        print("Creating static 3D plot with all frames...")
        visualizer.plot_static_3d()
        
    elif choice == "2":
        print("Creating static 3D plot with first 10 frames...")
        visualizer.plot_static_3d(frame_indices=list(range(10)))
        
    elif choice == "3":
        print("Creating animated 3D visualization...")
        print("Note: Animation might take a while to load...")
        # Use every 5th frame for faster animation
        visualizer.animate_3d(frame_step=5, interval=200)
        
    elif choice == "4":
        print("Summary already displayed above.")
        
    else:
        print("Invalid choice. Showing static plot with all frames...")
        visualizer.plot_static_3d()

if __name__ == "__main__":
    main()
