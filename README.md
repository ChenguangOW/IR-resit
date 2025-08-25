# Webots Robot Mapping and Localization System

## Project Overview

This project implements a complete robot mapping and localization system based on the Webots simulation environment using the TurtleBot3 platform. The system consists of three main modules:

1. **Manual Mapping** - Real-time mapping system based on LiDAR
2. **Autonomous Mapping** - Automatic mapping system with intelligent exploration algorithms  
3. **Particle Filter Localization** - Monte Carlo localization system based on existing maps

## Technical Features

### Core Algorithms
- **SLAM Mapping**: Real-time mapping combining LiDAR scanning and pose estimation
- **Intelligent Exploration**: Obstacle avoidance-based autonomous exploration with escape mechanisms
- **Particle Filter**: 100-particle Monte Carlo localization algorithm
- **Sensor Fusion**: LiDAR + motion encoder data fusion

### Technical Highlights
- **Zero External Dependencies**: Uses only Python standard library and Webots API
- **Modular Design**: Mapping and localization completely separated for independent testing
- **Multi-format Output**: Supports PPM images, ASCII visualization, CSV data export
- **Real-time Visualization**: Console displays real-time sensor data and algorithm status

## System Architecture

```
webots_poc/
├── controllers/
│   ├── mapping_controller/          # Manual mapping module
│   │   ├── mapping_controller.py    # Main controller
│   │   ├── simple_map_data.txt     # Mapping data output
│   │   └── map_image.ppm           # Map image
│   ├── mapping_controller_auto/     # Autonomous mapping module  
│   │   ├── mapping_controller_auto.py
│   │   ├── simple_map_data.txt     # Compatible format output
│   │   └── auto_map_image.ppm      # Autonomous mapping image
│   └── localization_controller/    # Particle filter localization
│       ├── localization_controller.py
│       ├── localization_results.txt
│       └── visualize_results.py    # Result analysis tool
├── tb_world/
│   └── turtlebot3_burger_world.wbt # Webots simulation world
└── requirements.txt
```

## Usage Workflow

### 1. Environment Setup
```bash
# Ensure Webots R2023a or higher is installed
# Clone project locally
cd webots_poc
```

### 2. Mapping Phase
Choose one of the following mapping methods:

**Manual Mapping** (Recommended for high accuracy):
```bash
# Set mapping_controller as robot controller in Webots
# Use WASD keys to manually explore environment
# Press Q to save map data
```

**Autonomous Mapping** (Recommended for high coverage):
```bash
# Set mapping_controller_auto as robot controller in Webots  
# System automatically explores environment
# Press M to switch between manual/auto modes
# Press Q to save map data
```

### 3. Localization Phase
```bash
# Ensure mapping phase has generated simple_map_data.txt
# Set localization_controller as robot controller in Webots
# Use WASD to control robot for localization testing
# Press Q to save localization results
```

### 4. Result Analysis
```bash
cd controllers/localization_controller
python visualize_results.py
# Generate trajectory visualization and error analysis report
```

## Performance Metrics

### Mapping Performance
- **Resolution**: 0.05 meters/pixel grid map
- **Sensor Range**: 5-meter LiDAR detection range
- **Update Frequency**: Real-time mapping, updated every time step
- **Output Formats**: PPM images + CSV data + ASCII visualization

### Localization Performance  
- **Algorithm**: 100-particle Monte Carlo localization
- **Sensors**: 4-directional LiDAR + differential drive odometry
- **Accuracy**: Average localization error typically 0.1-0.5 meters
- **Convergence Time**: Usually begins converging after 10-20 motion steps

### Autonomous Exploration Performance
- **Exploration Strategy**: Forward priority + intelligent obstacle avoidance + random exploration
- **Escape Capability**: Multi-level escape mechanisms including backup-turn-reset
- **Coverage Capability**: Supports unlimited exploration until manual stop

## Core Technical Implementation

### Mapping Algorithm
```python
# Grid mapping based on LiDAR
def collect_scan_data():
    # Get four-directional laser data
    front, left, right, back = get_sensor_distances()
    # Generate map points combining position and orientation
    position, angle = get_robot_pose()
    # Update grid map
```

### Particle Filter Localization
```python
# Classic three-step particle filter
def particle_filter_step():
    predict_particles()    # Motion prediction
    update_weights()       # Sensor update  
    resample_particles()   # Resampling
    return estimate_pose() # Pose estimation
```

### Intelligent Exploration
```python
# Obstacle avoidance-priority exploration strategy
def exploration_algorithm():
    if front_clear(): forward()
    elif side_clear(): turn_to_clear_side()
    else: execute_escape_sequence()
```

## Extensibility Design

This system uses modular design and supports the following extensions:

- **Sensor Extension**: Easy to add cameras, IMUs, and other sensors
- **Algorithm Extension**: Can be replaced with FastSLAM, EKF-SLAM, and other advanced algorithms
- **Map Representation**: Can be extended to semantic maps, topological maps, etc.
- **Path Planning**: Can add A*, RRT, and other path planning algorithms

## Troubleshooting

### Common Issues
1. **Controller fails to start**: Check file paths and Python environment
2. **No sensor data**: Confirm Webots sensor settings are correct
3. **Poor localization accuracy**: Ensure mapping data quality, check particle count settings
4. **Autonomous exploration stuck**: Check obstacle threshold settings, manual intervention available

### Debugging Tools
- Real-time console status output
- Visualization analysis tools
- Detailed CSV data logs
- Error tracking and exception handling

## Technical Dependencies

- **Webots**: R2023a or higher
- **Python**: 3.7+ (built into Webots)
- **Sensors**: LiDAR, GPS, Compass, Motor encoders
- **Platform**: TurtleBot3 Burger

## Contribution Guidelines

Welcome to submit improvement suggestions and extended features:
1. Fork project repository
2. Create feature branch
3. Submit changes and write tests
4. Initiate Pull Request

This project demonstrates a complete implementation of modern robot mapping and localization technologies, suitable for robotics learning, research, and development.
