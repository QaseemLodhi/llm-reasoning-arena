PUZZLES = [
    {
        "id": "coin_heads",
        "title": "Two Coins",
        "question": "You toss 2 coins. One of them is heads. What's the probability the other is tails? Answer with the probability only.",
        "correct_answer": "2/3",
        "explanation": "Given at least one head, outcomes are HH, HT, TH. Two of three have the other coin tails.",
        "difficulty": "easy",
    },
    {
        "id": "monty_hall",
        "title": "Monty Hall",
        "question": "You're on a game show with 3 doors. You pick door 1. The host opens door 3 (no prize). Should you switch to door 2? Answer: Switch or Stay, with brief reason.",
        "correct_answer": "switch",
        "explanation": "Switching wins 2/3 of the time.",
        "difficulty": "medium",
    },
    {
        "id": "lily_pad",
        "title": "Lily Pad",
        "question": "A lily pad doubles in size every day. It covers the whole pond in 48 days. On what day does it cover half the pond? Answer with the day number only.",
        "correct_answer": "47",
        "explanation": "One day before full coverage = half coverage.",
        "difficulty": "easy",
    },
    {
        "id": "bat_ball",
        "title": "Bat and Ball",
        "question": "A bat and ball cost $1.10 total. The bat costs $1.00 more than the ball. How much does the ball cost in cents? Answer with number only.",
        "correct_answer": "5",
        "explanation": "Ball = 5 cents, bat = $1.05.",
        "difficulty": "easy",
    },
    {
        "id": "sequence",
        "title": "Number Sequence",
        "question": "What comes next: 2, 6, 12, 20, 30, ? Answer with the number only.",
        "correct_answer": "42",
        "explanation": "Differences increase by 2: +4, +6, +8, +10, +12.",
        "difficulty": "medium",
    }
]


def get_puzzle_by_id(id:str) -> dict:
    for puzzle in PUZZLES:
        if puzzle["id"] == id:
            return puzzle
    return None

def make_custom_puzzle(question: str) -> dict:
    return {
        "id": "custom",
        "title": "Custom question",
        "question": question.strip(),
        "correct_answer": "",
        "explanation": "",
    }

def resolve_puzzle(use_custom: bool, puzzle_id: str, custom_question: str) -> dict:
    if use_custom:
        if not custom_question or not custom_question.strip():
            raise ValueError("Please enter a custom question.")
        return make_custom_puzzle(custom_question)
    puzzle = get_puzzle_by_id(puzzle_id)
    if puzzle is None:
        raise ValueError("Please select a puzzle.")
    return puzzle

def get_puzzle_titles() -> list[str]:
    return [(puzzle["title"], puzzle["id"]) for puzzle in PUZZLES]

