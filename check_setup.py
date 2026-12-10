"""Run this FIRST if the web app shows a blank page:   python check_setup.py

It checks your Python/Streamlit install and renders every page in a headless
test (no browser needed), then tells you exactly what is wrong, if anything.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)

print(f"Python  : {sys.version.split()[0]}")
try:
    import streamlit
    print(f"Streamlit: {streamlit.__version__}")
except ImportError:
    print("Streamlit is NOT installed.  Run:  python -m pip install -r requirements.txt")
    sys.exit(1)
try:
    import pandas
    print(f"pandas  : {pandas.__version__}")
except ImportError:
    print("pandas is NOT installed.  Run:  python -m pip install -r requirements.txt")
    sys.exit(1)

from streamlit.testing.v1 import AppTest  # noqa: E402

PAGES = ["🏠 Home", "🧪 Simulator", "⚔️ Battle Arena", "🎮 Beat the Scheduler", "🏁 Tournament",
         "🧠 Quiz Challenge", "📚 Learn", "👤 Profile & Leaderboard"]
failed = 0
for page in PAGES:
    try:
        at = AppTest.from_file("app.py", default_timeout=60).run()
        at.sidebar.radio(key="nav").set_value(page).run()
        if at.exception:
            failed += 1
            print(f"  FAIL  {page}: {at.exception[0].value}")
        else:
            print(f"  OK    {page}")
    except Exception as exc:  # noqa: BLE001
        failed += 1
        print(f"  FAIL  {page}: {exc}")

print()
if failed:
    print(f"{failed} page(s) failed - copy this output and send it for a fix.")
    sys.exit(1)
print("All pages render correctly. Start the app with:  python -m streamlit run app.py")
