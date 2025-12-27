#!/usr/bin/env python3
"""
Number Game Solver
Given 3 numbers, finds all possible results using +, -, *, /, ^, and factorial operations.
Only considers results <= 121 (board limit).
"""

import math
from itertools import permutations
from collections import defaultdict
import tkinter as tk
from tkinter import ttk

MAX_RESULT = 121

def is_prime(n):
    """Check if a number is prime."""
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    for i in range(3, int(math.sqrt(n)) + 1, 2):
        if n % i == 0:
            return False
    return True

def get_prime_splits(n):
    """Get all ways to split an even number > 12 into two primes."""
    if n <= 12 or n % 2 != 0:
        return []
    
    splits = []
    # Check all pairs of primes that sum to n
    for p in range(2, n // 2 + 1):
        if is_prime(p) and is_prime(n - p):
            splits.append((p, n - p))
    
    return splits

def factorial_safe(n):
    """Calculate factorial safely, only for non-negative integers <= 5 (since 6! = 720 > 121)."""
    if not isinstance(n, (int, float)):
        return None
    n_int = int(round(n))
    if n_int < 0 or n_int > 5:  # Only factorials <= 5 are useful (5! = 120 <= 121)
        return None
    if abs(n - n_int) > 1e-10:  # Not an integer
        return None
    try:
        result = math.factorial(n_int)
        if result > MAX_RESULT:
            return None
        return result
    except (ValueError, OverflowError):
        return None

def evaluate_expression(a, b, op, max_val=MAX_RESULT):
    """Evaluate a binary operation safely, with early pruning."""
    try:
        if op == '+':
            result = a + b
        elif op == '-':
            result = a - b
        elif op == '*':
            result = a * b
        elif op == '/':
            if abs(b) < 1e-10:  # Division by zero
                return None
            result = a / b
        elif op == '^':
            # Exponentiation: a^b
            if a == 0 and b < 0:  # 0 to negative power
                return None
            if a < 0 and not isinstance(b, int) and abs(b - round(b)) > 1e-10:
                # Negative base to non-integer power
                return None
            try:
                result = a ** b
                if math.isnan(result) or math.isinf(result):
                    return None
            except (OverflowError, ValueError):
                return None
        else:
            return None
        
        # Early pruning: if result is too large, skip it
        if abs(result) > max_val * 2:  # Allow some margin for intermediate calculations
            return None
        
        return result
    except (OverflowError, ValueError, ZeroDivisionError):
        return None

def is_whole_number(num):
    """Check if a number is a whole number (integer)."""
    if num is None:
        return False
    if isinstance(num, complex):
        return False
    if math.isnan(num) or math.isinf(num):
        return False
    
    # Check if it's a whole number (within floating point precision)
    return abs(num - round(num)) < 1e-10

def format_number(num):
    """Format a number for display, converting to int if it's a whole number."""
    if not is_whole_number(num):
        return None
    return int(round(num))

def try_expression(a, b, c, op1, op2, fact_a=None, fact_b=None, fact_c=None, results=None):
    """Try both parenthesization patterns for a given operation combination."""
    if results is None:
        results = defaultdict(list)
    
    # Use factorial values if provided, otherwise use original numbers
    val_a = fact_a if fact_a is not None else a
    val_b = fact_b if fact_b is not None else b
    val_c = fact_c if fact_c is not None else c
    
    # Build equation string
    a_str = f"{a}!" if fact_a is not None else str(a)
    b_str = f"{b}!" if fact_b is not None else str(b)
    c_str = f"{c}!" if fact_c is not None else str(c)
    
    # Pattern 1: (a op1 b) op2 c
    first = evaluate_expression(val_a, val_b, op1)
    if first is not None and abs(first) <= MAX_RESULT * 2:
        result = evaluate_expression(first, val_c, op2)
        if result is not None:
            formatted = format_number(result)
            if formatted is not None and abs(formatted) <= MAX_RESULT:
                eq = f"({a_str} {op1} {b_str}) {op2} {c_str}"
                results[formatted].append(eq)
    
    # Pattern 2: a op1 (b op2 c)
    second = evaluate_expression(val_b, val_c, op2)
    if second is not None and abs(second) <= MAX_RESULT * 2:
        result = evaluate_expression(val_a, second, op1)
        if result is not None:
            formatted = format_number(result)
            if formatted is not None and abs(formatted) <= MAX_RESULT:
                eq = f"{a_str} {op1} ({b_str} {op2} {c_str})"
                results[formatted].append(eq)
    
    return results


def generate_expressions(numbers):
    """Generate all possible expressions from 3 numbers."""
    results = defaultdict(list)
    ops = ['+', '-', '*', '/', '^']
    
    # All permutations of the 3 numbers
    for perm in permutations(numbers):
        a, b, c = perm
        
        # Pre-calculate factorials (only for numbers <= 5)
        fact_a = factorial_safe(a)
        fact_b = factorial_safe(b)
        fact_c = factorial_safe(c)
        
        # Try all combinations of operations
        for op1 in ops:
            for op2 in ops:
                # No factorials
                try_expression(a, b, c, op1, op2, None, None, None, results)
                
                # Factorial on a only
                if fact_a is not None:
                    try_expression(a, b, c, op1, op2, fact_a, None, None, results)
                
                # Factorial on b only
                if fact_b is not None:
                    try_expression(a, b, c, op1, op2, None, fact_b, None, results)
                
                # Factorial on c only
                if fact_c is not None:
                    try_expression(a, b, c, op1, op2, None, None, fact_c, results)
                
                # Factorial on a and b
                if fact_a is not None and fact_b is not None:
                    try_expression(a, b, c, op1, op2, fact_a, fact_b, None, results)
                
                # Factorial on a and c
                if fact_a is not None and fact_c is not None:
                    try_expression(a, b, c, op1, op2, fact_a, None, fact_c, results)
                
                # Factorial on b and c
                if fact_b is not None and fact_c is not None:
                    try_expression(a, b, c, op1, op2, None, fact_b, fact_c, results)
                
                # Factorial on all three
                if fact_a is not None and fact_b is not None and fact_c is not None:
                    try_expression(a, b, c, op1, op2, fact_a, fact_b, fact_c, results)
    
    # Now add prime splits for even numbers > 12
    # If we can get an even number > 12, we can also use the two primes that sum to it
    existing_results = set(results.keys())
    for result in existing_results:
        if isinstance(result, int) and result > 12 and result % 2 == 0:
            prime_splits = get_prime_splits(result)
            for prime1, prime2 in prime_splits:
                # Add both primes as valid results (with note about prime split)
                if 0 <= prime1 <= MAX_RESULT:
                    if prime1 not in results:
                        results[prime1] = []
                    results[prime1].append(f"Prime split from {result} ({prime1} + {prime2})")
                if 0 <= prime2 <= MAX_RESULT:
                    if prime2 not in results:
                        results[prime2] = []
                    results[prime2].append(f"Prime split from {result} ({prime1} + {prime2})")
    
    return results

def generate_spiral_board():
    """Generate a clockwise spiral board layout starting from center (1 at center).
    Returns a 2D list where board[row][col] = number, or None if empty."""
    # Use 12x12 grid to fit 122 numbers (0-121)
    grid_size = 12
    board = [[None for _ in range(grid_size)] for _ in range(grid_size)]
    
    # Start from center
    center_row, center_col = grid_size // 2, grid_size // 2
    
    # Place 1 at center
    row, col = center_row, center_col
    num = 1
    board[row][col] = num
    num = 2
    
    # Directions for clockwise spiral: right, up, left, down
    directions = [(0, 1), (-1, 0), (0, -1), (1, 0)]
    dir_idx = 0  # Start going right
    
    # Spiral pattern: 
    # Right: 1, 3, 5, 7, ... (odd numbers)
    # Up: 1, 3, 5, 7, ... (odd numbers)
    # Left: 2, 4, 6, 8, ... (even numbers)
    # Down: 2, 4, 6, 8, ... (even numbers)
    
    right_up_step = 1  # For right and up directions
    left_down_step = 2    # For left and down directions
    step_count = 0
    
    while num <= MAX_RESULT:
        # Determine step size based on direction
        if dir_idx == 0 or dir_idx == 1:  # right or up
            current_step_size = right_up_step
        else:  # left or down
            current_step_size = left_down_step
        
        # Move one step
        dr, dc = directions[dir_idx]
        row += dr
        col += dc
        step_count += 1
        
        # Place number if within bounds
        if 0 <= row < grid_size and 0 <= col < grid_size:
            board[row][col] = num
            num += 1
        
        # Check if we've taken enough steps in this direction
        if step_count >= current_step_size:
            # Before turning, check if we need to increment step sizes
            # After finishing up (dir_idx=1), increment right_up_step
            if dir_idx == 1:  # Just finished up
                right_up_step += 2
            # After finishing down (dir_idx=3), increment left_down_step
            elif dir_idx == 3:  # Just finished down
                left_down_step += 2
            
            step_count = 0
            dir_idx = (dir_idx + 1) % 4  # Turn clockwise
    
    # Place 0 at the position to the left of 1
    if center_col > 0:
        board[center_row][center_col - 1] = 0
    
    return board

def show_board_ui(initial_numbers=None):
    """Display the board with highlighted possible results."""
    root = tk.Tk()
    root.title("Number Game Board")
    root.geometry("1000x900")
    
    # Default numbers if not provided
    if initial_numbers is None:
        initial_numbers = [0, 0, 0]
    
    # Generate spiral board (static)
    board = generate_spiral_board()
    
    # Create main frame
    main_frame = ttk.Frame(root, padding="10")
    main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
    
    # Input frame for dice numbers
    input_frame = ttk.Frame(main_frame)
    input_frame.grid(row=0, column=0, columnspan=12, pady=10)
    
    ttk.Label(input_frame, text="Dice Numbers:", font=("Arial", 11)).grid(row=0, column=0, padx=5)
    
    num1_var = tk.StringVar(value=str(initial_numbers[0]))
    num2_var = tk.StringVar(value=str(initial_numbers[1]))
    num3_var = tk.StringVar(value=str(initial_numbers[2]))
    
    ttk.Label(input_frame, text="Number 1:").grid(row=0, column=1, padx=5)
    entry1 = ttk.Entry(input_frame, textvariable=num1_var, width=8)
    entry1.grid(row=0, column=2, padx=5)
    
    ttk.Label(input_frame, text="Number 2:").grid(row=0, column=3, padx=5)
    entry2 = ttk.Entry(input_frame, textvariable=num2_var, width=8)
    entry2.grid(row=0, column=4, padx=5)
    
    ttk.Label(input_frame, text="Number 3:").grid(row=0, column=5, padx=5)
    entry3 = ttk.Entry(input_frame, textvariable=num3_var, width=8)
    entry3.grid(row=0, column=6, padx=5)
    
    # Title (will be updated)
    title_label = ttk.Label(main_frame, text="", font=("Arial", 14, "bold"))
    title_label.grid(row=1, column=0, columnspan=12, pady=5)
    
    # Info label (will be updated)
    info_label = ttk.Label(main_frame, text="", font=("Arial", 10))
    info_label.grid(row=2, column=0, columnspan=12, pady=5)
    
    # Equation display label (shows equation when clicking on a number)
    equation_label = ttk.Label(main_frame, text="Click on a highlighted number to see equations", 
                              font=("Arial", 11, "italic"), foreground="gray")
    equation_label.grid(row=3, column=0, columnspan=12, pady=5)
    
    # Create board display
    board_frame = ttk.Frame(main_frame)
    board_frame.grid(row=4, column=0, columnspan=12, pady=10)
    
    # Store cell references for updating
    cell_widgets = {}
    
    # Create board cells (static layout)
    for i in range(12):
        for j in range(12):
            num = board[i][j]
            if num is not None:
                cell = tk.Label(board_frame, text=str(num), 
                              width=4, height=2, relief=tk.RAISED, borderwidth=1,
                              font=("Arial", 9))
                cell.grid(row=i, column=j, padx=1, pady=1)
                cell_widgets[num] = cell
            else:
                # Empty cell
                cell = tk.Label(board_frame, text="", 
                              width=4, height=2, relief=tk.FLAT,
                              bg="#E0E0E0")
                cell.grid(row=i, column=j, padx=1, pady=1)
    
    # Create scrollable results list
    results_frame = ttk.LabelFrame(main_frame, text="Possible Results & Equations", padding="10")
    results_frame.grid(row=5, column=0, columnspan=12, pady=10, sticky=(tk.W, tk.E, tk.N, tk.S))
    
    # Scrollable text widget
    text_widget = tk.Text(results_frame, width=90, height=20, wrap=tk.WORD, font=("Arial", 9))
    scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=text_widget.yview)
    text_widget.configure(yscrollcommand=scrollbar.set)
    
    text_widget.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
    scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
    text_widget.tag_config("bold", font=("Arial", 10, "bold"))
    
    # Store current valid results for click handler
    current_valid_results = {}
    
    # Function to handle cell clicks
    def on_cell_click(num):
        """Show equations for the clicked number."""
        if num in current_valid_results:
            equations = current_valid_results[num]
            unique_eqs = list(set(equations))
            if unique_eqs:
                eq_text = f"Number {num} - Equations:\n"
                for i, eq in enumerate(unique_eqs[:5], 1):
                    eq_text += f"  {i}. {eq}\n"
                if len(unique_eqs) > 5:
                    eq_text += f"  ... and {len(unique_eqs) - 5} more ways"
                equation_label.config(text=eq_text, foreground="black", font=("Arial", 10))
            else:
                equation_label.config(text=f"Number {num} - No equations found", foreground="red")
        else:
            equation_label.config(text=f"Number {num} - Not achievable with these dice", foreground="gray")
    
    # Function to update the display
    def update_display():
        """Update the board and results based on current dice numbers."""
        try:
            num1 = float(num1_var.get())
            num2 = float(num2_var.get())
            num3 = float(num3_var.get())
            
            numbers = [num1, num2, num3]
            
            # Update title
            title_label.config(text=f"Board View - Dice: {num1}, {num2}, {num3}")
            
            # Calculate results
            results = generate_expressions(numbers)
            
            # Filter to only whole numbers between 0 and 121
            valid_results = {k: v for k, v in results.items() 
                            if isinstance(k, int) and 0 <= k <= MAX_RESULT}
            possible_numbers = set(valid_results.keys())
            
            # Store for click handler
            current_valid_results.clear()
            current_valid_results.update(valid_results)
            
            # Update info label
            info_label.config(text=f"Possible results: {len(possible_numbers)} | Highlighted in green | Click on a number to see equations")
            
            # Update board cells
            for num, cell in cell_widgets.items():
                if num in possible_numbers:
                    cell.config(bg="#90EE90", fg="black", cursor="hand2")
                    # Update click handler
                    cell.bind("<Button-1>", lambda e, n=num: on_cell_click(n))
                else:
                    cell.config(bg="white", fg="black", cursor="")
                    cell.unbind("<Button-1>")
            
            # Update results text
            text_widget.config(state=tk.NORMAL)
            text_widget.delete(1.0, tk.END)
            
            sorted_results = sorted(valid_results.items())
            for result, equations in sorted_results:
                text_widget.insert(tk.END, f"\nResult: {result}\n", "bold")
                unique_eqs = list(set(equations))
                for i, eq in enumerate(unique_eqs[:2], 1):
                    text_widget.insert(tk.END, f"  {i}. {eq}\n")
                if len(unique_eqs) > 2:
                    text_widget.insert(tk.END, f"  ... and {len(unique_eqs) - 2} more ways\n")
            
            text_widget.config(state=tk.DISABLED)
            
            # Reset equation label
            equation_label.config(text="Click on a highlighted number to see equations", 
                                foreground="gray", font=("Arial", 11, "italic"))
            
        except ValueError:
            equation_label.config(text="Error: Please enter valid numbers", foreground="red")
    
    # Calculate button
    calculate_btn = ttk.Button(input_frame, text="Calculate", command=update_display)
    calculate_btn.grid(row=0, column=7, padx=10)
    
    # Bind Enter key to calculate
    def on_enter(event):
        update_display()
    
    entry1.bind("<Return>", on_enter)
    entry2.bind("<Return>", on_enter)
    entry3.bind("<Return>", on_enter)
    
    # Initial calculation
    update_display()
    
    # Configure grid weights
    root.columnconfigure(0, weight=1)
    root.rowconfigure(0, weight=1)
    main_frame.columnconfigure(0, weight=1)
    main_frame.rowconfigure(5, weight=1)
    results_frame.columnconfigure(0, weight=1)
    results_frame.rowconfigure(0, weight=1)
    
    root.mainloop()

def main():
    """Main function to run the number game solver."""
    import sys
    
    # Check if numbers were provided as command line arguments
    if len(sys.argv) >= 4:
        try:
            num1 = float(sys.argv[1])
            num2 = float(sys.argv[2])
            num3 = float(sys.argv[3])
            initial_numbers = [num1, num2, num3]
            print(f"Starting with dice numbers: {num1}, {num2}, {num3}")
        except ValueError:
            print("Invalid command line arguments. Using default values.")
            initial_numbers = None
    else:
        # Optional: ask for initial values, or just start with defaults
        initial_numbers = None
        print("Number Game Solver")
        print("=" * 50)
        print("You can enter dice numbers in the UI, or provide them now:")
        print("(Press Enter to skip and use defaults)")
        
        try:
            response = input("Enter 3 numbers separated by spaces (or press Enter): ").strip()
            if response:
                parts = response.split()
                if len(parts) >= 3:
                    num1 = float(parts[0])
                    num2 = float(parts[1])
                    num3 = float(parts[2])
                    initial_numbers = [num1, num2, num3]
                    print(f"Starting with dice numbers: {num1}, {num2}, {num3}")
        except (ValueError, KeyboardInterrupt):
            print("Using default values. You can enter numbers in the UI.")
            initial_numbers = None
    
    # Show the board UI
    show_board_ui(initial_numbers)

if __name__ == "__main__":
    main()
