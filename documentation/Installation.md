# Installation and Running Guide

socialiZe has a SvelteKit frontend and a FastAPI backend. The first time you use the program, install the prerequisites and project dependencies. After that, you only need to start the frontend and backend.

## Prerequisites

Install the following before setting up socialiZe:

1. [Node.js](https://nodejs.org/en/download/), for the SvelteKit frontend.
2. [Anaconda](https://www.anaconda.com/download), for the Python and Conda backend environment. See the installation instructions for [Windows](https://docs.anaconda.com/anaconda/install/windows/), [macOS](https://docs.anaconda.com/anaconda/install/mac-os/), or [Linux](https://docs.anaconda.com/anaconda/install/linux/).
3. [Git](https://git-scm.com/downloads), to download the source code.
4. The [Spinnaker SDK](https://www.teledynevisionsolutions.com/support/downloads/), if you are using the FLIR camera.

The Spinnaker SDK requires a free account. Download the Windows SDK, extract its Python `.whl` file, and place it in `backend/wheels/`. The wheel must match the Python version and architecture in `environment.yml`. The current environment uses Python 3.10 and includes:

```
spinnaker_python-4.3.0.190-cp310-cp310-win_amd64.whl
```

If you use a different compatible SDK release, update the wheel filename in `environment.yml` as well. Do not use a wheel for a different Python version unless you also update the Python dependency and verify compatibility.

## First-Time Installation

Complete these steps once, when you first download the program or when you create a new development environment.

### 1. Download the repository

```bash
git clone https://github.com/Lin-Lab-CSB/juvenile_fish_socialize.git
cd juvenile_fish_socialize
```

### 2. Create the backend environment

Run this from the repository root:

```bash
conda env create -f environment.yml
```

This creates a Conda environment named `socialize` and installs the Python dependencies, including the Spinnaker wheel in `backend/wheels/`.

### 3. Install frontend dependencies

Run this from the repository root:

```bash
cd frontend
npm install
```

The installation is now complete. Return to the repository root before following the run instructions, or open two terminals in the repository root.

## Running socialiZe

Every time you use the program, start both the backend and frontend. Use two terminal windows so both servers can keep running.

### Terminal 1: Backend

From the repository root:

```bash
conda activate socialize
cd backend
uvicorn main:app --reload
```

Keep this terminal open while using the program. The backend serves the API and camera connection.

### Terminal 2: Frontend

From the repository root:

```bash
cd frontend
npm run dev
```

Open [http://localhost:5173](http://localhost:5173) in your browser. Stop both servers with `Ctrl+C` when you are finished.

### Running the backend from the repository root

Instead of changing to `backend`, you can run this command from the repository root after activating the environment:

```bash
conda activate socialize
uvicorn main:app --reload --app-dir backend
```