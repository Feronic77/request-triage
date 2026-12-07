import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re

DATA = Path(__file__).with_name('examples.json')


def words(text):
    return re.findall(r'[a-z0-9]+', text.lower())


class Classifier:
    def __init__(self, examples):
        self.counts = {}
        self.documents = Counter()
        for category, text in examples:
            self.counts.setdefault(category, Counter()).update(words(text))
            self.documents[category] += 1
        self.vocabulary = set().union(*(counter.keys() for counter in self.counts.values()))

    def predict(self, text):
        tokens = [word for word in words(text) if word in self.vocabulary]
        if not tokens:
            return 'review'
        scores = {}
        for category, counter in self.counts.items():
            denominator = counter.total() + len(self.vocabulary)
            scores[category] = math.log(self.documents[category] / self.documents.total())
            scores[category] += sum(math.log((counter[word] + 1) / denominator)
                                    for word in tokens)
        first, second, *_ = sorted(scores, key=scores.get, reverse=True)
        return first if scores[first] - scores[second] >= 0.65 else 'review'


def evaluate(model, examples):
    results = []
    for expected, text in examples:
        results.append({'request': text, 'expected': expected, 'predicted': model.predict(text)})
    return {'correct': sum(row['expected'] == row['predicted'] for row in results),
            'total': len(results), 'results': results}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Route synthetic campus help-desk tickets')
    parser.add_argument('message', nargs='?')
    parser.add_argument('--evaluate', action='store_true')
    args = parser.parse_args()
    data = json.loads(DATA.read_text(encoding='utf-8'))
    model = Classifier(data['train'])
    if args.evaluate:
        print(json.dumps(evaluate(model, data['holdout']), indent=2))
    elif args.message:
        print(model.predict(args.message))
    else:
        parser.error('Give a message or use --evaluate.')
