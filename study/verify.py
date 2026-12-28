"""Recheck STAC against the original DISRPT rows with no model downloads."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from .corpus import fetch, file, SCORER


def main():
    fetch()
    saved=Path('results/v2')
    records=json.loads((saved/'stac_rows.json').read_text())
    with file('test').open(newline='') as f:
        reader=csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE)
        rows=list(reader)
    assert len(records)==len(rows)==1128
    for i,(r,p) in enumerate(zip(rows,records,strict=True)):
        assert (i,r['doc'],r['label'])==(p['i'],p['doc'],p['gold'])
    scorer=Path('cache/disrpt_eval_2024.py')
    assert hashlib.sha256(scorer.read_bytes()).hexdigest()==SCORER
    target=Path('cache/audit.rels')
    header,*body=file('test').read_text().splitlines()
    with target.open('w') as f:
        print(header,file=f)
        for line,record in zip(body,records,strict=True):
            print(line.rsplit('\t',2)[0],'_',record['predicted'],sep='\t',file=f)
    raw=subprocess.check_output([sys.executable,str(scorer),'-t','R','-g',str(file('test')),
                                 '-p',str(target)],text=True)
    total=sum(r['predicted']==r['gold'] for r in records)
    actual=json.loads(raw)['labels_accuracy']
    assert abs(actual-total/len(records))<1e-10
    assert actual==json.loads((saved/'official.json').read_text())['labels_accuracy']
    print(f'DISRPT · eng.sdrt.stac · {total}/{len(records)} · {actual:.4%}')


if __name__=='__main__':
    main()
