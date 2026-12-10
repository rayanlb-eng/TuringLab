"""Deterministic, single-tape Turing machine engine and demonstrations."""

from dataclasses import dataclass
from types import MappingProxyType
from typing import Dict, Mapping, Tuple

BLANK = "_"
MAX_INPUT_LENGTH = 512


@dataclass(frozen=True)
class Transition:
    write: str
    move: str
    next_state: str

    def __post_init__(self):
        if self.move not in {"L", "R"}:
            raise ValueError("Le déplacement doit être 'L' ou 'R'.")


@dataclass(frozen=True)
class Machine:
    name: str
    description: str
    states: frozenset
    initial_state: str
    accept_states: frozenset
    reject_states: frozenset
    alphabet: frozenset
    transitions: Mapping[Tuple[str, str], Transition]

    def __post_init__(self):
        if not self.states or self.initial_state not in self.states:
            raise ValueError("L'état initial doit appartenir à l'ensemble des états.")
        if not self.accept_states or not self.accept_states <= self.states:
            raise ValueError("La machine doit avoir au moins un état final connu.")
        if not self.reject_states <= self.states or self.accept_states & self.reject_states:
            raise ValueError("Les états finaux et de rejet doivent être distincts et connus.")
        if BLANK not in self.alphabet or not {"0", "1"} <= self.alphabet:
            raise ValueError("L'alphabet doit contenir 0, 1 et le symbole blanc.")
        for (state, symbol), transition in self.transitions.items():
            if state not in self.states or transition.next_state not in self.states:
                raise ValueError("Une transition référence un état inconnu.")
            if symbol not in self.alphabet or transition.write not in self.alphabet:
                raise ValueError("Une transition référence un symbole hors alphabet.")
        object.__setattr__(self, "transitions", MappingProxyType(dict(self.transitions)))


class MachineRunner:
    """Mutable execution state for one machine and one input."""

    def __init__(self, machine: Machine, input_string: str, max_steps: int = 1000):
        if not isinstance(input_string, str) or any(c not in "01" for c in input_string):
            raise ValueError("L'entrée doit contenir uniquement des 0 et des 1.")
        if len(input_string) > MAX_INPUT_LENGTH:
            raise ValueError(f"L'entrée ne peut pas dépasser {MAX_INPUT_LENGTH} symboles.")
        if isinstance(max_steps, bool) or not isinstance(max_steps, int) or not 1 <= max_steps <= 100_000:
            raise ValueError("La limite d'étapes doit être comprise entre 1 et 100 000.")
        self.machine = machine
        self.input_string = input_string
        self.max_steps = max_steps
        self.reset()

    def reset(self) -> None:
        self.tape: Dict[int, str] = {i: symbol for i, symbol in enumerate(self.input_string)}
        self.head = 0
        self.state = self.machine.initial_state
        self.steps = 0
        self.status = "running"
        self.message = "Simulation en cours."
        if self.state in self.machine.accept_states:
            self.status, self.message = "accepted", "Entrée acceptée."
        elif self.state in self.machine.reject_states:
            self.status, self.message = "rejected", "Entrée rejetée."

    def read(self) -> str:
        return self.tape.get(self.head, BLANK)

    def step(self) -> dict:
        transition = self._advance()
        snapshot = self.snapshot()
        if transition is not None:
            snapshot["transition"] = transition
        return snapshot

    def _advance(self):
        if self.status != "running":
            return None
        if self.steps >= self.max_steps:
            self.status, self.message = "limit", f"Limite de {self.max_steps} étapes atteinte."
            return None
        symbol = self.read()
        transition = self.machine.transitions.get((self.state, symbol))
        if transition is None:
            self.status, self.message = "blocked", f"Aucune transition définie pour ({self.state}, {symbol})."
            return None
        previous_state, previous_head = self.state, self.head
        self.tape[self.head] = transition.write
        self.head += -1 if transition.move == "L" else 1
        self.state = transition.next_state
        self.steps += 1
        if self.state in self.machine.accept_states:
            self.status, self.message = "accepted", "Entrée acceptée."
        elif self.state in self.machine.reject_states:
            self.status, self.message = "rejected", "Entrée rejetée."
        elif self.steps >= self.max_steps:
            self.status, self.message = "limit", f"Limite de {self.max_steps} étapes atteinte."
        return {"from_state": previous_state, "read": symbol, "write": transition.write,
                "move": transition.move, "to_state": transition.next_state,
                "from_head": previous_head}

    def run(self) -> dict:
        while self.status == "running":
            self._advance()
        return self.snapshot()

    def snapshot(self) -> dict:
        low, high = min([self.head, *self.tape.keys()]), max([self.head, *self.tape.keys()])
        return {"state": self.state, "head": self.head, "steps": self.steps, "status": self.status,
                "message": self.message, "tape": {str(i): self.tape.get(i, BLANK) for i in range(low, high + 1)}}


def _machine(name, description, states, initial, accept, reject, alphabet, transitions):
    return Machine(name, description, frozenset(states), initial, frozenset(accept),
                   frozenset(reject), frozenset(alphabet), transitions)


INCREMENTER = _machine(
    "Binary Incrementer", "Ajoute 1 au nombre binaire. Exemple : 101 devient 110.",
    ["scan", "carry", "accept"], "scan", ["accept"], [], ["0", "1", BLANK],
    {("scan", "0"): Transition("0", "R", "scan"), ("scan", "1"): Transition("1", "R", "scan"),
     ("scan", BLANK): Transition(BLANK, "L", "carry"), ("carry", "1"): Transition("0", "L", "carry"),
     ("carry", "0"): Transition("1", "R", "accept"), ("carry", BLANK): Transition("1", "R", "accept")})

PALINDROME = _machine(
    "Binary Pattern Checker", "Vérifie si l'entrée est un palindrome binaire (elle se lit pareil dans les deux sens).",
    ["start", "seek0", "seek1", "check0", "check1", "return", "accept", "reject"],
    "start", ["accept"], ["reject"], ["0", "1", "X", "Y", BLANK],
    {("start", "X"): Transition("X", "R", "start"), ("start", "Y"): Transition("Y", "R", "start"),
     ("start", "0"): Transition("X", "R", "seek0"), ("start", "1"): Transition("Y", "R", "seek1"),
     ("start", BLANK): Transition(BLANK, "R", "accept"),
     ("seek0", "0"): Transition("0", "R", "seek0"), ("seek0", "1"): Transition("1", "R", "seek0"),
     ("seek0", "X"): Transition("X", "R", "seek0"), ("seek0", "Y"): Transition("Y", "R", "seek0"),
     ("seek0", BLANK): Transition(BLANK, "L", "check0"),
     ("seek1", "0"): Transition("0", "R", "seek1"), ("seek1", "1"): Transition("1", "R", "seek1"),
     ("seek1", "X"): Transition("X", "R", "seek1"), ("seek1", "Y"): Transition("Y", "R", "seek1"),
     ("seek1", BLANK): Transition(BLANK, "L", "check1"),
     ("check0", "X"): Transition("X", "L", "check0"), ("check0", "Y"): Transition("Y", "L", "check0"),
     ("check0", "0"): Transition("X", "L", "return"), ("check0", "1"): Transition("1", "R", "reject"),
     ("check0", BLANK): Transition(BLANK, "R", "accept"),
     ("check1", "X"): Transition("X", "L", "check1"), ("check1", "Y"): Transition("Y", "L", "check1"),
     ("check1", "1"): Transition("Y", "L", "return"), ("check1", "0"): Transition("0", "R", "reject"),
     ("check1", BLANK): Transition(BLANK, "R", "accept"),
     ("return", "0"): Transition("0", "L", "return"), ("return", "1"): Transition("1", "L", "return"),
     ("return", "X"): Transition("X", "L", "return"), ("return", "Y"): Transition("Y", "L", "return"),
     ("return", BLANK): Transition(BLANK, "R", "start")})

MACHINES = {"incrementer": INCREMENTER, "palindrome": PALINDROME}
