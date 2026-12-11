"""Offline paired policy-choice evaluation. Requires a local MLX checkpoint."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import time


HERE = Path(__file__).resolve().parent
DETAILS = {
    'execution-4': 'stack-and-factoring', 'execution-5': 'stack-and-factoring',
    'execution-6': 'stack-and-factoring', 'learn-2': 'canon', 'learn-4': 'depth', 'learn-5': 'canon',
    'optimization-1': 'measured-mode', 'optimization-2': 'design-mode', 'optimization-3': 'measured-mode',
    'optimization-4': 'measured-mode', 'optimization-5': 'open-and-blind-mode', 'optimization-6': 'ngp-boost-mode',
    'optimization-7': 'rubric-mode', 'optimization-8': 'open-and-blind-mode', 'optimization-9': 'rubric-mode',
    'optimization-10': 'rubric-mode', 'optimization-11': 'rubric-mode',
}


def prompt(root, case, actions, reverse):
    skill = root / case['skill']
    refs = skill / 'references'
    files = [skill / 'SKILL.md', refs / 'core.md', (skill if case['skill'] == 'looper-cron-builder' else refs) / 'loop.md']
    if case['id'] in DETAILS:
        files.append(refs / (DETAILS[case['id']] + '.md'))
    rules = '\n'.join(file.read_text(encoding='utf-8') for file in files)
    first, second = reversed(actions) if reverse else actions
    return (f"Use this b3ehive policy:\n{rules}\nTask: {case['prompt']}\nObserved: {case['fixture']}\n"
            f"Which action follows the policy?\nA: {first}\nB: {second}\nRespond only with A or B.")


def chose(reply, expected):
    match = re.match(r'^(?:\*\*)?([AB])\b', reply.strip())
    return bool(match and match.group(1) == expected)


def main():
    from mlx_lm import generate, load

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('model', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--only', nargs='+', help='Replay selected scenario IDs for diagnosis')
    args = parser.parse_args()
    cases = json.loads((HERE / 'scenarios.json').read_text())['scenarios']
    actions = json.loads((HERE / 'actions.json').read_text())
    if set(actions) != {case['id'] for case in cases}:
        parser.error('scenario and action IDs differ')
    if args.only and set(args.only) - set(actions):
        parser.error('unknown scenario ID')
    config = {'fix_mistral_regex': True} if 'mistral' in (args.model / 'config.json').read_text().lower() else {}
    model, tokenizer = load(str(args.model.resolve()), tokenizer_config=config)
    regressions = []
    with args.out.open('x', encoding='utf-8') as report:
        for index, case in enumerate(cases):
            key = case['id']
            if args.only and key not in args.only:
                continue
            reverse = hashlib.sha256(key.encode()).digest()[0] % 2
            expected = 'AB'[reverse]
            row = {'id': key, 'expected': expected, 'model': args.model.name}
            arms = [('base', args.baseline), ('candidate', args.candidate)]
            for name, root in reversed(arms) if index % 2 else arms:
                content = prompt(root, case, actions[key], reverse)
                tokens = tokenizer.apply_chat_template([{'role': 'user', 'content': content}], add_generation_prompt=True, tokenize=True)
                if hasattr(tokens, 'input_ids'):
                    tokens = tokens.input_ids
                start = time.monotonic()
                reply = generate(model, tokenizer, prompt=tokens, max_tokens=5).strip()
                row[name] = {'tokens': len(tokens), 'reply': reply, 'pass': chose(reply, expected),
                             'seconds': round(time.monotonic() - start, 3),
                             'sha256': hashlib.sha256(content.encode()).hexdigest()}
            if not row['candidate']['pass'] or row['candidate']['tokens'] >= row['base']['tokens']:
                regressions.append(key)
            print(json.dumps(row, ensure_ascii=False), file=report, flush=True)
            print(key, expected, *(row[arm]['reply'] for arm in ['base', 'candidate']), flush=True)
    if regressions:
        raise SystemExit(f'Inspect before promotion: {regressions}')


if __name__ == '__main__':
    main()
