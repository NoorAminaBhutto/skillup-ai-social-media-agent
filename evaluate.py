import json
from pathlib import Path
from main import generate,score,brand
IDEAS=['Why students should learn practical Python skills','How small daily learning habits build confidence','Why responsible AI use matters for students','The value of building projects while learning to code','How teamwork helps students solve technical problems','Why data literacy is useful in everyday decisions','Ways beginners can make their first programming project','Why cybersecurity awareness matters for everyone','How technology can support more accessible learning','Why asking questions is an important part of learning']
def main():
 b=brand();results=[]
 for i,idea in enumerate(IDEAS,1):
  print(f'[{i}/10] {idea}')
  try:
   d=generate(idea);checks=score(d,b);passed=all(checks[k] for k in ['x_under_280','linkedin_present','instagram_present','banned_words_absent','call_to_action_present']);results.append({'idea':idea,'passed':passed,'checks':checks,'drafts':d.model_dump()})
  except Exception as e:results.append({'idea':idea,'passed':False,'error':str(e)})
 count=sum(r['passed'] for r in results);rate=count/10*100;out=Path(__file__).resolve().parent/'outputs'/'evaluation_results.json';out.write_text(json.dumps({'total':10,'passed':count,'pass_rate_percent':rate,'results':results},ensure_ascii=False,indent=2),encoding='utf-8');print(f'PASS RATE: {count}/10 = {rate:.1f}%');print(f'Results: {out}')
if __name__=='__main__':main()
