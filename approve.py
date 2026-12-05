import argparse,csv
from pathlib import Path
QUEUE=Path(__file__).resolve().parent/'outputs'/'approval_queue.csv'
def main():
 p=argparse.ArgumentParser();p.add_argument('request_id');p.add_argument('decision',choices=['APPROVED','REJECTED']);a=p.parse_args()
 if not QUEUE.exists():raise SystemExit('Run main.py first; approval queue not found.')
 with QUEUE.open(newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f));fields=list(rows[0]) if rows else []
 found=False
 for row in rows:
  if row['request_id']==a.request_id:row['status']=a.decision;found=True
 if not found:raise SystemExit('Request ID not found.')
 with QUEUE.open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
 print(f"{a.request_id}: {a.decision} recorded. No automatic publishing is configured.")
if __name__=='__main__':main()
