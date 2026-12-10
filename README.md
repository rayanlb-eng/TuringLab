# TuringLab — Interactive Turing Machine Simulator

**TuringLab** is an educational web application that simulates a deterministic single-tape Turing Machine. It was developed as a university project exploring the foundations of computation associated with Alan Turing and Ada Lovelace.

The application allows users to visualize how a Turing Machine reads and writes symbols, moves its tape head, changes states, and executes transition rules.

## Features

- **Step-by-step execution:** Observe each transition individually.
- **Automatic execution:** Run the simulation automatically.
- **Pause and resume:** Control the execution at any time.
- **Interactive tape:** Visualize the tape cells and the current head position.
- **Configurable execution limit:** Set a maximum of 1 to 100,000 transitions.
- **Two built-in machines:** Binary Incrementer and Binary Pattern Checker.

## Included Machines

### 1. Binary Incrementer

Increments a binary number by one.

| Input | Output |
|---|---|
| `0` | `1` |
| `1` | `10` |
| `101` | `110` |
| `111` | `1000` |

### 2. Binary Pattern Checker

Determines whether a binary string is a palindrome — a string that reads identically from left to right and right to left.

| Input | Result |
|---|---|
| `1001` | Accepted |
| `1010` | Rejected |
| `111` | Accepted |
| Empty string | Accepted |

Inputs can contain up to 512 binary symbols (`0` and `1`).

## How It Works

A Turing Machine consists of:
- A set of states.
- An initial state.
- Accepting and rejecting states.
- An alphabet.
- A transition table.

Each transition follows this rule:

**Current state + Read symbol → Write symbol + Head movement + New state**

The tape is theoretically infinite in both directions. Unwritten cells contain the blank symbol `_`, represented by a dot in the interface.

The machine stops when it reaches a final or rejecting state, when no transition applies, or when the execution limit is reached.

## Technologies

- Python 3.10+
- Flask 3.x
- HTML5
- CSS3
- Vanilla JavaScript
- `unittest` (Python standard library)

## Project Structure

```text
TuringLab/
├── turinglab/
│   ├── engine.py
│   └── app.py
├── templates/
│   └── index.html
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
├── tests/
├── requirements.txt
├── run.py
└── README.md
```

## Getting Started

### Requirements

- Python 3.10 or newer
- pip

### Installation (Windows PowerShell)

Clone the repository:

```powershell
git clone https://github.com/YOUR_USERNAME/TuringLab.git
cd TuringLab
```

Create a virtual environment and install dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Activation is optional. Using the virtual environment's Python executable directly avoids PowerShell execution-policy issues.

### Run the Application

```powershell
.\.venv\Scripts\python.exe run.py
```

Open your browser at:

**http://127.0.0.1:5000**

Stop the server with `Ctrl+C`.

## Running Tests

Run the test suite with:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The tests cover incrementer examples, tape movements, transitions, acceptance and rejection. The palindrome checker is also compared against the mathematical property of equality with the reversed string for all binary strings up to six symbols.

## JSON API

The application exposes two endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/machines` | Returns machine definitions, states, alphabet and transitions. |
| POST | `/api/simulate` | Executes a machine and returns the simulation result. |

Example PowerShell request (while the server is running):

```powershell
$payload = @{ machine = 'incrementer'; input = '101'; max_steps = 500 } | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/api/simulate `
  -ContentType 'application/json' -Body $payload
```

## Academic Context

This project explores fundamental concepts of computation through an interactive implementation of Turing Machines, connecting theoretical computer science with practical simulation.

It was developed as part of a university project inspired by the contributions of **Alan Turing** and **Ada Lovelace**.

## License

No license has been specified yet. All rights are reserved by the authors unless a license is added to this repository.