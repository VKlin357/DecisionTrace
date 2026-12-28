"""Export a blank evaluation form or compare two completed independent reviews."""
import argparse
import csv
from pathlib import Path
from challenge import examples

FIELDS=['id','задача','поле','диалог','ответ','основание','комментарий']


def export(dest):
    with dest.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,delimiter=';',lineterminator='\n')
        writer.writerow(FIELDS)
        for d in examples():
            topic,key=d['focus'].split('.')
            lines=[]
            for j,t in enumerate(d['turns'],1):
                link=f" → {t['reply']}" if t['reply'] else ''
                lines.append(f"{j}. {t['speaker']}{link} — {t['text']}")
            writer.writerow([d['id'],topic,'срок' if key=='due' else 'исполнитель','\n'.join(lines),'','',''])


def review(path):
    out={}
    base={d['id']:len(d['turns']) for d in examples()}
    with path.open(encoding='utf-8-sig',newline='') as f:
        for record in csv.DictReader(f,delimiter=';'):
            key=record['id']
            if key not in base or key in out:
                raise ValueError(f'{path} — неизвестный или повторный ID {key}')
            value=record['ответ'].strip().lower().replace('ё','е')
            raw=record['основание'].strip()
            if not value or not raw:
                raise ValueError(f'{path}, {key} — заполните ответ и основание')
            ids=() if raw=='-' else tuple(map(int,raw.split('+')))
            if not all(1<=n<=base[key] for n in ids) or sorted(set(ids))!=list(ids) or (value!='-' and not ids):
                raise ValueError(f'{path}, {key} — неверные номера реплик')
            out[key]=(value,ids)
    if set(out)!=set(base):
        raise ValueError(f'{path} — должны быть все {len(base)} строк')
    return out


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('reviews',type=Path,nargs='*')
    args=p.parse_args()
    if not args.reviews:
        export(Path('docs/review.csv'))
    elif len(args.reviews)==2:
        a,b=map(review,args.reviews)
        print('Совпали ответы',sum(a[k][0]==b[k][0] for k in a),'из',len(a))
        print('Совпали ответы с основаниями',sum(a[k]==b[k] for k in a),'из',len(a))
        print('Обсудить',', '.join(k for k in a if a[k]!=b[k]) or 'расхождений нет')
    else:
        p.error('Нужно ровно два заполненных файла.')
