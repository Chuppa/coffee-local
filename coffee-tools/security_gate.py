"""Retain all CodeQL findings; block HIGH/CRITICAL before automatic publication."""
import json
from pathlib import Path


def blocking(report):
    if not isinstance(report.get('runs'), list) or not report['runs']:
        raise ValueError('Missing CodeQL analysis runs; refusing release')
    count = 0
    for run in report.get('runs', []):
        # CodeQL can define rule metadata in an extension instead of the driver.
        tool = run['tool']
        scores = {}
        for component in [tool['driver'], *tool.get('extensions', [])]:
            for rule in component.get('rules', []):
                score = rule.get('properties', {}).get('security-severity')
                if score is not None:
                    scores[rule['id']] = max(scores.get(rule['id'], 0), float(score))
        for result in run.get('results', []):
            rule_id = result.get('ruleId') or result.get('rule', {}).get('id')
            if scores.get(rule_id, 0) >= 7:
                count += 1
    return count


if __name__ == '__main__':
    reports = list(Path('work/codeql').glob('*.sarif'))
    if not reports:
        raise SystemExit('CodeQL produced no reports; refusing release')
    total = sum(blocking(json.loads(path.read_text())) for path in reports)
    print(f'CodeQL security gate: {total} HIGH/CRITICAL findings; all reports retained')
    raise SystemExit(1 if total else 0)
