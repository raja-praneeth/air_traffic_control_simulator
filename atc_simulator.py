import heapq
import time
from collections import deque
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, Dict, List, Callable
import pandas as pd

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext

# Defines the possible status states for a plane.
class PlaneStatus(Enum):
    NORMAL = "Normal"
    LOW_FUEL = "Low Fuel"
    EMERGENCY = "Emergency"
    MEDICAL_EMERGENCY = "Medical Emergency"
    
    # Returns a list of all plane status values.
    @classmethod
    def get_values(cls):
        return [c.value for c in cls]

# Represents a node in the custom linked list queue.
class Node:
    # Initializes a node with a plane object.
    def __init__(self, plane):
        self.plane = plane
        self.next = None

# Implements a FIFO queue using a linked list structure.
class LinkedListQueue:
    # Initializes an empty queue.
    def __init__(self):
        self.front = None
        self.rear = None
        self.size = 0
    # Adds a plane to the rear of the queue.
    def enqueue(self, plane):
        node = Node(plane)
        if not self.rear:
            self.front = self.rear = node
        else:
            self.rear.next = node
            self.rear = node
        self.size += 1
    # Removes and returns the plane from the front of the queue.
    def dequeue(self):
        if not self.front:
            return None
        plane = self.front.plane
        self.front = self.front.next
        if not self.front:
            self.rear = None
        self.size -= 1
        return plane
    # Checks if the queue is empty.
    def is_empty(self):
        return self.size == 0
    # Returns the number of planes in the queue.
    def __len__(self):
        return self.size
    # Converts the queue content to a list.
    def to_list(self):
        result = []
        current = self.front
        while current:
            result.append(current.plane)
            current = current.next
        return result

# Implements a LIFO stack to track landed planes.
class Stack:
    # Initializes an empty stack.
    def __init__(self):
        self.items = []
    # Adds a plane to the top of the stack.
    def push(self, plane):
        self.items.append(plane)
    
    # Returns a string representation of the last 5 landed planes for display.
    def get_display_str(self) -> str:
        if not self.items:
            return "No landed planes yet."
        
        lines = ["\n Recently Landed Planes (Last 5):"]
        for plane in reversed(self.items[-5:]):
            lines.append(f"  - {plane}")
        return "\n".join(lines)
    
# Represents a plane with flight details and priority for landing.
@dataclass(order=True)
class Plane:
    priority: int = field(init=False, repr=False)
    flight_number: str
    fuel_level: int
    status: PlaneStatus
    arrival_time: float = field(default_factory=time.time, compare=False)
    
    # Calculates and sets the priority after initialization.
    def __post_init__(self):
        self.priority = self._calculate_priority()
        
    # Determines the plane's landing priority based on its status and fuel.
    def _calculate_priority(self):
        if self.status in [PlaneStatus.EMERGENCY, PlaneStatus.MEDICAL_EMERGENCY]:
            return max(0, 20 - self.fuel_level) 
        elif self.status == PlaneStatus.LOW_FUEL:
            return 100 + self.fuel_level
        else:
            return 200 + self.fuel_level
            
    # Returns a formatted string representation of the plane.
    def __str__(self):
        return (f"Flight {self.flight_number} | Fuel: {self.fuel_level} min | "
                f"Status: {self.status.value} | Priority: {self.priority}")

# Implements a min-heap based priority queue for emergency landings.
class EmergencyPriorityQueue:
    # Initializes an empty min-heap.
    def __init__(self):
        self.heap = []
    # Adds a plane to the priority queue.
    def enqueue(self, plane):
        heapq.heappush(self.heap, plane)
    # Removes and returns the highest priority plane (lowest priority number).
    def dequeue(self) -> Optional[Plane]:
        return heapq.heappop(self.heap) if self.heap else None
    # Checks if the queue is empty.
    def is_empty(self):
        return len(self.heap) == 0
    # Returns the number of planes in the queue.
    def __len__(self):
        return len(self.heap)

# Manages the flow of planes, queues, and runways at the airport.
class AirportTrafficController:
    # Initializes the ATC system with queues, stack, and available runways.
    def __init__(self, num_runways: int = 4):
        self.emergency_queue = EmergencyPriorityQueue()
        self.standard_queue = LinkedListQueue()
        self.landed_stack = Stack()
        self.runway_queue = deque(range(1, num_runways + 1))
        self.plane_registry: Dict[str, Plane] = {}
        self.num_runways = num_runways
        self.landing_duration = 3 

    # Registers a plane and places it into the appropriate queue, returning a status string.
    def register_plane(self, plane: Plane) -> str:
        if plane.flight_number in self.plane_registry:
            return f" Flight {plane.flight_number} is already registered."
            
        self.plane_registry[plane.flight_number] = plane
        if plane.status in [PlaneStatus.EMERGENCY, PlaneStatus.MEDICAL_EMERGENCY]:
            self.emergency_queue.enqueue(plane)
            return f" {plane.flight_number} -> EMERGENCY queue (Priority: {plane.priority})"
        else:
            self.standard_queue.enqueue(plane)
            if plane.status == PlaneStatus.LOW_FUEL:
                return f" {plane.flight_number} -> STANDARD queue (Priority: {plane.priority})"
            else:
                return f" {plane.flight_number} -> STANDARD queue (Priority: {plane.priority})"

    # Searches for a plane by flight number in the registry, returning its status.
    def find_plane(self, flight_number: str) -> str:
        plane = self.plane_registry.get(flight_number)
        if plane:
            return f" {plane}"
        else:
            return " Plane not found in registry."

    # Returns the count of currently available runways.
    def available_runways(self) -> int:
        return len(self.runway_queue)

    # Retrieves the next plane to land, prioritizing the emergency queue.
    def _get_next_plane(self) -> Optional[Plane]:
        if not self.emergency_queue.is_empty():
            return self.emergency_queue.dequeue()
        if not self.standard_queue.is_empty():
            return self.standard_queue.dequeue()
        return None
    
    # Generates a detailed string of the current airport and queue status.
    def get_status_string(self) -> str:
        lines = [
            "\n" + "=" * 70,
            " AIRPORT TRAFFIC CONTROL STATUS",
            "=" * 70,
            f"Total Runways: {self.num_runways}",
            f"Available Runways: {self.available_runways()} {list(self.runway_queue)}",
            f"Emergency Queue: {len(self.emergency_queue)}",
            f"Standard Queue: {len(self.standard_queue)}",
            self.landed_stack.get_display_str(),
            "=" * 70 + "\n"
        ]
        return "\n".join(lines)

# Loads planes from a specified Excel file and registers them with the ATC.
def register_planes_from_excel(atc: AirportTrafficController, file_path: str, log_func: Callable[[str], None]):
    try:
        df = pd.read_excel(file_path)
    except Exception as e:
        log_func(f" Error reading Excel file: {e}")
        return

    required_cols = {"FlightNumber", "FuelLevel", "Status"}
    if not required_cols.issubset(df.columns):
        log_func(f" Excel file must contain columns: {required_cols}")
        return
        
    count = 0
    for _, row in df.iterrows():
        try:
            flight_number = str(row["FlightNumber"]).strip()
            fuel_level = int(row["FuelLevel"])
            
            status_str = str(row["Status"]).strip().replace(" ", "_").upper()
            
            status_match = None
            for status in PlaneStatus:
                if status.name == status_str or status.value.replace(" ", "_").upper() == status_str:
                    status_match = status
                    break
            
            if status_match is None:
                raise ValueError(f"'{row['Status']}' is not a valid status.")

            plane = Plane(flight_number, fuel_level, status_match)
            status_message = atc.register_plane(plane)
            log_func(status_message)
            count += 1
            
        except Exception as e:
            log_func(f" Skipping row (Flight: {row.get('FlightNumber', 'N/A')}) due to error: {e}")
            
    log_func(f" Successfully registered {count} planes from {file_path}.")


# Main application class for the Air Traffic Control GUI.
class ATCGui(tk.Tk):
    # Initializes the main window and instance variables.
    def __init__(self):
        super().__init__()
        self.title("Air Traffic Control Simulator")
        self.geometry("1000x700")
        
        self.atc: Optional[AirportTrafficController] = None
        self.planes_to_land_count = 0
        self.landing_in_progress = False

        self.create_widgets()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    # Sets up all the GUI elements and layout.
    def create_widgets(self):
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        left_pane = ttk.Frame(main_frame, width=350)
        left_pane.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        right_pane = ttk.Frame(main_frame)
        right_pane.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.setup_frame = ttk.LabelFrame(left_pane, text="1. Simulation Setup")
        self.setup_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(self.setup_frame, text="Number of Runways:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.runway_entry = ttk.Entry(self.setup_frame, width=5)
        self.runway_entry.grid(row=0, column=1, padx=5, pady=5)
        self.runway_entry.insert(0, "4")
        
        self.start_button = ttk.Button(self.setup_frame, text="Start Simulation", command=self.start_simulation)
        self.start_button.grid(row=0, column=2, padx=5, pady=5)

        self.main_controls_frame = ttk.Frame(left_pane)
        self.main_controls_frame.pack(fill=tk.BOTH, expand=True)
        
        reg_frame = ttk.LabelFrame(self.main_controls_frame, text="2. Register Plane")
        reg_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(reg_frame, text="Flight Number:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.fn_entry = ttk.Entry(reg_frame)
        self.fn_entry.grid(row=0, column=1, columnspan=2, padx=5, pady=2, sticky="ew")
        
        ttk.Label(reg_frame, text="Fuel Level (min):").grid(row=1, column=0, padx=5, pady=2, sticky="w")
        self.fuel_entry = ttk.Entry(reg_frame, width=10)
        self.fuel_entry.grid(row=1, column=1, padx=5, pady=2, sticky="w")
        
        ttk.Label(reg_frame, text="Status:").grid(row=2, column=0, padx=5, pady=2, sticky="w")
        self.status_var = tk.StringVar(self)
        status_options = PlaneStatus.get_values()
        self.status_menu = ttk.OptionMenu(reg_frame, self.status_var, status_options[0], *status_options)
        self.status_menu.grid(row=2, column=1, columnspan=2, padx=5, pady=2, sticky="ew")
        
        self.register_button = ttk.Button(reg_frame, text="Register", command=self.register_manual_plane)
        self.register_button.grid(row=3, column=0, columnspan=3, pady=5)
        
        load_frame = ttk.LabelFrame(self.main_controls_frame, text="3. Load from File")
        load_frame.pack(fill=tk.X, pady=5)
        
        self.load_button = ttk.Button(load_frame, text="Load from Excel...", command=self.load_from_excel)
        self.load_button.pack(pady=5, padx=5)
        
        land_frame = ttk.LabelFrame(self.main_controls_frame, text="4. Process Landings")
        land_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(land_frame, text="Planes to land:").grid(row=0, column=0, padx=5, pady=5)
        self.land_spinbox = ttk.Spinbox(land_frame, from_=1, to=100, width=5)
        self.land_spinbox.grid(row=0, column=1, padx=5, pady=5)
        self.land_spinbox.set("1")
        
        self.land_button = ttk.Button(land_frame, text="Process Batch", command=self.process_batch)
        self.land_button.grid(row=0, column=2, padx=5, pady=5)
        
        util_frame = ttk.LabelFrame(self.main_controls_frame, text="5. Utilities")
        util_frame.pack(fill=tk.X, pady=5)
        
        self.status_button = ttk.Button(util_frame, text="Show System Status", command=self.show_gui_status)
        self.status_button.grid(row=0, column=0, columnspan=2, pady=5, padx=5, sticky="ew")
        
        ttk.Label(util_frame, text="Search Flight:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.search_entry = ttk.Entry(util_frame, width=15)
        self.search_entry.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        
        self.search_button = ttk.Button(util_frame, text="Search", command=self.search_plane)
        self.search_button.grid(row=2, column=0, columnspan=2, pady=5, padx=5, sticky="ew")

        log_frame = ttk.LabelFrame(right_pane, text="Simulation Log")
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, state="disabled", wrap=tk.WORD, font=("Consolas", 9))
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        for child in self.main_controls_frame.winfo_children():
            self.set_widget_state(child, "disabled")

    # Recursively sets the state (enabled/disabled) of a widget and its children.
    def set_widget_state(self, widget, state):
        try:
            widget.config(state=state)
        except tk.TclError:
            pass  
            
        for child in widget.winfo_children():
            self.set_widget_state(child, state)

    # Appends a message to the GUI's scrolled log window.
    def log(self, message: str):
        self.log_text.config(state="normal")
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state="disabled")

    # Initializes the AirportTrafficController and enables the main controls.
    def start_simulation(self):
        try:
            runways = int(self.runway_entry.get())
            if runways <= 0:
                raise ValueError("Must be > 0")
        except ValueError:
            messagebox.showerror("Error", "Invalid runway count. Must be a positive number.")
            return
            
        self.atc = AirportTrafficController(num_runways=runways)
        self.log(f" Simulation started with {runways} runways.")
        
        self.set_widget_state(self.setup_frame, "disabled")
        self.set_widget_state(self.main_controls_frame, "normal")

    # Registers a plane using the data entered in the manual input fields.
    def register_manual_plane(self):
        if not self.atc: return
        try:
            fn = self.fn_entry.get().strip()
            fuel = int(self.fuel_entry.get())
            status_val = self.status_var.get()
            status = PlaneStatus(status_val)
            
            if not fn:
                raise ValueError("Flight Number is required.")
            if fuel < 0:
                raise ValueError("Fuel must be positive.")
                
            plane = Plane(flight_number=fn, fuel_level=fuel, status=status)
            message = self.atc.register_plane(plane)
            self.log(message)
            
            self.fn_entry.delete(0, tk.END)
            self.fuel_entry.delete(0, tk.END)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to register plane: {e}")

    # Opens a file dialog to select an Excel file and calls the loading function.
    def load_from_excel(self):
        if not self.atc: return
        file_path = filedialog.askopenfilename(
            title="Select Excel File",
            filetypes=(("Excel files", "*.xlsx *.xls"), ("All files", "*.*"))
        )
        if not file_path:
            return
            
        self.log(f"Attempting to load planes from {file_path}...")
        register_planes_from_excel(self.atc, file_path, self.log)

    # Initiates the process for a batch of landings.
    def process_batch(self):
        if not self.atc: return
        
        if self.landing_in_progress:
            self.log(" Landing process already in progress. Please wait.")
            return

        try:
            count = int(self.land_spinbox.get())
            if count <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Invalid number of planes. Must be > 0.")
            return
            
        self.planes_to_land_count = count
        self.landing_in_progress = True
        self.land_button.config(state="disabled")
        self.log(f"--- Processing landing batch of {count} ---")
        self.try_land_next_plane()

    # Attempts to land the next prioritized plane using non-blocking 'after' calls.
    def try_land_next_plane(self):
        if not self.atc: return
        
        if self.planes_to_land_count <= 0:
            self.log("--- Landing batch finished ---")
            self.landing_in_progress = False
            self.land_button.config(state="normal")
            return
            
        if self.atc.available_runways() == 0:
            self.log(" All runways busy. Waiting...")
            self.after(1000, self.try_land_next_plane)
            return
            
        plane = self.atc._get_next_plane()
        
        if not plane:
            self.log(" No planes waiting for landing.")
            self.planes_to_land_count = 0 
            self.landing_in_progress = False
            self.land_button.config(state="normal")
            return
            
        runway = self.atc.runway_queue.popleft()
        self.log(f" {plane.flight_number} landing on Runway {runway} ({plane.status.value})...")
        
        self.atc.landed_stack.push(plane)
        self.planes_to_land_count -= 1
        
        self.after(
            self.atc.landing_duration * 1000, 
            self.release_runway, 
            plane, 
            runway
        )
        
        self.after(100, self.try_land_next_plane)

    # Frees up a runway after a plane has landed and adds it back to the available queue.
    def release_runway(self, plane: Plane, runway: int):
        if not self.atc: return
        
        self.atc.runway_queue.append(runway)
        self.log(f" {plane.flight_number} landed. Runway {runway} is now clear.")

    # Prints the current status of the ATC system to the log.
    def show_gui_status(self):
        if not self.atc: return
        self.log(self.atc.get_status_string())

    # Searches for a specific plane flight number and logs the result.
    def search_plane(self):
        if not self.atc: return
        code = self.search_entry.get().strip()
        if not code:
            self.log(" Please enter a flight number to search.")
            return
        
        message = self.atc.find_plane(code)
        self.log(message)
        self.search_entry.delete(0, tk.END)

    # Prompts the user to confirm before exiting the application.
    def on_close(self):
        if messagebox.askokcancel("Quit", "Do you want to exit the simulation?"):
            self.destroy()

# Executes the GUI application.
if __name__ == "__main__":
    app = ATCGui()
    app.mainloop()
