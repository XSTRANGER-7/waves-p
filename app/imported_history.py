"""Parse one request-scoped, user-supplied history without publishing a quote."""
import csv
import io
import math
from datetime import date, datetime, timezone

from .market import BENCHMARK


class ImportedHistory:
    mode = 'imported'

    def __init__(self, text):
        self.stock = []
        self.index = []
        seen = set()
        today = datetime.now(timezone.utc).date()
        reader = csv.reader(io.StringIO(text.lstrip(chr(0xfeff))), strict=True)
        try:
            header = next(reader, [])
            if [column.strip().lower() for column in header] != ['date', 'stock_close', 'nifty_close']:
                raise ValueError('Use the CSV header date,stock_close,nifty_close.')
            for number, row in enumerate(reader, start=2):
                if not row:
                    continue
                if len(self.stock) == 2000:
                    raise ValueError('Use at most 2,000 rows.')
                try:
                    day, stock, nifty = row
                    day = date.fromisoformat(day.strip())
                    prices = float(stock), float(nifty)
                    if day > today or day in seen or not all(math.isfinite(p) and 1e-6 <= p <= 1e9 for p in prices):
                        raise ValueError()
                except ValueError as error:
                    raise ValueError(f'Check CSV row {number} for a duplicate or future date, or an invalid price.') from error
                seen.add(day)
                for series, close in zip((self.stock, self.index), prices):
                    series.append({'date': day.isoformat(), 'close': close})
        except csv.Error as error:
            raise ValueError('The history file is not valid CSV.') from error
        if len(self.stock) < 2:
            raise ValueError('Provide at least two matching closing-price dates.')
        for series in (self.stock, self.index):
            series.sort(key=lambda row: row['date'])

    def documents(self, symbol):
        return [], 'You supplied the price history. An official filing or RBI release can verify a claim.'

    def history(self, symbol):
        bars = self.index if symbol == BENCHMARK else self.stock
        return {'bars': bars, 'as_of': bars[-1]['date'], 'provider': 'User-supplied CSV',
                'kind': 'Imported daily closes', 'source_url': None}
