"""Dependency-free audit for local HTML files. Heuristic signals, not WCAG certification."""
import argparse, json, re
from html.parser import HTMLParser
from pathlib import Path

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title_parts=[]; self.in_title=False; self.description=""; self.lang=""
        self.viewport=False; self.canonical=""; self.headings=[]; self.imgs=[]; self.links=[]
        self.ids=set(); self.duplicate_ids=set(); self.labels=set(); self.fields=[]; self.scripts=[]
        self.main=0
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if a.get("id"):
            if a["id"] in self.ids:self.duplicate_ids.add(a["id"])
            self.ids.add(a["id"])
        if tag=="html":self.lang=a.get("lang","")
        elif tag=="title":self.in_title=True
        elif tag=="meta":
            if a.get("name","").lower()=="description":self.description=a.get("content","").strip()
            if a.get("name","").lower()=="viewport":self.viewport=True
        elif tag=="link" and "canonical" in a.get("rel","").lower().split():self.canonical=a.get("href","")
        elif re.fullmatch(r"h[1-6]",tag):self.headings.append(int(tag[1]))
        elif tag=="img":self.imgs.append(a)
        elif tag=="label" and a.get("for"):self.labels.add(a["for"])
        elif tag in ("input","textarea","select") and a.get("type","").lower() not in ("hidden","submit","button","reset"):self.fields.append(a)
        elif tag=="script" and a.get("src"):self.scripts.append(a)
        elif tag=="main":self.main+=1
    def handle_endtag(self,tag):
        if tag=="title":self.in_title=False
    def handle_data(self,data):
        if self.in_title:self.title_parts.append(data)

def audit(html):
    p=PageParser();p.feed(html);title=" ".join(p.title_parts).strip()
    unlabeled=[a.get("id","(no id)") for a in p.fields if not (a.get("id") in p.labels or a.get("aria-label") or a.get("aria-labelledby"))]
    checks=[
      ("seo","Document title",bool(title),len(title),"Add a descriptive title."),
      ("seo","Meta description",bool(p.description),len(p.description),"Add a unique description."),
      ("seo","Canonical URL",bool(p.canonical),p.canonical,"Add a canonical URL where appropriate."),
      ("accessibility","Document language",bool(p.lang),p.lang,"Set the html lang attribute."),
      ("accessibility","Single main landmark",p.main==1,p.main,"Use one main landmark."),
      ("accessibility","Single H1",p.headings.count(1)==1,p.headings.count(1),"Provide one primary page heading."),
      ("accessibility","Heading levels",all(b<=a+1 for a,b in zip(p.headings,p.headings[1:])),p.headings,"Avoid skipping downward heading levels."),
      ("accessibility","Image alt attributes",all("alt" in a for a in p.imgs),sum("alt" not in a for a in p.imgs),"Add meaningful alt text or an empty alt for decorative images."),
      ("accessibility","Unique IDs",not p.duplicate_ids,sorted(p.duplicate_ids),"Remove repeated HTML IDs."),
      ("accessibility","Explicit form labels",not unlabeled,unlabeled,"Add associated label or accessible name; nested labels require manual review."),
      ("performance","Responsive viewport",p.viewport,p.viewport,"Add a responsive viewport meta tag."),
      ("performance","Image dimensions",all("width" in a and "height" in a for a in p.imgs),sum(not ("width" in a and "height" in a) for a in p.imgs),"Reserve intrinsic image dimensions."),
      ("performance","Non-blocking external scripts",all("defer" in a or "async" in a or a.get("type")=="module" for a in p.scripts),len(p.scripts),"Review render-blocking scripts."),
    ]
    return [{"category":c,"check":n,"status":"pass" if ok else "review","evidence":e,"recommendation":None if ok else tip} for c,n,ok,e,tip in checks]

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("html",type=Path);parser.add_argument("--json",action="store_true");args=parser.parse_args()
    if not args.html.is_file():parser.error("Provide a local HTML file.")
    results=audit(args.html.read_text(encoding="utf-8"))
    if args.json:print(json.dumps(results,indent=2))
    else:
        for r in results:print(f"{r['status'].upper():6} {r['category']:13} {r['check']}"+(f" — {r['recommendation']}" if r["recommendation"] else ""))
        print(f"\n{sum(r['status']=='pass' for r in results)}/{len(results)} heuristics passed; manual review required.")
if __name__=="__main__":main()
