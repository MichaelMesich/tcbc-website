#!/usr/bin/env python3
"""Fetch Meetup iCal, validate it, and update public/events.json only on success."""
import json, os, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

URL='https://www.meetup.com/Twin-Cities-Backgammon-Club/events/ical/'
OUTPUT=Path(__file__).resolve().parents[1]/'public/events.json'

def unfold(raw):
    lines=raw.replace('\r\n','\n').replace('\r','\n').split('\n')
    out=[]
    for line in lines:
        if line.startswith((' ','\t')) and out:out[-1]+=line[1:]
        else:out.append(line)
    return out

def unescape(s):
    return s.replace('\\n','\n').replace('\\N','\n').replace('\\,',',').replace('\\;',';').replace('\\\\','\\')

def date(value, key):
    if value.endswith('Z'):return datetime.strptime(value,'%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc).isoformat()
    if 'T' not in value:return datetime.strptime(value,'%Y%m%d').replace(tzinfo=ZoneInfo('America/Chicago')).isoformat()
    tz='America/Chicago'
    if 'TZID=' in key:tz=key.split('TZID=',1)[1].split(';',1)[0]
    return datetime.strptime(value,'%Y%m%dT%H%M%S').replace(tzinfo=ZoneInfo(tz)).isoformat()

def parse(text):
    if 'BEGIN:VCALENDAR' not in text or 'END:VCALENDAR' not in text:raise ValueError('Not a complete iCalendar document')
    events=[];current=None
    for line in unfold(text):
        if line=='BEGIN:VEVENT':current={}
        elif line=='END:VEVENT':
            if current is None:raise ValueError('Malformed VEVENT')
            def get(field):return next(((k,v) for k,v in current.items() if k.split(';')[0]==field),None)
            start,end,title,url,uid=[get(f) for f in ('DTSTART','DTEND','SUMMARY','URL','UID')]
            if not all((start,end,title,url,uid)):raise ValueError('Missing required event property')
            if not url[1].startswith('https://www.meetup.com/'):raise ValueError('Unexpected event URL')
            if not (get('STATUS') and get('STATUS')[1]=='CANCELLED'):
                events.append({'id':uid[1],'title':unescape(title[1]),'start':date(start[1],start[0]),'end':date(end[1],end[0]),'url':url[1]})
            current=None
        elif current is not None and ':' in line:
            key,value=line.split(':',1);current[key]=value
    if not events:raise ValueError('No events in feed; keeping prior data')
    if len(set(e['id'] for e in events))!=len(events):raise ValueError('Duplicate event IDs')
    return sorted(events,key=lambda e:e['start'])

def main():
    request=urllib.request.Request(URL,headers={'User-Agent':'TCBC-Calendar-Sync/1.0','Accept':'text/calendar'})
    with urllib.request.urlopen(request,timeout=25) as response:
        text=response.read(2_000_001).decode('utf-8-sig')
    if len(text)>2_000_000:raise ValueError('Feed too large')
    events=parse(text)
    previous=json.loads(OUTPUT.read_text()) if OUTPUT.exists() else {}
    if previous.get('events')==events:
        print('No calendar changes');return
    OUTPUT.write_text(json.dumps({'updatedAt':datetime.now(timezone.utc).isoformat(),'events':events},indent=2,ensure_ascii=False)+'\n')
    print(f'Updated {len(events)} events')
if __name__=='__main__':
    try:main()
    except Exception as exc:print(f'Calendar sync failed: {exc}',file=sys.stderr);sys.exit(1)
