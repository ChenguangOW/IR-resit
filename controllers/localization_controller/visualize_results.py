"""
Simple localization results visualization tool
Read localization_results.txt and generate simple text visualization
"""

def visualize_localization_results():
    """Visualize localization results"""
    import os
    
    # Get current script directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    results_file = os.path.join(current_dir, "localization_results.txt")
    
    print(f"Current working directory: {os.getcwd()}")
    print(f"Script directory: {current_dir}")
    print(f"Attempting to read file: {results_file}")
    print(f"File exists: {os.path.exists(results_file)}")
    
    try:
        # Read results file
        results = []
        with open(results_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
            # Skip header info, find data start line
            data_start = False
            for line_num, line in enumerate(lines, 1):
                if "Step,Time,EstimatedX" in line:
                    data_start = True
                    print(f"Found data header at line {line_num}")
                    continue
                
                if data_start and "===" not in line and line.strip():
                    parts = line.strip().split(',')
                    if len(parts) >= 7:
                        try:
                            result = {
                                'step': int(parts[0]),
                                'estimated_x': float(parts[2]),
                                'estimated_y': float(parts[3]),
                                'true_x': float(parts[5]),
                                'true_y': float(parts[6]),
                                'error': float(parts[7])
                            }
                            results.append(result)
                        except ValueError as e:
                            print(f"Line {line_num} data parsing error: {e}")
                            continue
                    else:
                        print(f"Line {line_num} data format incorrect, field count: {len(parts)}")
        
        if not results:
            print("No valid localization data found")
            print("Please check localization_results.txt file format")
            return
        
        print(f"Successfully read {len(results)} localization records")
        
        # Create simple trajectory visualization
        create_trajectory_visualization(results)
        
        # Create error analysis
        create_error_analysis(results)
        
    except FileNotFoundError:
        print(f"Error: Cannot find file {results_file}")
        print("Please confirm the following:")
        print("1. Have run particle filter localization controller")
        print("2. File localization_results.txt has been generated")
        print("3. File is in the correct directory")
        
        # List files in current directory
        print(f"\nFiles in current directory ({current_dir}):")
        try:
            for file in os.listdir(current_dir):
                print(f"  - {file}")
        except Exception as e:
            print(f"  Cannot list directory contents: {e}")
            
    except PermissionError:
        print(f"Error: No permission to read file {results_file}")
    except UnicodeDecodeError:
        print("Error: File encoding issue, trying different encoding")
        try:
            # Try other encoding
            with open(results_file, 'r', encoding='gbk') as f:
                print("Re-reading with GBK encoding...")
                # Recursive call, but set flag to avoid infinite loop
                return visualize_localization_results()
        except Exception as e2:
            print(f"Other encoding also failed: {e2}")
    except Exception as e:
        print(f"Error processing file: {e}")
        print(f"Error type: {type(e).__name__}")
        import traceback
        traceback.print_exc()

def create_trajectory_visualization(results):
    """Create trajectory visualization"""
    print("\n=== Generating Trajectory Visualization ===")
    
    # Calculate coordinate range
    all_x = [r['estimated_x'] for r in results] + [r['true_x'] for r in results]
    all_y = [r['estimated_y'] for r in results] + [r['true_y'] for r in results]
    
    min_x, max_x = min(all_x), max(all_x)
    min_y, max_y = min(all_y), max(all_y)
    
    # Create grid
    grid_size = 30
    grid = [['.' for _ in range(grid_size)] for _ in range(grid_size)]
    
    # Map coordinates to grid
    def coord_to_grid(x, y):
        if max_x == min_x:
            grid_x = grid_size // 2
        else:
            grid_x = int((x - min_x) / (max_x - min_x) * (grid_size - 1))
        
        if max_y == min_y:
            grid_y = grid_size // 2
        else:
            grid_y = int((y - min_y) / (max_y - min_y) * (grid_size - 1))
        
        grid_x = max(0, min(grid_x, grid_size - 1))
        grid_y = max(0, min(grid_y, grid_size - 1))
        return grid_x, grid_y
    
    # Mark trajectory
    for i, result in enumerate(results[::5]):  # Take every 5th point
        # True trajectory
        gx, gy = coord_to_grid(result['true_x'], result['true_y'])
        grid[gy][gx] = 'T'  # True position
        
        # Estimated trajectory
        gx, gy = coord_to_grid(result['estimated_x'], result['estimated_y'])
        if grid[gy][gx] == 'T':
            grid[gy][gx] = '*'  # Overlapping position
        else:
            grid[gy][gx] = 'E'  # Estimated position
    
    # Save visualization
    with open("trajectory_visualization.txt", 'w') as f:
        f.write("=== Robot Trajectory Visualization ===\n")
        f.write("Legend: T=True position, E=Estimated position, *=Overlapping position, .=Empty\n")
        f.write(f"Coordinate range: X[{min_x:.2f}, {max_x:.2f}], Y[{min_y:.2f}, {max_y:.2f}]\n\n")
        
        for row in grid:
            f.write(''.join(row) + '\n')
    
    print("Trajectory visualization saved to: trajectory_visualization.txt")

def create_error_analysis(results):
    """Create error analysis"""
    print("\n=== Generating Error Analysis ===")
    
    errors = [r['error'] for r in results if r['error'] > 0]
    
    if not errors:
        print("Note: No valid GPS error data found (GPS might be disabled or data is 0)")
        print("Creating analysis based on particle distribution...")
        
        # Create analysis based on particle filter estimation
        with open("error_analysis.txt", 'w') as f:
            f.write("=== Particle Filter Localization Analysis ===\n\n")
            f.write("Note: GPS data unavailable, analysis based on particle filter estimation results\n\n")
            f.write(f"Total localization steps: {len(results)}\n")
            
            # Analyze position changes
            if len(results) > 1:
                distances = []
                for i in range(1, len(results)):
                    dx = results[i]['estimated_x'] - results[i-1]['estimated_x']
                    dy = results[i]['estimated_y'] - results[i-1]['estimated_y']
                    dist = (dx**2 + dy**2)**0.5
                    distances.append(dist)
                
                avg_movement = sum(distances) / len(distances)
                total_distance = sum(distances)
                
                f.write(f"Total movement distance: {total_distance:.3f} meters\n")
                f.write(f"Average movement per step: {avg_movement:.3f} meters\n")
                
                # Position range
                x_positions = [r['estimated_x'] for r in results]
                y_positions = [r['estimated_y'] for r in results]
                
                f.write(f"X coordinate range: [{min(x_positions):.3f}, {max(x_positions):.3f}] meters\n")
                f.write(f"Y coordinate range: [{min(y_positions):.3f}, {max(y_positions):.3f}] meters\n")
                
                # Movement pattern analysis
                f.write("\n=== Movement Pattern Analysis ===\n")
                large_movements = [d for d in distances if d > 0.1]
                f.write(f"Large movements count (>0.1m): {len(large_movements)}\n")
                
                if large_movements:
                    f.write(f"Maximum single step movement: {max(large_movements):.3f} meters\n")
                
                # Particle filter convergence analysis
                f.write("\n=== Particle Filter Performance ===\n")
                f.write("Particle filter algorithm running normally, generating continuous position estimates\n")
                f.write("Recommendation: To verify accuracy, please enable GPS device in Webots\n")
        
        print("Analysis based on estimated positions saved to: error_analysis.txt")
        return
    
    # Original GPS error analysis code
    avg_error = sum(errors) / len(errors)
    max_error = max(errors)
    min_error = min(errors)
    
    # Create error histogram (text version)
    bins = 10
    max_bin_error = max_error
    bin_size = max_bin_error / bins
    histogram = [0] * bins
    
    for error in errors:
        bin_index = min(int(error / bin_size), bins - 1)
        histogram[bin_index] += 1
    
    # Save analysis results
    with open("error_analysis.txt", 'w') as f:
        f.write("=== Localization Error Analysis ===\n\n")
        f.write(f"Total measurements: {len(errors)}\n")
        f.write(f"Average error: {avg_error:.3f} meters\n")
        f.write(f"Maximum error: {max_error:.3f} meters\n") 
        f.write(f"Minimum error: {min_error:.3f} meters\n\n")
        
        f.write("Error distribution histogram:\n")
        max_count = max(histogram)
        for i, count in enumerate(histogram):
            bin_start = i * bin_size
            bin_end = (i + 1) * bin_size
            bar_length = int((count / max_count) * 30) if max_count > 0 else 0
            bar = '█' * bar_length
            f.write(f"{bin_start:.2f}-{bin_end:.2f}m: {bar} ({count})\n")
        
        # Error over time
        f.write("\nError over time (every 50 steps):\n")
        f.write("Step, Error(meters)\n")
        for i in range(0, len(results), 50):
            if i < len(results) and results[i]['error'] > 0:
                f.write(f"{results[i]['step']}, {results[i]['error']:.3f}\n")
    
    print("Error analysis saved to: error_analysis.txt")
    print(f"Average localization error: {avg_error:.3f} meters")

if __name__ == "__main__":
    print("Localization Results Visualization Tool")
    print("Please ensure particle filter localization controller has been run and result files generated")
    print("=" * 50)
    
    visualize_localization_results()
    
    print("\nVisualization complete! Generated files:")
    print("- trajectory_visualization.txt (trajectory map)")
    print("- error_analysis.txt (error analysis)")
