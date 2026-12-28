"""Generate an optional English subtitle track from the narration cues."""
from pathlib import Path
from timeline import TOTAL

def timestamp(t):
    m,s = divmod(round(t*1000),60000)
    return f'00:{m:02}:{s//1000:02},{s%1000:03}'

def write(path):
    script = Path(__file__).resolve().parents[1] / 'narration.md'
    cues = []
    for line in script.read_text().splitlines():
        if line.startswith('- '):
            stamp, words = line[2:].split(' ',1)
            m,s = map(int,stamp.split(':'))
            cues.append((60*m+s,words))
    cues.append((TOTAL,'-'))
    with open(path,'w') as stream:
        for i, ((start,words),(stop,_)) in enumerate(zip(cues,cues[1:]),1):
            if words != '-':
                end = min(start+6,stop-.08)
                stream.write(f'{i}\n{timestamp(start)} --> {timestamp(end)}\n{words}\n\n')
