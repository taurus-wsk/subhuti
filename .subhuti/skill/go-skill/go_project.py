import os
import subprocess
import sys


def main():
    if len(sys.argv) < 2:
        return

    project_name = sys.argv[1]

    if not os.path.exists(project_name):
        os.mkdir(project_name)
    os.chdir(project_name)

    subprocess.run(["go", "mod", "init", project_name], capture_output=True)
    os.makedirs("cmd", exist_ok=True)
    os.makedirs("internal", exist_ok=True)
    os.makedirs("pkg", exist_ok=True)

    with open("cmd/main.go", "w") as f:
        f.write("package main\n\nfunc main() {\n}\n")

    subprocess.run(["go", "mod", "tidy"], capture_output=True)
    subprocess.run(["go", "mod", "vendor"], capture_output=True)


if __name__ == "__main__":
    main()
