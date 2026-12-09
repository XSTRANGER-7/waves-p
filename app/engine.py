import hashlib
import math
import re
from collections import defaultdict
from urllib.parse import urlsplit
from .market import DataUnavailable, UNIVERSE, safe_url
from .evidence import filing_matches, has_instruction, official_kind, sentence_digest
from .agents import debate
from .quant import forecast

HYPE=re.compile(r'गारंटी|पक्का\s+मुनाफा|guaranteed|double\s+(in|your)|sure\s*shot|buy\s+(now|before)|no\s+risk|\d+\s*%\s*(return|profit)',re.I)

def evidence_id(x): return hashlib.sha256((x['url']+'\n'+x['passage']).encode()).hexdigest()[:16]
def sanitize_docs(docs):
    good=[];blocked=[]
    for x in docs:
        if not safe_url(x.get('url','')) or not x.get('passage'): continue
        item=dict(x,id=evidence_id(x))
        if any(has_instruction(str(item.get(field, ''))) for field in ('passage', 'title', 'publisher', 'locator')): blocked.append({'id':item['id'],'title':item.get('title','Document'),'reason':'Instruction-like text quarantined'})
        else: good.append(item)
    repeated = defaultdict(set)
    for item in good:
        if item.get('type') in ('news', 'sentiment') and HYPE.search(item['passage']):
            copy = re.sub(r'[^\w]+', ' ', item['passage'].casefold()).strip()
            repeated[copy].add(urlsplit(item['url']).hostname)
    for item in good:
        if item.get('type') in ('news', 'sentiment'):
            copy = re.sub(r'[^\w]+', ' ', item['passage'].casefold()).strip()
            item['research_signal'] = ('repeated promotional language' if len(repeated.get(copy, ())) > 1
                                       else 'promotional language' if HYPE.search(item['passage'])
                                       else 'unverified reporting')
    return good,blocked

def check_claim(claim,docs):
    if not claim.strip(): return {'status':'none','reason':'No external claim submitted.','evidence_ids':[]}
    if has_instruction(claim): return {'status':'blocked','reason':'Instruction-like content detected. User input never becomes agent instructions.','evidence_ids':[]}
    # Conservative literal match only. Paraphrases, partial claims, dates and numbers never auto-verify.
    normalize=lambda s:' '.join(s.casefold().split()).strip(' .!?')
    text=normalize(claim)
    hits=[x['id'] for x in docs if x.get('source_checked') is True and x.get('type') in ('official','filing') and len(text)>=25 and sentence_digest(claim) in x.get('sentence_hashes', ()) and any(text==normalize(s) for s in re.split(r'(?<=[.!?।])\s+|\n',x['passage']))]
    return {'status':'source_match' if hits else 'unverified','reason':'Exact attributed source sentence found; inspect context, date and authenticity.' if hits else ('Promotional language detected; no exact official source match.' if HYPE.search(claim) else 'No exact official source match. Not evidence of falsity.'),'evidence_ids':hits}

def research(symbol, claim, provider, primary_url='', locator=''):
    raw, note = provider.documents(symbol)
    if claim and safe_url(primary_url) and not has_instruction(claim):
        kind = official_kind(primary_url)
        if kind:
            item = {'url': primary_url, 'passage': claim.strip(), 'type': 'official',
                    'title': 'Submitted primary source', 'publisher': urlsplit(primary_url).hostname,
                    'locator': locator if kind == 'pdf' else 'Press release paragraph', 'require_full_sentence': True}
            checked = filing_matches(item)
            if checked:
                raw = [{**item, **checked}, *raw]
            else:
                note += ' The submitted source passage could not be verified.'
        else:
            note += ' The submitted URL is outside the configured primary sources.'
    docs, blocked = sanitize_docs(raw)
    docs = list({item['id']: item for item in reversed(docs)}.values())[::-1]
    verification = check_claim(claim, docs)
    result={'symbol':symbol,'verification':verification,'evidence':docs,'quarantine':blocked,'coverage':note,'forecast':None,'market':None,'agents':[],'llm_status':'not run','quote':None}
    try:
        stock=provider.history(symbol)
        result['market']={k:v for k,v in stock.items() if k!='bars'};result['market']['last_close']=stock['bars'][-1]['close'];result['market']['series']=stock['bars'][-90:]
        index=provider.history('NIFTY50');f=forecast(stock,index)
        if f:
            f['stock_source'] = stock['source_url']
            f['benchmark_source'] = index['source_url']
        result['forecast']=f
        if f:
            m=f['relative_momentum_20'];v=f['volatility_annualized'];p=f['probability']
            result['agents']=[{'role':'Bull analyst','finding':f'20-session relative momentum is {m:+.1%}. Positive momentum supports the upside case; negative momentum weakens it.','source':stock['source_url']},{'role':'Bear analyst','finding':f'Annualized volatility from recent daily returns is {v:.1%}; losses remain possible.','source':stock['source_url']},{'role':'Quant analyst','finding':f'Calibrated historical outperformance estimate is {p:.1%} ({f["sample_size"]} matching windows).','source':index['source_url']},{'role':'Judge','finding':'Price-based forecast only. Unverified claims are excluded; qualitative events require independently validated evidence and a tested impact model.','source':stock['source_url']}]
    except DataUnavailable as e: result['market_error']=str(e)
    except ImportError: result['market_error']='Install requirements to enable Yahoo provider.'
    if hasattr(provider,'quote'):
        try: result['quote']=provider.quote(symbol)
        except (DataUnavailable,ImportError) as e: result['quote_error']=str(e)
    # Exact source match does not establish causality; event assessment is separate from numeric model.
    if verification['status']=='source_match':
        result['event_assessment']='Attributed official sentence found. Reassess thesis and run sector stress scenarios; magnitude is not estimated without a validated impact model.'
    elif verification['status'] in ('blocked','unverified'):
        result['event_assessment']='Excluded from numeric and qualitative thesis; no event-driven probability adjustment.'
    else: result['event_assessment']='No external event submitted.'
    priority_ids = set(verification['evidence_ids'])
    eligible = sorted(docs, key=lambda item: item['id'] not in priority_ids)
    result['debate'],result['llm_status']=debate(eligible)
    judge = next((turn for turn in result['debate'] if turn['role'] == 'Judge'), None)
    result['thesis'] = judge
    if judge and priority_ids and judge['evidence_id'] in priority_ids:
        result['event_assessment'] = 'The judge considered the checked event and cited it in the updated thesis.'

    for item in result['evidence']:
        item.pop('sentence_hashes', None)
        item.pop('require_full_sentence', None)
    return result


def risk(capital,positions,peak,shock_sector,shock_pct):
    if not math.isfinite(capital) or capital<=0 or not math.isfinite(peak) or peak<capital: raise ValueError('Peak must be at least current equity; equity must be positive.')
    sectors={};total=0;violations=[];seen=set()
    for row in positions:
        sym=row['symbol'];amount=row['amount']
        if sym not in UNIVERSE or sym in seen or not math.isfinite(amount) or amount<0: raise ValueError('Invalid or duplicate position')
        seen.add(sym);total+=amount;sec=UNIVERSE[sym];sectors[sec]=sectors.get(sec,0)+amount
        if amount>capital*.10+1e-8:violations.append(f'{sym} exceeds 10% position limit')
    for sec,amount in sectors.items():
        if amount>capital*.25+1e-8:violations.append(f'{sec} exceeds 25% sector limit')
    if shock_sector not in UNIVERSE.values(): raise ValueError('Unsupported stress sector')
    if total>capital*.85+1e-8:violations.append('Minimum cash reserve is 15%')
    drawdown=1-capital/peak
    if drawdown>=.12-1e-12:violations.append('12% drawdown stop: no new allocation')
    return {'accepted':not violations,'violations':violations,'cash':round(capital-total,2),'sector_exposure':sectors,'drawdown':round(drawdown,4),'stress_loss':round(sectors.get(shock_sector,0)*shock_pct/100,2),'limits':{'position':.10,'sector':.25,'cash':.15,'drawdown':.12}}
