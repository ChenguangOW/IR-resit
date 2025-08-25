# Particle Filter Localization Controller

Monte Carlo method-based particle filter localization system for precise robot position estimation in known maps.

## Core Algorithms

### Particle Filter Framework
- **100-particle System**: Multi-hypothesis tracking improves localization accuracy
- **Classic Three Steps**: Prediction, update, resampling
- **Sensor Fusion**: LiDAR observations combined with motion models
- **Real-time Estimation**: Position estimates updated every time step

### Algorithm Features
- **Adaptive Weights**: Particle weight updates based on sensor likelihood
- **Resampling Strategy**: Low-variance resampling prevents particle degeneracy
- **Noise Models**: Motion and observation noise modeling improves robustness
- **Convergence Detection**: Particle clustering evaluates localization confidence

## Technical Implementation

### Particle Filter Core Algorithm
```python
def particle_filter_step():
    """Particle filter main loop"""
    # 1. Prediction step - motion model
    for particle in particles:
        particle.predict(motion_command, motion_noise)
    
    # 2. Update step - observation model  
    for particle in particles:
        particle.weight = compute_likelihood(sensor_data, map_data)
    
    # 3. Resampling step
    particles = resample_particles(particles, weights)
    
    # 4. Position estimation
    return weighted_average_pose(particles)
```

### Sensor Observation Model
```python
def compute_likelihood(sensor_reading, expected_reading):
    """Compute sensor observation likelihood"""
    # Gaussian noise model
    sigma = 0.1  # Sensor noise standard deviation
    diff = abs(sensor_reading - expected_reading)
    return exp(-0.5 * (diff/sigma)**2)
```

## Sensor Configuration

### LiDAR Array
- **4-directional Sensors**: Front, left, right, back LiDAR
- **Effective Range**: 0.1-5.0 meter precise ranging
- **Observation Frequency**: Real-time updates every control cycle
- **Noise Characteristics**: Gaussian distribution, 0.1-meter standard deviation

### Motion Sensors
- **Differential Drive**: Left and right wheel speed encoders
- **Motion Model**: Kinematics-based state prediction
- **Noise Modeling**: Cumulative error handling during motion

## Map Data Interface

### Input Format Requirements
- **Filename**: `simple_map_data.txt` (mapping phase output)
- **CSV Format**: X,Y,Value three-column data
- **Coordinate System**: Global coordinate system consistent with mapping phase
- **Encoding Standard**: 1(free space), 2(obstacles)

### Map Data Processing
```python
def load_map_data(filename):
    """Load and process map data"""
    map_points = {}
    with open(filename, 'r') as f:
        for line in f:
            if not line.startswith('#'):
                x, y, value = line.strip().split(',')
                map_points[(float(x), float(y))] = int(value)
    return map_points
```

## Control Interface

### Motion Control
| Key | Function | Motion Parameter |
|------|------|----------|
| **W** | Forward | Linear velocity: 2.0 m/s |
| **S** | Backward | Linear velocity: -2.0 m/s |
| **A** | Turn Left | Angular velocity: 2.0 rad/s |
| **D** | Turn Right | Angular velocity: -2.0 rad/s |
| **Space** | Stop | Zero velocity |
| **Q** | Save and Exit | - |

### Status Monitoring
Real-time console output:
```
Step: 145 | Position: (-1.25, 2.34) | Angle: 1.57 rad
Sensors: F:2.34 L:1.56 R:0.87 B:3.21
Particle Spread: 0.12 | Confidence: 0.89
Command: FORWARD | Linear: 2.0 | Angular: 0.0
```

## Performance Evaluation

### Localization Accuracy
- **Initial Convergence**: Usually begins converging after 10-20 steps
- **Steady-state Accuracy**: Average localization error 0.1-0.5 meters
- **Angular Accuracy**: Orientation error usually less than 0.1 radians
- **Confidence Assessment**: Particle distribution variance indicates localization confidence

### Algorithm Performance
- **Computational Complexity**: O(N), where N is particle count
- **Memory Usage**: Linear correlation with particle count
- **Real-time Performance**: Meets control cycle requirements
- **Convergence Speed**: Geometric convergence to true position

## Output Format

### Localization Results File (`localization_results.txt`)
```csv
# Step,X,Y,Theta,Confidence,SensorF,SensorL,SensorR,SensorB
1,-0.05,0.02,0.01,0.234,2.71,2.96,3.00,3.29
2,-0.03,0.05,0.02,0.267,2.68,2.93,2.97,3.26
```

### Data Field Description
- **Step**: Time step count
- **X,Y**: Estimated robot position coordinates
- **Theta**: Estimated robot orientation angle
- **Confidence**: Localization confidence (0-1)
- **SensorF/L/R/B**: Four-directional sensor readings

## Visualization Analysis

### Trajectory Visualization Tool
```python
# Run result analysis
python visualize_results.py
```

### Generated Content
- **Trajectory Plot**: Robot motion trajectory visualization
- **Error Analysis**: Localization error statistics and distribution
- **Sensor Data**: Sensor reading time series
- **Convergence Analysis**: Particle filter convergence process

## Usage Workflow

### 1. Environment Setup
```bash
# Ensure mapping phase completed, simple_map_data.txt generated
# Set localization_controller as controller in Webots
```

### 2. Start Localization
```bash
# Run Webots simulation
# Console displays particle filter initialization information
```

### 3. Control Testing
```bash
# Use WASD keys to control robot movement
# Observe localization accuracy changes with motion
# Verify algorithm convergence performance
```

### 4. Result Analysis
```bash
# Press Q key to save localization data
# Run visualize_results.py to analyze results
```

## Advanced Features

### Adaptive Particle Count
```python
def adaptive_particle_count(confidence):
    """Adjust particle count based on localization confidence"""
    if confidence > 0.8:
        return 50   # High confidence reduces particles
    elif confidence > 0.5:
        return 100  # Medium confidence standard particles
    else:
        return 200  # Low confidence increases particles
```

### Degeneracy Detection and Handling
```python
def effective_particle_number(weights):
    """Calculate effective particle number"""
    return 1.0 / sum(w*w for w in weights)

def need_resample(effective_n, total_n):
    """Determine if resampling is needed"""
    return effective_n < total_n / 2
```

## Parameter Tuning

### Core Parameters
```python
# Particle filter parameters
NUM_PARTICLES = 100        # Particle count
MOTION_NOISE_TRANS = 0.1   # Translation noise standard deviation
MOTION_NOISE_ROT = 0.05    # Rotation noise standard deviation
SENSOR_NOISE = 0.1         # Sensor noise standard deviation

# Resampling threshold
RESAMPLE_THRESHOLD = 0.5   # Effective particle ratio threshold
```

### Environmental Adaptability Tuning
- **Open Environment**: Reduce particle count, lower computational burden
- **Complex Environment**: Increase particle count, improve localization accuracy
- **High Dynamics**: Increase motion noise, adapt to rapid movement
- **High Precision Requirements**: Reduce sensor noise, increase observation weight

## Troubleshooting

### Common Issues
- **Localization Divergence**: Check map data quality and sensor calibration
- **Slow Convergence**: Increase particle count or adjust noise parameters
- **Insufficient Accuracy**: Verify sensor precision and map resolution
- **File Errors**: Confirm map file format and path correctness

### Debug Tools
```python
# Enable detailed debug information
DEBUG_PARTICLES = True     # Display particle status
DEBUG_WEIGHTS = True       # Display weight distribution
DEBUG_RESAMPLING = True    # Display resampling process
VERBOSE_OUTPUT = True      # Detailed console output
```

## Dependencies

### Prerequisites
Must complete mapping phase first, generating following files:
- `../mapping_controller/simple_map_data.txt`
- or `../mapping_controller_auto/simple_map_data.txt`

### File Detection
System automatically detects available map files:
1. Priority loading of manual mapping data
2. If not available, load autonomous mapping data
3. If neither available, use backup simplified map

## Algorithm Extensions

### Advanced Filters
- **Kalman Filter**: Optimal estimation for linear Gaussian systems
- **Extended Kalman Filter**: Approximate optimal estimation for nonlinear systems
- **Unscented Kalman Filter**: High-precision estimation for nonlinear systems
- **FastSLAM**: Simultaneous localization and mapping

### Sensor Extensions
- **Visual Sensors**: Camera data fusion
- **IMU Integration**: Inertial measurement unit data
- **GPS Assistance**: Global positioning system correction
- **Multi-sensor Fusion**: Heterogeneous sensor data fusion

## Theoretical Foundation

### Bayesian Filtering
Particle filtering is a non-parametric implementation of Bayesian filtering:
```
P(x_t|z_1:t) ∝ P(z_t|x_t) * ∫ P(x_t|x_{t-1}) * P(x_{t-1}|z_1:{t-1}) dx_{t-1}
```

### Monte Carlo Method
Using samples to approximate probability distributions:
```
P(x_t|z_1:t) ≈ Σ w_t^i * δ(x_t - x_t^i)
```

This localization system demonstrates core technologies of modern probabilistic robotics, providing reliable position estimation capabilities for autonomous robots.
