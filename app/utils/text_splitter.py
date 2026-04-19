import re

def split_document(document):
    sentences = re.split(r'[.?!]', document)

    return [
        s.strip()
        for s in sentences
        if len(s.strip()) > 20
    ]