import subprocess
import time
import os
import sys
import signal

def run_process(command, cwd=None, title=None):
    """Runs a process in a new independent console window (Windows)."""
    if sys.platform == 'win32':
        # start specific terminal for visibility
        cmd_str = f"start \"{title}\" cmd /k \"{command}\""
        return subprocess.Popen(cmd_str, shell=True, cwd=cwd)
    else:
        # Linux/Mac fallback (embedded)
        return subprocess.Popen(command, shell=True, cwd=cwd)

def main():
    print("🚀 Starting SciMind Development Environment...")
    
    root_dir = os.path.dirname(os.path.abspath(__file__))
    ui_dir = os.path.join(root_dir, "ui")
    
    # 0. Start Databases (WSL)
    print("   [0/2] Launching Databases in WSL...")
    # Assuming standard docker start command (or specific script) inside WSL
    # We will launch a new window that keeps open to show DB logs or status
    # Adjust 'Ubuntu' to your preferred distro if needed
    
    # Option A: Just ensure docker is running (if using Docker Desktop with WSL 2 backend)
    # Option B: Run a specific startup script inside WSL
    
    # Here we assume we want to run 'docker compose up' inside the project dir in WSL
    # Mapping path: C:\Users\gamur\... -> /mnt/c/Users/gamur/...
    
    wsl_project_path = "/mnt/c/Users/gamur/OneDrive\ -\ UNIVERSIDAD\ DE\ LAS\ FUERZAS\ ARMADAS\ ESPE/SciMind"
    
    # Command to run inside WSL: cd to dir and docker compose up
    wsl_cmd = f"wsl -d Ubuntu -e bash -c 'cd \"{wsl_project_path}\" && docker compose up'"
    
    subprocess.Popen(f"start \"SciMind Databases (WSL)\" cmd /k \"{wsl_cmd}\"", shell=True)
    
    time.sleep(5) # Wait a bit for DBs to initialize

    # 1. Start Backend (FastAPI)
    print("   [1/2] Launching Backend (System:8000)...")
    backend_cmd = f"{sys.executable} server.py"
    # Using 'start' via shell to open new window
    subprocess.Popen(f"start \"SciMind Backend\" cmd /k \"python server.py\"", shell=True, cwd=root_dir)
    
    # 2. Start Frontend (Next.js/Vite)
    print("   [2/2] Launching Frontend (UI:3000)...")
    # Check if node_modules exists
    if not os.path.exists(os.path.join(ui_dir, "node_modules")):
        print("!! node_modules not found. Run 'npm install' in /ui first.")
    
    subprocess.Popen(f"start \"SciMind Frontend\" cmd /k \"npm run dev\"", shell=True, cwd=ui_dir)
    
    print("\n✅ Services launched in separate windows.")
    print("   - API: http://localhost:8000")
    print("   - UI : http://localhost:3000 (usually)")
    print("\n(Close the new windows to stop the servers)")

if __name__ == "__main__":
    main()
