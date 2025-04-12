import streamlit as st
import pandas as pd
from code_analyzer import analyze_code, analyze_find_max_function

# Set page configuration
st.set_page_config(
    page_title="Python Code Error Analyzer",
    page_icon="🐍",
    layout="wide"
)

# App title and description
st.title("Python Code Error Analyzer")
st.markdown("""
This application analyzes Python code for common errors and suggests fixes.
Enter your Python code in the text area below or try our case study on the `find_max` function.
""")

# Create tabs
tab1, tab2 = st.tabs(["Code Analyzer", "find_max Case Study"])

with tab1:
    st.header("Code Analysis Tool")
    
    # Code input area
    user_code = st.text_area(
        "Enter your Python code here:",
        height=300,
        placeholder="Paste your Python code here..."
    )
    
    if st.button("Analyze Code"):
        if user_code:
            # Analyze the code
            errors = analyze_code(user_code)
            
            if errors:
                st.error("Found errors in your code:")
                
                # Display errors in a table
                error_data = []
                for i, (error_type, line_num, description, suggested_fix) in enumerate(errors, 1):
                    error_data.append({
                        "Error #": i,
                        "Type": error_type,
                        "Line": line_num,
                        "Description": description,
                        "Suggested Fix": suggested_fix
                    })
                
                st.dataframe(pd.DataFrame(error_data), use_container_width=True)
            else:
                st.success("No errors detected in your code.")
        else:
            st.warning("Please enter some code to analyze.")

with tab2:
    st.header("Case Study: find_max Function")
    
    # Original buggy function
    st.subheader("Original Function (With Errors)")
    buggy_code = """def find_max(arr):
    found_max = float('inf')
    for i in range(len(arr)):
        for j in range(len(arr[-1])):
            if arr[j][i] > found_max:
                found_max = arr[i][j]
                break
    return found_max"""
    
    st.code(buggy_code, language="python")
    
    # Analyze find_max function
    if st.button("Identify Errors in find_max"):
        errors = analyze_find_max_function()
        
        # Display the errors
        for i, (error_type, description, code_line, fix) in enumerate(errors, 1):
            with st.expander(f"Error #{i}: {error_type}"):
                st.markdown(f"**Description:** {description}")
                
                cols = st.columns(2)
                with cols[0]:
                    st.markdown("**Problematic code:**")
                    st.code(code_line, language="python")
                
                with cols[1]:
                    st.markdown("**Suggested fix:**")
                    st.code(fix, language="python")
    
    # Corrected function
    st.subheader("Corrected Function")
    corrected_code = """def find_max(arr):
    found_max = float('-inf')  # Initialize to negative infinity
    for i in range(len(arr)):
        for j in range(len(arr[0])):  # Using arr[0] for consistent length
            if arr[i][j] > found_max:
                found_max = arr[i][j]
                # No break here
    return found_max"""
    
    st.code(corrected_code, language="python")
    
    # Test the function
    st.subheader("Test the Fixed Function")
    
    test_code = """
# Test with a sample 2D array
test_array = [
    [1, 2, 3],
    [4, 5, 6],
    [7, 8, 9]
]

# Expected maximum: 9
result = find_max(test_array)
print(f"Maximum value in the array: {result}")
"""
    
    st.code(test_code, language="python")
    
    if st.button("Run Test"):
        def find_max(arr):
            found_max = float('-inf')  # Initialize to negative infinity
            for i in range(len(arr)):
                for j in range(len(arr[0])):  # Using arr[0] for consistent length
                    if arr[i][j] > found_max:
                        found_max = arr[i][j]
                        # No break here
            return found_max
        
        test_array = [
            [1, 2, 3],
            [4, 5, 6],
            [7, 8, 9]
        ]
        
        result = find_max(test_array)
        st.success(f"Maximum value in the array: {result}")
        
        # Demonstrate what would happen with the buggy version
        def buggy_find_max(arr):
            found_max = float('inf')
            for i in range(len(arr)):
                for j in range(len(arr[-1])):
                    if arr[j][i] > found_max:
                        found_max = arr[i][j]
                        break
            return found_max
        
        try:
            buggy_result = buggy_find_max(test_array)
            st.error(f"Buggy function result: {buggy_result} (incorrect)")
        except Exception as e:
            st.error(f"Buggy function raised an error: {str(e)}")

    # Add explanation of the errors
    st.subheader("Detailed Error Explanation")
    
    st.markdown("""
    ### Error 1: Incorrect Initialization
    Starting `found_max` with `float('inf')` (positive infinity) means no value will ever be greater than it.
    For finding maximum values, initialize with negative infinity or a very small number.
    
    ### Error 2: Inconsistent Array Indexing
    The code compares `arr[j][i]` but then assigns `arr[i][j]`. This mismatch can cause index errors or incorrect results.
    The indexing should be consistent throughout the function.
    
    ### Error 3: Premature Loop Exit
    The `break` statement exits the inner loop as soon as one value greater than `found_max` is found.
    This prevents checking all values in the 2D array, resulting in an incomplete search.
    """)

# Footer
st.markdown("---")
st.markdown("Python Code Error Analyzer - A tool to help identify and fix common coding errors")
