# Hand checks HC1-HC8, scripted evidence

Clean shop, 30 Nov 2026 04:05. Screenshots beside this file. The author confirms or rejects each.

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
 "visible_loading_indicators_after_40s": 3,
 "outside_origins": "allowed"
}
```

## HC5

```json
{
 "results": {
  "country_then_state": {
   "state_shown_before_save": "New York",
   "after_save_url": "http://127.0.0.1:4400/addresses",
   "errors": [],
   "saved": true
  },
  "state_then_country": {
   "state_shown_before_save": "Please choose",
   "after_save_url": "http://127.0.0.1:4400/address",
   "errors": [],
   "saved": false
  }
 },
 "verdict_hint": "not a bug: saves when Country is chosen first; the State reset follows the Country change"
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

## HC7

```json
{
 "tabs": [
  {
   "tab": "Description",
   "aria-selected": "true",
   "class": "nav-link",
   "panel": "description",
   "panel_visible": false
  },
  {
   "tab": "Product Details",
   "aria-selected": null,
   "class": "nav-link js-product-nav-active active",
   "panel": "product-details",
   "panel_visible": true
  }
 ],
 "verdict_hint": "reproduced (Description selected, panel hidden)"
}
```

## HC8

```json
{
 "results": {
  "empty": {
   "errors": [
    "×\nThe field name is required at least in English (English)."
   ],
   "success": [],
   "url": "http://127.0.0.1:4400/webtestpilot/index.php?controller=AdminAttributesGroups&token=140a1f45b7279e3d24af4f27dd6327a9"
  },
  "spaces": {
   "errors": [],
   "success": [
    "×\nSuccessful creation"
   ],
   "url": "http://127.0.0.1:4400/webtestpilot/index.php?controller=AdminAttributesGroups&id_attribute_group=5&conf=3&token=140a1f45b7279e3d24af4f27dd6327a9"
  }
 },
 "verdict_hint": "reproduced"
}
```

## HC9

```json
{
 "html_answers_to_xhr": [
  "http://127.0.0.1:4400/module/blockwishlist/action?action=getAllWishlist",
  "http://127.0.0.1:4400/module/blockwishlist/action?action=getAllWishlist",
  "http://127.0.0.1:4400/module/blockwishlist/action?action=getAllWishlist",
  "http://127.0.0.1:4400/module/blockwishlist/action?action=getAllWishlist"
 ],
 "guest_console_errors": [],
 "buyer_console_errors": [],
 "verdict_hint": "not reproduced"
}
```

## HC10

```json
{
 "errors": [],
 "verdict_hint": "not reproduced"
}
```
