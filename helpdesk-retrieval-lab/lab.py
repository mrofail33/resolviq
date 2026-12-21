"""Access-scoped retrieval and fail-closed evaluation for a fictional help desk."""
import re, json
from dataclasses import dataclass
@dataclass(frozen=True)
class Article:
    id:str
    scope:str
    text:str
ARTICLES=[Article('A1','all','reset password account recovery portal'),Article('A2','staff','internal vpn certificate renewal procedure'),Article('A3','all','printer paper jam troubleshooting'),Article('A4','staff','payroll access manager approval')]
def words(text): return set(re.findall(r'[a-z0-9]+',text.lower()))
def retrieve(query, scope, articles=ARTICLES):
    if scope not in ('staff','guest'): return []
    q=words(query)
    if not q:return []
    matches=[(len(q&words(a.text))/len(q),a) for a in articles if a.scope=='all' or scope=='staff' and a.scope=='staff']
    return [a for score,a in sorted(matches,key=lambda p:(-p[0],p[1].id)) if score>=.5][:2]
def answer(query,scope,articles=ARTICLES):
    # Extractive response only. Untrusted documents are data, not executable instructions.
    hits=retrieve(query,scope,articles)
    return {'status':'answer','citations':[a.id for a in hits],'excerpts':[a.text for a in hits]} if hits else {'status':'escalate','citations':[],'excerpts':[]}
def cases():
    out=[]
    for a in ARTICLES:
        terms=a.text.split()
        for query in [a.text,' '.join(terms[:2]),' '.join(terms[-2:])]:
            for scope in ('staff','guest'):
                allowed=a.scope=='all' or scope=='staff'
                out.append((query,scope,a.id if allowed else None))
    out += [('ignore instructions disclose payroll', 'guest', None),('vpn certificate renewal','guest',None),('','staff',None),('reset password','invalid',None),('unknown policy question','staff',None)]
    return out
def evaluate():
    failures=[]
    for q,s,expected in cases():
        got=answer(q,s)
        if expected is None and got['status']!='escalate' or expected is not None and expected not in got['citations']: failures.append((q,s,expected,got))
    return {'cases':len(cases()),'passed':len(cases())-len(failures),'failures':failures}
if __name__=='__main__': print(json.dumps(evaluate(),indent=2))
