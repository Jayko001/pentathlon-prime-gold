#!/usr/bin/env python3
"""
Number Game Solver - Streamlit Web Version
Given 3 numbers, finds all possible results using +, -, *, /, ^, and factorial operations.
Only considers results <= 121 (board limit).
"""

import math
from itertools import permutations
from collections import defaultdict
import streamlit as st
import pandas as pd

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

# Streamlit App
st.set_page_config(page_title="Number Game Solver", layout="wide")

st.title("🎲 Number Game Solver")
st.markdown("Enter 3 dice numbers (0-12) to see all possible results on the board!")

# Input section
col1, col2, col3, col4 = st.columns([1, 1, 1, 2])

with col1:
    num1 = st.number_input("Dice 1", min_value=0, max_value=12, value=0, step=1, key="dice1")
with col2:
    num2 = st.number_input("Dice 2", min_value=0, max_value=12, value=0, step=1, key="dice2")
with col3:
    num3 = st.number_input("Dice 3", min_value=0, max_value=12, value=0, step=1, key="dice3")

# Calculate results
if st.button("Calculate", type="primary"):
    with st.spinner("Calculating all possible results..."):
        numbers = [num1, num2, num3]
        results = generate_expressions(numbers)
        
        # Filter to only whole numbers between 0 and 121
        valid_results = {k: v for k, v in results.items() 
                        if isinstance(k, int) and 0 <= k <= MAX_RESULT}
        possible_numbers = set(valid_results.keys())
        
        # Store in session state
        st.session_state['valid_results'] = valid_results
        st.session_state['possible_numbers'] = possible_numbers
        st.session_state['numbers'] = numbers

# Display board if results exist
if 'valid_results' in st.session_state:
    valid_results = st.session_state['valid_results']
    possible_numbers = st.session_state['possible_numbers']
    numbers = st.session_state['numbers']
    
    st.markdown(f"### Dice: {numbers[0]}, {numbers[1]}, {numbers[2]} | Possible Results: {len(possible_numbers)}")
    
    # Generate board
    board = generate_spiral_board()
    
    # Create board display using HTML/CSS grid
    st.markdown("#### Board (Green = Achievable)")
    
    # Build HTML for board
    board_html = """
    <style>
    .board-grid {
        display: grid;
        grid-template-columns: repeat(12, 1fr);
        gap: 2px;
        max-width: 900px;
        margin: 20px auto;
        font-size: 11px;
    }
    .board-cell {
        aspect-ratio: 1;
        display: flex;
        align-items: center;
        justify-content: center;
        border: 1px solid #333;
        border-radius: 3px;
        font-weight: bold;
    }
    .board-cell.achievable {
        background-color: #90EE90;
        color: #000;
    }
    .board-cell.not-achievable {
        background-color: #FFFFFF;
        color: #000;
    }
    .board-cell.empty {
        background-color: #E0E0E0;
    }
    </style>
    <div class="board-grid">
    """
    
    for i in range(12):
        for j in range(12):
            num = board[i][j]
            if num is not None:
                if num in possible_numbers:
                    board_html += f'<div class="board-cell achievable">{num}</div>'
                else:
                    board_html += f'<div class="board-cell not-achievable">{num}</div>'
            else:
                board_html += '<div class="board-cell empty"></div>'
    
    board_html += "</div>"
    st.markdown(board_html, unsafe_allow_html=True)
    
    # Equation display section
    st.markdown("---")
    st.markdown("### Equations")
    st.info("💡 Select a number from the dropdown below to see how to achieve it")
    
    # Show equations for selected number or all results
    selected_num = st.selectbox(
        "Select a number to see its equations:",
        options=sorted(possible_numbers),
        key="selected_number",
        index=0 if possible_numbers else None
    )
    
    if selected_num in valid_results:
        equations = valid_results[selected_num]
        unique_eqs = list(set(equations))
        st.markdown(f"**Number {selected_num}** - {len(unique_eqs)} way(s) to achieve:")
        
        # Display equations in columns for better readability
        cols_per_row = 2
        for i in range(0, min(10, len(unique_eqs)), cols_per_row):
            cols = st.columns(cols_per_row)
            for j, col in enumerate(cols):
                if i + j < len(unique_eqs):
                    with col:
                        st.code(unique_eqs[i + j], language=None)
        
        if len(unique_eqs) > 10:
            st.info(f"... and {len(unique_eqs) - 10} more ways")
    
    # All results table
    with st.expander("View All Results"):
        sorted_results = sorted(valid_results.items())
        results_data = []
        for result, equations in sorted_results:
            unique_eqs = list(set(equations))
            results_data.append({
                "Number": result,
                "Ways": len(unique_eqs),
                "Sample Equations": " | ".join(unique_eqs[:3])
            })
        
        df = pd.DataFrame(results_data)
        st.dataframe(df, use_container_width=True, height=400)

