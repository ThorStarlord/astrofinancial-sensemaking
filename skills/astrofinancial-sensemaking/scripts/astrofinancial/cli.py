import argparse
import csv
import json
import math
import random
import tempfile
from datetime import datetime,timedelta,timezone
from pathlib import Path
from .study import run, read_rows, FRAME, sha
from .market import normalize_sessions
from .snapshot import snapshot
from .approximate import compare_reference
from .astronomy import skyfield_rows


def write_csv(path, fields, rows):
    with open(path,'w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(fields);w.writerows(rows)


def demo_inputs(folder, scenario="null"):
    folder=Path(folder); rng=random.Random(610); price=100.0; last=0.0
    market=[]; ephem=[]; prev_phase=None; start=datetime(2016,1,1,21,tzinfo=timezone.utc)
    for i in range(3650):
        dt=start+timedelta(days=i)
        if dt.weekday()>=5: continue
        last=0.12*last+rng.gauss(0.0002,0.011)
        if scenario=="positive" and prev_phase is not None:
            last+=0.009*math.sin(math.radians(prev_phase))
        price*=math.exp(last)
        sun=(280+i*360/365.2425)%360
        phase=(i*360/29.53059)%360
        prev_phase=phase
        market.append((dt.isoformat(),price)); ephem.append((dt.isoformat(),sun,(sun+phase)%360))
    p=folder/'market.csv'; e=folder/'ephemeris.csv'; m=folder/'manifest.json'
    write_csv(p,['timestamp','close'],market);write_csv(e,['timestamp','sun_deg','moon_deg'],ephem)
    m.write_text(json.dumps({'instrument':'SYNTHETIC-NOT-A-SECURITY','market_source':'seeded synthetic AR(1) returns; '+('injected previous-session lunar signal' if scenario=='positive' else 'no lunar signal'),'ephemeris_source':'synthetic mean-rate phase clock; not observed astronomy','coordinate_frame':FRAME,'price_policy':'synthetic close','session_calendar':'fictional weekday-only UTC cutoff','coverage_reviewed':True,'data_class':'synthetic','usage_rights':'original generated software fixture'}),encoding='utf-8')
    return p,e,m


def main(argv=None):
    parser=argparse.ArgumentParser(description='Astrofinancial research foundation')
    sub=parser.add_subparsers(dest='cmd',required=True)
    d=sub.add_parser('demo');d.add_argument('--output',required=True);d.add_argument('--scenario',choices=['null','positive'],default='null')
    s=sub.add_parser('study');s.add_argument('--market',required=True);s.add_argument('--ephemeris',required=True);s.add_argument('--manifest',required=True);s.add_argument('--output',required=True);s.add_argument('--controls');s.add_argument('--split-at');s.add_argument('--calendar-receipt')
    e=sub.add_parser('ephemeris');e.add_argument('--market',required=True);e.add_argument('--kernel',required=True);e.add_argument('--output',required=True)
    n=sub.add_parser('normalize-market');n.add_argument('--input',required=True);n.add_argument('--calendar',required=True);n.add_argument('--cutoff');n.add_argument('--output',required=True);n.add_argument('--receipt',required=True)
    g=sub.add_parser('geometry');g.add_argument('--input',required=True);g.add_argument('--orb',type=float,default=3.0);g.add_argument('--output',required=True)
    q=sub.add_parser('qualify-lunar');q.add_argument('--reference',required=True);q.add_argument('--output',required=True)
    a=parser.parse_args(argv)
    if a.cmd=='qualify-lunar':
        report=compare_reference(json.loads(Path(a.reference).read_text(encoding='utf-8')))
        report['reference_sha256']=sha(a.reference)
        Path(a.output).write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8');return 0
    if a.cmd=='normalize-market':
        rows,receipt=normalize_sessions(a.input,a.calendar,a.cutoff)
        write_csv(a.output,['timestamp','close'],rows)
        receipt.update({'input_sha256':sha(a.input),'output_sha256':sha(a.output)})
        Path(a.receipt).write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');return 0
    if a.cmd=='geometry':
        report=snapshot(json.loads(Path(a.input).read_text(encoding='utf-8')),a.orb)
        report['input_sha256']=sha(a.input)
        Path(a.output).write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8');return 0
    if a.cmd=='ephemeris':
        times=[r[0] for r in read_rows(a.market,['close'])]
        rows=[(t.isoformat(),s,m) for t,s,m in skyfield_rows(times,a.kernel)]
        write_csv(a.output,['timestamp','sun_deg','moon_deg'],rows);return 0
    if a.cmd=='demo':
        with tempfile.TemporaryDirectory() as tmp:
            report=run(*demo_inputs(tmp,a.scenario))
    else:
        report=run(a.market,a.ephemeris,a.manifest,a.controls,a.split_at,a.calendar_receipt)
    Path(a.output).write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(report['evidence_status'], report['sample'])
    return 0
