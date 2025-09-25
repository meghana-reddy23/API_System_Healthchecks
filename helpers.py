import re
from typing import Dict,List

def regex_search(pattern: str, text: str) -> bool:
    #Safely checks whether a regular expression appears anywhere inside text.
    # Returns True if found, False otherwise.
    try:
        return re.search(pattern,text,flags=re.DOTALL | re.IGNORECASE) is not None
    except re.error:
        return False

def word_count(text: str) -> Dict[str, int]:
    #Counts how many times each word appears in given i/p string text.
    counts: Dict[str, int] = {}
    buf=[]
    for ch in text:
        if ch.isalnum() or ch.isspace():
            buf.append(ch.lower())
        else:
            buf.append(" ")
    for word in "".join(buf).split():
        counts[word] = counts.get(word,0)+1
    return counts

def merge_right_wins(a: Dict[str,str],b:Dict[str,str])-> Dict[str, str]:
    #Merges two dictionaries (shallow). If the same key appears in both,
    # the right dict (b) overwrites.
    out: Dict[str, str] = {}
    for k in a:
        out[k] = a[k]
    for k in b:
        out[k] = b[k]
    return out

def filter_endpoints(endpoints: List[str], substring: str) -> List[str]:
    #Return only endpoints containing substring (case-insensitive).
    filtered_string = substring.lower()
    return [u for u in endpoints if filtered_string in u.lower()]
    #include URL u if filter substring is found inside u.lower()
