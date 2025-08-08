import re

def clean_junk_tokens(s: str) -> str:
    s = re.sub(r'\(\s*[^)]*?\s*\)', '', s)
    s = re.sub(r'\(\s*[^)]*$', '', s)
    s = re.sub(r'\bet\s*\.?\s*al\.?\b', '', s, flags=re.IGNORECASE)
    s = re.sub(r'\b(?:c\s*[/⁄]\s*o|care\s+of|℅)\b', ';', s, flags=re.IGNORECASE)
    s = re.sub(r'\s*&\s*w(?:ife)?\b', '', s, flags=re.IGNORECASE)
    return s

def normalize(s: str) -> str:
    s = re.sub(r'([^\w\s]),|,([^\w\s])', lambda m: f"{m.group(1) or ''} {m.group(2) or ''}", s)
    s = re.sub(r'\s*([;,])\s*', r' \1 ', s)
    return s

# Not being used currently, but kept 
def remove_commas(text: str) -> str:
    no_commas = text.replace(",", " ")
    return re.sub(r"\s{2,}", " ", no_commas).strip()

def collapse_exact_repeat(name: str):
    # Collapse if the full sequence is an exact repetition of a smaller phrase
    tokens = name.split()
    n = len(tokens)
    # Try to find the smallest repeated block
    for size in range(1, n // 2 + 1):
        if n % size == 0:
            block = tokens[:size]
            if block * (n // size) == tokens:
                return " ".join(block)
    return name

def preprocess(text: str) -> str:
    return clean_junk_tokens(normalize(collapse_exact_repeat(text)))
