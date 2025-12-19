# Data Structures Guide - Elevator System

A comprehensive guide to understanding all data structures used in the elevator system. This document explains what each data structure is, why it was chosen, and how it works.

---

## Table of Contents

- [Overview](#overview)
- [Enums (Type-Safe Constants)](#enums-type-safe-constants)
- [Dataclasses (Data Containers)](#dataclasses-data-containers)
- [Regular Classes (Complex Objects)](#regular-classes-complex-objects)
- [Collections (Sets, Deques, Dicts)](#collections-sets-deques-dicts)
- [Comparison Table](#comparison-table)
- [Why These Choices](#why-these-choices)
- [Memory & Performance](#memory--performance)

---

## Overview

The elevator system uses **7 main data structures** organized in a hierarchy:

```
┌─────────────────────────────────────────────┐
│        Elevator System Data Structures      │
├─────────────────────────────────────────────┤
│                                             │
│  ENUMS (Constants)                         │
│  ├── ElevatorState (5 values)              │
│  ├── Direction (3 values)                  │
│  └── RequestStatus (5 values)              │
│                                             │
│  DATACLASSES (Immutable Data)              │
│  ├── Request (User request info)           │
│  └── ElevatorStatus (Elevator snapshot)    │
│                                             │
│  REGULAR CLASSES (Stateful Objects)        │
│  ├── Elevator (Core logic)                 │
│  ├── Building (Coordinator)                │
│  ├── Button (UI interaction)               │
│  └── Display (Status display)              │
│                                             │
│  COLLECTIONS (Container Types)             │
│  ├── Set<int> (Floor queues)               │
│  ├── Deque (Request queue)                 │
│  └── Dict (Button/status maps)             │
│                                             │
└─────────────────────────────────────────────┘
```

---

## Enums (Type-Safe Constants)

### What is an Enum?

An **Enum** is a set of symbolic names (members) bound to unique, constant values. Instead of using magic strings or numbers, enums provide type-safe constants.

### Why Enums?

✓ **Type Safety** - Prevents invalid values  
✓ **Readability** - Clear meaning  
✓ **Maintainability** - Centralized constants  
✓ **IDE Support** - Autocomplete and validation  

### 1. ElevatorState

**Purpose**: Represents the operational state of an elevator

**Definition**:
```python
class ElevatorState(Enum):
    IDLE = "idle"              # Waiting, no requests
    MOVING_UP = "moving_up"    # Traveling upward
    MOVING_DOWN = "moving_down"  # Traveling downward
    STOPPED = "stopped"        # At a floor, doors open
    MAINTENANCE = "maintenance"  # Out of service
```

**State Transitions**:
```
         ┌─→ IDLE ←─┐
         │           │
MOVING_UP │           │ MOVING_DOWN
         │           │
         └─→ STOPPED ←─┘
```

**Usage Example**:
```python
if elevator.state == ElevatorState.IDLE:
    print("Elevator is waiting")

elevator.state = ElevatorState.MOVING_UP
```

**Memory**: ~56 bytes per enum (Python object overhead)

---

### 2. Direction

**Purpose**: Indicates movement direction

**Definition**:
```python
class Direction(Enum):
    UP = "up"      # Moving to higher floors
    DOWN = "down"  # Moving to lower floors
    IDLE = "idle"  # Not moving
```

**Usage Pattern**:
```python
# When assigning request
if source_floor < destination_floor:
    direction = Direction.UP
else:
    direction = Direction.DOWN

# In elevator logic
if self.direction == Direction.UP:
    self.current_floor += 1
```

**Memory**: ~48 bytes per enum

---

### 3. RequestStatus

**Purpose**: Tracks the lifecycle of a request

**Definition**:
```python
class RequestStatus(Enum):
    PENDING = "pending"          # Created, waiting for assignment
    ASSIGNED = "assigned"        # Assigned to an elevator
    IN_PROGRESS = "in_progress"  # Elevator moving to request
    COMPLETED = "completed"      # Delivered to destination
    CANCELLED = "cancelled"      # Cancelled by user
```

**Request Lifecycle**:
```
PENDING → ASSIGNED → IN_PROGRESS → COMPLETED
                          ↓
                      CANCELLED (at any point)
```

**Usage**:
```python
request.status = RequestStatus.ASSIGNED
if request.status == RequestStatus.COMPLETED:
    print("Request fulfilled")
```

**Memory**: ~56 bytes per enum

---

## Dataclasses (Data Containers)

### What is a Dataclass?

A **dataclass** is a class optimized for storing data with automatic `__init__`, `__repr__`, and other methods. They're immutable by default in this design.

### Why Dataclasses?

✓ **Less Boilerplate** - Auto generates methods  
✓ **Type Hints** - Built-in type checking  
✓ **Immutability** - Data consistency  
✓ **Easy Serialization** - Convert to dict/JSON  

---

### 1. Request

**Purpose**: Represents a single user's elevator request

**Definition**:
```python
@dataclass
class Request:
    source_floor: int              # Where user is (0-9)
    destination_floor: int         # Where user wants to go
    direction: Direction           # UP or DOWN
    timestamp: datetime = field(default_factory=datetime.now)  # When created
    status: RequestStatus = RequestStatus.PENDING  # Current status
    request_id: str = ""           # Unique identifier
```

**Structure Diagram**:
```
Request
├── source_floor: 2
├── destination_floor: 7
├── direction: Direction.UP
├── timestamp: 2025-12-19 10:30:45
├── status: RequestStatus.PENDING
└── request_id: "REQ_1702998456.789"
```

**Memory Per Request**: ~200-250 bytes

**Example**:
```python
# Create a request
request = Request(
    source_floor=2,
    destination_floor=7,
    direction=Direction.UP
)

# Access fields
print(f"Going from {request.source_floor} to {request.destination_floor}")

# Modify status
request.status = RequestStatus.ASSIGNED
```

**Why Immutable?**
- Prevents accidental modifications
- Thread-safe (no locks needed for reading)
- Can be used as dictionary key

---

### 2. ElevatorStatus

**Purpose**: Snapshot of an elevator's current state

**Definition**:
```python
@dataclass
class ElevatorStatus:
    elevator_id: int            # Which elevator (0, 1, 2, ...)
    current_floor: int          # Current position (0-9)
    direction: Direction        # UP, DOWN, or IDLE
    state: ElevatorState        # IDLE, MOVING_UP, etc.
    current_load: int           # Number of passengers
    max_capacity: int           # Max passengers
    next_stops: List[int] = field(default_factory=list)  # Planned stops
```

**Structure Diagram**:
```
ElevatorStatus
├── elevator_id: 0
├── current_floor: 5
├── direction: Direction.UP
├── state: ElevatorState.MOVING_UP
├── current_load: 3
├── max_capacity: 10
└── next_stops: [6, 8, 9]
```

**Memory Per Status**: ~300-350 bytes

**Example**:
```python
# Get elevator status
status = elevator.get_status()

# Check if full
if status.current_load >= status.max_capacity:
    print("Elevator full")

# Display
print(f"Elevator {status.elevator_id}: Floor {status.current_floor}")
```

**Usage Pattern**:
```python
# Get all statuses for display
statuses = building.get_all_elevator_status()
for status in statuses:
    print(status)  # Uses __str__ method
```

---

## Regular Classes (Complex Objects)

### What are Regular Classes?

Regular classes manage **state and behavior** over time. They're mutable and designed for complex logic.

### Why Regular Classes?

✓ **State Management** - Tracks changes over time  
✓ **Methods** - Implements logic  
✓ **Encapsulation** - Hide internal details  
✓ **Thread Safety** - Can use locks  

---

### 1. Elevator Class

**Purpose**: Represents and controls a single elevator

**Key Attributes**:
```python
class Elevator:
    # Identity
    elevator_id: int
    
    # Current State
    current_floor: int              # 0-9
    direction: Direction            # UP, DOWN, IDLE
    state: ElevatorState            # IDLE, MOVING_UP, etc.
    
    # Capacity Management
    max_capacity: int               # Max passengers
    current_load: int               # Current passengers
    passengers: List[int]           # Floor each passenger is on
    
    # Floor Queues
    up_queue: Set[int]              # Floors to visit going UP
    down_queue: Set[int]            # Floors to visit going DOWN
    
    # UI Components
    internal_buttons: Dict[int, InternalButton]
    display: Display
    
    # Thread Safety
    lock: threading.RLock()
    
    # Tracking
    current_requests: Dict[int, Request]
```

**Memory Breakdown Per Elevator**:
- Base object: ~56 bytes
- up_queue (10 floors): ~200 bytes
- down_queue (10 floors): ~200 bytes
- passengers (10 max): ~100 bytes
- Lock object: ~140 bytes
- Total: ~700 bytes per elevator

**Key Methods**:
```python
# Adding/removing requests
request_floor(floor)           # O(1)
add_passenger(count)           # O(1)
remove_passenger(floor, count) # O(n)

# Movement
move()                         # O(1)
stop_at_floor()               # O(1)
decide_direction()            # O(1)

# Status
get_status()                  # O(1)
is_full()                     # O(1)
is_idle()                     # O(1)
```

**State Machine**:
```python
# Transitions
IDLE → MOVING_UP/DOWN → STOPPED → MOVING_UP/DOWN → IDLE
```

---

### 2. Building Class

**Purpose**: Coordinates all elevators

**Key Attributes**:
```python
class Building:
    # Configuration
    num_floors: int
    
    # Elevators
    elevators: List[Elevator]       # All elevators
    
    # Requests
    pending_requests: deque         # Waiting for assignment
    completed_requests: List[Request]  # Completed requests
    assigned_requests: Dict[str, int]  # request_id → elevator_id
    
    # UI Components
    external_buttons: Dict[tuple, ExternalButton]  # (floor, direction)
    
    # Thread Safety
    lock: threading.RLock()
```

**Memory Per Building** (10 floors, 2 elevators):
- Base: ~56 bytes
- elevators list: ~200 bytes
- external_buttons dict: ~400 bytes
- locks: ~280 bytes
- Total: ~1KB base + elevator memory

**Key Methods**:
```python
# Request management
request_elevator(source, dest, direction)  # O(1) - add to queue
assign_elevator(request)                   # O(e) - find best elevator
process_requests()                         # O(r) - process queue

# Simulation
simulate_step()                            # O(e) - move elevators
get_all_elevator_status()                  # O(e) - snapshot all

# Display
display_status()                           # O(e) - print status
```

---

### 3. Button Classes

**Purpose**: Represent physical buttons

**ExternalButton** (on each floor):
```python
class ExternalButton:
    floor: int              # Which floor
    direction: Direction    # UP or DOWN
    is_pressed: bool       # Currently pressed?
```

**Memory**: ~100 bytes per button

**InternalButton** (inside elevator):
```python
class InternalButton:
    floor: int             # Which floor
    is_pressed: bool      # Currently pressed?
```

**Memory**: ~80 bytes per button

**Example Usage**:
```python
# Get button for floor 5, going UP
button = building.external_buttons[(5, Direction.UP)]
button.press()
# → Triggers request_elevator()
```

---

### 4. Display Class

**Purpose**: Shows elevator status

**Attributes**:
```python
class Display:
    elevator_id: int
    current_floor: int
    direction: Direction
```

**Memory**: ~100 bytes per display

**Usage**:
```python
display = Display(elevator_id=0)
display.current_floor = 5
display.direction = Direction.UP
print(display.show_status())
# Output: "Elevator 0: Floor 5, Direction: up"
```

---

## Collections (Container Types)

### 1. Set<int> (Floor Queues)

**Why Set for Floor Queues?**

```python
# Without set (list) - Problem: duplicates!
floors = [2, 5, 5, 8, 5, 3]  # Wasteful, 5 appears 3x

# With set - Solution: automatic deduplication
floors: Set[int] = {2, 5, 8, 3}  # Only unique values
```

**Characteristics**:
- **No Duplicates** - Each floor only once
- **O(1) Add/Remove** - Constant time
- **O(1) Contains** - Fast lookup
- **Unordered** - No particular order

**Usage in Elevator**:
```python
class Elevator:
    up_queue: Set[int] = set()
    down_queue: Set[int] = set()
    
    def request_floor(self, floor):
        if floor > self.current_floor:
            self.up_queue.add(floor)  # Duplicates auto-ignored
        else:
            self.down_queue.add(floor)
```

**Memory Per Set** (10 floors):
- Empty set: ~232 bytes
- With 5 floors: ~360 bytes
- With 10 floors: ~528 bytes

**Example**:
```python
up_queue = {3, 5, 8}
up_queue.add(5)  # Still {3, 5, 8}
up_queue.discard(3)  # {5, 8}
5 in up_queue  # True, O(1) lookup
```

---

### 2. Deque (Request Queue)

**What is a Deque?**

A **double-ended queue** - can add/remove from both ends.

**Why Deque for Requests?**

```python
# Regular list - inefficient for queuing
requests = []
requests.append(req1)  # O(1) add to end
requests.pop(0)        # O(n) remove from start - SLOW!

# Deque - efficient for queuing
from collections import deque
requests = deque()
requests.append(req1)  # O(1) add to end
requests.popleft()     # O(1) remove from start - FAST!
```

**FIFO Behavior** (First In, First Out):
```
REQUEST QUEUE (Deque)

        Head         Tail
         ↓            ↓
    [REQ1] ← [REQ2] ← [REQ3]  (new requests added here)
    ↑
    popleft() - processes first request
```

**Usage in Building**:
```python
class Building:
    pending_requests: deque = deque()
    
    def request_elevator(self, source, dest, direction):
        request = Request(source, dest, direction)
        self.pending_requests.append(request)  # Add to tail
    
    def process_requests(self):
        while self.pending_requests:
            request = self.pending_requests.popleft()  # Remove from head
            self.assign_elevator(request)
```

**Memory Per Deque**:
- Empty: ~120 bytes
- With 10 requests: ~800 bytes
- With 100 requests: ~7KB

**Complexity**:
```
Operation    | List  | Deque
append()     | O(1)  | O(1)
popleft()    | O(n)  | O(1)  ← Why we use deque!
pop()        | O(1)  | O(1)
```

---

### 3. Dict (Button & Status Maps)

**Purpose**: Fast lookup by key

**External Buttons Map**:
```python
external_buttons: Dict[tuple, ExternalButton] = {
    (0, Direction.UP): ExternalButton(0, Direction.UP),
    (1, Direction.UP): ExternalButton(1, Direction.UP),
    (1, Direction.DOWN): ExternalButton(1, Direction.DOWN),
    (2, Direction.UP): ExternalButton(2, Direction.UP),
    ...
}

# Lookup by floor and direction - O(1)
button = external_buttons[(5, Direction.UP)]
```

**Assigned Requests Map**:
```python
assigned_requests: Dict[str, int] = {
    "REQ_1702998456.789": 0,  # request_id → elevator_id
    "REQ_1702998456.790": 1,
    "REQ_1702998456.791": 0,
}

# Find which elevator has a request - O(1)
elevator_id = assigned_requests[request_id]
```

**Characteristics**:
- **O(1) Lookup** - Constant time access
- **O(1) Insert/Delete** - Constant time
- **Key-Value Pairs** - Flexible mapping
- **Unordered** (in Python 3.7+, insertion order preserved)

**Memory Per Dict**:
- Empty dict: ~240 bytes
- With 10 items: ~500 bytes
- With 100 items: ~3KB

---

## Comparison Table

| Data Structure | Type | Use Case | Memory | Lookup | Add/Remove |
|---|---|---|---|---|---|
| **Set<int>** | Collection | Floor queues (no duplicates) | Low | O(1) | O(1) |
| **Deque** | Collection | Request queue (FIFO) | Low | O(n) | O(1) both ends |
| **Dict** | Collection | Button/request mapping | Medium | O(1) | O(1) |
| **List<int>** | Collection | Passenger floors | Low | O(n) | O(n) |
| **Request** | Dataclass | Immutable request data | 200B | N/A | N/A |
| **ElevatorStatus** | Dataclass | Status snapshot | 300B | N/A | N/A |
| **Elevator** | Class | Stateful elevator logic | 700B+ | N/A | Methods |
| **Building** | Class | Coordinator logic | 1KB+ | N/A | Methods |

---

## Why These Choices

### Set vs List for Floor Queues

```python
# Problem with List
up_queue_list = [3, 5, 8, 5, 3]  # Duplicates!
up_queue_list.append(5)  # [3, 5, 8, 5, 3, 5]

# Solution with Set
up_queue_set = {3, 5, 8}  # Automatic deduplication
up_queue_set.add(5)  # Still {3, 5, 8}
```

**Benefits**:
- No duplicate stops
- Faster lookups (O(1) vs O(n))
- Smaller memory for same data
- Cleaner logic

### Deque vs List for Request Queue

```python
# Problem with List - slow removal from front
queue_list = [req1, req2, req3]
queue_list.pop(0)  # O(n) - must shift all elements!

# Solution with Deque - fast removal from front
queue_deque = deque([req1, req2, req3])
queue_deque.popleft()  # O(1) - direct pointer move!
```

**Benefits**:
- Process requests efficiently
- No array shifting overhead
- True FIFO behavior

### Dict for Button Mapping

```python
# Problem with List
buttons = [button1, button2, button3, ...]  # How to find by (floor, dir)?
# Must search linearly: O(n)

# Solution with Dict
buttons = {
    (0, Direction.UP): button1,
    (1, Direction.DOWN): button2,
    ...
}
# Direct lookup: O(1)
```

**Benefits**:
- Instant lookup by floor+direction
- Scalable to any building size
- Clear semantics

### Regular Classes for Stateful Objects

```python
# Why not dataclass for Elevator?
# Dataclass = immutable, no methods, no state changes
# Elevator needs:
# - State that changes (current_floor, direction)
# - Methods that modify state (move(), stop_at_floor())
# - Thread safety (locks)
# → Regular class required!
```

---

## Memory & Performance

### Total Memory Usage

**Example Building**: 10 floors, 2 elevators

```
Building:
├── Building object: 1 KB
├── Elevator 0: 700 B (queues, lock, etc.)
├── Elevator 1: 700 B
├── External buttons (18 total): 1.8 KB
├── Internal buttons (20 total): 1.6 KB
├── Pending requests queue: 500 B (empty)
└── Display objects: 200 B
────────────────────────
Total: ~7-8 KB baseline
```

**Per Active Request**: ~200-250 bytes

**Peak Scenario** (100 requests):
```
Base system: 8 KB
100 requests: 25 KB
Total: ~33 KB
```

### Performance Characteristics

**Operation Complexities**:

```
Operation                | Time | Space | Notes
─────────────────────────┼──────┼───────┼──────────────────
request_elevator()       | O(1) | O(1)  | Add to deque
assign_elevator()        | O(e) | O(1)  | e = elevators
process_requests()       | O(r) | O(1)  | r = requests
move() / stop_at_floor() | O(1) | O(1)  | Single updates
simulate_step()          | O(e) | O(1)  | e = elevators
get_all_status()         | O(e) | O(e)  | Copy all statuses
is_full() / is_idle()    | O(1) | O(1)  | Just check fields
up_queue.add()           | O(1) | O(1)  | Set operation
pending_requests.pop()   | O(1) | O(1)  | Deque operation
```

### Optimization Tricks

**1. Use Set for Floor Queues**
```python
# Good: O(1) duplicate check
if floor not in self.up_queue:
    self.up_queue.add(floor)

# Bad: O(n) duplicate check
if floor not in self.up_queue_list:  
    self.up_queue_list.append(floor)
```

**2. Use Deque for FIFO Queue**
```python
# Good: O(1) removal from front
request = self.pending_requests.popleft()

# Bad: O(n) removal from front
request = self.pending_requests.pop(0)
```

**3. Use Dict for Lookups**
```python
# Good: O(1) lookup
button = self.external_buttons[(floor, direction)]

# Bad: O(n) search
button = None
for b in self.all_buttons:
    if b.floor == floor and b.direction == direction:
        button = b
```

---

## Summary

| Structure | Type | Why Used | Key Benefit |
|-----------|------|----------|-------------|
| **Enum** | Constants | Type safety, readability | Prevents invalid values |
| **Dataclass** | Data holder | Less boilerplate | Immutable, type-safe |
| **Class** | Logic + state | Complex behavior | Methods, thread safety |
| **Set** | Collection | Floor queues | No duplicates, O(1) ops |
| **Deque** | Collection | Request queue | O(1) front removal |
| **Dict** | Collection | Button mapping | O(1) lookup by key |

All together, these structures create a **performant, scalable, and maintainable elevator system**!

---

**Next**: Study how these structures interact in [README.md](README.md)
