import re

NUM_REGEX = re.compile(r'[-+]?\$?\d{1,3}(?:[.,\s]\d{3})*(?:[.,]\d+)?%?')

def extract_numbers_from_text(text: str):
    """Extrae números, porcentajes y montos desde texto visible."""
    found = NUM_REGEX.findall(text)
    return [f.strip() for f in found]
