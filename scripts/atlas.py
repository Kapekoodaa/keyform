"""Read the same production tables as the agent. Standard library only."""
import argparse
from pathlib import Path
import re

base = Path(__file__).resolve().parents[1] / 'references' / 'atlas'
groups = ('jobs', 'looks', 'methods', 'surfaces', 'sounds')

def key(text):
    return re.sub(r'[^a-z0-9]+','-',text.lower()).strip('-')

def read(group):
    table = {}
    for line in (base / (group+'.md')).read_text(encoding='utf8').splitlines():
        if not line.startswith('| '):
            continue
        row = [s.strip() for s in line.strip('|').split('|')]
        if len(row)!=3 or not all(row):
            raise ValueError(line)
        if row[0] in ('Job','Look','Method','Surface','Sound','---'):
            continue
        slug = key(row[0])
        if not slug or slug in table:
            raise ValueError('Duplicate or empty key '+slug)
        table[slug] = row
    if not table:
        raise ValueError(group)
    return table

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--search', help='Find a term anywhere in the tables')
    parser.add_argument('--list', choices=groups+('all',))
    for group in groups:
        parser.add_argument('--'+group[:-1], action='append', default=[])
    args = vars(parser.parse_args())
    tables = {g: read(g) for g in groups}
    if not any(args.values()):
        parser.print_help()
        print('Entries:', {g:len(t) for g,t in tables.items()})
        return
    found = False
    for group, table in tables.items():
        if args['list'] in (group,'all'):
            print(group, ', '.join(table))
            found = True
        selected = [key(v) for v in args[group[:-1]]]
        for slug in selected:
            if slug not in table:
                parser.error(f'Unknown {group} entry {slug}. Use --list {group}')
        for slug,(name,build,check) in table.items():
            term=args['search']
            if slug in selected or (term and term.casefold() in ' '.join((slug,name,build,check)).casefold()):
                print(f'\n{group.upper()} / {name} ({slug})\n{build}')
                print('Reject if' if group=='jobs' else 'Review →',check)
                found=True
    if not found:
        parser.error('No matches. Use --list all')
if __name__=='__main__':
    main()
