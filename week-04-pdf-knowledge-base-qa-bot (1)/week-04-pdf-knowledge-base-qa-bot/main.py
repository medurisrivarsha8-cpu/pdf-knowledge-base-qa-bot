from pathlib import Path
import csv,json,re,math
from collections import Counter
ROOT=Path(__file__).parent; DOCS=ROOT/"documents"; OUT=ROOT/"outputs"; OUT.mkdir(exist_ok=True)
def words(s): return re.findall(r"\b[\w'-]+\b",s)
def chunk_text(text,window=40,overlap=10):
 if window<=0 or overlap<0 or overlap>=window: raise ValueError("Require window > 0 and 0 <= overlap < window")
 t=words(text); step=window-overlap; result=[]
 for start in range(0,len(t),step):
  part=t[start:start+window]
  if not part: break
  result.append({"start_offset":start,"end_offset":start+len(part),"text":" ".join(part)})
  if start+window>=len(t): break
 return result
def vector(text,vocab):
 c=Counter(x.lower() for x in words(text)); return [float(c.get(x,0)) for x in vocab]
def cosine(a,b):
 dot=sum(x*y for x,y in zip(a,b)); na=math.sqrt(sum(x*x for x in a)); nb=math.sqrt(sum(y*y for y in b))
 return dot/(na*nb) if na and nb else 0.0
def load():
 return [{"filename":p.name,"text":p.read_text(encoding="utf-8")} for p in sorted(DOCS.glob("*.txt"))]
def build_records():
 out=[]
 for d in load():
  m=re.search(r"Source:\s*([A-Z0-9-]+)",d["text"]); sid=m.group(1) if m else d["filename"]
  for page,ch in enumerate(chunk_text(d["text"]),1):
   out.append({"chunk_id":f"{sid}-C{page:02d}","source_id":sid,"filename":d["filename"],"page":page,"start_offset":ch["start_offset"],"text":ch["text"]})
 (OUT/"vector_records.json").write_text(json.dumps(out,indent=2),encoding="utf-8"); return out
def retrieve(q,records,k=3):
 vocab=sorted({x.lower() for s in [q]+[r["text"] for r in records] for x in words(s)})
 qv=vector(q,vocab); ranked=[]
 for r in records: ranked.append((cosine(qv,vector(r["text"],vocab)),r))
 return sorted(ranked,key=lambda z:z[0],reverse=True)[:k]
def answer(q,records):
 hits=[r for score,r in retrieve(q,records) if score>0]
 if not hits: return "No relevant information found.",[]
 return "Grounded answer from retrieved fictional documents: "+" ".join(r["text"] for r in hits[:2]),hits[:2]
def evaluate(records):
 tests=[("T01","How many books can students borrow?","LIB-001"),("T02","How many minutes before the exam should students arrive?","EXM-002"),("T03","How early should planned leave be requested?","LVE-003"),("T04","What is the leave process in the handbook?","HDB-004"),("T05","",""),("T06","What is the library borrowing period?","LIB-001"),("T07","How do I request planned leave?","LVE-003"),("T08","Tell me about ocean planets","")]
 rows=[]
 for tid,q,expected in tests:
  if not q: actual="EMPTY_QUERY"; status="PASS"
  else:
   hits=retrieve(q,records,3); actual=hits[0][1]["source_id"] if hits and hits[0][0]>.05 else "NONE"
   status=("PASS" if actual==expected else "FAIL") if expected else ("PASS" if actual=="NONE" else "REVIEW")
  rows.append([tid,q,expected,actual,status])
 with (OUT/"evaluation.csv").open("w",newline="",encoding="utf-8") as f:
  w=csv.writer(f); w.writerow(["test_id","query","expected_source","actual_source","status"]); w.writerows(rows)
 return rows
def main():
 records=build_records(); print(f"Loaded {len(load())} TXT docs; created {len(records)} chunk records.")
 print("\\nGENERAL ANSWER: Leave policies commonly require advance notice and approval; exact rules vary.")
 grounded,sources=answer("How do I request planned leave?",records)
 print("\\nGROUNDED ANSWER:",grounded); print("Sources:",[r["source_id"] for r in sources])
 sample=" ".join(f"word{i}" for i in range(1,101))
 print("\\n100-WORD CHUNKING:")
 for c in chunk_text(sample): print(f"start={c['start_offset']} end={c['end_offset']} words={len(words(c['text']))}")
 print("Ten-word overlap repeats context across adjacent chunks.")
 print("\\nEVALUATION:")
 for row in evaluate(records): print(" | ".join(row))
 print("Saved outputs/vector_records.json and outputs/evaluation.csv")
if __name__=="__main__": main()
