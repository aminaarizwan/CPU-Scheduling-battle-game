#!/usr/bin/env python3
"""CPU Scheduling Battle Arena - entry point.

    python main.py              open the WEB dashboard (Streamlit)  <- default
    python main.py --terminal   play the colourful terminal version instead
    python main.py --terminal --no-anim | --reset | --seed N
"""
import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def launch_web() -> int:
    try:
        import streamlit  # noqa: F401
    except ImportError:
        print("Streamlit is not installed. Run:\n    python -m pip install -r requirements.txt\n"
              "Or play the terminal version:\n    python main.py --terminal")
        return 1
    print("Starting the web dashboard - your browser will open at http://localhost:8501")
    print("(first start can take 10-20 seconds; press Ctrl+C here to stop)")
    return subprocess.call([sys.executable, "-m", "streamlit", "run", os.path.join(HERE, "app.py")], cwd=HERE)


def run_terminal(args) -> int:
    from battle import ui
    from battle.game import Game
    from battle.storage import Store

    ui.setup()
    store = Store()
    if args.reset:
        store.reset()
    ui.ANIMATE = store.settings.get("animations", True) and not args.no_anim
    game = Game(store, seed=args.seed)
    try:
        game.main_loop()
    except (KeyboardInterrupt, EOFError):
        print()
        game.goodbye()
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="CPU Scheduling Battle Arena")
    parser.add_argument("--terminal", action="store_true", help="play the terminal version instead of the web app")
    parser.add_argument("--no-anim", action="store_true", help="(terminal) disable animations")
    parser.add_argument("--reset", action="store_true", help="(terminal) erase saved progress")
    parser.add_argument("--seed", type=int, default=None, help="(terminal) fixed random seed")
    args = parser.parse_args()
    return run_terminal(args) if args.terminal else launch_web()


if __name__ == "__main__":
    sys.exit(main())
