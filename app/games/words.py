"""Random, persistent Dutch word exercises; only the current question is public."""

import random

from .word_catalog import BEGIN_WORDS, PICTURES, RHYMES, SPELLING

TITLE = "Woordenpret"
DESCRIPTION = "Luister, rijm en maak woorden. Vier niveaus voor groep 2 en 3, zonder klok."
ICON = "🔤"
LEVELS = (1, 2, 3, 4)
QUESTION_COUNT = 10
# Vowels and consonants should be confused with their own category, not another length.
VOWELS = ("a", "e", "i", "o", "u", "aa", "ee", "oo", "uu", "ie", "oe", "ui", "eu", "ei", "ij")
CONSONANTS = tuple("bdfghjklmnprstvwz")
RHYME_WORDS = {word: family for family in RHYMES for word in family}
BEGIN_BY_WORD = {word: onset for onset, words in BEGIN_WORDS.items() for word in words}


def picture(word):
    return {"word": word, "icon": PICTURES[word]}


def choose_words(rng, level, previous_words):
    pool = list(BEGIN_BY_WORD if level == 1 else RHYME_WORDS if level == 2 else SPELLING)
    fresh = [word for word in pool if word not in previous_words]
    old = [word for word in pool if word in previous_words]
    rng.shuffle(fresh)
    rng.shuffle(old)
    return (fresh + old)[:QUESTION_COUNT]


def question(rng, level, word):
    result = {"word": word, "picture": picture(word)}
    if level in (1, 2):
        if level == 1:
            onset = BEGIN_BY_WORD[word]
            result["onset"] = onset
            answer = word
            avoid = set(BEGIN_WORDS[onset])
        else:
            family = RHYME_WORDS[word]
            answer = rng.choice([member for member in family if member != word])
            avoid = set(family)
        # Exclude every picture with the same initial letter or rhyme family.
        candidates = [
            other
            for other in (PICTURES if level == 1 else RHYME_WORDS)
            if other not in avoid and (level != 1 or not other.startswith(onset))
        ]
        options = [answer, *rng.sample(candidates, 3)]
        rng.shuffle(options)
        result["options"] = [picture(option) for option in options]
        result["answer"] = options.index(answer)
    else:
        parts = list(SPELLING[word])
        result["parts"] = parts
        if level == 3:
            missing = rng.randrange(len(parts))
            answer = parts[missing]
            pool = VOWELS if answer in VOWELS else CONSONANTS
            options = [answer, *rng.sample([part for part in pool if part != answer], 3)]
            rng.shuffle(options)
            result.update(missing=missing, options=options, answer=options.index(answer))
        else:
            options = list(dict.fromkeys(parts))
            # Keep each grapheme reusable, even if a word repeats it.
            extra = [part for part in (*VOWELS, *CONSONANTS) if part not in options]
            options.extend(rng.sample(extra, max(2, 5 - len(options))))
            rng.shuffle(options)
            result["options"] = options
    return result


def create(photos, *, level, previous_words=()):
    if type(level) is not int or level not in LEVELS:
        raise ValueError
    rng = random.SystemRandom()
    words = choose_words(rng, level, previous_words)
    return {
        "level": level,
        "questions": [question(rng, level, word) for word in words],
        "completed": 0,
        "progress": 0,
        "mistakes": 0,
        "feedback": "",
    }


def correct_index(board, current):
    if board["level"] == 4:
        return current["options"].index(current["parts"][board["progress"]])
    return current["answer"]


def play(board, value):
    if board["completed"] >= len(board["questions"]):
        raise ValueError
    current = board["questions"][board["completed"]]
    if type(value) is not int or not 0 <= value < len(current["options"]):
        raise ValueError
    if value != correct_index(board, current):
        board["mistakes"] += 1
        board["feedback"] = "mistake"
        return False
    board["mistakes"] = 0
    board["feedback"] = "correct"
    if board["level"] == 4:
        board["progress"] += 1
        if board["progress"] < len(current["parts"]):
            return False
    board["completed"] += 1
    board["progress"] = 0
    return board["completed"] == len(board["questions"])


def view(board):
    level = board["level"]
    result = {
        "level": level,
        "total": len(board["questions"]),
        "completed": board["completed"],
        "feedback": board["feedback"],
        "mistakes": board["mistakes"],
        "question": None,
    }
    if board["completed"] == result["total"]:
        return result
    current = board["questions"][board["completed"]]
    public = {"options": current["options"]}
    if level == 1:
        public["onset"] = current["onset"]
    else:
        public["picture"] = current["picture"]
    if level == 3:
        public["slots"] = [
            part if i != current["missing"] else None for i, part in enumerate(current["parts"])
        ]
        public["active_slot"] = current["missing"]
    elif level == 4:
        public["slots"] = [
            part if i < board["progress"] else None for i, part in enumerate(current["parts"])
        ]
        public["active_slot"] = board["progress"]
    if board["mistakes"] >= 2:
        public["hint"] = correct_index(board, current)
    result["question"] = public
    return result
