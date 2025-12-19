#!/bin/bash

# Elevator System - Quick Start Guide

echo "======================================================================"
echo "            ELEVATOR SYSTEM - QUICK START"
echo "======================================================================"
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    exit 1
fi

echo "Available commands:"
echo ""
echo "1. Run the main simulation:"
echo "   python elevator.py"
echo ""
echo "2. Run specific test case:"
echo "   python test_elevator.py <test_number>"
echo ""
echo "   Test numbers:"
echo "   1 - Single elevator single request"
echo "   2 - Multiple requests same direction"
echo "   3 - Multiple elevators (load balancing)"
echo "   4 - Elevator capacity constraints"
echo "   5 - SCAN algorithm with UP/DOWN requests"
echo "   6 - Peak hour simulation"
echo "   7 - Status query operations"
echo "   8 - Stress test (50 floors, 5 elevators)"
echo ""
echo "3. Run all tests interactively:"
echo "   python test_elevator.py"
echo ""
echo "4. View documentation:"
echo "   - README.md - Complete system documentation"
echo "   - Problem.txt - Requirements and design document"
echo ""
echo "======================================================================"
echo ""

read -p "Enter your choice (1-4) or press Enter to exit: " choice

case $choice in
    1)
        echo "Running main simulation..."
        python elevator.py
        ;;
    2)
        read -p "Enter test number (1-8): " test_num
        echo "Running test $test_num..."
        python test_elevator.py "$test_num"
        ;;
    3)
        echo "Running all tests..."
        python test_elevator.py
        ;;
    4)
        echo "Documentation files:"
        echo "- README.md"
        echo "- Problem.txt"
        ;;
    *)
        echo "Exiting..."
        ;;
esac
