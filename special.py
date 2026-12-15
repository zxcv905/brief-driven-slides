"""Budget the spoken script, separate timed Q&A and track audience-specific explanations."""
import re,math
from office import require
from core import dump
def estimate(s,cn,en):
    han=len(re.findall(r'[\u3400-\u9fff]',s))
    tokens=len(re.findall(r"[A-Za-z0-9]+(?:[.'%-][A-Za-z0-9]+)*",s))
    return math.ceil(60*(han/cn+tokens/en))
def plan(ir,paths,out):
    audience=ir['audience'];require(audience.get('role'),'audience role missing')
    policy=ir.get('delivery',{});cn=policy.get('han_per_min',230);en=policy.get('words_per_min',125)
    require(0<cn<=450 and 0<en<=240,'invalid planning pace')
    budget=round(ir['duration_minutes']*60)
    slides=ir['slides'];qa=ir.get('questions',[])
    evidence={e['id'] for e in ir['evidence']}
    audience_map=[];indices={}
    for j,s in enumerate(slides,1):
        refs=list(dict.fromkeys(s.get('evidence_ids',[])+[k for b in s.get('bullets',[]) if isinstance(b,dict) for k in b.get('evidence_ids',[])]+[k for v in s.get('visuals',[]) for k in v['evidence_ids']]))
        for k in refs:indices.setdefault(k,[]).append(j)
        audience_map.append(dict(page=j,claim=s.get('key_message') or s['title'],intent=s.get('intent'),strength=s.get('strength'),evidence=refs,transition=s.get('transition',''),defines=s.get('defines',[]),requires=s.get('requires',[])))
    for x in qa:
        require(x.get('question') and x.get('answer') and x.get('evidence_ids') and set(x['evidence_ids'])<=evidence,'unanchored Q&A')
        pages=sorted({i for k in x['evidence_ids'] for i in indices.get(k,[])})
        if 'pages' in x:require(set(x['pages'])<=set(pages),'question references unrelated page')
        x.setdefault('pages',pages)
        x['answer_estimate_seconds']=estimate(x['answer'],cn,en)
        x['sources']=[{k:e[k] for k in ('id','source_id','locator')} for e in ir['evidence'] if e['id'] in x['evidence_ids']]
    if not policy.get('omit_qa_reason'):
        require(qa or any(s['role'] in ('qa','backup') for s in slides),'supply questions or a Q&A page')
    outside=policy.get('qa_outside',False)
    reserve=policy.get('reserve_seconds',0)
    require(not (outside and reserve),'do not reserve the same Q&A twice')
    require(not (reserve and any(s['role']=='qa' for s in slides)),'do not reserve the same Q&A twice')
    require(type(reserve)==int and 0<=reserve<budget,'invalid reserve')
    target=budget-reserve
    used=0;weights={};costs=[];extra=0
    for i,s in enumerate(slides):
        script=s['notes']+' '+s.get('transition','')
        speech=estimate(script,cn,en)
        pause=s.get('pause_seconds',2)
        require(type(pause)==int and pause>=0,'invalid pause')
        costs.append((speech,pause))
        if outside and s['role'] in ('qa','backup'):
            extra+=s.setdefault('duration_seconds',speech+pause)
        elif s.get('duration_seconds') is not None:
            require(type(s['duration_seconds']) is int and s['duration_seconds']>0,'invalid fixed time')
            used+=s['duration_seconds']
        else:weights[i]=s.get('weight',max(1,speech+pause)*(1.2 if s.get('visuals') else 1))
    free=target-used
    if weights:
        require(all(math.isfinite(v) and v>0 for v in weights.values()),'invalid time weights')
        # Saturate pages below their speech floor, then redistribute the remaining seconds.
        minimum={k:max(1,sum(costs[k])) for k in weights}
        if sum(minimum.values())>free:
            need=sum(minimum.values())+used
            dump(out/'timing.json',dict(available=target,needs_about_s=need,shortfall=need-target,minimum_per_page_s=[sum(c) for c in costs]))
            raise ValueError(f'talk needs about {need} seconds for {target} available; shorten by {need-target} seconds')
        pending=dict(weights);floors={};balance=free
        while pending:
            exact={k:balance*v/sum(pending.values()) for k,v in pending.items()}
            under=[k for k in pending if exact[k]<minimum[k]]
            if not under:
                floors.update({k:math.floor(v) for k,v in exact.items()})
                for k in sorted(exact,key=lambda i:-(exact[i]%1))[:free-sum(floors.values())]:floors[k]+=1
                break
            for k in under:
                floors[k]=minimum[k];balance-=minimum[k];pending.pop(k)
        for k,v in floors.items():slides[k]['duration_seconds']=v
    timeline=[];elapsed=0;issues=[];seen=set()
    for i,(s,(speech,pause)) in enumerate(zip(slides,costs),1):
        sec=s['duration_seconds'];require(type(sec)==int and sec>0,'use positive integer seconds')
        for term in s.get('requires',[]):
            if term not in seen and term not in audience.get('known_terms',[]):issues.append(f'page {i} uses {term} before introduction')
        seen.update(s.get('defines',[]))
        if sec<speech+pause:issues.append(f'page {i} needs about {speech+pause} seconds, allocated {sec}')
        timed=not (outside and s['role'] in ('qa','backup'))
        start=elapsed
        if timed:elapsed+=sec
        s['cue']=(f'{start//60}:{start%60:02} – {elapsed//60}:{elapsed%60:02}' if timed else 'Q&A outside talk')+f' · {sec} s'
        timeline.append(dict(page=i,id=s['id'],role=s['role'],start_s=start if timed else None,end_s=elapsed if timed else None,allocated_s=sec,estimated_s=speech+pause,cut_if_late=s.get('optional',''),transition=s.get('transition','')))
    if elapsed>target or elapsed<=0:issues.append('talk outside time budget')
    for t,s in zip(timeline,slides):
        cut=s.get('optional','')
        slow=estimate(s['notes']+' '+s.get('transition',''),cn*.85,en*.85)+s.get('pause_seconds',2)
        t.update(buffer_s=t['allocated_s']-t['estimated_s'],slow_estimate_s=slow,
                 slow_overrun_s=max(0,slow-t['allocated_s']),cut_s=estimate(cut,cn,en) if cut and s['notes'].count(cut)==1 else None)
    rehearsed=sum(t['slow_estimate_s'] for t in timeline if t['start_s'] is not None)
    dump(out/'rehearsal.json',dict(audience=audience,sequence=audience_map,pace_multiplier=.85,slower_estimated_s=rehearsed,
         slower_over_target_s=max(0,rehearsed-target),page_alerts=[t['page'] for t in timeline if t['slow_overrun_s']],
         answers_only_s=sum(x['answer_estimate_seconds'] for x in qa),qa_reserve_s=reserve,estimate_only=True))
    data=dict(budget_seconds=budget,planned_seconds=elapsed,reserve_seconds=reserve,external_qa_seconds=extra,slack=target-elapsed,pace=[cn,en],audience=audience,estimated_not_rehearsed=True,slides=timeline,issues=issues)
    dump(out/'timing.json',data);dump(out/'questions.json',qa)
    script=['# '+ir['title'],audience['role'],audience.get('goal','')]
    zh=ir.get('language',ir.get('brief',{}).get('language','zh')).lower().startswith('zh')
    for t,s in zip(timeline,slides):
        script.extend(['## '+s['cue']+'  '+s['title'],s['notes'],s.get('transition','')])
        if t['cut_if_late']:script.append(('> 可选删减 · ' if zh else '> If late, cut · ')+t['cut_if_late'])
        if t['slow_overrun_s']:script.append(('> 语速下降 15% 时本页预计超出 ' if zh else '> At 85% pace, overrun of ')+str(t['slow_overrun_s'])+' s')
    if reserve:script.append(('## 问答预留 ' if zh else '## Q&A reserve ')+str(reserve)+' s')
    for x in qa:
        page=', '.join('p.'+str(i) for i in x['pages'])
        refs=('证据 ' if zh else 'Evidence ')+', '.join(x['evidence_ids'])
        duration=('预计回答 ' if zh else 'Estimated reply ')+str(x['answer_estimate_seconds'])+' s'
        script+=['### '+x['question'],x['answer'],' · '.join(filter(None,[page,refs,duration]))]
    (out/'speaker.md').write_text('\n\n'.join(script),encoding='utf8')
    import delivery
    issues.extend(delivery.schedule(ir,out,timeline,estimate,cn,en))
    return issues
