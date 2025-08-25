"""
Simple Particle Filter Localization Controller - No External Dependencies Version
Robot localization based on maps generated from mapping phase
"""

from controller import Robot, Keyboard
import math
import random

class Particle:
    """Particle class - represents robot's possible position and orientation"""
    def __init__(self, x=0, y=0, theta=0, weight=1.0):
        self.x = x          # X coordinate
        self.y = y          # Y coordinate  
        self.theta = theta  # Orientation angle
        self.weight = weight # Weight

class SimpleParticleFilter:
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
        
        # GPS for verification (not used for actual localization)
        try:
            self.gps = self.robot.getDevice('gps')
            self.gps.enable(self.timestep)
            self.has_gps = True
        except Exception:
            self.has_gps = False
        
        # Particle filter parameters
        self.num_particles = 100  # Number of particles
        self.particles = []
        
        # Simple map data (based on Task 1 results)
        self.map_data = self.load_simple_map()
        
        # Initialize particles
        self.initialize_particles()
        
        # Estimated position
        self.estimated_x = 0
        self.estimated_y = 0
        self.estimated_theta = 0
        
        self.step_count = 0
        self.localization_results = []
        
        print("Particle filter localization controller started successfully!")
        print("=== Control Instructions ===")
        print("W: Forward")
        print("S: Backward") 
        print("A: Turn Left")
        print("D: Turn Right")
        print("Space: Stop")
        print("Q: Exit and Save Results")
        print("==================")
    
    def load_simple_map(self):
        """Load map data from Task 1 mapping results - supports both manual and auto mapping"""
        map_data = {
            'obstacles': [],  # Obstacle positions
            'free_space': [],  # Free space
            'scan_points': []  # Raw scan points
        }
        
        # Try to read Task 1 generated map data - supports both manual and auto mapping
        mapping_data_paths = [
            "../mapping_controller/simple_map_data.txt",      # Manual mapping results
            "../mapping_controller_auto/simple_map_data.txt"  # Auto mapping results
        ]
        
        loaded = False
        for mapping_data_path in mapping_data_paths:
            try:
                with open(mapping_data_path, 'r') as f:
                    lines = f.readlines()
                    
                    # Skip header, find data rows
                    data_start = False
                    for line in lines:
                        if "Step,Time,X,Y,Angle,Front,Left,Right,Back,MinDistance" in line:
                            data_start = True
                            continue
                        
                        if data_start and "===" not in line and line.strip():
                            parts = line.strip().split(',')
                            if len(parts) >= 10:
                                try:
                                    x = float(parts[2])
                                    y = float(parts[3])
                                    angle = float(parts[4])
                                    front_dist = float(parts[5])
                                    left_dist = float(parts[6])
                                    right_dist = float(parts[7])
                                    back_dist = float(parts[8])
                                    min_dist = float(parts[9])
                                    
                                    # Record scan points
                                    map_data['scan_points'].append({
                                        'x': x, 'y': y, 'angle': angle,
                                        'distances': {
                                            'front': front_dist,
                                            'left': left_dist,
                                            'right': right_dist,
                                            'back': back_dist
                                        }
                                    })
                                    
                                    # If close-range obstacles detected, infer obstacle positions
                                    if min_dist < 1.0:  # Consider obstacles within 1 meter
                                        # Calculate possible obstacle positions
                                        for direction, dist in [('front', front_dist), ('left', left_dist), 
                                                              ('right', right_dist), ('back', back_dist)]:
                                            if dist < 1.0:
                                                if direction == 'front':
                                                    obs_x = x + dist * math.cos(angle)
                                                    obs_y = y + dist * math.sin(angle)
                                                elif direction == 'left':
                                                    obs_x = x + dist * math.cos(angle + math.pi/2)
                                                    obs_y = y + dist * math.sin(angle + math.pi/2)
                                                elif direction == 'right':
                                                    obs_x = x + dist * math.cos(angle - math.pi/2)
                                                    obs_y = y + dist * math.sin(angle - math.pi/2)
                                                else:  # back
                                                    obs_x = x + dist * math.cos(angle + math.pi)
                                                    obs_y = y + dist * math.sin(angle + math.pi)
                                                
                                                map_data['obstacles'].append((obs_x, obs_y))
                                    
                                    # Robot's visited positions are free space
                                    map_data['free_space'].append((x, y))
                                    
                                except ValueError:
                                    continue
                
                print(" Successfully loaded Task 1 map data:")
                print(f"   - File: {mapping_data_path}")
                print(f"   - Scan points: {len(map_data['scan_points'])} points")
                print(f"   - Free space: {len(map_data['free_space'])} points")
                print(f"   - Inferred obstacles: {len(map_data['obstacles'])} points")
                loaded = True
                break
                
            except FileNotFoundError:
                continue  # Try next path
            except Exception as e:
                print(f" Error reading map data ({mapping_data_path}): {e}")
                continue
        
        if not loaded:
            print(" Warning: Cannot find any Task 1 map data files")
            print("   Attempted paths:")
            for path in mapping_data_paths:
                print(f"   - {path}")
            print("   Using fallback simplified map...")
            
            # Fallback simplified map (if Task 1 data doesn't exist)
            map_data['obstacles'] = [
                (2.5, 0.5), (2.5, -0.5), (-2.5, 0.5), (-2.5, -0.5),
                (0, 2.5), (0, -2.5), (1.5, 1.5), (-1.5, -1.5)
            ]
            
            for x in range(-30, 31, 5):
                for y in range(-30, 31, 5):
                    x_pos = x / 10.0
                    y_pos = y / 10.0
                    is_free = True
                    for obs_x, obs_y in map_data['obstacles']:
                        dist = math.sqrt((x_pos - obs_x)**2 + (y_pos - obs_y)**2)
                        if dist < 0.8:
                            is_free = False
                            break
                    if is_free:
                        map_data['free_space'].append((x_pos, y_pos))
        
        return map_data
    
    def initialize_particles(self):
        """Initialize particle swarm"""
        self.particles = []
        
        # Randomly distribute particles in free space
        for i in range(self.num_particles):
            if self.map_data['free_space']:
                # Randomly select position from free space
                x, y = random.choice(self.map_data['free_space'])
                # Add some random noise
                x += random.uniform(-0.2, 0.2)
                y += random.uniform(-0.2, 0.2)
            else:
                # If no map data, randomly distribute in smaller area
                x = random.uniform(-2, 2)
                y = random.uniform(-2, 2)
            
            theta = random.uniform(0, 2 * math.pi)
            self.particles.append(Particle(x, y, theta, 1.0/self.num_particles))
        
        print(f"Initialized {len(self.particles)} particles")
    
    def predict_particles(self, left_speed, right_speed, dt):
        """Prediction step: update particle positions based on motion model"""
        # Simple differential drive model
        wheel_radius = 0.0325  # Wheel radius (meters)
        wheel_base = 0.16      # Wheel base (meters)
        
        for particle in self.particles:
            # Calculate linear and angular velocities
            v_left = left_speed * wheel_radius
            v_right = right_speed * wheel_radius
            
            linear_vel = (v_left + v_right) / 2
            angular_vel = (v_right - v_left) / wheel_base
            
            # Update particle position (add noise to simulate uncertainty)
            noise_x = random.uniform(-0.01, 0.01)
            noise_y = random.uniform(-0.01, 0.01) 
            noise_theta = random.uniform(-0.05, 0.05)
            
            particle.x += (linear_vel * math.cos(particle.theta) + noise_x) * dt
            particle.y += (linear_vel * math.sin(particle.theta) + noise_y) * dt
            particle.theta += (angular_vel + noise_theta) * dt
            
            # Keep angle within [0, 2π] range
            particle.theta = particle.theta % (2 * math.pi)
    
    def update_weights(self, sensor_data):
        """Update step: update particle weights based on sensor data"""
        total_weight = 0
        
        for particle in self.particles:
            # Calculate expected sensor readings at particle position
            expected_readings = self.simulate_sensor_reading(particle.x, particle.y, particle.theta)
            
            # Calculate likelihood of actual readings vs expected readings
            likelihood = self.calculate_likelihood(sensor_data, expected_readings)
            
            particle.weight = likelihood
            total_weight += likelihood
        
        # Normalize weights
        if total_weight > 0:
            for particle in self.particles:
                particle.weight /= total_weight
        else:
            # If all weights are 0, redistribute uniformly
            for particle in self.particles:
                particle.weight = 1.0 / self.num_particles
    
    def simulate_sensor_reading(self, x, y, theta):
        """Simulate sensor readings at given position"""
        readings = {'front': 5.0, 'left': 5.0, 'right': 5.0, 'back': 5.0}
        
        # Calculate four directions
        directions = {
            'front': theta,
            'right': theta - math.pi/2,
            'back': theta + math.pi,
            'left': theta + math.pi/2
        }
        
        for direction_name, angle in directions.items():
            min_dist = 5.0  # Maximum detection distance
            
            # Check distance to nearest obstacle
            for obs_x, obs_y in self.map_data['obstacles']:
                # Calculate distance to obstacle
                dx = obs_x - x
                dy = obs_y - y
                
                # Check if obstacle is in this direction
                obs_angle = math.atan2(dy, dx)
                angle_diff = abs(obs_angle - angle)
                angle_diff = min(angle_diff, 2*math.pi - angle_diff)  # Handle angle wrapping
                
                if angle_diff < math.pi/4:  # Within 45 degree range
                    dist = math.sqrt(dx**2 + dy**2)
                    if dist < min_dist:
                        min_dist = dist
            
            readings[direction_name] = min_dist
        
        return readings
    
    def calculate_likelihood(self, actual, expected):
        """Calculate likelihood of sensor readings"""
        likelihood = 1.0
        sigma = 0.3  # Sensor noise standard deviation
        
        for direction in ['front', 'left', 'right', 'back']:
            actual_dist = actual.get(direction, 5.0)
            expected_dist = expected.get(direction, 5.0)
            
            # Gaussian likelihood
            error = abs(actual_dist - expected_dist)
            likelihood *= math.exp(-(error**2) / (2 * sigma**2))
        
        return likelihood
    
    def resample_particles(self):
        """Resampling step: resample particles based on weights"""
        new_particles = []
        
        # Calculate cumulative weights
        weights = [p.weight for p in self.particles]
        
        # Use roulette wheel algorithm for resampling
        for i in range(self.num_particles):
            # Randomly select a weight value
            rand_weight = random.uniform(0, sum(weights))
            
            cumulative_weight = 0
            for j, particle in enumerate(self.particles):
                cumulative_weight += particle.weight
                if cumulative_weight >= rand_weight:
                    # Copy this particle (add small amount of noise)
                    new_particle = Particle(
                        particle.x + random.uniform(-0.05, 0.05),
                        particle.y + random.uniform(-0.05, 0.05), 
                        particle.theta + random.uniform(-0.1, 0.1),
                        1.0 / self.num_particles
                    )
                    new_particles.append(new_particle)
                    break
        
        self.particles = new_particles
    
    def estimate_position(self):
        """Estimate robot position (weighted average)"""
        total_weight = sum(p.weight for p in self.particles)
        
        if total_weight > 0:
            self.estimated_x = sum(p.x * p.weight for p in self.particles) / total_weight
            self.estimated_y = sum(p.y * p.weight for p in self.particles) / total_weight
            
            # Weighted average for angles requires special handling
            cos_sum = sum(math.cos(p.theta) * p.weight for p in self.particles) / total_weight
            sin_sum = sum(math.sin(p.theta) * p.weight for p in self.particles) / total_weight
            self.estimated_theta = math.atan2(sin_sum, cos_sum)
    
    def get_sensor_data(self):
        """Get sensor data"""
        lidar_data = self.lidar.getRangeImage()
        
        if lidar_data:
            num_points = len(lidar_data)
            return {
                'front': lidar_data[num_points//2] if num_points > 0 else 5.0,
                'left': lidar_data[num_points//4] if num_points > 1 else 5.0,
                'right': lidar_data[3*num_points//4] if num_points > 2 else 5.0,
                'back': lidar_data[0] if num_points > 0 else 5.0
            }
        else:
            return {'front': 5.0, 'left': 5.0, 'right': 5.0, 'back': 5.0}
    
    def handle_keyboard(self):
        """Handle keyboard input"""
        key = self.keyboard.getKey()
        
        left_speed = 0.0
        right_speed = 0.0
        
        if key == ord('W') or key == ord('w'):
            left_speed = right_speed = 2.0
        elif key == ord('S') or key == ord('s'):
            left_speed = right_speed = -2.0
        elif key == ord('A') or key == ord('a'):
            left_speed = -2.0
            right_speed = 2.0
        elif key == ord('D') or key == ord('d'):
            left_speed = 2.0
            right_speed = -2.0
        elif key == ord(' '):
            left_speed = right_speed = 0.0
        elif key == ord('Q') or key == ord('q'):
            return False, left_speed, right_speed
        
        self.left_motor.setVelocity(left_speed)
        self.right_motor.setVelocity(right_speed)
        
        return True, left_speed, right_speed
    
    def save_results(self):
        """Save localization results"""
        try:
            with open("localization_results.txt", 'w') as f:
                f.write("=== Particle Filter Localization Results ===\n")
                f.write(f"Total steps: {len(self.localization_results)}\n")
                f.write(f"Number of particles: {self.num_particles}\n\n")
                
                f.write("Step,Time,EstimatedX,EstimatedY,EstimatedAngle,TrueX,TrueY,ErrorDistance\n")
                
                for result in self.localization_results:
                    f.write(f"{result['step']},{result['time']:.2f},"
                           f"{result['estimated_x']:.3f},{result['estimated_y']:.3f},"
                           f"{result['estimated_theta']:.3f},"
                           f"{result['true_x']:.3f},{result['true_y']:.3f},"
                           f"{result['error']:.3f}\n")
                
                # Calculate statistics
                if self.localization_results:
                    errors = [r['error'] for r in self.localization_results]
                    f.write("\n=== Statistics ===\n")
                    f.write(f"Average localization error: {sum(errors)/len(errors):.3f} meters\n")
                    f.write(f"Maximum localization error: {max(errors):.3f} meters\n")
                    f.write(f"Minimum localization error: {min(errors):.3f} meters\n")
            
            print("Localization results saved to: localization_results.txt")
            
        except Exception as e:
            print(f"Error saving results: {e}")
    
    def run(self):
        """Main loop"""
        print("Starting particle filter localization! Use WASD to control the robot...")
        
        try:
            while self.robot.step(self.timestep) != -1:
                # Handle keyboard input
                continue_run, left_speed, right_speed = self.handle_keyboard()
                if not continue_run:
                    break
                
                # Get sensor data
                sensor_data = self.get_sensor_data()
                
                # Execute particle filter algorithm
                dt = self.timestep / 1000.0  # Convert to seconds
                
                # 1. Prediction step
                self.predict_particles(left_speed, right_speed, dt)
                
                # 2. Update weights
                self.update_weights(sensor_data)
                
                # 3. Resampling
                if self.step_count % 10 == 0:  # Resample every 10 steps
                    self.resample_particles()
                
                # 4. Estimate position
                self.estimate_position()
                
                # Record results (if GPS available for verification)
                if self.has_gps:
                    true_pos = self.gps.getValues()
                    true_x, true_y = true_pos[0], true_pos[1]
                    error = math.sqrt((self.estimated_x - true_x)**2 + (self.estimated_y - true_y)**2)
                else:
                    true_x, true_y, error = 0, 0, 0
                
                result = {
                    'step': self.step_count,
                    'time': self.robot.getTime(),
                    'estimated_x': self.estimated_x,
                    'estimated_y': self.estimated_y, 
                    'estimated_theta': self.estimated_theta,
                    'true_x': true_x,
                    'true_y': true_y,
                    'error': error
                }
                self.localization_results.append(result)
                
                # Display information
                if self.step_count % 50 == 0:
                    print(f"Step: {self.step_count}")
                    print(f"Estimated position: ({self.estimated_x:.2f}, {self.estimated_y:.2f})")
                    if self.has_gps:
                        print(f"True position: ({true_x:.2f}, {true_y:.2f})")
                        print(f"Localization error: {error:.2f} meters")
                    print("---")
                
                self.step_count += 1
                
        except KeyboardInterrupt:
            print("Program interrupted by user")
        except Exception as e:
            print(f"Error during program execution: {e}")
        finally:
            print("Saving localization results...")
            self.save_results()
            print("Localization test completed!")

# Main program
if __name__ == "__main__":
    try:
        controller = SimpleParticleFilter()
        controller.run()
    except Exception as e:
        print(f"Controller startup failed: {e}")
        print("Please check Webots environment settings")
