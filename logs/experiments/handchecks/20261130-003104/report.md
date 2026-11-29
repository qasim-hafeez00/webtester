# Hand checks HC1-HC8, scripted evidence

Clean shop, 30 Nov 2026 00:35. Screenshots beside this file. The author confirms or rejects each.

## HC2

```json
{
 "results": {
  "empty": {
   "errors": [
    "The name field is required."
   ],
   "advanced": false
  },
  "spaces": {
   "errors": [],
   "advanced": true
  }
 },
 "verdict_hint": "reproduced"
}
```

## HC4a

```json
{
 "visible_loading_indicators_after_40s": 3,
 "outside_origins": "blocked (as the harness)"
}
```

## HC4b

```json
{
 "visible_loading_indicators_after_40s": 0,
 "outside_origins": "allowed"
}
```

## HC5

```json
{
 "error": "TimeoutError: Locator.select_option: Timeout 30000ms exceeded.\nCall log:\n  - waiting for locator(\"select[name=id_state]\")\n"
}
```
