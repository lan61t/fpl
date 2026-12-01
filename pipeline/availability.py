"""Injury / suspension return dates. FPL gives one 'chance of playing' figure, for the next gameweek only. When its news text
also gives a return date ('Expected back 13 Dec', 'Suspended until 5 Dec'), later gameweeks get their own availability.
The ramp values are judgement calls: there is no saved news history to fit them on."""
import re, datetime
MONTHS={m:i+1 for i,m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())}
PAT=re.compile(r'(?:Expected back|Suspended until)\s+(\d{1,2})\s+([A-Z][a-z]{2})')
RAMP={'i':(0.5,0.75,0.9),'s':(1.0,),'n':(1.0,)}   # 1st, 2nd, 3rd+ gameweek after the return date; injured players stay capped at 0.9

def today():
    import os
    v=os.environ.get('FPL_NOW')
    return (datetime.datetime.fromisoformat(v.replace('Z','+00:00')) if v else datetime.datetime.now(datetime.timezone.utc)).date()

def parse_return(news,now):
    """date named in the news text, or None. The year is not given, so take the one that lands from 60 days ago to ~10 months ahead."""
    m=PAT.search(news or '')
    if not m or m.group(2) not in MONTHS: return None
    for y in (now.year-1,now.year,now.year+1):
        try: d=datetime.date(y,MONTHS[m.group(2)],int(m.group(1)))
        except ValueError: continue
        if -60<=(d-now).days<=305: return d
    return None

def returners(elements,now):
    """{id: (return date, status)} for players who are out now and have a return date that has not passed.
    A date already in the past means the estimate slipped, so that player is left as before."""
    out={}
    for e in elements:
        if e['status'] not in RAMP: continue
        d=parse_return(e.get('news'),now)
        if d and d>=now: out[e['id']]=(d,e['status'])
    return out

def per_gw(base,ret,fixture_dates):
    """base = availability for the next gameweek (kept as is: FPL's own figure wins there).
    fixture_dates = one list per gameweek of this team's match dates. Returns one availability per gameweek."""
    out=[base]; n=0; date,status=ret if ret else (None,None)
    for dates in fixture_dates[1:]:
        frac=sum(d>=date for d in dates)/len(dates) if date and dates else 0
        if not frac: out.append(base); continue
        r=RAMP[status][min(n,len(RAMP[status])-1)]; n+=1
        out.append(max(base,frac*r+(1-frac)*base))
    return out

def team_fixture_dates(fixtures,gw0,h):
    t={}
    for f in fixtures:
        g=f.get('event')
        if g and gw0<=g<gw0+h and f.get('kickoff_time'):
            d=datetime.date.fromisoformat(f['kickoff_time'][:10])
            for team in (f['team_h'],f['team_a']): t.setdefault(team,[[] for _ in range(h)])[g-gw0].append(d)
    return t
