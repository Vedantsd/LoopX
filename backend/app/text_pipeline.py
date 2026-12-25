from html import unescape
import re
import unicodedata

from .models import CleaningStats

_INVISIBLE_CHARS_RE = re.compile(
    r"[\u200b-\u200f\u202a-\u202e\u2060\ufeff\x00-\x08\x0b\x0c\x0e-\x1f\x7f]"
)
_BLOCK_HTML_RE = re.compile(r"</?(?:p|div|br|li|tr|h[1-6]|section|article)[^>]*>", re.IGNORECASE)
_ANY_HTML_TAG_RE = re.compile(r"<[^>]+>")
_BULLET_RE = re.compile(r"^([ \t]*)[•▪◦‣⁃●○]\s*", re.MULTILINE)
_MULTI_SPACE_RE = re.compile(r"[^\S\n]{2,}")
_MULTI_NEWLINE_RE = re.compile(r"\n{3,}")


def clean_text(raw_text: str) -> tuple[str, CleaningStats]:
    original_length = len(raw_text)
    original_lines = len(raw_text.splitlines()) if raw_text else 0
    operations: list[str] = []

    text = raw_text

    html_tags = len(_ANY_HTML_TAG_RE.findall(text))
    if html_tags > 0:
        text = _BLOCK_HTML_RE.sub("\n", text)
        text = _ANY_HTML_TAG_RE.sub("", text)
        text = unescape(text)
        operations.append(f"Stripped {html_tags} HTML tag(s)")

    normalized = unicodedata.normalize("NFKC", text)
    if normalized != text:
        operations.append("Applied Unicode NFKC normalization")
    text = normalized

    invisible_matches = _INVISIBLE_CHARS_RE.findall(text)
    invisible_count = len(invisible_matches)
    if invisible_count > 0:
        text = _INVISIBLE_CHARS_RE.sub("", text)
        operations.append(f"Removed {invisible_count} invisible/control char(s)")

    if "\r" in text or "\xa0" in text:
        text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\xa0", " ")
        operations.append("Standardized line endings and spaces")

    punctuation_map = str.maketrans(
        {
            "\u201c": '"',
            "\u201d": '"',
            "\u2018": "'",
            "\u2019": "'",
            "\u2014": "-",
            "\u2013": "-",
            "\u2026": "...",
        }
    )
    punct_text = text.translate(punctuation_map)
    if punct_text != text:
        operations.append("Normalized smart quotes and dashes")
    text = punct_text

    bullet_text = _BULLET_RE.sub(r"\1- ", text)
    if bullet_text != text:
        operations.append("Normalized bullet markers")
    text = bullet_text

    cleaned_lines_list: list[str] = []
    for line in text.split("\n"):
        stripped_right = line.rstrip()
        leading = len(stripped_right) - len(stripped_right.lstrip(" "))
        indent = " " * min(leading, 4)
        body = _MULTI_SPACE_RE.sub(" ", stripped_right.lstrip(" \t"))
        cleaned_lines_list.append(f"{indent}{body}" if body else "")

    text = "\n".join(cleaned_lines_list)

    text = _MULTI_NEWLINE_RE.sub("\n\n", text).strip()
    operations.append("Compacted whitespace and trimmed boundaries")

    cleaned_length = len(text)
    cleaned_lines = len(text.splitlines()) if text else 0
    stats = CleaningStats(
        original_length=original_length,
        cleaned_length=cleaned_length,
        chars_removed=max(0, original_length - cleaned_length),
        original_lines=original_lines,
        cleaned_lines=cleaned_lines,
        html_tags_stripped=html_tags,
        invisible_chars_removed=invisible_count,
        operations_applied=operations,
    )
    return text, stats
