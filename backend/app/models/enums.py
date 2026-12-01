from enum import Enum


class DiscoveryType(str, Enum):
    QUESTION = "question"
    STRANGE_BUT_REAL = "strange_but_real"
    HYPOTHETICAL = "hypothetical"
    MYSTERY = "mystery"
    CONCEPT = "concept"
    TECHNOLOGY = "technology"
    HISTORY = "history"
    THOUGHT_EXPERIMENT = "thought_experiment"