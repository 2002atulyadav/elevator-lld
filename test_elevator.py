"""
Test cases and usage examples for Elevator System
Demonstrates various scenarios for interview preparation
"""

from elevator import Building, Direction, ElevatorState
import time


def test_single_elevator_single_request():
    """Test 1: Single elevator, single request"""
    print("\n" + "="*70)
    print("TEST 1: Single Elevator, Single Request")
    print("="*70)
    
    building = Building(num_floors=5, num_elevators=1, capacity_per_elevator=5)
    
    building.request_elevator(source_floor=0, destination_floor=3, direction=Direction.UP)
    
    for step in range(10):
        building.simulate_step()
        if all(e.is_idle() for e in building.elevators):
            break
    
    building.display_status()


def test_multiple_requests_same_direction():
    """Test 2: Multiple requests in same direction"""
    print("\n" + "="*70)
    print("TEST 2: Multiple Requests Same Direction")
    print("="*70)
    
    building = Building(num_floors=10, num_elevators=1, capacity_per_elevator=5)
    
    # All going up
    building.request_elevator(0, 5, Direction.UP)
    building.request_elevator(1, 7, Direction.UP)
    building.request_elevator(2, 9, Direction.UP)
    
    for step in range(30):
        building.simulate_step()
        if all(e.is_idle() for e in building.elevators):
            break
    
    building.display_status()


def test_multiple_elevators():
    """Test 3: Multiple elevators load balancing"""
    print("\n" + "="*70)
    print("TEST 3: Multiple Elevators Load Balancing")
    print("="*70)
    
    building = Building(num_floors=10, num_elevators=2, capacity_per_elevator=5)
    
    # Create competing requests
    building.request_elevator(0, 5, Direction.UP)
    building.request_elevator(1, 7, Direction.UP)
    building.request_elevator(9, 2, Direction.DOWN)
    building.request_elevator(3, 8, Direction.UP)
    
    for step in range(30):
        building.simulate_step()
        print(f"Step {step + 1}")
        for elevator in building.elevators:
            print(f"  {elevator}")
        
        if all(e.is_idle() for e in building.elevators):
            break
    
    building.display_status()


def test_capacity_constraint():
    """Test 4: Elevator capacity constraints"""
    print("\n" + "="*70)
    print("TEST 4: Elevator Capacity Constraints")
    print("="*70)
    
    building = Building(num_floors=10, num_elevators=1, capacity_per_elevator=2)
    
    # Try to create requests that exceed capacity
    print("Creating 4 requests with capacity 2...")
    building.request_elevator(0, 5, Direction.UP)
    building.request_elevator(1, 6, Direction.UP)
    building.request_elevator(2, 7, Direction.UP)
    building.request_elevator(3, 8, Direction.UP)
    
    for step in range(40):
        building.simulate_step()
        if step % 5 == 0:
            print(f"\nStep {step}: {building.elevators[0]}")
        
        if all(e.is_idle() for e in building.elevators):
            break
    
    building.display_status()


def test_up_and_down_requests():
    """Test 5: Mixed UP and DOWN requests"""
    print("\n" + "="*70)
    print("TEST 5: Mixed UP and DOWN Requests (SCAN Algorithm)")
    print("="*70)
    
    building = Building(num_floors=10, num_elevators=1, capacity_per_elevator=5)
    
    # Mixed requests
    building.request_elevator(0, 8, Direction.UP)   # UP
    building.request_elevator(3, 6, Direction.UP)   # UP
    building.request_elevator(9, 4, Direction.DOWN) # DOWN
    building.request_elevator(7, 2, Direction.DOWN) # DOWN
    
    print("Requests created. Watch SCAN algorithm in action...")
    
    for step in range(50):
        building.simulate_step()
        if step % 3 == 0:
            print(f"Step {step}: {building.elevators[0]}")
        
        if all(e.is_idle() for e in building.elevators):
            print(f"All requests completed at step {step}")
            break
    
    building.display_status()


def test_peak_hour_simulation():
    """Test 6: Peak hour with many requests"""
    print("\n" + "="*70)
    print("TEST 6: Peak Hour Simulation (10 Requests, 3 Elevators)")
    print("="*70)
    
    building = Building(num_floors=20, num_elevators=3, capacity_per_elevator=8)
    
    print("Simulating peak hour with 10 simultaneous requests...\n")
    
    # Create 10 requests
    requests_data = [
        (0, 5), (1, 15), (5, 12), (3, 18), (7, 2),
        (10, 8), (15, 3), (12, 19), (8, 14), (2, 16)
    ]
    
    for i, (src, dst) in enumerate(requests_data, 1):
        direction = Direction.UP if src < dst else Direction.DOWN
        building.request_elevator(src, dst, direction)
        print(f"  Request {i}: Floor {src} → {dst}")
    
    print("\nSimulating...")
    for step in range(100):
        building.simulate_step()
        
        if step % 10 == 0:
            print(f"\n--- Step {step} ---")
            for elevator in building.elevators:
                print(f"  {elevator}")
        
        if all(e.is_idle() for e in building.elevators):
            print(f"\n✓ All requests completed at step {step}!")
            break
    
    building.display_status()


def test_get_status():
    """Test 7: Status query operations"""
    print("\n" + "="*70)
    print("TEST 7: Status Query Operations")
    print("="*70)
    
    building = Building(num_floors=10, num_elevators=2, capacity_per_elevator=5)
    
    print("Initial Status:")
    for status in building.get_all_elevator_status():
        print(f"  {status}")
    
    building.request_elevator(0, 5, Direction.UP)
    building.request_elevator(1, 8, Direction.UP)
    
    for step in range(5):
        building.simulate_step()
        print(f"\nStep {step + 1} Status:")
        for status in building.get_all_elevator_status():
            print(f"  {status}")


def test_stress_test():
    """Test 8: Stress test with many floors and elevators"""
    print("\n" + "="*70)
    print("TEST 8: Stress Test (50 Floors, 5 Elevators, 15 Requests)")
    print("="*70)
    
    building = Building(num_floors=50, num_elevators=5, capacity_per_elevator=10)
    
    import random
    random.seed(42)
    
    print("Creating 15 random requests...")
    for i in range(15):
        src = random.randint(0, 49)
        dst = random.randint(0, 49)
        while dst == src:
            dst = random.randint(0, 49)
        direction = Direction.UP if src < dst else Direction.DOWN
        building.request_elevator(src, dst, direction)
        print(f"  Request {i+1}: Floor {src} → {dst}")
    
    print("\nSimulating...")
    start_time = time.time()
    
    for step in range(200):
        building.simulate_step()
        
        if all(e.is_idle() for e in building.elevators):
            elapsed = time.time() - start_time
            print(f"\n✓ All requests completed at step {step}!")
            print(f"Time taken: {elapsed:.2f} seconds")
            break
    
    building.display_status()


# ============================================================================
# EDGE CASE TESTS
# ============================================================================

def test_edge_case_invalid_floors():
    """Test: Invalid floor numbers"""
    print("\n" + "="*70)
    print("TEST: Edge Case - Invalid Floors")
    print("="*70)
    
    building = Building(num_floors=5, num_elevators=1)
    
    try:
        building.request_elevator(0, 10, Direction.UP)  # Floor 10 doesn't exist
        print("ERROR: Should have raised ValueError")
    except ValueError as e:
        print(f"✓ Correctly caught error: {e}")
    
    try:
        building.request_elevator(-1, 3, Direction.UP)  # Negative floor
        print("ERROR: Should have raised ValueError")
    except ValueError as e:
        print(f"✓ Correctly caught error: {e}")


def test_edge_case_same_floor():
    """Test: Request on same floor (no movement needed)"""
    print("\n" + "="*70)
    print("TEST: Edge Case - Same Floor")
    print("="*70)
    
    building = Building(num_floors=5, num_elevators=1)
    
    building.request_elevator(3, 3, Direction.UP)  # Same source and dest
    print("Request created for same source and destination")
    
    building.simulate_step()
    print(f"After step 1: {building.elevators[0]}")


# ============================================================================
# MAIN TEST RUNNER
# ============================================================================

def run_all_tests():
    """Run all test cases"""
    print("\n" + "#"*70)
    print("# ELEVATOR SYSTEM - COMPREHENSIVE TEST SUITE")
    print("#"*70)
    
    tests = [
        ("Single Elevator Single Request", test_single_elevator_single_request),
        ("Multiple Requests Same Direction", test_multiple_requests_same_direction),
        ("Multiple Elevators", test_multiple_elevators),
        ("Capacity Constraint", test_capacity_constraint),
        ("UP and DOWN Requests (SCAN)", test_up_and_down_requests),
        ("Peak Hour Simulation", test_peak_hour_simulation),
        ("Status Queries", test_get_status),
        ("Stress Test", test_stress_test),
        ("Invalid Floors", test_edge_case_invalid_floors),
        ("Same Floor Request", test_edge_case_same_floor),
    ]
    
    for i, (name, test_func) in enumerate(tests, 1):
        try:
            test_func()
            print(f"\n✓ Test {i} PASSED: {name}")
        except Exception as e:
            print(f"\n✗ Test {i} FAILED: {name}")
            print(f"  Error: {e}")
        
        input("\nPress Enter to continue to next test...")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        test_name = sys.argv[1]
        if test_name == "1":
            test_single_elevator_single_request()
        elif test_name == "2":
            test_multiple_requests_same_direction()
        elif test_name == "3":
            test_multiple_elevators()
        elif test_name == "4":
            test_capacity_constraint()
        elif test_name == "5":
            test_up_and_down_requests()
        elif test_name == "6":
            test_peak_hour_simulation()
        elif test_name == "7":
            test_get_status()
        elif test_name == "8":
            test_stress_test()
        else:
            print("Usage: python test_elevator.py [test_number]")
            print("  1 - Single elevator single request")
            print("  2 - Multiple requests same direction")
            print("  3 - Multiple elevators")
            print("  4 - Capacity constraint")
            print("  5 - UP and DOWN requests")
            print("  6 - Peak hour simulation")
            print("  7 - Status queries")
            print("  8 - Stress test")
    else:
        # Run all tests interactively
        run_all_tests()
