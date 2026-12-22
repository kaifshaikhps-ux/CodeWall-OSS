from pygments import lex
from pygments.lexers import get_lexer_for_filename
from pygments.token import Comment, Name, Number, String


def tokenize(code, filename):
    lexer = get_lexer_for_filename(filename)
    tokens = []

    for token_type, value in lex(code, lexer):

        if token_type in Comment or not value.strip():
            continue

        if token_type in Name:
            tokens.append("IDENTIFIER")

        elif token_type in Number:
            tokens.append("NUMBER")

        elif token_type in String:
            tokens.append("STRING")

        else:
            tokens.append(value.strip())

    if len(tokens) > 3000:
        raise ValueError("Source code exceeds 3000 tokens.")

    return tokens


def jaccard_similarity(a, b):
    set1 = set(a)
    set2 = set(b)

    union = set1 | set2

    if not union:
        return 0

    return len(set1 & set2) / len(union) * 100


def lcs_similarity(a, b):
    if not a or not b:
        return 0

    previous = [0] * (len(b) + 1)

    for x in a:
        current = [0] * (len(b) + 1)

        for j, y in enumerate(b, 1):
            if x == y:
                current[j] = previous[j - 1] + 1
            else:
                current[j] = max(
                    previous[j], current[j - 1]
                )

        previous = current

    return previous[-1] / max(len(a), len(b)) * 100


def compare_code(code1, code2, file1, file2):
    a = tokenize(code1, file1)
    b = tokenize(code2, file2)

    if not a or not b:
        raise ValueError("Both files must contain source code.")

    jaccard = jaccard_similarity(a, b)
    lcs = lcs_similarity(a, b)

    similarity = 0.4 * jaccard + 0.6 * lcs

    if similarity >= 80:
        level = "High"
    elif similarity >= 50:
        level = "Moderate"
    else:
        level = "Low"

    return {
        "jaccard": round(jaccard, 2),
        "lcs": round(lcs, 2),
        "similarity": round(similarity, 2),
        "level": level
    }
from difflib import SequenceMatcher


def highlight_matches(code1, code2, file1, file2):

    lines1 = code1.splitlines()
    lines2 = code2.splitlines()

    normalized1 = [
        tuple(tokenize(line, file1))
        for line in lines1
    ]

    normalized2 = [
        tuple(tokenize(line, file2))
        for line in lines2
    ]

    matcher = SequenceMatcher(
        None, normalized1, normalized2,
        autojunk=False
    )

    matched1 = set()
    matched2 = set()

    for block in matcher.get_matching_blocks():
        for i in range(block.size):
            if normalized1[block.a + i]:
                matched1.add(block.a + i)
                matched2.add(block.b + i)

    result1 = [
        {
            "number": i + 1,
            "code": line,
            "matched": i in matched1
        }
        for i, line in enumerate(lines1)
    ]

    result2 = [
        {
            "number": i + 1,
            "code": line,
            "matched": i in matched2
        }
        for i, line in enumerate(lines2)
    ]

    return result1, result2