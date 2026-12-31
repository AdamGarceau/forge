"""Score a local snapshot. No network, no gate writes, no authority to sell."""
import argparse
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

def count_buyers(orders, start, end, price, currency, offer):
    """Count unique independent buyers with a real paid order in [start, end)."""
    for t in (start, end):
        if not isinstance(t, datetime) or t.utcoffset() != timedelta(0):
            raise ValueError("start and end must be timezone-aware UTC datetimes")
    if start >= end or type(price) is not int or price <= 0:
        raise ValueError("need start before end and a positive integer price")
    seen, buyers = {}, set()
    for i, row in enumerate(orders):
        if not isinstance(row, dict):
            raise ValueError(f"row {i}: not a dictionary")
        oid = row.get("order_id")
        if isinstance(oid, str) and oid.strip():
            if seen.setdefault(oid.strip(), json.dumps(row, sort_keys=True)) != json.dumps(row, sort_keys=True):
                raise ValueError(f"row {i}: conflicting snapshots for order {oid!r}")
        if row.get("offer_id") != offer or row.get("status") != "paid":
            continue
        for key, kind in (("amount_minor", int), ("currency", str), ("source", str),
                          ("independent", bool), ("test", bool)):
            if type(row.get(key)) is not kind:
                raise ValueError(f"row {i}: missing or malformed {key}")
        if not row["source"].strip():
            raise ValueError(f"row {i}: missing receipt reference")
        if (row["amount_minor"] != price or row["currency"] != currency or row["test"]
                or not row["independent"]):
            continue
        for key in ("order_id", "buyer_id", "paid_at"):
            if not isinstance(row.get(key), str) or not row[key].strip():
                raise ValueError(f"row {i}: missing or malformed {key}")
        paid = timestamp(row["paid_at"])  # raises ValueError if malformed
        if paid.utcoffset() is None:
            raise ValueError(f"row {i}: paid_at has no timezone")
        if start <= paid < end:
            buyers.add(row["buyer_id"].strip())
    return len(buyers)

def timestamp(value):
    t = datetime.fromisoformat(value.replace('Z','+00:00'))
    if t.utcoffset() is None:
        raise ValueError('timezone required')
    return t.astimezone(timezone.utc)

def populated(row, key):
    return isinstance(row.get(key), str) and bool(row[key].strip())

def score(data, now=None):
    now = now or datetime.now(timezone.utc)
    if not isinstance(data,dict):
        raise ValueError('expected an object')
    if data.get('live') is not True:
        return {'status':'UNRUN','buyers':None}
    for key in ['offer_id','currency','first_offer_at','offer_evidence','as_of','ledger_evidence']:
        if not populated(data,key):
            raise ValueError('missing '+key)
    if not re.fullmatch('[A-Z]{3}',data['currency']):
        raise ValueError('currency must be a three-letter uppercase code')
    if not isinstance(data.get('orders'),list):
        raise ValueError('orders must be an array')
    start=timestamp(data['first_offer_at'])
    cutoff=start+timedelta(hours=48)
    observed=timestamp(data['as_of'])
    if not start <= observed <= now:
        raise ValueError('invalid observation time')
    if data.get('checkout_verified') is not True or data.get('ledger_complete') is not True:
        return {'status':'INCONCLUSIVE','buyers':None}
    for row in data['orders']:
        if not isinstance(row,dict) or not all(populated(row,k) for k in ('order_id','offer_id','status')):
            raise ValueError('missing snapshot identity or status')
        if row['status'] not in {'paid','refunded','partially_refunded','canceled','disputed','pending','failed','void','chargeback'}:
            raise ValueError('normalize payment status before scoring')
        if row['status']=='paid' and timestamp(row['paid_at'])>observed:
            raise ValueError('order dated after observation')
    count=count_buyers(data['orders'],start,cutoff,data['price_minor'],data['currency'],data['offer_id'])
    verdict='IN_PROGRESS' if observed<cutoff else ('REVIEW_FOR_FORGE' if count>=3 else 'RETEST' if count else 'STOP_OFFER')
    return dict(status=verdict,buyers=count,deadline=cutoff.isoformat(),build_authorized=False)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot',type=Path)
    parser.add_argument('--init',action='store_true',help='create an unrun file, never overwrite')
    args=parser.parse_args()
    try:
        if args.init:
            with args.snapshot.open('x',encoding='utf8') as out:
                json.dump(dict(live=False,offer_id='',price_minor=None,currency='',first_offer_at=None,
                    offer_evidence='',checkout_verified=False,as_of=None,ledger_evidence='',
                    ledger_complete=False,orders=[]),out,indent=2)
        print(json.dumps(score(json.loads(args.snapshot.read_text(encoding='utf8')))))
    except (ValueError,TypeError,AttributeError,KeyError,OSError,OverflowError) as exc:
        parser.error('cannot score snapshot: '+str(exc))

if __name__=='__main__':
    main()
