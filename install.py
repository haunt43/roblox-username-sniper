import subprocess, sys, os

print("=== SECRES SNIPER INSTALLER ===\n")

if os.path.exists("requirements.txt"):
    print("Found requirements.txt - installing from it...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
else:
    print("No requirements.txt found, installing manually...")
    for dep in ["requests", "colorama"]:
        print(f"Installing {dep}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", dep, "--quiet"])

print("\n✅ All dependencies installed!")
print("Run: python checker.py")
input("Press enter...")