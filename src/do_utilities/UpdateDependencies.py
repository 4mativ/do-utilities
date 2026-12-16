import os

try:
    from do_utilities.Constants import github_file_path
except:
    from Constants import github_file_path


# Generates a requirements.txt file based on imported libraries
def generateRequirementsFile(repo_name):
    try:
        
        repo_path = os.path.join(github_file_path, repo_name)
        requirements_path = os.path.join(repo_path, "requirements.txt")
        
        command = f"python.exe -m pipreqs --force {repo_path}"
        
        os.chdir(repo_path)
        data_ops_libraries = getDataOpsDependencies(repo_name)
        os.system(command)
        
        with open(requirements_path, "r", encoding = "utf-8") as file:
            requirements = [
                line
                for line in file
                if line.strip() and "#" != line.strip()[0] and len(line.strip()) > 1
            ]
        with open(requirements_path, "w", encoding = "utf-8") as file:
            for cur_library in requirements:
                if cur_library.split("=")[0] in data_ops_libraries:
                    cur_library = cur_library.split("=")[0]
                    cur_library = f"{cur_library.replace("-", "_")} @ git+https://github.com/4mativ/{cur_library.replace("_", "-")}.git@main\n"
                cur_library = cur_library.replace("==", "~=")
                file.write(cur_library)
    except Exception:
        print("Failed to generate new requirements file")


def forceReinstallLibrary(repo_name, library, ignore_deps=True):
    try:
        command = f"python.exe -m pip install --upgrade --force-reinstall"
        if ignore_deps:
            command += " --no-deps"
        if library[:3] in ["do_", "do-"]:
            # The string below is an GitHub Personal Access Token that allows you to download our repos
            command += f" git+https://github.com/4mativ/{library.replace("_", "-")}.git@main"
        else:
            command += library
        
        repo_path = os.path.join(github_file_path, repo_name)
        os.chdir(repo_path)
        print("From", repo_path)
        print(command)
        os.system(command)
    except Exception as ex:
        print(ex, "Failed to force re-install", library)


def getDataOpsDependencies(repo_name):
    
    try:
        requirements_path = os.path.join(github_file_path, repo_name, "requirements.txt")
        if not os.path.isfile(requirements_path):
            return []
        
        with open(requirements_path, "r", encoding = "utf-8") as file:
            requirements = [
                line.strip().split(" ")[0]
                for line in file
                if line.strip() and "@" in line.strip()
            ]
        return requirements
    except Exception as ex:
        print(ex, "Failed to find data ops dependencies in existing requirements file")
        return []


def forceReinstallDataOpsLibraries(repo_name, ignore_deps=True):
    
    requirements = getDataOpsDependencies(repo_name)
    
    for cur_library in requirements:
        forceReinstallLibrary(repo_name, cur_library, ignore_deps)


if __name__ == "__main__":
    repo = "do-utilities"
    forceReinstallDataOpsLibraries(repo, ignore_deps = False)
    generateRequirementsFile(repo)
    with open(os.path.join(github_file_path, repo, "requirements.txt"), "a", encoding = "utf-8") as file:
        file.write("db-dtypes~=1.4.3\n")
        file.write("pandas-gbq~=0.26.1\n")
        file.write("pipreqs~=0.6.0\n")
