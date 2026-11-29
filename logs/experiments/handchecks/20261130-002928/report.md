# Hand checks HC1-HC8, scripted evidence

Clean shop, 30 Nov 2026 00:29. Screenshots beside this file. The author confirms or rejects each.

## HC1

```json
{
 "error": "Error: Locator.fill: Error: strict mode violation: get_by_label(\"Email address\") resolved to 2 elements:\n    1) <input value=\"\" id=\"email\" name=\"email\" type=\"email\" tabindex=\"1\" class=\"form-control\" autofocus=\"autofocus\" placeholder=\" test@example.com\"/> aka get_by_role(\"textbox\", name=\"Email address\")\n    2) <input type=\"text\" tabindex=\"5\" id=\"email_forgot\" name=\"email_forgot\" class=\"form-control\" autofocus=\"autofocus\" placeholder=\" test@example.com\"/> aka locator(\"#email_forgot\")\n\nCall log:\n"
}
```

## HC3

```json
{
 "error": "Error: Locator.fill: Error: strict mode violation: get_by_label(\"Email address\") resolved to 2 elements:\n    1) <input value=\"\" id=\"email\" name=\"email\" type=\"email\" tabindex=\"1\" class=\"form-control\" autofocus=\"autofocus\" placeholder=\" test@example.com\"/> aka get_by_role(\"textbox\", name=\"Email address\")\n    2) <input type=\"text\" tabindex=\"5\" id=\"email_forgot\" name=\"email_forgot\" class=\"form-control\" autofocus=\"autofocus\" placeholder=\" test@example.com\"/> aka locator(\"#email_forgot\")\n\nCall log:\n"
}
```

## HC6

```json
{
 "error": "Error: Locator.fill: Error: strict mode violation: get_by_label(\"Email address\") resolved to 2 elements:\n    1) <input value=\"\" id=\"email\" name=\"email\" type=\"email\" tabindex=\"1\" class=\"form-control\" autofocus=\"autofocus\" placeholder=\" test@example.com\"/> aka get_by_role(\"textbox\", name=\"Email address\")\n    2) <input type=\"text\" tabindex=\"5\" id=\"email_forgot\" name=\"email_forgot\" class=\"form-control\" autofocus=\"autofocus\" placeholder=\" test@example.com\"/> aka locator(\"#email_forgot\")\n\nCall log:\n"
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
