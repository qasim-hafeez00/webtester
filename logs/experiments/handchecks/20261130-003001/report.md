# Hand checks HC1-HC8, scripted evidence

Clean shop, 30 Nov 2026 00:30. Screenshots beside this file. The author confirms or rejects each.

## HC1

```json
{
 "url": "http://127.0.0.1:4400/webtestpilot/index.php?controller=AdminCarrierWizard&token=a0b88438a26aec523c1d3e378380fab3",
 "undefined_in_text": [
  "hoose a file  Format: JPG, GIF, PNG, WEBP. Filesize: 8.00 MB max. Current size: undefined.  Tracking URL  For example: 'http://example.com/track.php?num=@' with '@' wher"
 ],
 "verdict_hint": "reproduced"
}
```

## HC3

```json
{
 "url": "http://127.0.0.1:4400/webtestpilot/index.php?controller=AdminSearch&token=99b15362527236d63fe4f92726d9e500",
 "summary": [
  "46 results match your query \"%\"."
 ],
 "percent_in_results": 1,
 "verdict_hint": "read the screenshot: do the listed results contain '%'?"
}
```

## HC6

```json
{
 "url": "http://127.0.0.1:4400/webtestpilot/index.php?controller=AdminStats&module=statscheckup&token=5181c38ffd21ea5d428884e31da840fd&module=statsnewsletter",
 "errors": [
  "Cannot read properties of undefined (reading 'data')"
 ],
 "verdict_hint": "reproduced"
}
```
