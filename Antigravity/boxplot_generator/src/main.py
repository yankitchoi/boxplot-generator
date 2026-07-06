import sys
import os

# Dynamic path resolution to support direct run and package run
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from gui import BoxPlotApp

def main():
    try:
        app = BoxPlotApp()
        app.mainloop()
    except Exception as e:
        import traceback
        print(f"Error running application: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    main()
