from sqlalchemy import select

from .database import Base, SessionLocal, engine
from .models import Question


def seed():
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        if db.scalar(select(Question.id).limit(1)):
            print("Questions already exist; seed skipped.")
            return
        db.add_all([
            Question(title="Pair Sum", statement="Given a list of integers and a target, return the indices of two distinct values whose sum equals the target. You may assume exactly one answer exists. Read one JSON object from standard input and print a JSON array of indices.", difficulty="beginner", topic="Hash maps", tags=["arrays", "hash map"], constraints="Input: {\"nums\":[2,7,11,15],\"target\":9}. Expected target: O(n) time.", examples=[{"input": "{\"nums\":[2,7,11,15],\"target\":9}", "output": "[0,1]"}], starter_code={"python": "import json\ndata = json.loads(input())\nnums, target = data[\"nums\"], data[\"target\"]\nseen = {}\nfor i, value in enumerate(nums):\n    need = target - value\n    if need in seen:\n        print(json.dumps([seen[need], i]))\n        break\n    seen[value] = i\n"}, test_cases=[{"input": "{\"nums\":[2,7,11,15],\"target\":9}", "output": "[0,1]"}, {"input": "{\"nums\":[3,2,4],\"target\":6}", "output": "[1,2]"}, {"input": "{\"nums\":[3,3],\"target\":6}", "output": "[0,1]"}]),
            Question(title="Balanced Brackets", statement="Given a string containing round, square, and curly brackets, return whether every opening bracket is closed in the correct order. Read one JSON string from standard input and print true or false.", difficulty="beginner", topic="Stacks", tags=["string", "stack"], constraints="Input: \"{[()]}\". The input has length at most 10,000.", examples=[{"input": "\"{[()]}\"", "output": "true"}, {"input": "\"([)]\"", "output": "false"}], starter_code={"python": "import json\ntext = json.loads(input())\npairs = {')': '(', ']': '[', '}': '{'}\nstack = []\nfor char in text:\n    if char in '([{': stack.append(char)\n    elif not stack or stack.pop() != pairs[char]:\n        print('false'); break\nelse:\n    print('true' if not stack else 'false')\n"}, test_cases=[{"input": "\"{[()]}\"", "output": "true"}, {"input": "\"([)]\"", "output": "false"}, {"input": "\"\"", "output": "true"}]),
            Question(title="Longest Unique Window", statement="Given a string, return the length of its longest substring with no repeated characters. Read one JSON string from standard input and print the integer answer.", difficulty="intermediate", topic="Sliding window", tags=["string", "two pointers"], constraints="Aim for O(n) time. The string may be empty. Input: \"abcabcbb\".", examples=[{"input": "\"abcabcbb\"", "output": "3"}], starter_code={"python": "import json\ntext = json.loads(input())\nlast, left, best = {}, 0, 0\nfor right, char in enumerate(text):\n    if char in last and last[char] >= left: left = last[char] + 1\n    last[char] = right\n    best = max(best, right - left + 1)\nprint(best)\n"}, test_cases=[{"input": "\"abcabcbb\"", "output": "3"}, {"input": "\"bbbbb\"", "output": "1"}, {"input": "\"\"", "output": "0"}]),
        ])
        db.commit()
        print("Seeded three demo questions with small input/output test sets.")


if __name__ == "__main__":
    seed()
