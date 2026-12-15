"""Generate cue sheets for rehearsal with an explicit optional question pool."""
from core import dump
from office import require
def schedule(ir,out,timeline,estimate,cn,en):
    p=ir.get('delivery',{});reserve=p.get('reserve_seconds',0)
    change=p.get('switch_seconds',2);outside=p.get('qa_outside',False)
    require(type(change)==int and 0<=change<60,'invalid Q&A handover time')
    issues=[];pool=[];used=0
    slow_total=0;slow_required=0
    zh=ir.get('language',ir.get('brief',{}).get('language','zh')).lower().startswith('zh')
    slides=ir['slides'];refs={}
    for i,s in enumerate(slides,1):
        refs[i]=set(s.get('evidence_ids',[]))|{k for b in s.get('bullets',[]) if isinstance(b,dict) for k in b.get('evidence_ids',[])}|{k for v in s.get('visuals',[]) for k in v['evidence_ids']}
    for i,q in enumerate(ir.get('questions',[]),1):
        pages=q['pages']
        require(len(set(pages))==len(pages) and all(type(j)==int and j in refs for j in pages),'invalid Q&A pages')
        mapped={k for k in q['evidence_ids'] if any(k in r for r in refs.values())}
        require(all(any(k in refs[j] for j in pages) for k in mapped),'Q&A omits supporting page')
        sec=estimate(q['question'],cn,en)+q['answer_estimate_seconds']+change
        slow=estimate(q['question'],cn*.85,en*.85)+estimate(q['answer'],cn*.85,en*.85)+change
        if q.get('required'):slow_required+=slow
        pool.append(dict(slow_estimated_s=slow,index=i,pages=pages,estimated_s=sec,required=q.get('required',False),question=q['question']))
    explicit=sum(t['allocated_s'] for t in timeline if t['role']=='qa')
    limit=reserve or explicit
    for r in sorted(pool,key=lambda r:not r['required']):
        if outside:r['slot']='outside'
        elif used+r['estimated_s']<=limit:
            r['slot']='live';used+=r['estimated_s']
        else:
            r['slot']='backup'
            if r['required']:issues.append(f"required Q{r['index']} exceeds the Q&A budget by {used+r['estimated_s']-limit} s")
    for v in sorted(pool,key=lambda k:not k['required']):
        take=v['slot']=='live' and (v['required'] or slow_total+v['slow_estimated_s']<=limit)
        v['slow_slot']='outside' if outside else ('live' if take else 'backup')
        if take:slow_total+=v['slow_estimated_s']
    cards=['# '+ir['title'],ir['audience']['role']+' · '+ir['audience'].get('goal','')]
    cuts=[];elapsed=0
    for t,s in zip(timeline,slides):
        cut=s.get('optional','')
        require(not cut or s['notes'].count(cut)==1,'optional must occur exactly once in notes')
        text=s['notes'].replace(cut,'',1).strip() if cut else s['notes']
        require(text,'cannot cut the entire script')
        for word in s.get('defines',[]):
            if word not in text+' '+s['title']+' '+str(s.get('bullets',[]))+' '+s.get('key_message',''):
                issues.append(f"page {t['page']} defined term absent after cuts: {word}")
        cost=estimate(text+' '+s.get('transition',''),cn*.85,en*.85)+s.get('pause_seconds',2)
        if t['start_s'] is not None:elapsed+=cost
        cuts.append(dict(page=t['page'],cut=cut,slow_after_cut_s=cost,slow_saving_s=t['slow_estimate_s']-cost,over_page_s=max(0,cost-t['allocated_s'])))
        cards.extend(['## '+s['cue']+' · '+s['title'],text])
        if s.get('transition'):cards.append('→ '+s['transition'])
        if cut:cards.append(('> 赶时间时可略去「' if zh else '> Optional “')+cut+('」' if zh else '”'))
    if pool:cards.append('## '+('问答安排' if zh else 'Q&A'))
    if pool and not outside:
        chosen=', '.join('Q'+str(v['index']) for v in pool if v['slow_slot']=='live')
        cards.append(('慢速时优先保留 ' if zh else 'Keep at slower pace ')+(chosen or '—')+' · '+str(slow_total)+' s')
        if slow_required>limit:cards.append(('慢速必答预计超时 ' if zh else 'Slow required Q&A exceeds reserve by ')+str(slow_required-limit)+' s')
    for q,v in zip(ir.get('questions',[]),pool):
        title={'live':'现场','backup':'备选','outside':'场外'}[v['slot']] if zh else v['slot']
        cards.extend([f"### Q{v['index']} · {title} · {v['estimated_s']} s · "+', '.join('p.'+str(j) for j in v['pages']),v['question'],q['answer']])
    (out/'cue_cards.md').write_text('\n\n'.join(cards),encoding='utf8')
    dump(out/'delivery_plan.json',dict(estimated_only=True,slow_qa_live_s=slow_total,slow_required_overrun_s=0 if outside else max(0,slow_required-limit),qa_budget_s=limit,qa_live_s=used,qa_spare_s=limit-used,
        switch_s=change,questions=pool,slow_talk_s_after_cuts=elapsed,slow_overrun_s=max(0,elapsed-round(ir['duration_minutes']*60)+reserve),pages=cuts,issues=issues))
    return issues
