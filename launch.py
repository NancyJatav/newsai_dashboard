#!/usr/bin/env python
"""
Quick Launcher for News Analytics Dashboard
Double-click this file to launch the dashboard!
"""
import subprocess
import sys
import os

def main():
    print("""
    ╔══════════════════════════════════════════════════════════════════╗
    ║                                                                  ║
    ║         📰 NEWS ANALYTICS DASHBOARD 🚀                           ║
    ║                                                                  ║
    ╚══════════════════════════════════════════════════════════════════╝
    """)
    
    print("\n🚀 Launching News Analytics Dashboard...")
    print("📍 Dashboard will open at: http://localhost:8501")
    print("⏹️  Press Ctrl+C to stop\n")
    
    try:
        # Launch Streamlit
        subprocess.call([
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "bert_analysis_dashboard_two.py",
            "--server.headless=false"
        ])
    except KeyboardInterrupt:
        print("\n\n⏹️  Dashboard stopped by user")
    except Exception as e:
        print(f"\n\n❌ Error launching dashboard: {e}")
        print("\nPlease run manually:")
        print("  streamlit run bert_analysis_dashboard_two.py")
        input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()