import os, math, re
from datetime import datetime, timezone
from urllib.parse import urlparse
import httpx

UNIVERSE = {'RELIANCE':'Energy','TCS':'IT','INFY':'IT','HDFCBANK':'Financials','ICICIBANK':'Financials','SBIN':'Financials','ITC':'Consumer','HINDUNILVR':'Consumer','LT':'Industrials','BHARTIARTL':'Telecom','MARUTI':'Auto','SUNPHARMA':'Healthcare'}
BENCHMARK='NIFTY50'
class DataUnavailable(Exception): pass

def utcnow(): return datetime.now(timezone.utc).isoformat()
def safe_url(s):
    try:
        u=urlparse(s)
        return u.scheme=='https' and bool(u.hostname) and not u.username and not u.password
    except Exception: return False

def normalize_bars(items):
    out={}
    for item in items:
        try:
            date=str(item['date'])[:10]; datetime.strptime(date,'%Y-%m-%d')
            close=float(item['close'])
            if math.isfinite(close) and close>0: out[date]=close
        except (ValueError,TypeError,KeyError): continue
    return [{'date':k,'close':v} for k,v in sorted(out.items())]

class Provider:
    def __init__(self):
        self.mode=os.getenv('MARKET_PROVIDER','disabled')
        self.permission=os.getenv('MARKET_DATA_PERMISSION','')
    def gateway(self,path,params):
        base=os.getenv('MARKET_GATEWAY_URL','').rstrip('/')
        if not safe_url(base) or self.permission!='licensed': raise DataUnavailable('A licensed HTTPS gateway must be configured.')
        try:
            r=httpx.get(base+path,params=params,headers={'Authorization':'Bearer '+os.getenv('MARKET_GATEWAY_TOKEN','')},timeout=15,follow_redirects=False);r.raise_for_status();return r.json()
        except (httpx.HTTPError,ValueError): raise DataUnavailable('Licensed market gateway unavailable.')
    def history(self,symbol):
        if symbol not in UNIVERSE and symbol!=BENCHMARK: raise DataUnavailable('Unsupported symbol')
        if self.mode=='gateway':
            raw=self.gateway('/history',{'symbol':symbol,'period':'5y'});bars=normalize_bars(raw.get('bars',[]));source=raw.get('source_url',''); label=raw.get('provider','Licensed provider');kind='historical / end-of-day'
            if not safe_url(source): raise DataUnavailable('Missing provider provenance.')
        elif self.mode=='yahoo' and self.permission=='private':
            import yfinance as yf
            ticker='^NSEI' if symbol==BENCHMARK else symbol+'.NS'
            try:
                df=yf.Ticker(ticker).history(period='5y',auto_adjust=True,timeout=12)
                bars=normalize_bars([{'date':str(i.date()),'close':r['Close']} for i,r in df.iterrows()])
            except Exception: raise DataUnavailable('Yahoo history unavailable. Check network and provider access.')
            source='https://finance.yahoo.com/quote/'+ticker+'/history/';label='Yahoo Finance via yfinance (private use)';kind='adjusted daily history; not streaming'
        else: raise DataUnavailable('Market data is disabled. Configure a permitted provider in .env.')
        if len(bars)<90: raise DataUnavailable('Insufficient history from provider.')
        return {'symbol':symbol,'bars':bars,'source_url':source,'provider':label,'kind':kind,'as_of':bars[-1]['date'],'fetched_at':utcnow()}
    def quote(self,symbol):
        if symbol not in UNIVERSE: raise DataUnavailable('Unsupported symbol')
        if self.mode=='gateway':
            raw=self.gateway('/quote',{'symbol':symbol})
            try:
                price=float(raw['price']); stamp=str(raw['as_of']); dt=datetime.fromisoformat(stamp.replace('Z','+00:00'))
                if not math.isfinite(price) or price<=0 or dt.tzinfo is None or not safe_url(raw['source_url']): raise ValueError()
            except (KeyError,TypeError,ValueError): raise DataUnavailable('Invalid quote or provenance')
            return {'price':price,'as_of':stamp,'source_url':raw['source_url'],'provider':str(raw.get('provider','Licensed gateway')),'kind':str(raw.get('kind','provider quote; latency unspecified')),'fetched_at':utcnow()}
        if self.mode=='yahoo' and self.permission=='private':
            import yfinance as yf
            try:
                ticker=symbol+'.NS';df=yf.Ticker(ticker).history(period='5d',interval='1m',auto_adjust=False,timeout=12).dropna(subset=['Close']);price=float(df['Close'].iloc[-1]);stamp=df.index[-1].isoformat()
                if not math.isfinite(price) or price<=0: raise ValueError()
                return {'price':price,'as_of':stamp,'source_url':'https://finance.yahoo.com/quote/'+ticker+'/','provider':'Yahoo Finance via yfinance','kind':'latest available 1-minute bar; may be delayed or market closed','fetched_at':utcnow()}
            except Exception: raise DataUnavailable('Intraday bar unavailable')
        raise DataUnavailable('Quote provider disabled')
    def documents(self,symbol):
        # Public deployment must use a licensed gateway that returns exact attributed passages.
        if self.mode=='gateway':
            try: raw=self.gateway('/evidence',{'symbol':symbol})
            except DataUnavailable: return [], 'Evidence provider unavailable'
            records=[]
            for x in raw.get('items',[])[:40]:
                if not isinstance(x,dict) or not safe_url(x.get('url','')) or not x.get('passage') or not x.get('published_at'): continue
                try: datetime.fromisoformat(str(x['published_at']).replace('Z','+00:00'))
                except ValueError: continue
                if x.get('type') not in ('filing','news','sentiment','official'): continue
                records.append({k:str(x.get(k,''))[:(4000 if k=='passage' else 500) ] for k in ('url','title','passage','published_at','type','publisher','locator')})
            return records,'Licensed gateway; publisher and passages require provenance review'
        if self.mode=='yahoo' and self.permission=='private':
            try:
                import yfinance as yf
                records=[]
                for item in yf.Ticker(symbol+'.NS').get_news(count=15):
                    c=item.get('content',item); url=(c.get('canonicalUrl') or c.get('clickThroughUrl') or {}).get('url','');stamp=c.get('pubDate','');passage=c.get('summary') or c.get('title','')
                    if not safe_url(url) or not stamp or not passage:continue
                    records.append({'url':url,'title':c.get('title','News'),'passage':passage,'published_at':stamp,'type':'news','publisher':(c.get('provider') or {}).get('displayName','Yahoo Finance'),'locator':'Provider headline/summary, not full article'})
                return records,'Private-use Yahoo news headlines/summaries; not official filings or verified sentiment.'
            except Exception:return [],'Private news feed unavailable; no official evidence.'
        return [],'No authorized filings/news/sentiment adapter configured; claims cannot be verified from prices alone.'
