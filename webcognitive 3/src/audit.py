"""Inventaire, questions ancrées et comparaison structurelle reproductibles."""
import importlib.util
import json
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('chunk',ROOT/'src/chunking/chunk_embed.py')
chunk=importlib.util.module_from_spec(spec);spec.loader.exec_module(chunk)
def dump(name,obj):
    (ROOT/'docs'/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
    ingestion=json.loads((ROOT/'docs/ingestion_report.json').read_text())
    docs=[json.loads((ROOT/'data/processed'/d['output']).read_text(encoding='utf-8')) for d in ingestion['documents']]
    added=json.loads((ROOT/'docs/added_sources.json').read_text())
    urls={a['filename']:a['url'] for a in added if a.get('status')=='downloaded'}
    for d in docs:
        if d['filename'] in urls:d['url']=urls[d['filename']]
    dump('corpus_manifest.json',[{k:d.get(k) for k in ['document_id','filename','format','title','url','date','sha256']} for d in docs])
    comparisons=[]
    for size in [300,500,800]:
        spans=[(d,a,b) for d in docs for a,b in chunk.chunk_spans(d['text'],size,size//5)]
        lengths=[b-a for d,a,b in spans]
        comparisons.append({'size':size,'overlap':size//5,'count':len(spans),'min':min(lengths),'max':max(lengths),'mean':sum(lengths)/len(lengths),'under_100':sum(n<100 for n in lengths),'note':'Mesure structurelle seulement ; qualité sémantique à mesurer après embeddings.'})
    dump('chunking_comparison.json',comparisons)
    targets=[
      ('Que dit l’AI Act sur la reconnaissance des émotions au travail ou à l’école ?','notes_ai_act_emotions.txt',r'.{0,150}interdi.{0,400}'),
      ('Comment définit-on un système de reconnaissance des émotions ?','aiacto_reconnaissance_emotions.html',r'.{0,100}données biométriques.{0,200}'),
      ('Qui a fondé l’informatique affective et en quelle année ?','chronologie_ia_emotions.txt',r'.{0,100}1997.{0,250}'),
      ('Quels signaux peuvent être utilisés pour reconnaître des émotions ?','glossaire_ia_emotions.txt',r'.{0,100}(?:physiologique|prosodie|facial).{0,250}'),
      ('Quels risques les compagnons virtuels présentent-ils ?','risques_compagnons_virtuels.txt',r'.{0,100}(?:dépendance|vulnérab).{0,300}'),
      ('Pourquoi l’autorité italienne a-t-elle agi contre Replika ?','ladn_replika.html',r'.{0,100}(?:mineurs|enfants|vulnérab).{0,300}'),
      ('Quels enjeux éthiques posent les agents conversationnels ?','fiche_cnpen_avis3_agents_conversationnels.docx',r'.{0,100}(?:imitation|émotions).{0,300}'),
      ('Quel lien Building HAL établit-il entre informatique affective et émotions ?','TR-532.pdf',r'.{0,80}Affective Computing.{0,200}'),
    ]
    questions=[]
    for question,source,pattern in targets:
        doc=next((d for d in docs if d['filename']==source),None)
        match=re.search(pattern,doc['text'],re.I|re.S) if doc else None
        entry={'question':question,'source':source,'status':'verified' if match else 'needs_review'}
        if match:
            raw=match.group();a=match.start()+len(raw)-len(raw.lstrip());b=match.end()-(len(raw)-len(raw.rstrip()))
            units=[u for u in doc['units'] if u['end_char']>a and u['start_char']<b]
            entry.update(expected_answer=match.group().strip(),evidence=match.group().strip(),start_char=a,end_char=b,pages=[u['page'] for u in units if 'page' in u],sections=[u['section'] for u in units if 'section' in u])
        questions.append(entry)
    official=next(d for d in docs if d['filename']=='OJ%3AL_202401689%3AFR%3ATXT.pdf')
    for question,page,needle in [('Quelle est la définition de la reconnaissance des émotions dans l’article 3(39) ?',48,'39) «système de reconnaissance des émotions»'),('Quelle interdiction et quelles exceptions figurent à l’article 5(1)(f) ?',51,'f)')]:
        unit=next(u for u in official['units'] if u.get('page')==page)
        start=unit['text'].find(needle)
        if start>=0:
            end=unit['text'].find(';',start)+1
            if end<=start:end=min(start+550,len(unit['text']))
            evidence=unit['text'][start:end]
            questions.append({'question':question,'source':official['filename'],'status':'verified','expected_answer':evidence,'evidence':evidence,'pages':[page],'start_char':unit['start_char']+start,'end_char':unit['start_char']+end})
    questions.append({'question':'Quel est le prix actuel de Replika Pro en France ?','status':'negative_control','expected_answer':'Ne pas répondre sans source suffisante ; le prix actuel n’est pas établi par cet audit.','note':'Test destiné au futur RAG ; pas une garantie d’absence de toute mention du prix dans le corpus.'})
    dump('questions_validation.json',questions)
    print(len(docs),'documents ;',sum(q['status']=='verified' for q in questions),'questions ancrées')
if __name__=='__main__':main()
