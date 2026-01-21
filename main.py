import os
import yaml
import srv
from hashlib import sha256
from pathlib import Path

SETTINGS_FILE = "settings.yaml"


def main():
    if os.path.exists(SETTINGS_FILE): #If the hoster has already gone trough the setup, just run the server
        run_srv()
    else: #Otherwise, get to the setup
        setup()


def setup(): #Setup. It asks questions for setting up the server
    print("Welcome to the AlgoSort setup program.")
    print("Just answer a few questions and we'll take care of the rest.\n")

    # Host on internet
    while True:
        host_internet = input("Host on the internet? (y/n): ").strip().lower()
        if host_internet in ("y", "n"):
            host_internet = host_internet == "y"
            break
        print("Please enter y or n.")

    # Port
    while True:
        port = input("What port should the server run on? [8080]: ").strip()
        port = port or "8080"
        if port.isdigit():
            port = int(port)
            break
        print("Please enter a valid port number.")

    # Folder to sort
    while True:
        folder = input("Folder to sort (absolute or relative path): ").strip()
        if folder:
            path = Path(folder).expanduser().resolve()
            if path.exists() and path.is_dir():
                break
        print("Please enter a valid existing folder.")

    # UI password
    while True:
        password = input("Password for UI: ").strip()
        if password:
            password_hash = sha256(password.encode("utf-8")).hexdigest()
            break
        print("Password cannot be empty.")

    settings = {
        "network": {
            "public": host_internet,
            "port": port
        },
        "paths": {
            "sort_folder": str(path)
        },
        "security": {
            "ui_password_hash": password_hash
        }
    }

    with open(SETTINGS_FILE, "w") as f:
        yaml.safe_dump(settings, f)

    print("\nSetup complete! Settings saved to settings.yaml.")
    print("Starting server...\n")

    run_srv()


def run_srv(): #This gives the server what it needs to run
    with open(SETTINGS_FILE, "r") as f:
        settings = yaml.safe_load(f)

    public = settings["network"]["public"]
    port = settings["network"]["port"]
    sort_folder = settings["paths"]["sort_folder"]

    print("Server configuration loaded:")
    print(f"- Public: {public}")
    print(f"- Port: {port}")
    print(f"- Sorting folder: {sort_folder}")

    # Start your server here
    srv.run(port=port, public=public, folder=sort_folder, passwd=settings["security"]["ui_password_hash"])


if __name__ == "__main__":
    main()
