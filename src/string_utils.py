"""String helpers used as a CI/CD teaching example."""


def reverse(text):
    return text[::-1]


def is_palindrome(text):
    cleaned = "".join(ch.lower() for ch in text if ch.isalnum())
    return cleaned == cleaned[::-1]


def word_count(text):
    return len(text.split())
