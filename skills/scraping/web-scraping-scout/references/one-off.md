# Single extract

Use this route only for one run with a verified public source. If the
user needs recurring runs, write the handoff and route to build.
Follow [access approvals](../../web-scraping-references/references/legal-ethics.md).
Use the default HTTP client in [the registry](../../web-scraping-references/references/toolbox.md).
If the probe rules it out, use the verified transport instead.

For a public JSON array, install the selected client and adapt this script.
Use the captured fields and stop on unexpected responses. Never persist
tokens. For HTML, replace the JSON decoding with verified selectors.

```python
import json
import sys
from pathlib import Path

from curl_cffi.requests import get

response = get(sys.argv[1], impersonate="chrome", timeout=20)
response.raise_for_status()
rows = response.json()
if not isinstance(rows, list) or not rows or not all(isinstance(row, dict) for row in rows):
    raise ValueError("Expected a non-empty array of records")
with Path(sys.argv[2]).open("x", encoding="utf-8") as output:
    for row in rows:
        output.write(json.dumps(row, ensure_ascii=False) + "\n")
```

Check the JSONL count, required fields and a sample against the source.
Report the file path and gaps. Do not scaffold a project or add a schedule.
