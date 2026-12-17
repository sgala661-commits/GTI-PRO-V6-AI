
import compileall
import importlib
import os
import sys

print("\n===== GTI PRO V6 AI PROJECT TEST =====\n")

# Step 1: Check Python syntax
print("STEP 1: Checking Python syntax...")

syntax_ok = compileall.compile_dir(
    ".",
    quiet=1,
    force=True,
    maxlevels=5
)

if not syntax_ok:
    print("FAILED: Python syntax errors found.")
    sys.exit(1)

print("PASS: Python syntax check")


# Step 2: Import all project modules
print("\nSTEP 2: Checking module imports...")

modules = [
    "config",
    "angel_client",
    "market_data",
    "technical_indicators",
    "market_structure",
    "confluence_engine",
    "risk_manager",
    "signal_engine",
    "symbol_universe",
    "scanner",
    "telegram_alerts",
    "chart_generator",
    "options_engine",
    "dashboard",
    "ai_assistant",
    "telegram_charts",
    "report_manager",
    "market_filters",
    "futures_engine",
    "self_test"
]

failed = []

for module in modules:
    try:
        importlib.import_module(module)
        print("PASS:", module)

    except Exception as error:
        print("FAILED:", module, "-", str(error))
        failed.append(module)


# Step 3: Final result
print("\n===== FINAL RESULT =====")

if failed:
    print("FAILED MODULES:", failed)
    sys.exit(1)

print("ALL PROJECT MODULE IMPORTS PASSED")
print("GTI PRO V6 AI BASIC PROJECT TEST PASSED")
