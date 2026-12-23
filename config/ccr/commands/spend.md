---
description: Show live DeepInfra balance and recent CCR token usage from usage.sqlite
---

Run this exact command via Bash and show the output verbatim (no extra commentary):

```bash
python -c "
import json, os, sqlite3, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ccr = Path(os.environ['APPDATA']) / 'claude-code-router' if os.name == 'nt' else Path.home() / '.claude-code-router'
cfg = json.loads(sqlite3.connect(str(ccr / 'config.sqlite')).execute(\"SELECT value_json FROM app_config WHERE key='default'\").fetchone()[0])
di = next(p for p in cfg['Providers'] if p['name'] == 'deepinfra')
req = urllib.request.Request('https://api.deepinfra.com/payment/checklist', headers={'Authorization': f\"Bearer {di['api_key']}\"})
info = json.loads(urllib.request.urlopen(req, timeout=8).read().decode())
credit = -float(info.get('stripe_balance') or 0)
recent = float(info.get('recent') or 0)
rem = credit - recent
print(f'DeepInfra Balance: ${rem:.2f} left (credit ${credit:.2f} - recent ${recent:.2f}, limit ${float(info.get(\"limit\") or 0):.2f}, suspended={info.get(\"suspended\")})')

since = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat().replace('+00:00', 'Z')
con = sqlite3.connect(str(ccr / 'usage.sqlite'))
rows = con.execute('''
    SELECT model, COUNT(*), SUM(input_tokens), SUM(output_tokens), SUM(cache_read_tokens)
    FROM usage_events
    WHERE created_at >= ? AND status_code = 200
    GROUP BY model ORDER BY COUNT(*) DESC
''', (since,)).fetchall()
print('\nLast 24h (CCR usage.sqlite):')
if not rows:
    print('  (no requests in last 24h)')
for m, cnt, inp, out, cache in rows:
    print(f'  {m}: {cnt} calls | in={inp or 0:,} | out={out or 0:,} | cache_read={cache or 0:,}')
"
```
