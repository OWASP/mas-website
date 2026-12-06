# How to Run the OWASP MAS Website Locally

This guide will help you set up and run the OWASP MAS website locally on your machine. Follow the steps below to get started.

Overview:

1. [Running the Website](#running-the-website) using one of the following methods:
    - [Using a Development Container](#using-a-development-container): Repositories and Python dependencies are set up for you.
    - [Using Docker](#using-docker): Python dependencies come pre-installed.
    - [Building the Website Manually](#building-the-website-manually): You'll need to install Python dependencies manually.
2. [Debugging the Website](#debugging-the-website)

## Running the Website

### Using a Development Container

The easiest way to start developing is to run MAS within a [development container](https://containers.dev/). The dev container clones all required MAS repositories, installs the Python dependencies and starts the website for you.

1. Make sure you have [Docker](https://docs.docker.com/get-started/get-docker/) installed.
2. Open the mas-website repository in an editor that supports dev containers (e.g., Visual Studio Code or PyCharm).
3. The dev container automatically starts the server (`runMasWebsite --dirty`), making the MAS website accessible at [http://localhost:8000](http://localhost:8000).

> You can manually start the server any time using the `runMasWebsite` command. The flag `--dirty` only rebuilds pages that have changed. This can shorten rebuilds, but pages that are not rebuilt may show outdated navigation and links.

### Using Docker

Prerequisite: [Clone the required repositories](#cloning-the-repositories).

The following commands will build the Docker image and run the website, which will be accessible at [http://localhost:8000](http://localhost:8000).

```bash
cd mas-website
docker build . -t mas-website
docker run --rm -it \
  -p 8000:8000 \
  -u $(id -u):$(id -g) \
  -e GITHUB_TOKEN \
  -v "$PWD":/workspaces/mas-website \
  -v "$PWD/../mastg":/workspaces/mastg \
  -v "$PWD/../masvs":/workspaces/masvs \
  -v "$PWD/../maswe":/workspaces/maswe \
  mas-website
```

### Building the Website Manually

> **TLDR for advanced users:**
>
> - Set up a virtual environment
> - Install dependencies from `mas-website/requirements.txt`
> - Run the website using `./run_web.sh`

#### Prerequisites

[Clone the required repositories](#cloning-the-repositories) and ensure you have the following installed on your system:

- Python 3.10 or higher
- pip (Python package manager)
- Git
- Visual Studio Code (vscode)

#### Step 1: Open the OWASP MAS Website Repository in vscode

Run the following commands in your terminal:

```bash
cd mas-website
code .
```

#### Step 2: Install Python Dependencies

It is highly recommended to use a virtual environment (venv) to manage dependencies and avoid conflicts with other Python projects.

Use vscode's [`Command Palette`](https://code.visualstudio.com/docs/getstarted/userinterface#_command-palette) (Press `⌘+Shift+P` on macOS or `Ctrl+Shift+P` on Windows/Linux)

1. Create a venv:
    - Press `⌘+Shift+P` (macOS) or `Ctrl+Shift+P` (Windows/Linux) -> `Python: Create Environment`
    - Select `"Quick Create"`
2. Select the venv as the Python interpreter:
    - Press `⌘+Shift+P` (macOS) or `Ctrl+Shift+P` (Windows/Linux) -> `Python: Select Interpreter`
    - Choose the venv you just created.
3. Install the dependencies
   - Press ``Ctrl+` `` (macOS and Windows/Linux) to open the terminal
   - Run `pip install -r requirements.txt`

#### Step 3: Run the Website

Run the following command in the terminal:

```bash
./run_web.sh
```

The script runs `mkdocs serve -a localhost:8000`. Open the script in a code editor for more options.

Access the website at [http://localhost:8000](http://localhost:8000).

### Cloning the Repositories

This is only required when [using Docker](#using-docker) or [building the website manually](#building-the-website-manually). Open your terminal and run the following commands to clone the repositories from GitHub:

```bash
git clone https://github.com/OWASP/mastg.git
git clone https://github.com/OWASP/masvs.git
git clone https://github.com/OWASP/maswe.git
git clone https://github.com/OWASP/mas-website.git
```

**Note 1:** Any local changes in the mastg, masvs, or maswe repositories will be reflected in the website when it is built locally, including errors.

**Note 2:** Without a GitHub token, requests to the GitHub API will not work, which means some dynamically retrieved content will not be available. If you want to use the GitHub API, [create a personal access token](https://github.com/settings/personal-access-tokens) and export it as an environment variable (e.g., in your .zshrc file). Make sure to export this token in your shell before running the website:

```bash
export GITHUB_TOKEN=<TOKEN>
```

## Debugging the Website

Debugging works in vscode, both in the [development container](#using-a-development-container) and when [building the website manually](#building-the-website-manually). It is not supported [with Docker](#using-docker).

To debug the website:

- Go to `Run and Debug` in vscode (or press `⌘+Shift+D` on macOS or `Ctrl+Shift+D` on Windows/Linux)
- Select `Python: MkDocs Serve`
- Click the green play button to start debugging
- Open the website at [http://localhost:8002](http://localhost:8002)
- Set breakpoints in the code as needed
