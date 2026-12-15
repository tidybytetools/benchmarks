"""Broken-JSON corpus with exact ground truth. Every case is hand-written here (no third-party text).
Truth rules: the value a careful human would recover. For truncated input the truth keeps every
complete key/value plus a partial string value (that is what the stream contained) and closes the rest.
Cases marked multi=True hold several documents; truth is the list of documents."""
import json, os
OUT = os.path.join(os.path.dirname(__file__), '..', 'corpus', 'json')
FENCE = '```'
C = []
def case(cid, cat, text, truth, multi=False):
    C.append({'id': cid, 'category': cat, 'input': text, 'truth': truth, 'multi': multi})

# 1 markdown code fences and chatter around the JSON
case('fence-json', 'fences', FENCE + 'json\n{"name": "Ada", "age": 36}\n' + FENCE, {'name': 'Ada', 'age': 36})
case('fence-plain', 'fences', FENCE + '\n[1, 2, 3]\n' + FENCE, [1, 2, 3])
case('chatter-before-after', 'fences', 'Sure! Here is the JSON you asked for:\n\n{"ok": true, "items": ["a", "b"]}\n\nLet me know if you need more.', {'ok': True, 'items': ['a', 'b']})
case('fence-with-chatter', 'fences', 'Result:\n' + FENCE + 'json\n{"id": 7, "tags": []}\n' + FENCE + '\nDone.', {'id': 7, 'tags': []})
# 2 comments
case('line-comments', 'comments', '{\n  // user id\n  "id": 12,\n  "name": "Lin" // display name\n}', {'id': 12, 'name': 'Lin'})
case('block-comment', 'comments', '{"a": 1, /* old field "b": 2, */ "c": 3}', {'a': 1, 'c': 3})
case('hash-comment', 'comments', '{\n  # config\n  "debug": false\n}', {'debug': False})
case('url-in-string-not-comment', 'comments', '{"url": "https://example.com/a//b", "n": 1,}', {'url': 'https://example.com/a//b', 'n': 1})
# 3 Pythonisms and JS-isms
case('python-literals', 'pythonisms', "{'a': None, 'b': True, 'c': False}", {'a': None, 'b': True, 'c': False})
case('single-quotes-apostrophe', 'pythonisms', "{'title': \"Kim's notes\", 'n': 2}", {'title': "Kim's notes", 'n': 2})
case('unquoted-keys', 'pythonisms', '{name: "Bo", count: 4, nested: {ok: true}}', {'name': 'Bo', 'count': 4, 'nested': {'ok': True}})
case('trailing-commas', 'pythonisms', '{"a": [1, 2, 3,], "b": {"c": 1,},}', {'a': [1, 2, 3], 'b': {'c': 1}})
case('missing-commas', 'pythonisms', '{"a": 1 "b": 2\n"c": [1 2 3]}', {'a': 1, 'b': 2, 'c': [1, 2, 3]})
case('python-tuple-ish', 'pythonisms', "{'pts': [1.5, -2, 3e2], 'none': None}", {'pts': [1.5, -2, 300.0], 'none': None})
# 4 type preservation ("123" stays a string, 123 stays a number)
case('types-string-vs-number', 'types', '{"zip": "02139", "id": "123", "n": 123, "f": 1.50, "s": "true",}', {'zip': '02139', 'id': '123', 'n': 123, 'f': 1.5, 's': 'true'})
case('types-big-int', 'types', '{"big": 12345678901234567890, "neg": -0, "e": 1E3,}', {'big': 12345678901234567890, 'neg': 0, 'e': 1000.0})
case('types-null-string', 'types', "{'a': 'None', 'b': None, 'c': 'null'}", {'a': 'None', 'b': None, 'c': 'null'})
case('types-numeric-strings-in-list', 'types', '["1", 1, "1.0", 1.0, "", null,]', ['1', 1, '1.0', 1.0, '', None])
# 5 escapes and inner quotes
case('inner-quotes-unescaped', 'quotes', '{"text": "He said "hi" to me", "n": 1}', {'text': 'He said "hi" to me', 'n': 1})
case('inner-quotes-end', 'quotes', '{"q": "the "best" tool"}', {'q': 'the "best" tool'})
case('valid-escapes-kept', 'quotes', r'{"path": "C:\\temp\\new", "q": "say \"x\"", "u": "caf\u00e9"}', {'path': 'C:\\temp\\new', 'q': 'say "x"', 'u': 'café'})
case('bad-backslash', 'quotes', r'{"re": "\d+\.\d+"}', {'re': '\\d+\\.\\d+'})
case('literal-newline-in-string', 'quotes', '{"poem": "line one\nline two"}', {'poem': 'line one\nline two'})
case('brackets-inside-string', 'quotes', '{"code": "if (a[0] == \'}\') { return; }", "ok": 1,}', {'code': "if (a[0] == '}') { return; }", 'ok': 1})
case('colon-comma-in-string', 'quotes', "{'s': 'a, b: c', 't': 'x'}", {'s': 'a, b: c', 't': 'x'})
# 6 truncation (LLM stream cut off)
case('trunc-mid-string', 'truncation', '{"title": "Monthly report", "summary": "Sales grew in the', {'title': 'Monthly report', 'summary': 'Sales grew in the'})
case('trunc-mid-array', 'truncation', '{"ids": [1, 2, 3', {'ids': [1, 2, 3]})
case('trunc-nested', 'truncation', '{"user": {"name": "Ana", "roles": ["admin", "dev"', {'user': {'name': 'Ana', 'roles': ['admin', 'dev']}})
case('trunc-after-comma', 'truncation', '[{"a": 1}, {"a": 2},', [{'a': 1}, {'a': 2}])
case('trunc-after-key', 'truncation', '{"a": 1, "b":', {'a': 1, 'b': None})
case('trunc-deep', 'truncation', '{"l1": {"l2": {"l3": {"l4": [true, false', {'l1': {'l2': {'l3': {'l4': [True, False]}}}})
case('trunc-string-with-escape', 'truncation', '{"msg": "path C:\\\\dir and \\"quote', {'msg': 'path C:\\dir and "quote'})
case('trunc-in-fence', 'truncation', FENCE + 'json\n{"rows": [{"x": 1}, {"x": 2', {'rows': [{'x': 1}, {'x': 2}]})
# 7 several documents
case('ndjson', 'multi', '{"a": 1}\n{"a": 2}\n{"a": 3}\n', [{'a': 1}, {'a': 2}, {'a': 3}], multi=True)
case('ndjson-one-broken', 'multi', '{"a": 1}\n{"a": 2,}\n{\'a\': 3}\n', [{'a': 1}, {'a': 2}, {'a': 3}], multi=True)
case('concatenated', 'multi', '{"a": 1}{"b": 2}', [{'a': 1}, {'b': 2}], multi=True)
case('concatenated-arrays', 'multi', '[1, 2][3]', [[1, 2], [3]], multi=True)
# 8 already valid (a tool must not change these)
case('valid-object', 'valid', '{"a": [1, {"b": null}], "c": "d"}', {'a': [1, {'b': None}], 'c': 'd'})
case('valid-unicode', 'valid', '{"emoji": "\u2705", "jp": "\u6771\u4eac"}', {'emoji': '\u2705', 'jp': '\u6771\u4eac'})
case('valid-string-with-braces', 'valid', '{"t": "{not: json}"}', {'t': '{not: json}'})

def big_case():
    # 2 MB valid-ish array with a trailing comma, for throughput
    rows = [{'id': i, 'name': f'user {i}', 'tags': ['a', 'b'], 'score': i * 0.5, 'active': i % 2 == 0} for i in range(20000)]
    text = json.dumps(rows)[:-1] + ',]'
    return {'id': 'big-trailing-comma', 'category': 'throughput', 'input': text, 'truth': rows, 'multi': False}

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    allc = C + [big_case()]
    json.dump(allc, open(os.path.join(OUT, 'cases.json'), 'w'), ensure_ascii=False)
    print(len(allc), 'json cases')
