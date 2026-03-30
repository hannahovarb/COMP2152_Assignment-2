"""
Author: <Hannah Bravo>
Assignment: #2
Description: Port Scanner — A tool that scans a target machine for open network ports
"""

import socket
import threading
import sqlite3
import os
import platform
import datetime

print(f"Python Version: {platform.python_version()}")
print(f"Operating System: {os.name}")

common_ports = {
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    110: "POP3",
    143: "IMAP",
    443: "HTTPS",
    3306: "MySQL",
    3389: "RDP",
    8080: "HTTP-Alt"
}

# Parent class for network tooks that manages target information
class NetworkTool:
# Constructor that stores target as a private property
    def __init__(self, target):
        self.__target = target
        # Getter for target property
    @property
    def target(self):
        return self.__target
# Setter for target property wth validation  
    @target.setter
    def target(self, value):
        if value == "":
            print("Error: Target cannot be empty")
        else:
            self.__target = value
# Destructor that prints when instance is destroyed
    def __del__(self):
        print("NetworkTool instance destroyed")
# ========================================================================================

# Q3: What is the benefit of using @property and @target.setter?
# Using @property and @target.setter let us control how the target name is read and changed.
# Instead of letting anyone put a blank name in, the setter acts as a gatekeeper that
# checks for errors first. This Keeps our data accurate and makes the code easier to updare 
# later without breaking anything.

# ========================================================================================

# Q1: How does PortScanner reuse code from NetworkTool?
# PortScanner "borrows" all the target handling logic from the NetworkTool class so
# we don't have to write it twice. By calling super().__init__(target), the child class
# uses the parent's setup to store the IP adress safely. This means PortScanner automatically
# gets the same validation and cleanup rules.

# ========================================================================================

# Child class that scans ports using threading
class PortScanner(NetworkTool):
    
    def __init__(self, target):
        super().__init__(target)
        self.scan_results = []
        self.lock = threading.Lock()

    def __del__(self):
        print("PortScanner instance destroyed")
        super().__del__()

# ========================================================================================

# Q4: What would happen without try-except here?
# If the code hits a network snag like a blocked port or a dead connection, the
# whole program woul just quit and crash. Thhis would stop the scan instantly for
# all other ports and leave the computer's "doors" stucl open. Using this 
# block keeps the program running so it can finsih cheacking every port.

# ========================================================================================
 
    def scan_port(self, port):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex((self.target, port))
            
            if result == 0:
                status = "Open"
            else:
                status = "Closed"
            
            # Look up service name from common_ports dictionary
            service_name = common_ports.get(port, "Unknown")
            
            # Thread-safe append to results list
            with self.lock:
                self.scan_results.append((port, status, service_name))
        
        except socket.error as e:
            print(f"Error scanning port {port}: {e}")
        
        finally:
            # Always close the socket even if an error occurred
            sock.close()
    # Return only the open ports using list comprehension
    def get_open_ports(self):
        return [result for result in self.scan_results if result[1] == "Open"]
    
# ========================================================================================

# Q2: Why do we use threading instead of scanning one port at a time?
# Without threads, the computer has to wait for each port to respond before 
# moving to the next one, which could take over 15 minutes for 1,024 ports. 
# Threading lets the program check all those "doors" at the same time. This 
# turns a long, boring wait into a scan that finishes in just a few seconds.

# ========================================================================================

# Scan a range of ports usig threading
    def scan_range(self, start_port, end_port):
        """Scan a range of ports using threading"""
        threads = []
        
        # Create and start threads for each port
        for port in range(start_port, end_port + 1):
            thread = threading.Thread(target=self.scan_port, args=(port,))
            threads.append(thread)
            thread.start()
        
        # Join all threads (wait for completion)
        for thread in threads:
            thread.join()

# Save scan resutls to SQlite database 
def save_results(target, results):
    try:
        conn = sqlite3.connect("scan_history.db")
        cursor = conn.cursor()
        
        # Create scans table with required columns
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                target TEXT,
                port INTEGER,
                status TEXT,
                service TEXT,
                scan_date TEXT
            )
        """)
        
        # Insert each result into the database
        for port, status, service in results:
            scan_date = str(datetime.datetime.now())
            cursor.execute("""
                INSERT INTO scans (target, port, status, service, scan_date)
                VALUES (?, ?, ?, ?, ?)
            """, (target, port, status, service, scan_date))
        
        conn.commit()
        conn.close()
    
    except sqlite3.Error as e:
        print(f"Database error: {e}")

# Load and display past scan results from the database
def load_past_scans():
    try:
        conn = sqlite3.connect("scan_history.db")
        cursor = conn.cursor()
        
        cursor.execute("SELECT scan_date, target, port, service, status FROM scans")
        rows = cursor.fetchall()
        
        if rows:
            for row in rows:
                print(f"[{row[0]}] {row[1]} : Port {row[2]} ({row[3]}) - {row[4]}")
        else:
            print("No past scans found.")
        
        conn.close()
    
    except sqlite3.Error:
        print("No past scans found.")

# ============================================================
# MAIN PROGRAM
# ============================================================
if __name__ == "__main__":
    target = input("Enter target IP address (default: 127.0.0.1): ").strip()
    if target == "":
        target = "127.0.0.1"
    
    # Get start port with validation
    while True:
        try:
            start_port = int(input("Enter starting port (1-1024): "))
            if 1 <= start_port <= 1024:
                break
            else:
                print("Port must be between 1 and 1024.")
        except ValueError:
            print("Invalid input. Please enter a valid integer.")
    
    # Get end port with validation
    while True:
        try:
            end_port = int(input("Enter ending port (1-1024): "))
            if 1 <= end_port <= 1024:
                if end_port >= start_port:
                    break
                else:
                    print("End port must be greater than or equal to start port.")
            else:
                print("Port must be between 1 and 1024.")
        except ValueError:
            print("Invalid input. Please enter a valid integer.")
    
    # Perform the scan
    scanner = PortScanner(target)
    print(f"Scanning {target} from port {start_port} to {end_port}...")
    
    scanner.scan_range(start_port, end_port)
    
    # Display results
    open_ports = scanner.get_open_ports()
    print(f"\n--- Scan Results for {target} ---")
    for port, status, service in open_ports:
        print(f"Port {port}: Open ({service})")
    print("-" * 40)
    print(f"Total open ports found: {len(open_ports)}")
    
    # Save results to database
    save_results(target, scanner.scan_results)
    
    # Ask about viewing history
    view_history = input("\nWould you like to see past scan history? (yes/no): ").strip().lower()
    if view_history == "yes":
        print("\n--- Past Scan History ---")
        load_past_scans()

# ========================================================================================
# Q5: New Feature Proposal
# I would add a "Risk Level" feature that color-codes open ports based on how 
# dangerous they are for a hacker to find. It would use a nested if statement 
# to check if a port is "High Risk" (like 21 or 23), "Medium Risk" or "Low 
# Risk" then label each result so the user knows which ones to fix first.
# Diagram: See diagram_101127115.png in the repository root.
# ========================================================================================