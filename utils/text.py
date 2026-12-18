import re


def escape_markdown(value):
    return re.sub(r"([\\`*_{}\[\]()#+\-.!|>])", r"\\\1", str(value))
