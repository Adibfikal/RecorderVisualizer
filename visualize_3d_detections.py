import json
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import matplotlib.animation as animation
import matplotlib.cm as cm
from matplotlib.lines import Line2D
from datetime import datetime
import argparse
import os

class Detection3DVisualizer:
    def __init__(self, json_file_path):
        """
        Initialize the visualizer with the JSON detection file.
        
        Args:
            json_file_path (str): Path to the JSON file containing detection data
        """
        self.json_file_path = json_file_path
        self.data = None
        self.frames_data = []
        
    def load_data(self):
        """Load and parse the JSON detection data."""
        try:
            with open(self.json_file_path, 'r') as file:
                self.data = json.load(file)
            
            print(f"Loaded data with {self.data['total_frames']} frames")
            print(f"Model: {self.data['model_path']}")
            
            # Extract frame data
            self.frames_data = self.data['frames']
            print(f"Successfully loaded {len(self.frames_data)} frames")
            
        except FileNotFoundError:
            print(f"Error: File {self.json_file_path} not found")
            return False
        except json.JSONDecodeError:
            print(f"Error: Invalid JSON format in {self.json_file_path}")
            return False
        except Exception as e:
            print(f"Error loading data: {str(e)}")
            return False
        
        return True
    
    def extract_3d_positions(self, frame_data):
        """
        Extract valid 3D positions from a frame.
        
        Args:
            frame_data (dict): Frame data containing detections
            
        Returns:
            tuple: (x_coords, y_coords, z_coords, tracker_ids, class_names)
        """
        x_coords = []
        y_coords = []
        z_coords = []
        tracker_ids = []
        class_names = []
        
        for detection in frame_data.get('detections', []):
            pos_3d = detection.get('position_3d', {})
            if pos_3d.get('valid', False):
                x_coords.append(pos_3d['x'])
                y_coords.append(pos_3d['y'])
                z_coords.append(pos_3d['z'])
                tracker_ids.append(detection['tracker_id'])
                class_names.append(detection['class_name'])
        
        return np.array(x_coords), np.array(y_coords), np.array(z_coords), tracker_ids, class_names
    
    def plot_static_3d(self, frame_indices=None, save_path=None):
        """
        Create a static 3D plot showing all detections across specified frames.
        
        Args:
            frame_indices (list): List of frame indices to plot. If None, plot all frames.
            save_path (str): Path to save the plot. If None, display the plot.
        """
        if not self.data:
            print("No data loaded. Call load_data() first.")
            return
        
        fig = plt.figure(figsize=(12, 8))
        ax = fig.add_subplot(111, projection='3d')
        
        # Color map for different classes
        colors = cm.get_cmap('tab10')(np.linspace(0, 1, 10))
        class_color_map = {}
        
        if frame_indices is None:
            frame_indices = range(len(self.frames_data))
        
        all_x, all_y, all_z = [], [], []
        
        for frame_idx in frame_indices:
            if frame_idx >= len(self.frames_data):
                continue
                
            frame = self.frames_data[frame_idx]
            x_coords, y_coords, z_coords, tracker_ids, class_names = self.extract_3d_positions(frame)
            
            all_x.extend(x_coords)
            all_y.extend(y_coords)
            all_z.extend(z_coords)
            
            # Plot each detection
            plotted_classes = set()
            for i, (x, y, z, tracker_id, class_name) in enumerate(zip(x_coords, y_coords, z_coords, tracker_ids, class_names)):
                if class_name not in class_color_map:
                    class_color_map[class_name] = colors[len(class_color_map) % len(colors)]
                
                # Only add label for the first occurrence of each class
                label = class_name if class_name not in plotted_classes else ""
                if class_name not in plotted_classes:
                    plotted_classes.add(class_name)
                
                ax.scatter(x, y, z, c=[class_color_map[class_name]], 
                          s=50, alpha=0.6, label=label)
        
        # Set labels and title
        ax.set_xlabel('X (meters)')
        ax.set_ylabel('Y (meters)')
        ax.set_zlabel('Z (meters)')
        ax.set_title(f'3D Object Detections\nFrames: {frame_indices[0] if frame_indices else "All"} - {frame_indices[-1] if frame_indices else "All"}')
        
        # Set equal aspect ratio
        if all_x and all_y and all_z:
            max_range = np.array([np.max(all_x) - np.min(all_x), 
                                 np.max(all_y) - np.min(all_y), 
                                 np.max(all_z) - np.min(all_z)]).max() / 2.0
            mid_x = (np.max(all_x) + np.min(all_x)) * 0.5
            mid_y = (np.max(all_y) + np.min(all_y)) * 0.5
            mid_z = (np.max(all_z) + np.min(all_z)) * 0.5
            
            ax.set_xlim(mid_x - max_range, mid_x + max_range)
            ax.set_ylim(mid_y - max_range, mid_y + max_range)
            ax.set_zlim(mid_z - max_range, mid_z + max_range)
        
        # Add legend
        handles, labels = ax.get_legend_handles_labels()
        if handles:
            by_label = dict(zip(labels, handles))
            ax.legend(by_label.values(), by_label.keys())
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Plot saved to {save_path}")
        else:
            plt.show()
    
    def plot_static_2d(self, frame_indices=None, save_path=None, view='xy'):
        """
        Create a static 2D plot showing all detections across specified frames.
        
        Args:
            frame_indices (list): List of frame indices to plot. If None, plot all frames.
            save_path (str): Path to save the plot. If None, display the plot.
            view (str): 2D view plane ('xy', 'xz', 'yz')
        """
        if not self.data:
            print("No data loaded. Call load_data() first.")
            return
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # Color map for different classes
        colors = cm.get_cmap('tab10')(np.linspace(0, 1, 10))
        class_color_map = {}
        
        if frame_indices is None:
            frame_indices = range(len(self.frames_data))
        
        # Initialize labels
        xlabel, ylabel = 'X (meters)', 'Y (meters)'
        
        for frame_idx in frame_indices:
            if frame_idx >= len(self.frames_data):
                continue
                
            frame = self.frames_data[frame_idx]
            x_coords, y_coords, z_coords, tracker_ids, class_names = self.extract_3d_positions(frame)
            
            # Select coordinates based on view
            if view == 'xy':
                coord1, coord2 = x_coords, y_coords
                xlabel, ylabel = 'X (meters)', 'Y (meters)'
            elif view == 'xz':
                coord1, coord2 = x_coords, z_coords
                xlabel, ylabel = 'X (meters)', 'Z (meters)'
            elif view == 'yz':
                coord1, coord2 = y_coords, z_coords
                xlabel, ylabel = 'Y (meters)', 'Z (meters)'
            else:
                coord1, coord2 = x_coords, y_coords
                xlabel, ylabel = 'X (meters)', 'Y (meters)'
            
            # Plot each detection
            plotted_classes = set()
            for i, (c1, c2, tracker_id, class_name) in enumerate(zip(coord1, coord2, tracker_ids, class_names)):
                if class_name not in class_color_map:
                    class_color_map[class_name] = colors[len(class_color_map) % len(colors)]
                
                # Only add label for the first occurrence of each class
                label = class_name if class_name not in plotted_classes else ""
                if class_name not in plotted_classes:
                    plotted_classes.add(class_name)
                
                ax.scatter(c1, c2, c=class_color_map[class_name], 
                          s=50, alpha=0.6, label=label)
        
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.set_title(f'2D Object Detections ({view.upper()} view)\nFrames: {frame_indices[0] if frame_indices else "All"} - {frame_indices[-1] if frame_indices else "All"}')
        ax.grid(True, alpha=0.3)
        ax.set_aspect('equal')
        
        # Add legend
        handles, labels = ax.get_legend_handles_labels()
        if handles:
            by_label = dict(zip(labels, handles))
            ax.legend(by_label.values(), by_label.keys())
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Plot saved to {save_path}")
        else:
            plt.show()

    def animate_3d(self, frame_step=1, interval=100, save_animation=None):
        """
        Create an animated 3D plot showing detections over time.
        
        Args:
            frame_step (int): Step between frames to animate
            interval (int): Time between frames in milliseconds
            save_animation (str): Path to save animation as GIF/MP4. If None, display animation.
        """
        if not self.data:
            print("No data loaded. Call load_data() first.")
            return
        
        fig = plt.figure(figsize=(12, 8))
        ax = fig.add_subplot(111, projection='3d')
        
        # Color map for different classes
        colors = cm.get_cmap('tab10')(np.linspace(0, 1, 10))
        class_color_map = {}
        
        # Calculate plot bounds from all data
        all_x, all_y, all_z = [], [], []
        for frame in self.frames_data[::frame_step]:
            x_coords, y_coords, z_coords, _, _ = self.extract_3d_positions(frame)
            all_x.extend(x_coords)
            all_y.extend(y_coords)
            all_z.extend(z_coords)
        
        if not all_x:
            print("No valid 3D positions found in the data.")
            return
        
        max_range = np.array([np.max(all_x) - np.min(all_x), 
                             np.max(all_y) - np.min(all_y), 
                             np.max(all_z) - np.min(all_z)]).max() / 2.0
        mid_x = (np.max(all_x) + np.min(all_x)) * 0.5
        mid_y = (np.max(all_y) + np.min(all_y)) * 0.5
        mid_z = (np.max(all_z) + np.min(all_z)) * 0.5
        
        def animate_frame(frame_idx):
            ax.clear()
            
            if frame_idx * frame_step >= len(self.frames_data):
                return []
            
            frame = self.frames_data[frame_idx * frame_step]
            x_coords, y_coords, z_coords, tracker_ids, class_names = self.extract_3d_positions(frame)
            
            artists = []
            
            # Plot each detection
            for i, (x, y, z, tracker_id, class_name) in enumerate(zip(x_coords, y_coords, z_coords, tracker_ids, class_names)):
                if class_name not in class_color_map:
                    class_color_map[class_name] = colors[len(class_color_map) % len(colors)]
                
                scatter = ax.scatter(x, y, z, c=[class_color_map[class_name]], 
                          s=100, alpha=0.8, label=class_name)
                artists.append(scatter)
                
                # Add tracker ID as text
                text = ax.text(x, y, z, f'  {tracker_id}')
                artists.append(text)
            
            # Set labels and title
            ax.set_xlabel('X (meters)')
            ax.set_ylabel('Y (meters)')
            ax.set_zlabel('Z (meters)')
            
            # Convert timestamp to readable format
            timestamp = frame['timestamp']
            readable_time = datetime.fromtimestamp(timestamp).strftime('%H:%M:%S.%f')[:-3]
            
            ax.set_title(f'Frame {frame["frame_number"]} - Time: {readable_time}\n'
                        f'Detections: {len(x_coords)}')
            
            # Set consistent bounds
            ax.set_xlim(mid_x - max_range, mid_x + max_range)
            ax.set_ylim(mid_y - max_range, mid_y + max_range)
            ax.set_zlim(mid_z - max_range, mid_z + max_range)
            
            # Add legend for unique classes in current frame
            if class_names:
                unique_classes = list(set(class_names))
                legend_handles = []
                legend_labels = []
                for class_name in unique_classes:
                    legend_handles.append(Line2D([0], [0], marker='o', color='w', 
                                                   markerfacecolor=class_color_map[class_name], 
                                                   markersize=8))
                    legend_labels.append(class_name)
                ax.legend(legend_handles, legend_labels, loc='upper right')
            
            return artists
        
        # Create animation
        frames_to_animate = len(self.frames_data) // frame_step
        anim = animation.FuncAnimation(fig, animate_frame, frames=frames_to_animate, 
                                     interval=interval, repeat=True, blit=False)
        
        if save_animation:
            if save_animation.endswith('.gif'):
                anim.save(save_animation, writer='pillow', fps=10)
            elif save_animation.endswith('.mp4'):
                anim.save(save_animation, writer='ffmpeg', fps=10)
            print(f"Animation saved to {save_animation}")
        else:
            plt.show()
    
    def animate_2d_3d_sidebyside(self, frame_step=1, interval=100, view_2d='xy', save_animation=None):
        """
        Create side-by-side 2D and 3D animations showing detections over time.
        
        Args:
            frame_step (int): Step between frames to animate
            interval (int): Time between frames in milliseconds
            view_2d (str): 2D view plane ('xy', 'xz', 'yz')
            save_animation (str): Path to save animation as GIF/MP4. If None, display animation.
        """
        if not self.data:
            print("No data loaded. Call load_data() first.")
            return
        
        fig = plt.figure(figsize=(20, 8))
        
        # Create 2D subplot
        ax_2d = fig.add_subplot(121)
        
        # Create 3D subplot
        ax_3d = fig.add_subplot(122, projection='3d')
        
        # Color map for different classes
        colors = cm.get_cmap('tab10')(np.linspace(0, 1, 10))
        class_color_map = {}
        
        # Calculate plot bounds from all data
        all_x, all_y, all_z = [], [], []
        for frame in self.frames_data[::frame_step]:
            x_coords, y_coords, z_coords, _, _ = self.extract_3d_positions(frame)
            all_x.extend(x_coords)
            all_y.extend(y_coords)
            all_z.extend(z_coords)
        
        if not all_x:
            print("No valid 3D positions found in the data.")
            return
        
        # 3D plot bounds
        max_range = np.array([np.max(all_x) - np.min(all_x), 
                             np.max(all_y) - np.min(all_y), 
                             np.max(all_z) - np.min(all_z)]).max() / 2.0
        mid_x = (np.max(all_x) + np.min(all_x)) * 0.5
        mid_y = (np.max(all_y) + np.min(all_y)) * 0.5
        mid_z = (np.max(all_z) + np.min(all_z)) * 0.5
        
        # 2D plot bounds - initialize default values
        xlabel_2d, ylabel_2d = 'X (meters)', 'Y (meters)'
        mid_c1, mid_c2 = mid_x, mid_y
        range_c1, range_c2 = np.max(all_x) - np.min(all_x), np.max(all_y) - np.min(all_y)
        
        if view_2d == 'xy':
            coord1_all, coord2_all = all_x, all_y
            xlabel_2d, ylabel_2d = 'X (meters)', 'Y (meters)'
            mid_c1, mid_c2 = mid_x, mid_y
            range_c1 = np.max(all_x) - np.min(all_x)
            range_c2 = np.max(all_y) - np.min(all_y)
        elif view_2d == 'xz':
            coord1_all, coord2_all = all_x, all_z
            xlabel_2d, ylabel_2d = 'X (meters)', 'Z (meters)'
            mid_c1, mid_c2 = mid_x, mid_z
            range_c1 = np.max(all_x) - np.min(all_x)
            range_c2 = np.max(all_z) - np.min(all_z)
        elif view_2d == 'yz':
            coord1_all, coord2_all = all_y, all_z
            xlabel_2d, ylabel_2d = 'Y (meters)', 'Z (meters)'
            mid_c1, mid_c2 = mid_y, mid_z
            range_c1 = np.max(all_y) - np.min(all_y)
            range_c2 = np.max(all_z) - np.min(all_z)
        
        max_range_2d = max(range_c1, range_c2) / 2.0
        
        def animate_frame(frame_idx):
            # Clear both axes
            ax_2d.clear()
            ax_3d.clear()
            
            if frame_idx * frame_step >= len(self.frames_data):
                return []
            
            frame = self.frames_data[frame_idx * frame_step]
            x_coords, y_coords, z_coords, tracker_ids, class_names = self.extract_3d_positions(frame)
            
            artists = []
            
            # Initialize 2D coordinates - default to xy view
            coord1, coord2 = x_coords, y_coords
            
            # 2D Plot coordinate selection
            if view_2d == 'xy':
                coord1, coord2 = x_coords, y_coords
            elif view_2d == 'xz':
                coord1, coord2 = x_coords, z_coords
            elif view_2d == 'yz':
                coord1, coord2 = y_coords, z_coords
            
            for i, (c1, c2, x, y, z, tracker_id, class_name) in enumerate(zip(coord1, coord2, x_coords, y_coords, z_coords, tracker_ids, class_names)):
                if class_name not in class_color_map:
                    class_color_map[class_name] = colors[len(class_color_map) % len(colors)]
                
                # 2D scatter
                scatter_2d = ax_2d.scatter(c1, c2, c=class_color_map[class_name], 
                                         s=100, alpha=0.8)
                artists.append(scatter_2d)
                
                # Add tracker ID as text for 2D
                text_2d = ax_2d.text(c1, c2, f'  {tracker_id}', fontsize=8)
                artists.append(text_2d)
                
                # 3D scatter
                scatter_3d = ax_3d.scatter(x, y, z, c=[class_color_map[class_name]], 
                                         s=100, alpha=0.8)
                artists.append(scatter_3d)
                
                # Add tracker ID as text for 3D
                text_3d = ax_3d.text(x, y, z, f'  {tracker_id}')
                artists.append(text_3d)
            
            # Set 2D plot properties
            ax_2d.set_xlabel(xlabel_2d)
            ax_2d.set_ylabel(ylabel_2d)
            ax_2d.set_title(f'2D View ({view_2d.upper()})')
            ax_2d.grid(True, alpha=0.3)
            ax_2d.set_aspect('equal')
            
            # Set consistent 2D bounds
            ax_2d.set_xlim(mid_c1 - max_range_2d, mid_c1 + max_range_2d)
            ax_2d.set_ylim(mid_c2 - max_range_2d, mid_c2 + max_range_2d)
            
            # Set 3D plot properties
            ax_3d.set_xlabel('X (meters)')
            ax_3d.set_ylabel('Y (meters)')
            ax_3d.set_zlabel('Z (meters)')
            ax_3d.set_title('3D View')
            
            # Set consistent 3D bounds
            ax_3d.set_xlim(mid_x - max_range, mid_x + max_range)
            ax_3d.set_ylim(mid_y - max_range, mid_y + max_range)
            ax_3d.set_zlim(mid_z - max_range, mid_z + max_range)
            
            # Convert timestamp to readable format
            timestamp = frame['timestamp']
            readable_time = datetime.fromtimestamp(timestamp).strftime('%H:%M:%S.%f')[:-3]
            
            # Add main title
            fig.suptitle(f'Frame {frame["frame_number"]} - Time: {readable_time} - Detections: {len(x_coords)}', 
                        fontsize=14, y=0.95)
            
            # Add legend for unique classes in current frame
            if class_names:
                unique_classes = list(set(class_names))
                legend_handles = []
                legend_labels = []
                for class_name in unique_classes:
                    legend_handles.append(Line2D([0], [0], marker='o', color='w', 
                                                   markerfacecolor=class_color_map[class_name], 
                                                   markersize=8))
                    legend_labels.append(class_name)
                
                # Add legend to the 2D plot
                ax_2d.legend(legend_handles, legend_labels, loc='upper right')
            
            return artists
        
        # Create animation
        frames_to_animate = len(self.frames_data) // frame_step
        anim = animation.FuncAnimation(fig, animate_frame, frames=frames_to_animate, 
                                     interval=interval, repeat=True, blit=False)
        
        plt.tight_layout()
        
        if save_animation:
            if save_animation.endswith('.gif'):
                anim.save(save_animation, writer='pillow', fps=10)
            elif save_animation.endswith('.mp4'):
                anim.save(save_animation, writer='ffmpeg', fps=10)
            print(f"Animation saved to {save_animation}")
        else:
            plt.show()

    def print_summary(self):
        """Print a summary of the detection data."""
        if not self.data:
            print("No data loaded. Call load_data() first.")
            return
        
        print("\n=== Detection Data Summary ===")
        print(f"Total frames: {self.data['total_frames']}")
        print(f"Model: {os.path.basename(self.data['model_path'])}")
        print(f"Config: {self.data['config']}")
        
        # Analyze detections
        total_detections = 0
        class_counts = {}
        valid_3d_count = 0
        
        timestamps = []
        
        for frame in self.frames_data:
            timestamps.append(frame['timestamp'])
            detections = frame.get('detections', [])
            total_detections += len(detections)
            
            for detection in detections:
                class_name = detection['class_name']
                class_counts[class_name] = class_counts.get(class_name, 0) + 1
                
                if detection.get('position_3d', {}).get('valid', False):
                    valid_3d_count += 1
        
        print(f"\nTotal detections: {total_detections}")
        print(f"Valid 3D positions: {valid_3d_count}")
        print(f"Detection classes: {dict(class_counts)}")
        
        if timestamps:
            duration = max(timestamps) - min(timestamps)
            print(f"Recording duration: {duration:.2f} seconds")
            print(f"Average FPS: {len(self.frames_data) / duration:.2f}")


def main():
    parser = argparse.ArgumentParser(description='Visualize 3D detections from JSON recording file')
    parser.add_argument('json_file', help='Path to the JSON detection file')
    parser.add_argument('--mode', choices=['static', 'animate', 'sidebyside', 'summary'], default='static',
                       help='Visualization mode (default: static)')
    parser.add_argument('--frames', nargs='+', type=int,
                       help='Specific frame numbers to visualize (for static mode)')
    parser.add_argument('--frame-step', type=int, default=1,
                       help='Frame step for animation (default: 1)')
    parser.add_argument('--interval', type=int, default=100,
                       help='Animation interval in ms (default: 100)')
    parser.add_argument('--view-2d', choices=['xy', 'xz', 'yz'], default='xy',
                       help='2D view plane for sidebyside mode (default: xy)')
    parser.add_argument('--save', type=str,
                       help='Path to save the plot/animation')
    
    args = parser.parse_args()
    
    # Create visualizer
    visualizer = Detection3DVisualizer(args.json_file)
    
    # Load data
    if not visualizer.load_data():
        return
    
    # Print summary
    visualizer.print_summary()
    
    # Visualize based on mode
    if args.mode == 'static':
        visualizer.plot_static_3d(frame_indices=args.frames, save_path=args.save)
    elif args.mode == 'animate':
        visualizer.animate_3d(frame_step=args.frame_step, interval=args.interval, 
                             save_animation=args.save)
    elif args.mode == 'sidebyside':
        visualizer.animate_2d_3d_sidebyside(frame_step=args.frame_step, interval=args.interval,
                                           view_2d=args.view_2d, save_animation=args.save)
    elif args.mode == 'summary':
        pass  # Summary already printed


if __name__ == "__main__":
    # If no command line arguments, run with the default file
    import sys
    if len(sys.argv) == 1:
        # Default usage for the current file
        json_file = "recording_20250724_004429_detection_detections.json"
        if os.path.exists(json_file):
            visualizer = Detection3DVisualizer(json_file)
            if visualizer.load_data():
                visualizer.print_summary()
                print("\nCreating static 3D visualization...")
                visualizer.plot_static_3d()
        else:
            print(f"File {json_file} not found in current directory.")
            print("Usage: python visualize_3d_detections.py <json_file> [options]")
    else:
        main()
