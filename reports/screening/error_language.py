"""Locked text rule written on the 2025 examples. For document review only."""
import re

POS = re.compile(r'\b(?:errors?|faults?|faulted|faulting|alarm(?:ed|s)?|warning(?:s)?|errorcodes?|alerts?)\b',re.I)
NEG = re.compile(r'\b(?:no|without|never|none|denied|negative for|not (?:show|find|see|observe|report|experience|encounter|display|have|receive|generate|identify|indicate|notice)\w*)\b',re.I)
POST = re.compile(r'\b(?:did not (?:occur|appear|happen|show)|(?:were|was|are|is) not (?:reported|observed|displayed|found|seen|generated|present))\b',re.I)

def classify(text):
    labels=set()
    for sentence in re.split(r'[.!?;\n]|\b(?:but|however)\b',text,flags=re.I):
        for hit in POS.finditer(sentence):
            prior=sentence[max(0,hit.start()-58):hit.start()]
            after=sentence[hit.end():hit.end()+64]
            label='negative' if NEG.search(prior) or POST.search(after) else 'positive'
            labels.add(label)
    if 'positive' in labels: return 'positive'
    if 'negative' in labels: return 'negative'
    return 'unknown'
