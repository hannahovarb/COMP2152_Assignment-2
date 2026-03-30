"""
Unit Tests for Assignment 2 — Port Scanner
"""

import unittest
import sys
import os

from assignment2_101127115 import PortScanner, common_ports

# Test cases for PortScanner class
class TestPortScanner(unittest.TestCase):

# Test that PortScanner initializes corretly
    def test_scanner_initialization(self):
        scanner = PortScanner("127.0.0.1")
        self.assertEqual(scanner.target, "127.0.0.1")
        self.assertEqual(scanner.scan_results, [])

# Test that get_open_ports returns only open ports
    def test_get_open_ports_filters_correctly(self):
        scanner = PortScanner("127.0.0.1")
        # Manually add test data
        scanner.scan_results = [
            (22, "Open", "SSH"),
            (23, "Closed", "Telnet"),
            (80, "Open", "HTTP")
        ]
        open_ports = scanner.get_open_ports()
        self.assertEqual(len(open_ports), 2)
        self.assertIn((22, "Open", "SSH"), open_ports)
        self.assertIn((80, "Open", "HTTP"), open_ports)
        self.assertNotIn((23, "Closed", "Telnet"), open_ports)

# Test that common_ports dictionary has correct entries. 
    def test_common_ports_dict(self):
        self.assertEqual(common_ports[80], "HTTP")
        self.assertEqual(common_ports[22], "SSH")

# Test that setter reject empty string target
    def test_invalid_target(self):
        scanner = PortScanner("127.0.0.1")
        # This should be rejected
        scanner.target = ""  
        # Should remain unchanged
        self.assertEqual(scanner.target, "127.0.0.1")  

if __name__ == "__main__":
    unittest.main()