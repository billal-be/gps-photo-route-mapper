# main_app.py
"""
GPS Photo Route Mapper - Entry Point
Clean architecture with separated concerns
"""
import tkinter as tk
from ui.main_window import MainWindow


def main():
    """Main entry point"""
    root = tk.Tk()
    app = MainWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
