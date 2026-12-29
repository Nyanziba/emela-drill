#!/usr/bin/env python3
"""Runs every lesson, and every lesson with the changes of its exercises, with the `emela` on the PATH.

The right answers are written in this file, not read from the text of the lessons. Change both together.
"""

import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

LESSONS = Path(__file__).resolve().parent.parent / 'lessons'

# What each lesson prints. The time in lesson 2 is replaced by 時刻.
PRINTS = {
    'lesson1_handler': 'こんにちは、Emelaさん\nよっ、Emela\n',
    'lesson2_uses': '答えは 3\n(時刻) 答えは 3\n',
    'lesson3_init': '日誌 を開く\n  [日誌] 一行目\n  [日誌] 二行目\n日誌 を閉じる\n',
    'lesson4_outer': 'A: 100 円\nB: 99 円\nC: 90 円\n',
    'lesson5_suspend': (
        'Quick\n  A1: 42\n  A2: 42\n  A3: 42\n  B1: 42\n  B2: 42\n  B3: 42\n'
        'Slow\n  A1: 42\n  B1: 42\n  A2: 42\n  B2: 42\n  A3: 42\n  B3: 42\n'
    ),
    'lesson6_state': '[11, 12, 13] 最後の値は 13\nhello が書いた行: ["こんにちは", "さようなら"]\n',
    'lesson7_label': '100 個を直接解く\n5 個を直接解く\n2500 個を 10 個ずつまとめて解く\n',
    'lesson8_where': '[呼んだ所] こんにちは\n',
    'lesson9_plan': '下調べ: 重みの合計は 4.0\n17.5\n3.0\n',
}

MEAN = 'weights.zip(values).fold(0.0, |sum, (w, x)| sum + w * x) / total'
SAY_INSIDE = 'with Titled(title: "呼んだ所") { say("こんにちは") }'

# The exercises: the lesson, the number, the changes, and what comes out. That is either what the
# program prints, or the codes of all errors. The words after them are in the messages.
TRIES = [
    ('lesson1_handler', '1', [('fn hello() {', 'fn hello() uses {} {')],
     ['E4301', 'E4301'], ['`Greeter`', '`Console`']),
    ('lesson1_handler', '2', [
        ('# だれが', 'handler Shout: Greeter {\n  fn greet(name) { "おーい、#{name}" }\n}\n\n# だれが'),
        ('    with Casual { hello() }\n', '    with Casual { hello() }\n    with Shout { hello() }\n'),
    ], 'こんにちは、Emelaさん\nよっ、Emela\nおーい、Emela\n', []),
    ('lesson1_handler', '3', [('with Polite { hello() }', 'hello()')], ['E4301'], ['`Greeter`']),
    ('lesson2_uses', '1', [
        ('fn add(a: Int, b: Int) { a + b }', 'fn add(a: Int, b: Int) -> Int uses {} {\n  a + b\n}'),
    ], PRINTS['lesson2_uses'], []),
    ('lesson2_uses', '2', [
        ('fn add(a: Int, b: Int) { a + b }',
         'fn add(a: Int, b: Int) -> Int uses {} {\n  report(a)\n  a + b\n}'),
    ], ['E4301'], ['`Console`']),
    ('lesson2_uses', '答え stamped', [('fn stamped() {', 'fn stamped() uses {} {')],
     ['E4301', 'E4301'], ['`Console`', '`Clock`']),
    ('lesson2_uses', '答え quiet', [('fn quiet() {', 'fn quiet() uses {} {')],
     PRINTS['lesson2_uses'], []),
    ('lesson3_init', '1', [('log.write("二行目")', 'panic("止まれ")')],
     '日誌 を開く\n  [日誌] 一行目\n日誌 を閉じる\n', ['defect: 止まれ']),
    ('lesson3_init', '2', [
        ('with Process() {\n    with Titled(title: "日誌") {', 'with Titled(title: "日誌") {\n    with Process() {'),
    ], ['E4301'], ['`Console`']),
    ('lesson3_init', '2 並べた形', [
        ('with Process() {\n    with Titled(title: "日誌") {', 'with Titled(title: "日誌"), Process() {\n    {'),
    ], PRINTS['lesson3_init'], []),
    ('lesson3_init', '3', [
        ('  init(title: String) {\n    console <- Console\n    console.print_line("#{title} を開く")\n'
         '    Self(title:)\n  }\n', ''),
    ], ['E4006', 'E4104'], []),
    ('lesson4_outer', '1', [('with Process(), Base {', 'with Process() {')], ['E4301'], ['`Shop`']),
    ('lesson5_suspend', '1', [('    clock.sleep(10)\n', '')],
     'Quick\n  A1: 42\n  A2: 42\n  A3: 42\n  B1: 42\n  B2: 42\n  B3: 42\n'
     'Slow\n  A1: 42\n  A2: 42\n  A3: 42\n  B1: 42\n  B2: 42\n  B3: 42\n', []),
    ('lesson5_suspend', '2', [('Task.both(|| work("A"), || work("B"))', 'Task.both(work("A"), work("B"))')],
     ['E3001', 'E3001'], ['found `()`']),
    ('lesson5_suspend', '3', [('suspend fn read(resume) { resume(42) }', 'fn read() { 42 }')],
     ['E4004'], []),
    ('lesson6_state', '1', [('State.run(10,', 'State.run(0,')],
     '[1, 2, 3] 最後の値は 3\nhello が書いた行: ["こんにちは", "さようなら"]\n', []),
    ('lesson6_state', '2', [
        ('    console.print_line("hello が書いた行: #{lines}")\n',
         '    console.print_line("hello が書いた行: #{lines}")\n    hello()\n'),
    ], PRINTS['lesson6_state'] + 'こんにちは\nさようなら\n', []),
    ('lesson6_state', '3', [('fn three() -> List[Int] {', 'fn three() -> List[Int] uses { Counter } {')],
     PRINTS['lesson6_state'], []),
    ('lesson7_label', '1', [(', MapSolver by Coarse(group: 10) {', ' {')], ['E4301'], ['`MapSolver`']),
    ('lesson7_label', '2', [('with Usual() {', 'with Usual(), Coarse(group: 3) {')],
     '100 個を 3 個ずつまとめて解く\n5 個を直接解く\n2500 個を 10 個ずつまとめて解く\n', []),
    ('lesson7_label', '3', [('  Process()\n  Direct\n}', '  Process()\n  Direct\n  Coarse(group: 3)\n}')],
     ['E4102'], []),
    ('lesson8_where', '1', [(SAY_INSIDE, 'say("こんにちは")')], ['E4301'], ['`Log`']),
    ('lesson8_where', '2', [('say = with', 'say: fn(String) -> () uses {} = with')],
     ['E4301'], ['uses {}', 'uses { Log }']),
    ('lesson9_plan', '1', [
        (f'|values| {MEAN}', f'|values| {{\n      console.print_line("計算")\n      {MEAN}\n    }}'),
    ], ['E4301'], ['uses {}', 'uses { Console }']),
    ('lesson9_plan', '2', [
        ('fn main() {',
         'handler Plain: Average {\n  fn plan(weights) {\n    count = Float.from_int(weights.length())\n'
         '    |values| values.fold(0.0, |sum, x| sum + x) / count\n  }\n}\n\nfn main() {'),
        ('mean = with Weighted {', 'mean = with Plain {'),
    ], '15.0\n2.0\n', []),
]


def run(program, folder):
    """The lines that a program prints, and the messages of the compiler or of the runtime."""
    file = Path(folder) / 'lesson.emel'
    file.write_text(program, encoding='utf-8')
    done = subprocess.run(['emela', 'run', file, '--out-dir', Path(folder) / 'out'],
                          capture_output=True, text=True, encoding='utf-8', timeout=60)
    return re.sub(r'\(\d{13}\)', '(時刻)', done.stdout), done.stderr


def problem(lesson, changes, expected, words):
    """What is wrong, or None."""
    program = (LESSONS / f'{lesson}.emel').read_text(encoding='utf-8')
    for old, new in changes:
        # The exercises quote the code that they change, so only what stands above them is looked at.
        count = program.partition('# やってみよう')[0].count(old)
        if count != 1:
            return f'{old!r} is in the code {count} times'
        program = program.replace(old, new, 1)
    with tempfile.TemporaryDirectory() as folder:
        printed, messages = run(program, folder)
    if isinstance(expected, list):
        codes = sorted(re.findall(r'^error\[(\w+)\]', messages, re.M))
        right = codes == expected
    else:
        # The words name the defects that have to come out. There may be no other message.
        stops = re.findall(r'^(?:error|warning|defect|interrupted)\b', messages, re.M)
        right = printed == expected and len(stops) == len(words)
    if right and all(word in messages for word in words):
        return None
    return f'expected {expected!r} with {words}\n--- printed\n{printed}--- messages\n{messages}'


def main():
    files = {f.stem for f in LESSONS.glob('*.emel')}
    if files != set(PRINTS):
        sys.exit(f'lessons without a check, or checks without a lesson: {files ^ set(PRINTS)}')
    cases = [(lesson, '', [], text, []) for lesson, text in PRINTS.items()] + TRIES
    with ThreadPoolExecutor(4) as pool:
        problems = list(pool.map(lambda c: problem(c[0], *c[2:]), cases))
    for (lesson, number, *_), wrong in zip(cases, problems):
        print('ok  ' if wrong is None else 'FAIL', lesson, number)
        if wrong:
            print(wrong)
    sys.exit(any(problems))


if __name__ == '__main__':
    main()
