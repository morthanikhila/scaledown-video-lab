
import json
from sd_client import classify, ScaleDownError

labels = [
    {
        'name': 'urgent',
        'rubric': 'Does this require immediate attention?'
    },
    {
        'name': 'routine',
        'rubric': 'Is this a nonurgent request?'
    },
]


def main():
    try:
        result = classify(
            'Our billing portal is down for all users.',
            labels
        )

    except ScaleDownError as exc:
        print(f'FAIL: {exc}')
        return 1

    print(json.dumps(
        {
            k: result[k]
            for k in ('top_label', 'scores')
        },
        indent=2
    ))

    print('PASS: Classify connection and response validation')

    if result['top_label'] != 'urgent':
        print('REVIEW: Unexpected label for synthetic input')

    return 0


if __name__ == '__main__':
    raise SystemExit(main())
