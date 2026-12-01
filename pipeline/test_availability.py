"""Run: python pipeline/test_availability.py"""
from datetime import date
from availability import *
NOW=date(2026,12,1)
assert parse_return('Knee injury - Expected back 13 Dec',NOW)==date(2026,12,13)
assert parse_return('Suspended until 5 Jan',NOW)==date(2027,1,5)          # rolls into next year
assert parse_return('Expected back 28 Dec',date(2027,1,2))==date(2026,12,28)
assert parse_return('Hamstring injury - Unknown return date',NOW) is None
assert parse_return('Knock - 75% chance of playing',NOW) is None
assert parse_return('Expected back 31 Feb',NOW) is None
assert parse_return(None,NOW) is None
el=lambda i,s,n:dict(id=i,status=s,news=n)
assert returners([el(1,'i','Expected back 13 Dec'),el(2,'i','Expected back 20 Nov'),el(3,'d','Expected back 13 Dec'),
                  el(4,'u','Expected back 13 Dec'),el(5,'s','Suspended until 5 Dec')],NOW)=={1:(date(2026,12,13),'i'),5:(date(2026,12,5),'s')}
D=[[date(2026,12,2)],[date(2026,12,5)],[date(2026,12,12)],[date(2026,12,19)],[date(2026,12,26)],[date(2026,12,30)]]
assert per_gw(0,(date(2026,12,13),'i'),D)==[0,0,0,0.5,0.75,0.9]
assert per_gw(0,(date(2026,12,12),'i'),D)==[0,0,0.5,0.75,0.9,0.9]          # match on the return date counts
assert per_gw(0,(date(2026,12,5),'s'),D)==[0,1,1,1,1,1]
assert per_gw(0,(date(2026,12,1),'i'),D)[0]==0                            # FPL's own figure wins for the next gameweek
assert per_gw(0.75,None,D)==[0.75]*6                                      # no date: unchanged
assert per_gw(0,(date(2027,3,1),'i'),D)==[0]*6                            # back after the window
blank=D[:2]+[[]]+D[3:]
assert per_gw(0,(date(2026,12,5),'i'),blank)==[0,0.5,0,0.75,0.9,0.9]       # blank week does not use up a ramp step
double=D[:2]+[[date(2026,12,12),date(2026,12,15)]]+D[3:]
assert per_gw(0,(date(2026,12,13),'s'),double)[2]==0.5                    # double week: only the second match
print('availability tests passed')
