"""Local, deterministic invoice JSON validation for agents. No network or database writes."""
import argparse
import json
from pathlib import Path
from pydantic import ValidationError
from .main import validate, normalize
from .models import Invoice


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('invoice', type=Path, help='Invoice JSON using the documented schema')
    parser.add_argument('--history', type=Path, help='Optional JSON array of previously recorded invoices')
    args = parser.parse_args()
    try:
        invoice = Invoice.model_validate_json(args.invoice.read_text(encoding='utf-8-sig'))
        issues = validate(invoice)
        duplicates = []
        if args.history:
            rows = json.loads(args.history.read_text(encoding='utf-8-sig'))
            if not isinstance(rows, list):
                raise ValueError('History must be a JSON array.')
            for index, row in enumerate(rows):
                previous = Invoice.model_validate(row)
                if (normalize(invoice.vendor), normalize(invoice.invoice_number)) == (normalize(previous.vendor), normalize(previous.invoice_number)):
                    duplicates.append(index)
        if duplicates:
            issues.append('Possible duplicate in supplied history (zero-based indexes): ' + ', '.join(map(str,duplicates)))
        print(json.dumps({'status':'needs_review' if issues else 'checks_passed', 'issues':issues,
                          'duplicate_indexes':duplicates, 'invoice':invoice.model_dump(mode='json'),
                          'notice':'Consistency checks only. No payment authorization or extraction accuracy guarantee.'}))
        return 1 if issues else 0
    except (ValidationError, ValueError, OSError) as exc:
        errors = [{'field':'.'.join(map(str,e['loc'])), 'message':e['msg']} for e in exc.errors(include_input=False,include_url=False)] if isinstance(exc,ValidationError) else [{'message':str(exc)}]
        print(json.dumps({'status':'invalid_input','errors':errors}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
