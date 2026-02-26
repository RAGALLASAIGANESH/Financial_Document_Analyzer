from main import run_crew

print("Starting financial analysis on data/sample.pdf...")
try:
    result = run_crew("Analyze this financial document for market insights and investment recommendation", "data/sample.pdf")
    print("----- ANALYSIS RESULT -----")
    print(result)
except Exception as e:
    print(f"Error during execution: {e}")
