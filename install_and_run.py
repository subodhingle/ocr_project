"""Simple installation and run script."""
import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and print status."""
    print(f"\n{'='*60}")
    print(f"{description}")
    print(f"{'='*60}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error: {e}")
        print(f"Output: {e.stdout}")
        print(f"Error: {e.stderr}")
        return False

def main():
    """Main installation and run process."""
    print("AI-Powered Medical Prescription Digitizer Backend")
    print("Installation and Setup Script")
    
    # Check if virtual environment exists
    if not os.path.exists("venv"):
        print("\nCreating virtual environment...")
        if not run_command(f"{sys.executable} -m venv venv", "Creating virtual environment"):
            print("Failed to create virtual environment")
            return
    
    # Determine pip path
    if os.name == 'nt':  # Windows
        pip_path = r"venv\Scripts\pip.exe"
        python_path = r"venv\Scripts\python.exe"
    else:  # Unix/Linux/Mac
        pip_path = "venv/bin/pip"
        python_path = "venv/bin/python"
    
    # Install dependencies
    print("\nInstalling dependencies...")
    if not run_command(f"{pip_path} install --upgrade pip", "Upgrading pip"):
        print("Warning: Failed to upgrade pip, continuing...")
    
    if not run_command(f"{pip_path} install -r requirements.txt", "Installing requirements"):
        print("Failed to install dependencies")
        return
    
    # Check if .env exists
    if not os.path.exists(".env"):
        print("\nCreating .env file...")
        if os.path.exists(".env.example"):
            import shutil
            shutil.copy(".env.example", ".env")
            print(".env file created from .env.example")
        else:
            print("Warning: .env.example not found")
    
    # Run the application
    print("\n" + "="*60)
    print("Starting FastAPI Server")
    print("="*60)
    print("\nAPI will be available at: http://localhost:8000")
    print("API Docs will be available at: http://localhost:8000/docs")
    print("\nPress Ctrl+C to stop the server\n")
    
    try:
        subprocess.run(
            f"{python_path} -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000",
            shell=True
        )
    except KeyboardInterrupt:
        print("\n\nServer stopped by user")

if __name__ == "__main__":
    main()
