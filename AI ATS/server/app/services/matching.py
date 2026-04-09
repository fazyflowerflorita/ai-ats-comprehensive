from math import sqrt
from typing import List

def normalize(tokens: List[str]):
    return [t.strip().lower() for t in tokens if t and t.strip()]

def vectorize(vocab: List[str], tokens: List[str]):
    counts = {v: 0 for v in vocab}
    for t in tokens:
        if t in counts:
            counts[t] += 1
    return [counts[v] for v in vocab]

def cosine(a: List[float], b: List[float]):
    dot = sum(x*y for x, y in zip(a, b))
    na = sqrt(sum(x*x for x in a))
    nb = sqrt(sum(y*y for y in b))
    return dot / (na * nb) if na and nb else 0.0

def score_candidate(candidate_skills: List[str], job_skills: List[str]):
    c = normalize(candidate_skills)
    j = normalize(job_skills)
    vocab = sorted(set(c + j))
    v1 = vectorize(vocab, c)
    v2 = vectorize(vocab, j)
    return round(cosine(v1, v2), 4)
