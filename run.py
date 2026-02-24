import subprocess
import time
import os
import sys
import shlex

def clean_port(port):
    """Attempts to kill processes using a specific port on Windows."""
    try:
        output = subprocess.check_output(f'netstat -ano | findstr :{port}', shell=True, text=True)
        for line in output.strip().split('\n'):
            parts = line.split()
            if len(parts) > 4:
                pid = parts[-1]
                if pid != "0":
                    print(f"   [!] Cleaning port {port} (Killing PID {pid})...")
                    subprocess.run(f'taskkill /F /PID {pid}', shell=True, capture_output=True)
    except:
        pass

def main():
    print("🚀 Starting SciMind Development Environment...")
    
    root_dir = os.path.dirname(os.path.abspath(__file__))
    ui_dir = os.path.join(root_dir, "ui")
    venv_python = os.path.join(root_dir, ".venv", "Scripts", "python.exe")
    
    if not os.path.exists(venv_python):
        venv_python = sys.executable # Fallback

    # Detect ports
    import socket
    def is_port_open(port):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.5)
            return s.connect_ex(('127.0.0.1', port)) == 0

    # 0. Clean only Next.js lock if exists (to avoid 'Unable to acquire lock' even if it crashed)
    lock_file = os.path.join(ui_dir, ".next", "dev", "lock")
    if os.path.exists(lock_file):
        try:
            os.remove(lock_file)
            print("   [*] Cleaned up Next.js lock file.")
        except:
            pass

    # 1. Check & Start Databases (WSL)
    print("   [1/3] Checking Databases status...")
    db_skip = is_port_open(7687) or is_port_open(54320)
    

    
    if db_skip:
        print("   [!] Databases detected. Skipping launch.")
    else:
        print("   [1/3] Launching Databases in WSL...")
        try:
            wsl_project_path = subprocess.check_output(['wsl', 'wslpath', root_dir], text=True).strip()
        except:
            drive = root_dir[0].lower()
            path_tail = root_dir[2:].replace('\\', '/')
            wsl_project_path = f"/mnt/{drive}{path_tail}"
        
        inner_cmd = f"cd {shlex.quote(wsl_project_path)} && docker compose up -d"
        wsl_cmd = f'wsl -d Ubuntu sh -c "{inner_cmd}"'
        subprocess.run(wsl_cmd, shell=True, capture_output=True)
        print("   [*] Docker Compose (detached) executed.")
    
    time.sleep(1)

    # 2. Start Backend (FastAPI)
    print("   [2/3] Checking Backend status (Port 8000)...")
    if is_port_open(8000):
        print("   [!] Backend already running on port 8000. Skipping.")
    else:
        print("   [2/3] Launching Backend...")
        backend_cmd = f'"{venv_python}" server.py'
        subprocess.Popen(f'start "SciMind Backend" cmd /k "{backend_cmd}"', shell=True, cwd=root_dir)
    
    # 3. Start Frontend (Next.js)
    print("   [3/3] Checking Frontend status (Port 3000)...")
    if is_port_open(3000):
        print("   [!] Frontend already running on port 3000. Skipping.")
    else:
        print("   [3/3] Launching Frontend...")
        if not os.path.exists(os.path.join(ui_dir, "node_modules")):
            print("!! node_modules not found. Run 'npm install' in /ui first.")
        subprocess.Popen(f'start "SciMind Frontend" cmd /k "npm run dev"', shell=True, cwd=ui_dir)
    
    print("\n✅ All services verified.")
    print("   - API: http://localhost:8000")
    print("   - UI : http://localhost:3000")

if __name__ == "__main__":
    main()
