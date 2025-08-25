"""
Autonomous Mapping Controller - Based on Simple Exploration Algorithm
Adds autonomous exploration capability to the manual mapping controller
"""

from controller import Robot, Keyboard
import math
import random

class AutoMappingController:
    def __init__(self):
        # Initialize robot
        self.robot = Robot()
        self.timestep = int(self.robot.getBasicTimeStep())
        
        # Get devices
        self.left_motor = self.robot.getDevice('left wheel motor')
        self.right_motor = self.robot.getDevice('right wheel motor')
        self.lidar = self.robot.getDevice('LDS-01')
        self.keyboard = Keyboard()
        
        # Enable devices
        self.left_motor.setPosition(float('inf'))
        self.right_motor.setPosition(float('inf'))
        self.left_motor.setVelocity(0.0)
        self.right_motor.setVelocity(0.0)
        self.lidar.enable(self.timestep)
        self.keyboard.enable(self.timestep)
        
        # GPS and compass (if available)
        try:
            self.gps = self.robot.getDevice('gps')
            self.gps.enable(self.timestep)
            self.has_gps = True
        except Exception:
            self.has_gps = False
            print("Warning: GPS not found")
        
        try:
            self.compass = self.robot.getDevice('compass')
            self.compass.enable(self.timestep)
            self.has_compass = True
        except Exception:
            self.has_compass = False
            print("Warning: Compass not found")
        
        # Simple data storage
        self.scan_data = []
        self.position_data = []
        self.step_count = 0
        
        # Autonomous exploration parameters - Extremely aggressive exploration settings
        self.mode = "auto"  # "auto" or "manual"
        self.exploration_time = float('inf')  # Infinite exploration until user presses Q
        self.obstacle_threshold = 0.3  # Obstacle detection threshold (meters) - further reduced
        self.turn_threshold = 0.1  # Turn threshold (extremely low, turn if any space available)
        self.min_safe_distance = 0.05  # Minimum safe distance (almost wall-hugging)
        self.force_turn_threshold = 0.25  # Forced turn threshold
        self.turn_time = 0  # Turn timer
        self.move_direction = 1  # 1=forward, -1=backward, 0=turning
        self.stuck_counter = 0  # Stuck counter
        self.exploration_direction = 1  # Exploration preference: 1=turn right, -1=turn left
        self.continuous_turn_time = 0  # Continuous turn time
        
        print("Autonomous mapping controller started successfully!")
        print("=== Extremely Aggressive Exploration Mode ===")
        print("Default: Autonomous exploration mode (extremely aggressive free algorithm)")
        print("Exploration time: Unlimited (until Q pressed to exit)")
        print(f"Obstacle threshold: {self.obstacle_threshold}m (extremely sensitive)")
        print(f"Turn threshold: {self.turn_threshold}m (extremely low, maximum exploration space)")
        print(f"Minimum safe distance: {self.min_safe_distance}m (almost wall-hugging)")
        print("M key: Toggle manual/auto mode")
        print("Manual mode: WASD control")
        print("Q: Exit and save data")
        print("====================")
    
    def get_robot_position(self):
        """Get robot position (if GPS available)"""
        if self.has_gps:
            gps_values = self.gps.getValues()
            return gps_values[0], gps_values[1]
        else:
            # Simple position estimation (based on step count)
            return self.step_count * 0.01, 0
    
    def get_robot_orientation(self):
        """Get robot orientation (if compass available)"""
        if self.has_compass:
            compass_values = self.compass.getValues()
            return math.atan2(compass_values[0], compass_values[1])
        else:
            return 0.0
    
    def get_sensor_distances(self):
        """Get sensor distance data"""
        lidar_data = self.lidar.getRangeImage()
        if lidar_data:
            num_points = len(lidar_data)
            front = lidar_data[num_points//2] if num_points > 0 else 999
            left = lidar_data[num_points//4] if num_points > 1 else 999
            right = lidar_data[3*num_points//4] if num_points > 2 else 999
            back = lidar_data[0] if num_points > 0 else 999
            
            # Handle infinity values, set to maximum detection range
            front = min(front, 5.0) if front != float('inf') else 5.0
            left = min(left, 5.0) if left != float('inf') else 5.0
            right = min(right, 5.0) if right != float('inf') else 5.0
            back = min(back, 5.0) if back != float('inf') else 5.0
            
            return front, left, right, back
        return 5.0, 5.0, 5.0, 5.0
    
    def collect_scan_data(self):
        """Collect LiDAR data"""
        front, left, right, back = self.get_sensor_distances()
        
        # Get position information
        x, y = self.get_robot_position()
        angle = self.get_robot_orientation()
        
        # Save data
        scan_record = {
            'step': self.step_count,
            'time': self.robot.getTime(),
            'position': (x, y),
            'angle': angle,
            'distances': {
                'front': front,
                'left': left,
                'right': right,
                'back': back
            },
            'min_distance': min([d for d in [front, left, right, back] if d != float('inf')]),
            'avg_distance': sum([d for d in [front, left, right, back] if d != float('inf')]) / 4
        }
        
        self.scan_data.append(scan_record)
        
        # Display information
        if self.step_count % 50 == 0:
            mode_str = "Auto" if self.mode == "auto" else "Manual"
            print(f"[{mode_str}] Steps: {self.step_count}, Position: ({x:.2f}, {y:.2f})")
            print(f"  Sensors: Front{front:.2f}m, Left{left:.2f}m, Right{right:.2f}m, Back{back:.2f}m")
            if self.mode == "auto":
                print(f"  Status: Stuck count{self.stuck_counter}, Exploration direction{'Right' if self.exploration_direction > 0 else 'Left'}")
                print(f"  Thresholds: Obstacle{self.obstacle_threshold}m, Turn{self.turn_threshold}m, Safe{self.min_safe_distance}m")
                print(f"  Continuous turn: {self.continuous_turn_time} steps")
    
    def simple_exploration_algorithm(self):
        """Extremely aggressive free exploration algorithm - maximize exploration space, force escape"""
        front, left, right, back = self.get_sensor_distances()
        
        left_speed = 0.0
        right_speed = 0.0
        
        # Extremely aggressive exploration strategy - never stop exploring
        if front > self.obstacle_threshold:
            # Front relatively safe, move forward quickly
            left_speed = right_speed = 3.0  # Increase forward speed
            self.move_direction = 1
            self.turn_time = 0
            self.stuck_counter = 0
            self.continuous_turn_time = 0
        elif front > self.min_safe_distance:
            # Front space small but still passable, move carefully
            left_speed = right_speed = 1.0
            self.stuck_counter = 0
        else:
            # Front blocked - immediately start forced exploration
            self.stuck_counter += 1
            self.continuous_turn_time += 1
            
            # Super lenient turn conditions - turn if any space available
            if right > self.turn_threshold:
                # Turn right - use higher speed to ensure escape
                left_speed = 3.0
                right_speed = -3.0
                self.exploration_direction = 1
                print(f"Right turn escape: Right space {right:.2f}m")
            elif left > self.turn_threshold:
                # Turn left - use higher speed to ensure escape
                left_speed = -3.0
                right_speed = 3.0
                self.exploration_direction = -1
                print(f"Left turn escape: Left space {left:.2f}m")
            elif right > 0.05:  # Extremely low threshold - turn if sensor detects any space
                # Force right turn even with minimal space
                left_speed = 2.5
                right_speed = -2.5
                print(f"Forced right turn: Minimal right space {right:.2f}m")
            elif left > 0.05:  # Extremely low threshold - turn if sensor detects any space  
                # Force left turn even with minimal space
                left_speed = -2.5
                right_speed = 2.5
                print(f"Forced left turn: Minimal left space {left:.2f}m")
            else:
                # Completely stuck - activate strongest escape mode
                if self.stuck_counter < 5:
                    # Quick reverse
                    left_speed = right_speed = -3.0
                    print(f"Quick reverse escape: Stuck for {self.stuck_counter} steps")
                elif self.stuck_counter < 15:
                    # Force large angle turn, ignore space constraints
                    if self.exploration_direction > 0:
                        left_speed = 4.0  # Use maximum turn speed
                        right_speed = -4.0
                        print("Forced right turn escape: Maximum speed")
                    else:
                        left_speed = -4.0
                        right_speed = 4.0
                        print("Forced left turn escape: Maximum speed")
                elif self.stuck_counter < 25:
                    # Reverse + turn combination
                    if self.stuck_counter % 2 == 0:
                        left_speed = right_speed = -2.5
                    else:
                        left_speed = 3.5 * self.exploration_direction
                        right_speed = -3.5 * self.exploration_direction
                    print("Reverse-turn combination escape")
                else:
                    # Change exploration direction and execute brute force escape
                    self.exploration_direction *= -1
                    left_speed = 5.0 * self.exploration_direction  # Use ultra-high speed
                    right_speed = -5.0 * self.exploration_direction
                    self.stuck_counter = 0
                    print("Brute force escape: Change direction, ultra-high speed")
        
        # More aggressive exploration direction changes
        if self.step_count % 50 == 0:  # Change direction more frequently
            self.exploration_direction *= -1
            print(f"Periodic exploration direction change: {'Right' if self.exploration_direction > 0 else 'Left'}")
        
        # Add more random exploration
        if self.step_count % 30 == 0 and random.random() > 0.5:  # More frequent random turns
            # Random powerful turn
            if random.random() > 0.5:
                left_speed = 3.5
                right_speed = -3.5
                print("Random right turn exploration")
            else:
                left_speed = -3.5
                right_speed = 3.5
                print("Random left turn exploration")
        
        # Prevent continuous turning too long - force forward
        if self.continuous_turn_time > 30:
            left_speed = right_speed = 2.0  # Force forward
            self.continuous_turn_time = 0
            print("Force forward to break turn cycle")
        
        return left_speed, right_speed
    
    def handle_input(self):
        """Handle input (keyboard or automatic algorithm)"""
        key = self.keyboard.getKey()
        
        # Check mode switch
        if key == ord('M') or key == ord('m'):
            self.mode = "manual" if self.mode == "auto" else "auto"
            mode_str = "Manual" if self.mode == "manual" else "Auto"
            print(f"Switched to {mode_str} mode")
        
        # Check exit
        if key == ord('Q') or key == ord('q'):
            print("Preparing to exit...")
            return False
        
        left_speed = 0.0
        right_speed = 0.0
        
        if self.mode == "auto":
            # Automatic exploration mode
            if self.step_count < self.exploration_time:
                left_speed, right_speed = self.simple_exploration_algorithm()
            else:
                print("Automatic exploration complete!")
                return False
        else:
            # Manual control mode
            if key == ord('W') or key == ord('w'):
                left_speed = right_speed = 2.0
                print("Forward")
            elif key == ord('S') or key == ord('s'):
                left_speed = right_speed = -2.0
                print("Backward")
            elif key == ord('A') or key == ord('a'):
                left_speed = -2.0
                right_speed = 2.0
                print("Turn left")
            elif key == ord('D') or key == ord('d'):
                left_speed = 2.0
                right_speed = -2.0
                print("Turn right")
            elif key == ord(' '):  # Space
                left_speed = right_speed = 0.0
                print("Stop")
        
        # Set motor speeds
        self.left_motor.setVelocity(left_speed)
        self.right_motor.setVelocity(right_speed)
        
        return True
    
    def save_simple_map(self):
        """Save simple map data - compatible with Task 2 particle filter localization"""
        if not self.scan_data:
            print("No data collected!")
            return
        
        # Create file compatible with manual mapping - Task 2 needs this filename
        filename = "simple_map_data.txt"
        
        try:
            with open(filename, 'w') as f:
                f.write("=== Autonomous Mapping Data ===\n")
                f.write(f"Total steps: {len(self.scan_data)}\n")
                f.write(f"Total time: {self.robot.getTime():.2f} seconds\n")
                f.write("Mapping method: Autonomous exploration algorithm\n")
                f.write("\n=== Scan Data ===\n")
                f.write("Step,Time,X,Y,Angle,Front,Left,Right,Back,MinDistance\n")
                
                for record in self.scan_data:
                    f.write(f"{record['step']},{record['time']:.2f},"
                           f"{record['position'][0]:.3f},{record['position'][1]:.3f},"
                           f"{record['angle']:.3f},"
                           f"{record['distances']['front']:.2f},"
                           f"{record['distances']['left']:.2f},"
                           f"{record['distances']['right']:.2f},"
                           f"{record['distances']['back']:.2f},"
                           f"{record['min_distance']:.2f}\n")
                
                # Statistics
                f.write("\n=== Statistics ===\n")
                all_distances = []
                for record in self.scan_data:
                    distances = record['distances']
                    for dist in distances.values():
                        if dist != float('inf') and dist > 0:
                            all_distances.append(dist)
                
                if all_distances:
                    f.write(f"Average distance: {sum(all_distances)/len(all_distances):.2f}m\n")
                    f.write(f"Minimum distance: {min(all_distances):.2f}m\n")
                    f.write(f"Maximum distance: {max(all_distances):.2f}m\n")
                    f.write(f"Valid measurements: {len(all_distances)}\n")
            
            print(f"Autonomous mapping data saved to: {filename}")
            print("   This file is fully compatible with Task 2 particle filter localization!")
            
            # Also create a timestamped backup file
            import time
            backup_filename = f"auto_map_backup_{int(time.time())}.txt"
            with open(backup_filename, 'w') as f:
                with open(filename, 'r') as source:
                    f.write(source.read())
            print(f"   Backup file: {backup_filename}")
            
            # Also create visualization file
            self.create_simple_visualization()
            print("Complete autonomous mapping files generated, including:")
            print("   - simple_map_data.txt (Task 2 compatible main file)")
            print(f"   - {backup_filename} (timestamped backup)")
            print("   - auto_map_visualization.txt (ASCII visualization)")  
            print("   - auto_map_image.ppm (image file for reports)")
            print("   Task 2 particle filter can now directly use these mapping results!")
            
        except Exception as e:
            print(f"Error saving file: {e}")
    
    def create_simple_visualization(self):
        """Create improved ASCII art map and PPM image - fix map generation logic"""
        try:
            # Create ASCII text map
            with open("auto_map_visualization.txt", 'w') as f:
                f.write("=== Autonomous Mapping Visualization ===\n")
                f.write("Legend: . = Free space, # = Obstacle, R = Robot path\n")
                f.write("Mapping method: Autonomous exploration algorithm (improved version)\n\n")
                
                # Improved grid map - dynamically calculate range
                grid_size = 60  # Increase grid for better resolution
                
                # First find actual coordinate range
                min_x = min_y = float('inf')
                max_x = max_y = float('-inf')
                
                for record in self.scan_data:
                    x, y = record['position']
                    min_x = min(min_x, x)
                    max_x = max(max_x, x)
                    min_y = min(min_y, y)
                    max_y = max(max_y, y)
                
                # Add margin
                margin = 2.0
                min_x -= margin
                max_x += margin
                min_y -= margin
                max_y += margin
                
                range_x = max_x - min_x
                range_y = max_y - min_y
                
                f.write(f"Map range: X[{min_x:.1f}, {max_x:.1f}], Y[{min_y:.1f}, {max_y:.1f}]\n")
                f.write(f"Grid size: {grid_size}x{grid_size}\n\n")
                
                grid = [['.' for _ in range(grid_size)] for _ in range(grid_size)]
                
                # Mark robot path and correctly calculate obstacle positions
                for record in self.scan_data[::2]:  # Take every 2nd record to reduce density
                    x, y = record['position']
                    angle = record['angle']
                    
                    # Convert to grid coordinates - use actual range
                    grid_x = int((x - min_x) / range_x * (grid_size - 1))
                    grid_y = int((y - min_y) / range_y * (grid_size - 1))
                    
                    # Mark robot path
                    if 0 <= grid_x < grid_size and 0 <= grid_y < grid_size:
                        grid[grid_y][grid_x] = 'R'
                    
                    # Correctly infer obstacle positions from sensor data
                    distances = record['distances']
                    
                    # Front obstacle
                    if distances['front'] < 1.5:  # Obstacle within 1.5m
                        obs_x = x + distances['front'] * math.cos(angle)
                        obs_y = y + distances['front'] * math.sin(angle)
                        obs_grid_x = int((obs_x - min_x) / range_x * (grid_size - 1))
                        obs_grid_y = int((obs_y - min_y) / range_y * (grid_size - 1))
                        if 0 <= obs_grid_x < grid_size and 0 <= obs_grid_y < grid_size:
                            grid[obs_grid_y][obs_grid_x] = '#'
                    
                    # Left obstacle
                    if distances['left'] < 1.5:
                        left_angle = angle + math.pi/2
                        obs_x = x + distances['left'] * math.cos(left_angle)
                        obs_y = y + distances['left'] * math.sin(left_angle)
                        obs_grid_x = int((obs_x - min_x) / range_x * (grid_size - 1))
                        obs_grid_y = int((obs_y - min_y) / range_y * (grid_size - 1))
                        if 0 <= obs_grid_x < grid_size and 0 <= obs_grid_y < grid_size:
                            grid[obs_grid_y][obs_grid_x] = '#'
                    
                    # Right obstacle
                    if distances['right'] < 1.5:
                        right_angle = angle - math.pi/2
                        obs_x = x + distances['right'] * math.cos(right_angle)
                        obs_y = y + distances['right'] * math.sin(right_angle)
                        obs_grid_x = int((obs_x - min_x) / range_x * (grid_size - 1))
                        obs_grid_y = int((obs_y - min_y) / range_y * (grid_size - 1))
                        if 0 <= obs_grid_x < grid_size and 0 <= obs_grid_y < grid_size:
                            grid[obs_grid_y][obs_grid_x] = '#'
                    
                    # Back obstacle
                    if distances['back'] < 1.5:
                        back_angle = angle + math.pi
                        obs_x = x + distances['back'] * math.cos(back_angle)
                        obs_y = y + distances['back'] * math.sin(back_angle)
                        obs_grid_x = int((obs_x - min_x) / range_x * (grid_size - 1))
                        obs_grid_y = int((obs_y - min_y) / range_y * (grid_size - 1))
                        if 0 <= obs_grid_x < grid_size and 0 <= obs_grid_y < grid_size:
                            grid[obs_grid_y][obs_grid_x] = '#'
                
                # Print grid (show more rows for observation)
                for i, row in enumerate(grid):
                    if i < 30:  # Show first 30 rows
                        f.write(''.join(row) + '\n')
                    elif i == 30:
                        f.write("... (remaining rows omitted, see complete map in PPM image file)\n")
                        break
                
                # Statistics
                robot_count = sum(row.count('R') for row in grid)
                obstacle_count = sum(row.count('#') for row in grid)
                free_count = sum(row.count('.') for row in grid)
                
                f.write("\nMap statistics:\n")
                f.write(f"Robot path points: {robot_count}\n")
                f.write(f"Obstacle points: {obstacle_count}\n")
                f.write(f"Free space points: {free_count}\n")
                f.write(f"Autonomous exploration visited {len(self.scan_data)} positions\n")
            
            print("Autonomous mapping visualization saved to: auto_map_visualization.txt")
            
            # Create improved PPM image file
            self.create_ppm_image(grid)
            
        except Exception as e:
            print(f"Error creating visualization: {e}")
            import traceback
            traceback.print_exc()
    
    def create_ppm_image(self, grid):
        """Create improved PPM format map image (no external libraries needed)"""
        try:
            grid_size = len(grid)
            pixel_size = 8  # Each grid cell corresponds to 8x8 pixels (slightly reduced for larger grid)
            img_size = grid_size * pixel_size
            
            with open("auto_map_image.ppm", 'w') as f:
                # PPM header
                f.write("P3\n")
                f.write("# Auto-generated map from exploration algorithm\n")
                f.write(f"{img_size} {img_size}\n")
                f.write("255\n")
                
                # Generate pixel data
                for grid_y in range(grid_size):
                    for pixel_y in range(pixel_size):
                        for grid_x in range(grid_size):
                            cell = grid[grid_y][grid_x]
                            
                            # Set colors - improved color scheme
                            if cell == '#':  # Obstacle - dark blue (more visible)
                                color = "0 0 128"
                            elif cell == 'R':  # Robot path - bright red
                                color = "255 0 0"
                            else:  # Free space - light gray (easier to see than pure white)
                                color = "240 240 240"
                            
                            # Repeat each grid cell pixel_size times
                            for pixel_x in range(pixel_size):
                                f.write(f"{color} ")
                        f.write("\n")
            
            print("Autonomous mapping image saved to: auto_map_image.ppm")
            print("Tip: Robot path is red, obstacles are dark blue, free space is light gray")
            print(f"Image size: {img_size}x{img_size} pixels")
            
        except Exception as e:
            print(f"Error creating PPM image: {e}")
            import traceback
            traceback.print_exc()
    
    def run(self):
        """Main loop"""
        print("Starting autonomous mapping! Default autonomous exploration, press M to switch to manual mode...")
        
        try:
            while self.robot.step(self.timestep) != -1:
                # Handle input (automatic or manual)
                if not self.handle_input():
                    break
                
                # Collect sensor data
                self.collect_scan_data()
                
                # Increment step counter
                self.step_count += 1
        
        except KeyboardInterrupt:
            print("User interrupted program")
        except Exception as e:
            print(f"Error during program execution: {e}")
        finally:
            # Save data
            print("Saving autonomous mapping data...")
            self.save_simple_map()
            print("Autonomous mapping complete!")

# Main program
if __name__ == "__main__":
    try:
        controller = AutoMappingController()
        controller.run()
    except Exception as e:
        print(f"Controller startup failed: {e}")
        print("Please check Webots environment settings")
