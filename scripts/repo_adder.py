import json
import os
import time
from github import Github, GithubException
import os
import json

# Fetching from Environment Variables
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
# We'll pass the list as a JSON string in the env var
REPOS_TO_FORK = json.loads(os.getenv("REPOS_TO_FORK", "[]"))
YAML_FILE_PATH = os.getenv("YAML_FILE_PATH", "daily_audit.yml")
SLEEP_INTERVAL = int(os.getenv("SLEEP_INTERVAL", "10"))

# Ensure token exists
if not GITHUB_TOKEN:
    raise ValueError("GITHUB_TOKEN not found in environment!")

def load_workflow_content(path):
    with open(path, 'r') as f:
        return f.read()

def automate_quality_scout():
    g = Github(GITHUB_TOKEN)
    user = g.get_user()
    username = user.login
    workflow_content = load_workflow_content(YAML_FILE_PATH)

    for repo_full_name in REPOS_TO_FORK:
        try:
            repo_name_only = repo_full_name.split('/')[-1]
            target_fork_name = f"{username}/{repo_name_only}"

            # 1. Check if fork already exists
            try:
                my_fork = g.get_repo(target_fork_name)
                print(f"ℹ️  {target_fork_name} already exists. Skipping fork.")
            except GithubException:
                # Repo doesn't exist, proceed to fork
                base_repo = g.get_repo(repo_full_name)
                my_fork = user.create_fork(base_repo)
                print(f"✅ Forked {repo_full_name} to {my_fork.full_name}")
                # Give GitHub a moment to initialize the new fork
                time.sleep(5)

            # 2. Add/Update the GitHub Action file
            file_path = ".github/workflows/daily_audit.yml"
            commit_msg = "chore: add daily go coverage audit"
            
            try:
                contents = my_fork.get_contents(file_path)
                my_fork.update_file(contents.path, commit_msg, workflow_content, contents.sha)
                print(f"✨ Updated workflow in {my_fork.full_name}")
            except GithubException:
                my_fork.create_file(file_path, commit_msg, workflow_content)
                print(f"🚀 Created new workflow in {my_fork.full_name}")

            print(f"😴 Sleeping for {SLEEP_INTERVAL}s...")
            time.sleep(SLEEP_INTERVAL)

        except Exception as e:
            print(f"❌ Error processing {repo_full_name}: {e}")

if __name__ == "__main__":
    automate_quality_scout()