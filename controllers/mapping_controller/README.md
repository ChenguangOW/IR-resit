# Manual Mapping Controller

LiDAR-based mapping system for TurtleBot3 supporting manual control exploration and real-time map construction.

## Core Features

### Interactive Mapping
- **Manual Control**: WASD key control for robot movement
- **Real-time Mapping**: LiDAR data converted to grid maps in real-time
- **Multi-format Output**: PPM images, CSV data, ASCII visualization
- **Sensor Fusion**: LiDAR + GPS + compass data fusion

### Technical Features
- **High-precision Mapping**: 0.05-meter resolution grid maps
- **Four-directional Detection**: Front, back, left, right LiDAR sensors
- **Real-time Feedback**: Console displays sensor status and map construction progress
- **Data Compatibility**: Output format compatible with downstream localization algorithms

## Algorithm Implementation

### Core Mapping Algorithm
```python
def collect_scan_data():
    """LiDAR data collection and processing"""
    # Get four-directional distance data
    distances = {
        'front': get_sensor_distance('front'),
        'left': get_sensor_distance('left'), 
        'right': get_sensor_distance('right'),
        'back': get_sensor_distance('back')
    }
    
    # Combine robot pose information
    position = get_robot_position()
    orientation = get_robot_orientation()
    
    # Convert to global coordinate system map points
    return convert_to_global_coordinates(distances, position, orientation)
```

### Grid Map Representation
- **Grid Resolution**: 0.05 meters/pixel
- **Data Encoding**: 0(unknown), 1(free space), 2(obstacle)
- **Coordinate System**: Global coordinate system with robot start position as origin
- **Update Strategy**: Cumulative mapping, multiple observations improve reliability

## Control Interface

| Key | Function | Speed Parameter |
|------|------|----------|
| **W** | Forward | 2.0 rad/s |
| **S** | Backward | -2.0 rad/s |
| **A** | Turn Left | 2.0 rad/s |
| **D** | Turn Right | -2.0 rad/s |
| **Space** | Stop | 0.0 rad/s |
| **Q** | Save and Exit | - |

## Sensor Configuration

### LiDAR Array
- **Sensor Count**: 4 directional LiDAR sensors
- **Detection Range**: 0.1-5.0 meters
- **Sampling Frequency**: Updated every control cycle
- **Data Precision**: Millimeter-level distance measurement

### Pose Sensors
- **GPS**: Provides global position information (meters)
- **Compass**: Provides orientation angle information (radians)
- **Update Frequency**: Real-time synchronized updates

## Output Formats

### 1. CSV Data File (`simple_map_data.txt`)
Contains detailed robot scanning data in format:
```csv
# X coordinate, Y coordinate, Cell value
-1.25,-0.85,1
-1.20,-0.85,1
-1.15,-0.85,2
```

### 2. PPM Image File (`map_image.ppm`)
- **Format**: P3 PPM color image
- **Color Encoding**: 
  - White(255,255,255): Free space
  - Black(0,0,0): Obstacles
  - Blue(0,0,255): Robot trajectory
- **Usage**: Visualization and report generation

### 3. ASCII Visualization (`simple_map_visualization.txt`)
```
. . . # # #
. . . . # #
. . . . . #
```
- **Symbols**: '.'(free space), '#'(obstacles), ' '(unknown areas)

## Image Format Conversion

### PPM to PNG Conversion
```bash
# Using ImageMagick (if installation needed)
convert map_image.ppm map_image.png

# Online conversion tools
# Visit convertio.co to upload PPM files for conversion
```

### Using GIMP Conversion
1. Open GIMP
2. File → Open → Select map_image.ppm
3. File → Export As → Select PNG format

## Performance Optimization

### Mapping Efficiency
- **Data Structure**: Dictionary storage for sparse maps, saves memory
- **Real-time Processing**: Map while exploring, no offline processing required
- **Coordinate Transformation**: Optimized trigonometric calculations, reduced computational overhead

### Exploration Strategy Recommendations
1. **Systematic Exploration**: Gradual coverage by regions
2. **Overlapping Observations**: Appropriate repeat scanning improves accuracy
3. **Boundary Detection**: Focus on exploring unknown area boundaries
4. **Verification Scanning**: Multi-angle verification for critical areas

## Usage Workflow

### 1. Environment Setup
```bash
# Open turtlebot3_burger_world.wbt in Webots
# Set mapping_controller as robot controller
```

### 2. Start Mapping
```bash
# Run Webots simulation
# Console displays sensor initialization information
```

### 3. Manual Exploration
```bash
# Use WASD keys to control robot movement
# Observe real-time sensor data output in console
# Cover areas of interest
```

### 4. Save Data
```bash
# Press Q key to trigger save process
# System automatically generates three format map files
```

## Troubleshooting

### Common Issues
- **No sensor response**: Check Webots sensor configuration
- **Coordinate offset**: Verify GPS and compass calibration
- **Discontinuous map**: Ensure exploration trajectory has sufficient overlap
- **File save failure**: Check directory permissions and disk space

### Debug Output
Console displays in real-time:
- Sensor distance readings
- Robot pose information
- Map size statistics
- File save status

## Technical Specifications

- **External Dependencies**: Python standard library only
- **Memory Usage**: Dynamic sparse map storage
- **Computational Complexity**: O(n) linear scan processing
- **File Compatibility**: Standard CSV and PPM formats

This mapping system provides high-quality map data for subsequent localization algorithms and serves as the foundation module for complete SLAM systems.
