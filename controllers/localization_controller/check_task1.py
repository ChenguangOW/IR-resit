#!/usr/bin/env python3
"""
Task 1 Completion Status Checker
Run this script to verify if Task 1 has been completed correctly
"""

import os

def check_task1_completion():
    """Check if Task 1 is completed"""
    print("=== Task 1 Completion Status Check ===\n")
    
    # Check required files
    required_files = [
        "../mapping_controller/simple_map_data.txt",
        "../mapping_controller/map_image.ppm",
        "../mapping_controller/simple_map_visualization.txt"
    ]
    
    all_good = True
    
    for file_path in required_files:
        if os.path.exists(file_path):
            file_size = os.path.getsize(file_path)
            print(f" {file_path} - exists ({file_size} bytes)")
        else:
            print(f" {file_path} - missing")
            all_good = False
    
    # Check data file contents
    map_data_path = "../mapping_controller/simple_map_data.txt"
    if os.path.exists(map_data_path):
        try:
            with open(map_data_path, 'r') as f:
                lines = f.readlines()
                data_lines = [line for line in lines if ',' in line and not line.startswith('=')]
                
                if len(data_lines) > 50:  # At least 50 data points
                    print(f" Map data quality check - contains {len(data_lines)} scan points")
                else:
                    print(f"  Map data may be insufficient - only {len(data_lines)} scan points")
                    print("   Suggestion: Re-run mapping_controller, collect more data")
                    
        except Exception as e:
            print(f" Failed to read map data: {e}")
            all_good = False
    
    print("\n" + "="*50)
    
    if all_good:
        print(" Task 1 completed correctly! Can run Task 2")
        print("\nNext steps:")
        print("1. Set controller to localization_controller.py in Webots")
        print("2. Run simulation to start particle filter localization")
    else:
        print(" Task 1 incomplete or has issues")
        print("\nPlease follow these steps:")
        print("1. Set controller to mapping_controller.py in Webots")
        print("2. Use WASD to control robot and explore environment")
        print("3. Press Q to save map data")
        print("4. Re-run this check script")
    
    return all_good

if __name__ == "__main__":
    check_task1_completion()
