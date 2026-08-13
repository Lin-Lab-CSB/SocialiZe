# Installation Guide

## Prerequisites

Here are some prerequisites you'll need to have ready on your system:

1. Node.js

Install Node.js which is useful for developing server-side and networking applications. SvelteKit is built on top of it.

You can download it from [here](https://nodejs.org/en/download/).

2. Anaconda

Since the backend of socialiZe uses an older Python version (limited by the compatibility of the Spinnaker SDK), you should use Conda to install the required version of Python.

You can download Anaconda from [here](https://www.anaconda.com/download). For more instructions on setting it up on your system, follow the link below to your operating system:

| Operating System |
| ---------------- |
| [Windows](https://docs.anaconda.com/anaconda/install/windows/) |
| [macOS](https://docs.anaconda.com/anaconda/install/mac-os/) |
| [Linux](https://docs.anaconda.com/anaconda/install/linux/) |

3. Git

Install Git which is a free and open source distributed version control system designed to handle everything from small to very large projects with speed and efficiency.

You can download it from [here](https://git-scm.com/downloads).

4. Spinnaker SDK

Since the current implementation of socialiZe uses a FLIR camera, it needs the Spinnaker SDK for the rest of the application to interact with it. The SDK is not available through standard means (i.e., how Python packages are usually available through `pip`), and it must be downloaded from the [Teledyne Vision Solutions support downloads page](https://www.teledynevisionsolutions.com/support/downloads/). The download requires a free account and sign-in.

Download the Spinnaker SDK release for Windows, extract the Python `.whl` file from the archive, and place it in the repository's `backend/wheels/` directory. The wheel must match the Python version and architecture of the Conda environment. This repository currently uses Python 3.10 and includes the following wheel:

```
spinnaker_python-4.3.0.190-cp310-cp310-win_amd64.whl
```

Here, `cp310` means CPython 3.10, and `win_amd64` denotes 64-bit Windows. If the current download page provides a newer compatible release, replace the wheel in `backend/wheels/` and update the wheel path in `environment.yml` to match its exact filename. Do not use a `cp38` wheel with this environment. If the wheel is for another Python version, update both the `python` dependency and the wheel filename together, provided that all other project dependencies support that Python version.

## Setup

Setup is divided into two parts: frontend and backend. The frontend is built using SvelteKit and the backend is built using FastAPI.

Please use two separate terminals windows to setup/run the frontend and backend. Cloning the repository can be done in either terminal and will be required to setup both the frontend and backend (should be done only once when first downloading the program).

### Cloning the repository

1. Clone the repository

```bash
git clone https://github.com/Lin-Lab-CSB/juvenile_fish_socialize.git
```

This will clone the repository into a folder named `Social` in your current directory. For example, if you called `git clone` from your `Downloads` directory, you will find the cloned repository in `~/Downloads/juvenile_fish_socialize`.

2. Create the Conda environment

```bash
conda env create -f environment.yml
```

This will create a Conda environment named `socialize` with all the required dependencies installed. The dependencies are listed in the `environment.yml` file.

3. Activate the Conda environment

```bash
conda activate socialize
```

This will activate the Conda environment. You will need to activate the Conda environment every time you want to run the backend.

### Setting up the Frontend

1. Navigate to the `frontend` directory

```bash
cd frontend
```

This will change your current directory to the `frontend` directory. Make sure you are in the `frontend` directory that is inside the `Social` directory you cloned in the first part of the setup.

2. Install the dependencies

```bash
npm install
```

This will install all the dependencies required to run the frontend. The dependencies are listed in the `package.json` file.

3. Run the frontend

```bash
npm run dev
```

This will run the frontend in development mode. You can access the frontend at `localhost:5173` in your browser.

### Setting up the Backend

1. Navigate to the `backend` directory

```bash
cd backend
```

This will change your current directory to the `backend` directory. Make sure you are in the `backend` directory that is inside the `Social` directory you cloned in the first part of the setup.

2. Run the backend

```bash
uvicorn main:app --reload
```

This will run the FastAPI backend server which the frontend will be communicating with to receive the camera feed.

If you prefer to run from the repository root instead of `backend`, use:

```bash
uvicorn main:app --reload --app-dir backend
```

## Post Installation

After the setup is complete, you can run the frontend and backend using the following commands:

### Activate the Environment

```bash
conda activate socialize
```

NOTE: This should only be done in the Terminal that will be used to run the backend.

### Running the Frontend

```bash
cd frontend
npm run dev
```

### Running the Backend

```bash
cd backend
uvicorn main:app --reload
```

Or from the repository root:

```bash
uvicorn main:app --reload --app-dir backend
```