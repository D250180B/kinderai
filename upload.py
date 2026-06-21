import os
import subprocess

# ⚠️ CHANGE THIS URL to your actual GitHub repository link
GITHUB_REPO_URL = "https://github.com/D250180B/kinderai.git"

def run_git_automation():
    print("🚀 Starting fully automatic GitHub upload...")

    # 1. Automatically create .gitignore if it doesn't exist
    if not os.path.exists(".gitignore"):
        with open(".gitignore", "w") as f:
            f.write("venv/\n*.pyc\n__pycache__/\nTest_Known/\nTest_Events/\nTest_Output/\n")
        print("✅ Automatically created .gitignore to protect heavy folders.")

    try:
        # 2. Initialize Git
        print("📦 Initializing local repository...")
        subprocess.run(["git", "init"], check=True)
        
        # 3. Stage all source files
        print("📝 Staging code files...")
        subprocess.run(["git", "add", "."], check=True)
        
        # 4. Commit locally
        print("💾 Creating local commit...")
        subprocess.run(["git", "commit", "-m", "Initial commit of KinderSort application with DeepFace integration"], check=True)
        
        # 5. Set branch to main
        subprocess.run(["git", "branch", "-M", "main"], check=True)
        
        # 6. Link to your GitHub remote (removes old link if it exists to avoid errors)
        print("🔗 Linking to GitHub remote repository...")
        subprocess.run(["git", "remote", "remove", "origin"], stderr=subprocess.DEVNULL)
        subprocess.run(["git", "remote", "add", "origin", "https://github.com/D250180B/kinderai.git"], check=True)
        
        # 7. Push up to GitHub
        print("📤 Pushing code to GitHub... (Watch for a browser login popup!)")
        subprocess.run(["git", "push", "-u", "origin", "main"], check=True)
        
        print("\n🎉 SUCCESS! Your entire project is now live on GitHub!")

except subprocess.CalledProcessError as e:
        print(f"\n❌ Automation stopped due to an error. Make sure Git is installed and your URL is correct. Error: {e}")

if __name__ == "__main__":
    if "D250180B" in "https://github.com/D250180B/kinderai.git":
        print("❌ ERROR: You forgot to replace 'D250180B' in the script with your real GitHub username!")
    else:
        run_git_automation()