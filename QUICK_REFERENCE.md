# Elevator System - Quick Reference for Interviews

## Core Classes Quick Reference

### 1. Request
```python
Request(
    source_floor: int,
    destination_floor: int,
    direction: Direction,
    status: RequestStatus
)
```

### 2. Elevator
```python
Elevator(elevator_id, max_capacity=10)

# Key methods:
- request_floor(floor)         # Add floor to queue
- add_passenger(count)         # Load passenger
- remove_passenger(floor, count) # Unload passenger
- move()                       # Move one floor
- stop_at_floor()             # Stop if needed
- decide_direction()          # SCAN algorithm
- get_status()                # Current status
- is_full() / is_idle()       # State checks
```

### 3. Building
```python
Building(num_floors, num_elevators, capacity_per_elevator)

# Key methods:
- request_elevator(source, dest, direction) # Create request
- assign_elevator(request)     # Dispatch to elevator
- process_requests()           # Handle queue
- simulate_step()             # One simulation step
- get_all_elevator_status()   # Status of all
- display_status()            # Print status
```

## Enums

```python
ElevatorState: IDLE, MOVING_UP, MOVING_DOWN, STOPPED, MAINTENANCE
Direction: UP, DOWN, IDLE
RequestStatus: PENDING, ASSIGNED, IN_PROGRESS, COMPLETED, CANCELLED
```

## Quick Examples

### Example 1: Create Building and Request
```python
from elevator import Building, Direction

# Create 10 floor building with 2 elevators
building = Building(num_floors=10, num_elevators=2, capacity_per_elevator=5)

# Request elevator
request = building.request_elevator(
    source_floor=2,
    destination_floor=7,
    direction=Direction.UP
)
```

### Example 2: Run Simulation
```python
# Process one step
building.simulate_step()

# Check status
for elevator in building.elevators:
    print(elevator.get_status())
    
# Display all
building.display_status()
```

### Example 3: Loop Until Done
```python
for step in range(100):
    building.simulate_step()
    
    # Check if all done
    if all(e.is_idle() for e in building.elevators):
        if len(building.pending_requests) == 0:
            print("All requests completed!")
            break
```

## SCAN Algorithm Explanation

The SCAN algorithm (also called Elevator Algorithm):

1. **Move in one direction** (UP) and serve all requests
2. **Reverse direction** when no more requests in current direction
3. **Move in opposite direction** (DOWN) and serve all requests
4. **Repeat** until all requests completed

**Why SCAN is best:**
- ✓ Minimizes average wait time
- ✓ Fair distribution of service
- ✓ Most realistic (matches real elevators)
- ✓ Easy to implement and explain

## Thread Safety Pattern

```python
# All operations use locks:
self.lock = threading.RLock()

with self.lock:
    # Safe operation here
    self.current_floor += 1
```

## Common Interview Questions & Answers

### Q1: How do you handle elevator at capacity?
```python
def assign_elevator(request):
    for elevator in elevators:
        if elevator.is_full():
            continue  # Skip full elevators
        # Assign to this elevator
```

### Q2: How do you implement SCAN algorithm?
```python
def decide_direction(self):
    if self.direction == Direction.UP:
        if not self.up_queue:  # No more UP requests
            self.direction = Direction.DOWN  # Switch to DOWN
    elif self.direction == Direction.DOWN:
        if not self.down_queue:  # No more DOWN requests
            self.direction = Direction.UP  # Switch to UP
```

### Q3: How do you choose best elevator for a request?
```python
def assign_elevator(request):
    best_elevator = None
    best_score = infinity
    
    for elevator in elevators:
        if elevator.is_full():
            continue
        
        distance = abs(elevator.current_floor - request.source_floor)
        
        # Prefer idle elevators
        if elevator.is_idle():
            distance -= 100
        
        if distance < best_score:
            best_score = distance
            best_elevator = elevator
    
    return best_elevator
```

### Q4: What about thread safety?
```python
# Use RLock for recursive locking
self.lock = threading.RLock()

# Wrap all shared state access
with self.lock:
    self.current_load += 1
    self.up_queue.add(floor)
```

### Q5: How to handle requests from same floor, different directions?
```python
# Store buttons separately per direction
self.external_buttons[(floor, Direction.UP)]
self.external_buttons[(floor, Direction.DOWN)]

# Handle each independently
for direction in [Direction.UP, Direction.DOWN]:
    if (floor, direction) in self.external_buttons:
        # Process this request
```

## Time & Space Complexity

| Operation | Time | Space |
|-----------|------|-------|
| request_elevator | O(e) | O(1) |
| assign_elevator | O(e) | O(1) |
| move | O(1) | O(1) |
| get_status | O(e) | O(e*f) |
| simulate_step | O(e) | O(1) |

Where: e = elevators, f = floors

## Testing Tips

1. **Test single elevator first** - simple debugging
2. **Test capacity** - ensure full elevator skips requests
3. **Test direction changes** - verify SCAN logic
4. **Test stress** - many requests, many elevators
5. **Test edge cases** - same floor, invalid floors

## File Structure

```
elavator/
├── elevator.py          # Main implementation (450+ lines)
├── test_elevator.py     # 10 comprehensive test cases
├── README.md            # Full documentation
├── Problem.txt          # Requirements document
├── QUICK_REFERENCE.md   # This file
└── run.sh              # Quick start script
```

## Running Tests

```bash
# Run specific test
python test_elevator.py 1        # Single elevator
python test_elevator.py 6        # Peak hour
python test_elevator.py 8        # Stress test

# Run all tests interactively
python test_elevator.py

# Run main simulation
python elevator.py
```

## Key Implementation Details

### Data Structures
```python
# Use sets for floor queues (no duplicates)
self.up_queue: Set[int] = set()
self.down_queue: Set[int] = set()

# Use deque for request queue (FIFO)
self.pending_requests: deque = deque()

# Dictionary for buttons
self.external_buttons: Dict[tuple, ExternalButton] = {}
```

### State Transitions
```
IDLE → MOVING_UP → STOPPED → MOVING_DOWN → IDLE
        ↘         ↙
         MOVING_DOWN
```

### Request Flow
```
User Request
    ↓
request_elevator() → Creates Request
    ↓
Process requests → assign_elevator()
    ↓
Elevator.request_floor() → Add to queue
    ↓
simulate_step() → Move, stop, decide direction
    ↓
Completed
```

## Interview Tips

1. **Explain design choices**
   - "I use sets for queues to avoid duplicate floors"
   - "I use locks for thread safety"
   - "I use SCAN for optimal performance"

2. **Discuss trade-offs**
   - SCAN vs FCFS vs LOOK
   - Capacity vs wait time
   - Memory vs performance

3. **Mention scalability**
   - "System scales to 100+ floors"
   - "Supports any number of elevators"
   - "Thread-safe for concurrent requests"

4. **Ask clarifying questions**
   - "How many floors? Elevators?"
   - "What's the max capacity per elevator?"
   - "Should we optimize for wait time or energy?"

5. **Start simple, build up**
   - Implement basic elevator first
   - Add multiple elevators
   - Implement SCAN algorithm
   - Add edge cases
   - Optimize

## Common Mistakes to Avoid

❌ Don't forget thread safety
✓ Use locks for all shared state

❌ Don't use simple FCFS
✓ Implement SCAN algorithm

❌ Don't forget capacity check
✓ Skip full elevators

❌ Don't forget direction changes
✓ Reverse when queue empty

❌ Don't ignore edge cases
✓ Handle same floor, invalid input, etc.

## Final Checklist

- [ ] Basic elevator movement (move up/down)
- [ ] State management (IDLE, MOVING, STOPPED)
- [ ] Request queuing (up_queue, down_queue)
- [ ] Multiple elevators
- [ ] Capacity constraints
- [ ] SCAN algorithm
- [ ] Direction management
- [ ] Thread safety
- [ ] Status display
- [ ] Comprehensive tests

---

**Good luck with your interview!** 🚀

For detailed explanations, see README.md
For requirements, see Problem.txt
For code examples, see elevator.py and test_elevator.py
