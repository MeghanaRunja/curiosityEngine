"""A stand-in for the OpenAI client, for testing our own AI code."""
import json
from types import SimpleNamespace


class FakeOpenAI:
    """Mimics client.chat.completions.create(**kwargs).

    Queue what each call should do. A string is returned as the message text,
    None is an empty message, and an Exception is raised. Every call's keyword
    arguments are recorded in `calls`.
    """

    def __init__(self):
        self.calls = []
        self._outcomes = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def queue(self, outcome):
        self._outcomes.append(outcome)
        return self

    def queue_json(self, data):
        return self.queue(json.dumps(data))

    def _create(self, **kwargs):
        self.calls.append(kwargs)
        if not self._outcomes:
            raise AssertionError("FakeOpenAI was called with nothing queued")

        outcome = self._outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome

        message = SimpleNamespace(content=outcome)
        return SimpleNamespace(
            choices=[SimpleNamespace(message=message)],
            usage=SimpleNamespace(prompt_tokens=11, completion_tokens=22),
        )

    # Convenience for reading what we sent.
    def system_prompt(self, call=0):
        return self.calls[call]["messages"][0]["content"]

    def user_prompt(self, call=0):
        return self.calls[call]["messages"][1]["content"]
