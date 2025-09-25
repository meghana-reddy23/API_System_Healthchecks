import pytest
from  helpers import regex_search, word_count, merge_right_wins, filter_endpoints


@pytest.mark.parametrize("pattern,text,is_found",[
    (r"Hi.*meghana","Hi I am Meghana",True),
    (r"^hello$", "Hello\n", True),
    (r"^hello$", "hello", True),
    (r"[", "bad regex", False)])
def test_regex_search(pattern, text, is_found):
    assert regex_search(pattern,text) == is_found


@pytest.mark.parametrize("text,expected",[
    ('Hi meghana. @Meghana is smart$ and #meghana is good', {'hi': 1, 'meghana': 3, 'is': 2, 'smart': 1, 'and': 1, 'good': 1}),
    ("One two two THREE", {"one": 1, "two": 2, "three": 1}),
    ("", {}),
    ("...,?!", {}),
    ("AA aa Aa aA", {"aa": 4})])
def test_word_count(text, expected):
    assert word_count(text) == expected

@pytest.mark.parametrize("left,right,expected",[
        # right overwrites status
        ({"status": "OLD", "owner": "qa"}, {"status": "NEW"}, {"status": "NEW", "owner": "qa"}),

        # right adds a new field
        ({"status": "OLD"}, {"priority": "HIGH"}, {"status": "OLD", "priority": "HIGH"}),

        # right is empty → left untouched
        ({"status": "OLD"}, {}, {"status": "OLD"}),

        # both empty
        ({}, {}, {})])
def test_merge_right_wins(left, right,expected):
    assert merge_right_wins(left,right) == expected


@pytest.mark.parametrize("substring,expected",
                         [("posts",[
                             "https://jsonplaceholder.typicode.com/posts/1",
                             "https://jsonplaceholder.typicode.com/posts/2"]),
                          ("comments",["https://jsonplaceholder.typicode.com/comments/1"]),
                          ("absent",[])])
def test_filter_endpoints(urls,substring,expected):
    assert filter_endpoints(urls,substring) == expected


