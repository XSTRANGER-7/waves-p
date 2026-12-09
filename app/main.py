import os,sqlite3,json,secrets,hashlib
from pathlib import Path
from datetime import date, datetime, timezone
from typing import Literal
from dotenv import load_dotenv
from fastapi import FastAPI,Request,Response,HTTPException
from fastapi.responses import FileResponse,JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field,ConfigDict
from .market import Provider,UNIVERSE,DataUnavailable
from .engine import research,risk
from . import accounts, paper
from .shock import scenario
from .imported_history import ImportedHistory
from contextlib import asynccontextmanager, closing, contextmanager
load_dotenv()
@asynccontextmanager
async def lifespan(application):
    if os.getenv('PUBLIC_MODE', '').lower() == 'true':
        required = {'REQUIRE_ACCOUNT': 'true', 'COOKIE_SECURE': 'true',
                    'MARKET_PROVIDER': 'gateway', 'MARKET_DATA_PERMISSION': 'licensed'}
        unset = [key for key, value in required.items() if os.getenv(key, '').lower() != value]
        if not os.getenv('MARKET_GATEWAY_TOKEN') or not os.getenv('MARKET_GATEWAY_URL'):
            unset.append('licensed gateway credentials')
        if not os.getenv('APP_ORIGIN', '').startswith('https://'):
            unset.append('HTTPS APP_ORIGIN')
        if unset:
            raise RuntimeError('Public mode requires ' + ', '.join(unset))
    yield

app=FastAPI(title='Clarivest',version='0.2.0',lifespan=lifespan)
BASE=Path(__file__).parent
app.mount('/assets',StaticFiles(directory=BASE/'static'),name='assets')

@contextmanager
def db():
    c=sqlite3.connect(os.getenv('DATABASE_PATH','clarivest.sqlite3'),timeout=10);c.row_factory=sqlite3.Row
    c.execute('PRAGMA journal_mode=WAL');c.execute('CREATE TABLE IF NOT EXISTS forecasts (id TEXT PRIMARY KEY, owner TEXT, symbol TEXT, created TEXT, payload TEXT, outcome TEXT)');c.execute('CREATE TABLE IF NOT EXISTS portfolios (owner TEXT PRIMARY KEY, payload TEXT)');accounts.initialize(c)
    c.execute('CREATE TABLE IF NOT EXISTS forecast_issues (owner TEXT, symbol TEXT, as_of TEXT, model TEXT, forecast_id TEXT, PRIMARY KEY(owner,symbol,as_of,model))')
    c.execute('CREATE TABLE IF NOT EXISTS paper_books (owner TEXT PRIMARY KEY, version INTEGER, payload TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS paper_events (owner TEXT, version INTEGER, created TEXT, payload TEXT, PRIMARY KEY(owner, version))')
    with closing(c), c:
        yield c

def owner(request,response):
    with db() as connection:
        user = accounts.active(connection, request)
    if user:
        return 'account:' + user['id']
    if os.getenv('REQUIRE_ACCOUNT', '').lower() == 'true':
        raise HTTPException(401, 'Sign in to use this workspace')
    token=request.cookies.get('clarivest_session','')
    if len(token)!=64 or any(x not in '0123456789abcdef' for x in token):
        token=secrets.token_hex(32);response.set_cookie('clarivest_session',token,httponly=True,samesite='strict',secure=os.getenv('COOKIE_SECURE','false').lower()=='true',max_age=60*60*24*30)
    return hashlib.sha256(token.encode()).hexdigest()

@app.middleware('http')
async def guard(request,call_next):
    if request.method=='POST':
        if request.headers.get('content-type', '').split(';', 1)[0] != 'application/json':
            return JSONResponse({'detail':'Use application/json'},415)
        if request.headers.get('transfer-encoding'):
            return JSONResponse({'detail':'A bounded request body is required'},411)

        origin=request.headers.get('origin');host=request.headers.get('host','')
        public_origin = os.getenv('APP_ORIGIN', '').rstrip('/')
        origins = (public_origin,) if public_origin else ('http://'+host,'https://'+host)
        if origin and origin not in origins:return JSONResponse({'detail':'Cross-origin write rejected'},403)
        try:
            if int(request.headers.get('content-length','0'))>100000:return JSONResponse({'detail':'Request too large'},413)
        except ValueError:return JSONResponse({'detail':'Invalid length'},400)
    response=await call_next(request);response.headers['X-Content-Type-Options']='nosniff'
    if request.url.path.startswith('/api/'):
        response.headers['Cache-Control'] = 'no-store'
    if os.getenv('PUBLIC_MODE', '').lower() == 'true':
        response.headers['Strict-Transport-Security'] = 'max-age=31536000'
    response.headers['Referrer-Policy']='no-referrer';response.headers['X-Frame-Options']='DENY';response.headers['Content-Security-Policy']="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; frame-ancestors 'none'";return response

class ResearchInput(BaseModel):
    model_config=ConfigDict(extra='forbid')
    symbol:str=Field(max_length=20);claim:str=Field(default='',max_length=4000)
    language:Literal['en','hi']='en'
    primary_url:str=Field(default='',max_length=2048)
    locator:str=Field(default='',max_length=120)
class Position(BaseModel):
    symbol:str;amount:float=Field(ge=0,le=1e9,allow_inf_nan=False)
class RiskInput(BaseModel):
    capital:float=Field(gt=0,le=1e10,allow_inf_nan=False);peak:float=Field(gt=0,le=1e10,allow_inf_nan=False);positions:list[Position]=Field(max_length=12);shock_sector:str='Financials';shock_pct:float=Field(default=20,ge=0,le=100,allow_inf_nan=False)
@app.get('/')
def index():return FileResponse(BASE/'static'/'index.html')
@app.get('/api/status')
def status(request:Request,response:Response):
    if os.getenv('REQUIRE_ACCOUNT', '').lower() != 'true': owner(request,response)
    p=Provider();return {'provider':p.mode,'permission':p.permission,'universe':UNIVERSE,'note':'Education only. No real trades. Data freshness depends on provider.'}
class DeskInput(ResearchInput):
    history_csv: str = Field(default='', max_length=65000)


@app.post('/api/research')
def run(inp:DeskInput,request:Request,response:Response):
    who=owner(request,response);symbol=inp.symbol.upper()
    if symbol not in UNIVERSE:raise HTTPException(422,'Unsupported symbol')
    with db() as connection:
        permitted = accounts.reserve(connection, 'research:' + (request.client.host if request.client else 'unknown'), 24, 600)
    if not permitted:
        raise HTTPException(429, 'Research limit reached. Retry later.')
    try:
        source = ImportedHistory(inp.history_csv) if inp.history_csv.strip() else Provider()
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
    result = research(symbol, inp.claim, source, inp.primary_url, inp.locator)
    f = result['forecast']
    if isinstance(source, ImportedHistory):
        result['imported_history'] = True
        result['forecast'] = None
        result['historical_estimate'] = f
        result['forecast_message'] = 'Estimate from your CSV. The forecast ledger uses the connected market feed.'
        result['explanation'] = explanation(result['verification']['status'], f is not None, inp.language)
        return result
    if f and not 0 <= (datetime.now(timezone.utc).date() - date.fromisoformat(f['as_of'])).days <= 7:
        result['historical_estimate'] = result.pop('forecast')
        result['forecast'] = None
        result['forecast_message'] = 'A dated estimate is available, but current forecast issuance requires recent closes.'
        f = None
    result['explanation'] = explanation(result['verification']['status'], f is not None, inp.language)
    if f:
        key=secrets.token_hex(12);created=datetime.now(timezone.utc).isoformat()
        with db() as c:
            identity = (who, symbol, f['as_of'], f['model_version'])
            issued = c.execute('INSERT OR IGNORE INTO forecast_issues VALUES (?,?,?,?,?)', (*identity, key))
            if issued.rowcount:
                c.execute('INSERT INTO forecasts VALUES (?,?,?,?,?,NULL)', (key, who, symbol, created, json.dumps(f)))
            else:
                existing = c.execute('SELECT forecasts.id, forecasts.payload FROM forecast_issues JOIN forecasts ON forecast_id=forecasts.id WHERE forecast_issues.owner=? AND forecast_issues.symbol=? AND as_of=? AND model=?', identity).fetchone()
                key, payload = existing
                result['forecast'] = json.loads(payload)
        result['forecast_id']=key
    return result
@app.get('/api/forecasts')
def ledger(request:Request,response:Response):
    who=owner(request,response)
    with db() as c:rows=c.execute('SELECT id,symbol,created,payload,outcome FROM forecasts WHERE owner=? ORDER BY created DESC LIMIT 100',(who,)).fetchall()
    return [{'id':r['id'],'symbol':r['symbol'],'created':r['created'],**json.loads(r['payload']),'outcome':json.loads(r['outcome']) if r['outcome'] else None} for r in rows]
@app.post('/api/forecasts/evaluate')
def evaluate(request:Request,response:Response):
    who=owner(request,response);p=Provider();count=0
    with db() as c:rows=c.execute('SELECT * FROM forecasts WHERE owner=? AND outcome IS NULL LIMIT 30',(who,)).fetchall()
    if not rows:return {'evaluated':0}
    try:
        index=p.history('NIFTY50');cache={};b={x['date']:x['close'] for x in index['bars']}
        for r in rows:
            f=json.loads(r['payload']);sym=r['symbol']
            if sym not in cache:cache[sym]=p.history(sym)
            s={x['date']:x['close'] for x in cache[sym]['bars']};dates=sorted(d for d in s.keys()&b.keys() if d>f['as_of'])
            if len(dates)<f['horizon_sessions'] or f['as_of'] not in s or f['as_of'] not in b:continue
            end=dates[f['horizon_sessions']-1]
            if end < r['created'][:10]:
                continue
            stock_return = s[end] / s[f['as_of']] - 1
            benchmark_return = b[end] / b[f['as_of']] - 1
            y = int(stock_return > benchmark_return)
            out = {'date': end, 'outperformed': bool(y), 'brier': round((f['probability'] - y)**2, 5),
                   'stock_return': round(stock_return, 6), 'benchmark_return': round(benchmark_return, 6),
                   'anchor_revised': f['stock_start'] != s[f['as_of']] or f['index_start'] != b[f['as_of']]}
            with db() as c:
                changed = c.execute('UPDATE forecasts SET outcome=? WHERE id=? AND owner=? AND outcome IS NULL',(json.dumps(out),r['id'],who))
                count += changed.rowcount
    except DataUnavailable as e:raise HTTPException(503,str(e))
    return {'evaluated':count}
@app.post('/api/risk')
def check(inp:RiskInput,request:Request,response:Response):
    who=owner(request,response)
    try:result=risk(inp.capital,[x.model_dump() for x in inp.positions],inp.peak,inp.shock_sector,inp.shock_pct)
    except ValueError as e:raise HTTPException(422,str(e))
    if result['accepted']:
        with db() as c:c.execute('INSERT INTO portfolios VALUES (?,?) ON CONFLICT(owner) DO UPDATE SET payload=excluded.payload',(who,json.dumps(inp.model_dump())))
    return result
@app.get('/api/portfolio')
def portfolio(request:Request,response:Response):
    who=owner(request,response)
    with db() as c:r=c.execute('SELECT payload FROM portfolios WHERE owner=?',(who,)).fetchone()
    return json.loads(r['payload']) if r else None


class Credentials(BaseModel):
    model_config = ConfigDict(extra='forbid')
    username: str = Field(min_length=3, max_length=48)
    password: str = Field(min_length=12, max_length=128)


@app.get('/healthz')
def health():
    return {'status': 'ok'}


@app.get('/api/account')
def account(request: Request):
    with db() as c:
        row = accounts.active(c, request)
    return {'username': row['username'] if row else None, 'required': os.getenv('REQUIRE_ACCOUNT', '').lower() == 'true'}


@app.post('/api/account/{action}')
def authenticate(action: Literal['register', 'login'], inp: Credentials, request: Request, response: Response):
    username = inp.username.strip().lower()
    if not accounts.NAME.fullmatch(username):
        raise HTTPException(422, 'Choose a valid username')
    client = request.client.host if request.client else 'unknown'
    with db() as c:
        allowed = accounts.reserve(c, 'auth-ip:' + client, 20, 900)
        allowed_name = accounts.reserve(c, 'auth-name:' + username, 8, 900)
    if not allowed or not allowed_name:
        raise HTTPException(429, 'Too many attempts. Retry later.')
    with db() as c:
        if action == 'register':
            if os.getenv('ALLOW_REGISTRATION', 'true').lower() != 'true':
                raise HTTPException(403, 'Registration is closed')
            salt = secrets.token_bytes(16)
            user_id = secrets.token_hex(16)
            hashed = accounts.password_hash(inp.password, salt)
            try:
                c.execute('INSERT INTO users VALUES (?,?,?,?)', (user_id, username, salt, hashed))
            except sqlite3.IntegrityError:
                raise HTTPException(409, 'Username unavailable')
        else:
            row = c.execute('SELECT * FROM users WHERE username=?', (username,)).fetchone()
            if not accounts.credentials_match(row, inp.password):
                raise HTTPException(401, 'Invalid credentials')
            user_id = row['id']
        accounts.new_session(c, request, response, user_id)
    return {'username': username}


@app.post('/api/logout')
def logout(request: Request, response: Response):
    with db() as c:
        c.execute('DELETE FROM sessions WHERE token_hash=?',
                  (accounts.digest(request.cookies.get(accounts.ACCOUNT_COOKIE, '')),))
    response.delete_cookie(accounts.ACCOUNT_COOKIE, httponly=True, samesite='strict',
                           secure=os.getenv('COOKIE_SECURE', '').lower() == 'true')
    return {'username': None}


def explanation(status, has_forecast, language):
    if language == 'hi':
        claim = {'none': 'कोई दावा नहीं दिया गया।', 'blocked': 'संदिग्ध निर्देशों वाला दावा अलग रखा गया।',
                 'unverified': 'दावे का प्राथमिक स्रोत में हूबहू मिलान नहीं मिला।',
                 'source_match': 'दावे का वाक्य मूल दस्तावेज़ में मिला। संदर्भ और तारीख देखें।'}[status]
        quant = ('अनुमान अगले 20 कारोबारी सत्रों में निफ्टी 50 से बेहतर प्रदर्शन की संभावना दिखाता है।'
                 if has_forecast else 'पर्याप्त मूल्य इतिहास उपलब्ध नहीं है।')
    else:
        claim = {'none': 'No claim was submitted.', 'blocked': 'The claim was quarantined.',
                 'unverified': 'A checked primary source did not match the claim.',
                 'source_match': 'The sentence appears in a checked filing. Review its context and date.'}[status]
        quant = ('The estimate concerns performance relative to Nifty 50 over the next 20 trading sessions.'
                 if has_forecast else 'A forecast requires enough eligible price history.')
    return {'language': language, 'claim': claim, 'forecast': quant}


class ShockInput(ResearchInput):
    mode: Literal['hypothetical', 'reported'] = 'reported'
    market_move: float = Field(default=0, ge=-.25, le=.25, allow_inf_nan=False)


@app.post('/api/shock')
def shock(inp: ShockInput, request: Request, response: Response):
    owner(request, response)
    symbol = inp.symbol.upper()
    if symbol not in UNIVERSE:
        raise HTTPException(422, 'Unsupported symbol')
    with db() as c:
        permitted = accounts.reserve(c, 'research:' + (request.client.host if request.client else 'unknown'), 24, 600)
    if not permitted:
        raise HTTPException(429, 'Research limit reached. Retry later.')
    source = Provider()
    result = research(symbol, inp.claim, source, inp.primary_url, inp.locator)
    result['scenario'] = scenario(result, source, inp.market_move, inp.mode)
    result['explanation'] = explanation(result['verification']['status'], result['forecast'] is not None, inp.language)
    return result


class Target(BaseModel):
    model_config = ConfigDict(extra='forbid')
    symbol: str
    weight: float = Field(ge=0, le=1, allow_inf_nan=False)


class Rebalance(BaseModel):
    model_config = ConfigDict(extra='forbid')
    initial_capital: float = Field(gt=0, le=1e9, allow_inf_nan=False)
    positions: list[Target] = Field(max_length=12)
    shock_sector: str = 'Financials'
    shock_pct: float = Field(default=20, ge=0, le=100, allow_inf_nan=False)


def paper_book(who):
    with db() as c:
        row = c.execute('SELECT payload FROM paper_books WHERE owner=?', (who,)).fetchone()
    return json.loads(row['payload']) if row else None


@app.post('/api/paper/rebalance')
def rebalance(inp: Rebalance, request: Request, response: Response):
    who = owner(request, response)
    book = paper_book(who)
    try:
        assessment, updated = paper.rebalance(book, Provider(), inp.initial_capital,
                                             [row.model_dump() for row in inp.positions],
                                             inp.shock_sector, inp.shock_pct)
    except DataUnavailable as error:
        raise HTTPException(503, str(error)) from error
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
    if updated:
        payload = json.dumps(updated)
        created = datetime.now(timezone.utc).isoformat()
        try:
            with db() as c:
                if book:
                    original = c.execute('SELECT payload FROM paper_books WHERE owner=? AND version=?',
                                         (who, book['version'])).fetchone()
                    if not original or json.loads(original['payload']) != book:
                        raise HTTPException(409, 'Portfolio changed. Refresh and retry.')
                    changed = c.execute('UPDATE paper_books SET version=?,payload=? WHERE owner=? AND version=? AND payload=?',
                                        (updated['version'], payload, who, book['version'], original['payload']))
                    if not changed.rowcount:
                        raise HTTPException(409, 'Portfolio changed. Refresh and retry.')
                else:
                    c.execute('INSERT INTO paper_books VALUES (?,?,?)', (who, updated['version'], payload))
                c.execute('INSERT INTO paper_events VALUES (?,?,?,?)', (who, updated['version'], created, payload))
        except sqlite3.IntegrityError as error:
            raise HTTPException(409, 'Portfolio changed. Refresh and retry.') from error
    return {'risk': assessment, 'book': updated}


@app.post('/api/paper/mark')
def mark_portfolio(request: Request, response: Response):
    who = owner(request, response)
    book = paper_book(who)
    if not book:
        return None
    try:
        mark = paper.mark(book, Provider(), {})
    except DataUnavailable as error:
        raise HTTPException(503, str(error)) from error
    if mark['peak'] > book['peak']:
        book['peak'] = mark['peak']
        with db() as c:
            row = c.execute('SELECT payload FROM paper_books WHERE owner=? AND version=?',
                            (who, book['version'])).fetchone()
            if row and json.loads(row['payload'])['peak'] < mark['peak']:
                c.execute('UPDATE paper_books SET payload=? WHERE owner=? AND payload=?',
                          (json.dumps(book), who, row['payload']))
    return mark
