"""
Test map loading functionality (independent of Webots)
"""

import math

def test_load_map():
    """Test loading map data from Task 1"""
    map_data = {
        'obstacles': [],
        'free_space': [],
        'scan_points': []
    }
    
    mapping_data_path = "../mapping_controller/simple_map_data.txt"
    
    try:
        with open(mapping_data_path, 'r') as f:
            lines = f.readlines()
            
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
                            
                            map_data['scan_points'].append({
                                'x': x, 'y': y, 'angle': angle,
                                'distances': {
                                    'front': front_dist,
                                    'left': left_dist,
                                    'right': right_dist,
                                    'back': back_dist
                                }
                            })
                            
                            if min_dist < 1.0:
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
                            
                            map_data['free_space'].append((x, y))
                            
                        except ValueError:
                            continue
        
        print(" Successfully loaded Task 1 map data:")
        print(f"   - Scan points: {len(map_data['scan_points'])} points")
        print(f"   - Free space: {len(map_data['free_space'])} points")
        print(f"   - Inferred obstacles: {len(map_data['obstacles'])} points")
        
        # Display some sample data
        if map_data['scan_points']:
            first_point = map_data['scan_points'][0]
            print("\n📍 First scan point example:")
            print(f"   Position: ({first_point['x']:.3f}, {first_point['y']:.3f})")
            print(f"   Angle: {first_point['angle']:.3f}")
            print(f"   Distances: front{first_point['distances']['front']:.2f}m, "
                  f"left{first_point['distances']['left']:.2f}m")
        
        if map_data['obstacles']:
            print("\n🚧 First 3 obstacle positions:")
            for i, (ox, oy) in enumerate(map_data['obstacles'][:3]):
                print(f"   Obstacle{i+1}: ({ox:.3f}, {oy:.3f})")
        
        return True
        
    except FileNotFoundError:
        print(" Warning: Cannot find Task 1 map data file")
        print(f"   Expected path: {mapping_data_path}")
        return False
    
    except Exception as e:
        print(f" Error reading map data: {e}")
        return False

if __name__ == "__main__":
    print("=== Task 1 Map Data Loading Test ===")
    success = test_load_map()
    
    if success:
        print("\n Map loading test passed! Task 2 can correctly use Task 1 data")
    else:
        print("\n Please complete Task 1 mapping first, or check file paths")
