"""
Elevator System Design - LLD (Low-Level Design)
A scalable, thread-safe elevator system for multi-floor buildings
"""

from enum import Enum
from typing import List, Set, Dict, Optional
from dataclasses import dataclass, field
from datetime import datetime
import threading
from collections import deque
import time


# ============================================================================
# ENUMS - Define constants
# ============================================================================

class ElevatorState(Enum):
    """Elevator operational states"""
    IDLE = "idle"
    MOVING_UP = "moving_up"
    MOVING_DOWN = "moving_down"
    STOPPED = "stopped"
    MAINTENANCE = "maintenance"


class Direction(Enum):
    """Movement direction"""
    UP = "up"
    DOWN = "down"
    IDLE = "idle"


class RequestStatus(Enum):
    """Request processing status"""
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


# ============================================================================
# DATA CLASSES - Core entities
# ============================================================================

@dataclass
class Request:
    """Represents an elevator request from a user"""
    source_floor: int
    destination_floor: int
    direction: Direction
    timestamp: datetime = field(default_factory=datetime.now)
    status: RequestStatus = RequestStatus.PENDING
    request_id: str = ""
    
    def __post_init__(self):
        if not self.request_id:
            self.request_id = f"REQ_{self.timestamp.timestamp()}"


@dataclass
class ElevatorStatus:
    """Current status of an elevator"""
    elevator_id: int
    current_floor: int
    direction: Direction
    state: ElevatorState
    current_load: int
    max_capacity: int
    next_stops: List[int] = field(default_factory=list)
    
    def __str__(self):
        return (f"Elevator {self.elevator_id}: Floor {self.current_floor}, "
                f"Direction: {self.direction.value}, State: {self.state.value}, "
                f"Load: {self.current_load}/{self.max_capacity}")


# ============================================================================
# BUTTON CLASS - Floor and elevator buttons
# ============================================================================

class ExternalButton:
    """Button on each floor (UP/DOWN)"""
    
    def __init__(self, floor: int, direction: Direction):
        self.floor = floor
        self.direction = direction
        self.is_pressed = False
    
    def press(self):
        """User presses the button"""
        self.is_pressed = True
    
    def reset(self):
        """Reset button after elevator serves"""
        self.is_pressed = False


class InternalButton:
    """Button inside elevator (floor destination)"""
    
    def __init__(self, floor: int):
        self.floor = floor
        self.is_pressed = False
    
    def press(self):
        """User presses button inside elevator"""
        self.is_pressed = True
    
    def reset(self):
        """Reset button after reaching floor"""
        self.is_pressed = False


# ============================================================================
# DISPLAY CLASS - Show elevator info
# ============================================================================

class Display:
    """Display information about elevator"""
    
    def __init__(self, elevator_id: int):
        self.elevator_id = elevator_id
        self.current_floor = 0
        self.direction = Direction.IDLE
    
    def show_status(self):
        """Display current elevator status"""
        return (f"Elevator {self.elevator_id}: Floor {self.current_floor}, "
                f"Direction: {self.direction.value}")


# ============================================================================
# ELEVATOR CLASS - Core elevator logic
# ============================================================================

class Elevator:
    """Represents a single elevator"""
    
    def __init__(self, elevator_id: int, max_capacity: int = 10):
        self.elevator_id = elevator_id
        self.current_floor = 0
        self.direction = Direction.IDLE
        self.state = ElevatorState.IDLE
        self.max_capacity = max_capacity
        self.current_load = 0
        
        # Destinations to visit
        self.up_queue: Set[int] = set()  # Floors to visit going up
        self.down_queue: Set[int] = set()  # Floors to visit going down
        
        # Internal and external buttons
        self.internal_buttons: Dict[int, InternalButton] = {}
        self.display = Display(elevator_id)
        
        # Passengers on elevator
        self.passengers: List[int] = []
        
        # Thread safety
        self.lock = threading.RLock()
        
        # Requests being served
        self.current_requests: Dict[int, Request] = {}
    
    def request_floor(self, floor: int):
        """Add floor to elevator's destination queue"""
        with self.lock:
            if floor == self.current_floor:
                return
            
            if floor > self.current_floor:
                self.up_queue.add(floor)
                if self.direction == Direction.IDLE:
                    self.direction = Direction.UP
            else:
                self.down_queue.add(floor)
                if self.direction == Direction.IDLE:
                    self.direction = Direction.DOWN
    
    def add_passenger(self, count: int = 1) -> bool:
        """Add passenger(s) to elevator"""
        with self.lock:
            if self.current_load + count <= self.max_capacity:
                self.current_load += count
                for _ in range(count):
                    self.passengers.append(self.current_floor)
                return True
            return False
    
    def remove_passenger(self, floor: int, count: int = 1) -> int:
        """Remove passenger(s) at specified floor"""
        with self.lock:
            removed = 0
            for _ in range(count):
                if floor in self.passengers:
                    self.passengers.remove(floor)
                    self.current_load -= 1
                    removed += 1
            return removed
    
    def move(self) -> bool:
        """Move elevator one floor in current direction"""
        with self.lock:
            if self.state != ElevatorState.IDLE:
                # Move in current direction
                if self.direction == Direction.UP:
                    self.current_floor += 1
                    self.state = ElevatorState.MOVING_UP
                elif self.direction == Direction.DOWN:
                    self.current_floor -= 1
                    self.state = ElevatorState.MOVING_DOWN
                
                self.display.current_floor = self.current_floor
                self.display.direction = self.direction
                return True
            return False
    
    def stop_at_floor(self) -> bool:
        """Stop elevator at current floor"""
        with self.lock:
            if (self.current_floor in self.up_queue or 
                self.current_floor in self.down_queue or
                self.current_load > 0):
                self.state = ElevatorState.STOPPED
                
                # Remove floor from queues
                self.up_queue.discard(self.current_floor)
                self.down_queue.discard(self.current_floor)
                
                return True
            return False
    
    def decide_direction(self):
        """Decide next direction using SCAN algorithm"""
        with self.lock:
            if not self.up_queue and not self.down_queue:
                self.direction = Direction.IDLE
                self.state = ElevatorState.IDLE
                return
            
            # If going up and no more up requests, go down
            if self.direction == Direction.UP:
                if not self.up_queue:
                    self.direction = Direction.DOWN if self.down_queue else Direction.IDLE
            # If going down and no more down requests, go up
            elif self.direction == Direction.DOWN:
                if not self.down_queue:
                    self.direction = Direction.UP if self.up_queue else Direction.IDLE
    
    def get_status(self) -> ElevatorStatus:
        """Get current elevator status"""
        with self.lock:
            next_stops = sorted(list(self.up_queue) + list(self.down_queue))
            return ElevatorStatus(
                elevator_id=self.elevator_id,
                current_floor=self.current_floor,
                direction=self.direction,
                state=self.state,
                current_load=self.current_load,
                max_capacity=self.max_capacity,
                next_stops=next_stops
            )
    
    def is_full(self) -> bool:
        """Check if elevator is at capacity"""
        return self.current_load >= self.max_capacity
    
    def is_empty(self) -> bool:
        """Check if elevator is empty"""
        return self.current_load == 0
    
    def is_idle(self) -> bool:
        """Check if elevator is idle"""
        return self.state == ElevatorState.IDLE
    
    def __str__(self):
        return self.get_status().__str__()


# ============================================================================
# BUILDING CLASS - Main elevator system controller
# ============================================================================

class Building:
    """Represents the building with multiple elevators"""
    
    def __init__(self, num_floors: int, num_elevators: int, capacity_per_elevator: int = 10):
        self.num_floors = num_floors
        self.elevators: List[Elevator] = [
            Elevator(i, capacity_per_elevator) for i in range(num_elevators)
        ]
        
        # Request tracking
        self.pending_requests: deque = deque()
        self.completed_requests: List[Request] = []
        self.assigned_requests: Dict[str, int] = {}  # request_id -> elevator_id
        
        # Floor buttons
        self.external_buttons: Dict[tuple, ExternalButton] = {}
        self._initialize_buttons()
        
        # Thread safety
        self.lock = threading.RLock()
    
    def _initialize_buttons(self):
        """Initialize external buttons for each floor"""
        for floor in range(self.num_floors):
            if floor < self.num_floors - 1:  # Not top floor
                self.external_buttons[(floor, Direction.UP)] = ExternalButton(floor, Direction.UP)
            if floor > 0:  # Not ground floor
                self.external_buttons[(floor, Direction.DOWN)] = ExternalButton(floor, Direction.DOWN)
    
    def request_elevator(self, source_floor: int, destination_floor: int, 
                        direction: Direction) -> Request:
        """User requests an elevator"""
        if not (0 <= source_floor < self.num_floors):
            raise ValueError(f"Invalid source floor: {source_floor}")
        if not (0 <= destination_floor < self.num_floors):
            raise ValueError(f"Invalid destination floor: {destination_floor}")
        
        request = Request(
            source_floor=source_floor,
            destination_floor=destination_floor,
            direction=direction
        )
        
        with self.lock:
            self.pending_requests.append(request)
            print(f"✓ Request created: {request.request_id} "
                  f"(Floor {source_floor} -> {destination_floor})")
        
        return request
    
    def assign_elevator(self, request: Request) -> Optional[Elevator]:
        """Assign best elevator to request (SCAN-based algorithm)"""
        with self.lock:
            best_elevator = None
            best_score = float('inf')
            
            for elevator in self.elevators:
                if elevator.is_full():
                    continue
                
                # Calculate score: distance from source floor
                distance = abs(elevator.current_floor - request.source_floor)
                
                # Prefer idle elevators
                if elevator.is_idle():
                    distance -= 100
                
                if distance < best_score:
                    best_score = distance
                    best_elevator = elevator
            
            if best_elevator:
                best_elevator.request_floor(request.source_floor)
                best_elevator.request_floor(request.destination_floor)
                request.status = RequestStatus.ASSIGNED
                self.assigned_requests[request.request_id] = best_elevator.elevator_id
                print(f"✓ Assigned {request.request_id} to Elevator {best_elevator.elevator_id}")
                return best_elevator
            
            return None
    
    def process_requests(self):
        """Process pending requests and assign elevators"""
        with self.lock:
            while self.pending_requests:
                request = self.pending_requests.popleft()
                self.assign_elevator(request)
    
    def simulate_step(self):
        """Simulate one time step"""
        self.process_requests()
        
        for elevator in self.elevators:
            with elevator.lock:
                if elevator.state == ElevatorState.STOPPED:
                    # Passengers get off
                    if elevator.current_load > 0:
                        elevator.remove_passenger(elevator.current_floor, elevator.current_load)
                        print(f"  Elevator {elevator.elevator_id}: Passengers exited at floor {elevator.current_floor}")
                    
                    # Decide next direction
                    elevator.decide_direction()
                    if elevator.direction != Direction.IDLE:
                        elevator.state = ElevatorState.MOVING_UP if elevator.direction == Direction.UP else ElevatorState.MOVING_DOWN
                else:
                    # Check if should stop at current floor
                    if elevator.stop_at_floor():
                        print(f"  Elevator {elevator.elevator_id}: Stopped at floor {elevator.current_floor}")
                    elif elevator.direction != Direction.IDLE:
                        # Move to next floor
                        elevator.move()
    
    def get_all_elevator_status(self) -> List[ElevatorStatus]:
        """Get status of all elevators"""
        return [elevator.get_status() for elevator in self.elevators]
    
    def display_status(self):
        """Display status of all elevators"""
        print("\n" + "="*70)
        print("BUILDING STATUS")
        print("="*70)
        for elevator in self.elevators:
            print(f"  {elevator}")
        print(f"Pending Requests: {len(self.pending_requests)}")
        print(f"Completed Requests: {len(self.completed_requests)}")
        print("="*70 + "\n")


# ============================================================================
# MAIN SIMULATION
# ============================================================================

def main():
    """Main simulation"""
    print("\n" + "="*70)
    print("ELEVATOR SYSTEM SIMULATION")
    print("="*70 + "\n")
    
    # Create building with 10 floors and 2 elevators
    building = Building(num_floors=10, num_elevators=2, capacity_per_elevator=5)
    
    # Create some requests
    print("Creating elevator requests...")
    building.request_elevator(source_floor=0, destination_floor=5, direction=Direction.UP)
    building.request_elevator(source_floor=2, destination_floor=7, direction=Direction.UP)
    building.request_elevator(source_floor=8, destination_floor=3, direction=Direction.DOWN)
    building.request_elevator(source_floor=1, destination_floor=6, direction=Direction.UP)
    
    # Simulate for several steps
    print("\nStarting simulation...\n")
    for step in range(30):
        print(f"--- STEP {step + 1} ---")
        building.simulate_step()
        building.display_status()
        time.sleep(0.3)  # Small delay for visualization
        
        # Break if all requests processed and elevators idle
        all_idle = all(e.is_idle() for e in building.elevators)
        if all_idle and len(building.pending_requests) == 0:
            print("✓ All requests completed!")
            break
    
    print("\nFinal Status:")
    building.display_status()


if __name__ == "__main__":
    main()









