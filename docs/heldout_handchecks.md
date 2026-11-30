# Held-out hand checks (PrestaShop, D51 section 7)

New-bug candidates from the held-out runs. D51 counts a new bug only after a reproduction by hand. Until then the
signature is labelled `fp` ("hand check pending", `scripts/label_ps.py`). Checks run on the **clean** shop (faults
off) after the held-out queue, so the experiment's app is never touched while runs are going. A reproduced candidate
is relabelled `new: <what>` (and checked against PrestaShop's tracker for a duplicate); a failed one stays `fp`.

| ID | Rule, run(s) | Candidate | How to check | Result |
|---|---|---|---|---|
| HC1 | R01, b4 psrep1 (gate 3/3) | Carrier wizard (Shipping > Carriers > Add new carrier) shows "Current size: undefined" under the logo upload | Open the wizard as a seller, read the logo field's help text before choosing a file | pending |
| HC2 | R17, b4 psrep1 (unverified) | Carrier wizard accepts a carrier name of only spaces (an empty one is rejected) | Name = 3 spaces, fill the other fields, step through to Finish; is a carrier with a blank name saved? | pending |
| HC3 | R23m, b4 psrep1 (unverified) | Back-office search for `%` returns 10 results none of which contain it (LIKE wildcard not escaped) | Back-office search box, query `%` and a control query `zz%zz` | pending |
| HC4 | R54, b4 psrep1 (unverified) | Dashboard widget loading indicator still shown after 32 s | Open the Dashboard with outside origins blocked and not blocked; if it settles only with them, it is the sandbox (`harness:`) | pending |
| HC5 | R21s, b4 psrep2 (unverified); also /address in b4 psclean1-4 (psclean1 gate-confirmed) | Checkout and My account > Addresses: State 'Illinois' / 'New York' chosen and the address saved, the form then shows 'Please choose' | Checkout as a buyer, new address with country United States, State Illinois, Continue, go back to addresses; then My account > Addresses > edit the saved address and read State. Likely cause (b4 psclean5 trail): the worker chose State before Country, and choosing the Country re-renders the form and resets State; repeat with Country first, then State: if that saves, label `fp` (by design) | pending |
| HC6 | page_error, b0 psrep1-3 | JS error "Cannot read properties of undefined (reading 'data')" on Stats > Newsletter | Open AdminStats module=statsnewsletter with the console open | pending |
| HC7 | R64, b4 psrep4 (gate 3/3) | Product page: after clicking the 'Product Details' tab, the 'Description' tab still reports selected (aria) while its panel is hidden | Product page, click 'Product Details', inspect the 'Description' tab's `aria-selected` and `.active` | pending |
| HC8 | R17, b4 psclean2-4 (psclean2 gate-confirmed) | Back office Attributes: an attribute group or value name of only spaces is accepted (an empty one is rejected) | Catalog > Attributes & Features > Add new attribute, Name '   ', Public name 'x', Save; then Add new value with Value '   ' | pending |

## Scripted evidence, 30 Nov 00:29-00:37 (`scripts/handchecks_ps.py`, logs/experiments/handchecks/)

Run against the shop while Crawljax rep 2 was crawling it; the shop's faults are client-side (injected only by the
harness or the Crawljax proxy), so a direct browser sees the fault-free shop. Accounts seller02 and buyer01, which
Crawljax does not use. To be confirmed by the author from the screenshots and report.json.

| Check | Scripted result | Evidence | Proposed label |
|---|---|---|---|
| HC1 | reproduced: the carrier wizard shows "Current size: undefined." under the logo upload | 20261130-003001/HC1.png | `new: carrier wizard shows 'Current size: undefined' for the logo` |
| HC2 | reproduced: empty name rejected ("The name field is required."), a name of three spaces accepted, wizard advances | 20261130-003104/HC2_*.png | `new: carrier wizard accepts a name of only spaces` |
| HC3 | reproduced: '%' returns 46 results (all 8 categories, 19 products, 19 customers), none containing '%' | 20261130-003001/HC3.png | `new: back-office search treats '%' as a wildcard` |
| HC4 | outside origins blocked: 3 loading indicators after 40 s; allowed: 0 | 20261130-003104/HC4a.png, HC4b.png | `harness: dashboard widgets wait for an outside origin the sandbox blocks` |
| HC5 | not yet run (the State list appears only after United States is chosen; script fixed) | - | pending (end of the Crawljax queue) |
| HC6 | reproduced: "Cannot read properties of undefined (reading 'data')" on Stats > Newsletter | 20261130-003001/HC6.png | `new: Stats > Newsletter throws a JS error` |
| HC7 | reproduced: after 'Product Details' is clicked, 'Description' keeps aria-selected="true" while its panel is hidden | 20261130-002928/HC7.png | `new: product tabs keep aria-selected on the tab that was left` |
| HC8 | not yet run (writes attribute groups Crawljax's seller would see) | - | pending (end of the Crawljax queue) |

Source check for HC3 (30 Nov, PrestaShop 8.2.8 in the container): `classes/Customer.php` line 906 builds
`<field> LIKE '%<item>%'` with `pSQL()` (= `Db::escape`, quotes only), so `%` and `_` in the query act as wildcards;
the catalog part of the search was not traced.

## From the Crawljax runs (K7)

| ID | Rule, run | Candidate | Check on the clean shop | Status |
|---|---|---|---|---|
| HC9 | console_error, Crawljax cjrep2 (4 times) | On the home page a request expecting JSON gets an HTML page ("Unexpected token '<', "<html> <he"... is not valid JSON"), next to the wishlist GraphQL error | Open `/` as a guest and as a logged-in buyer with the console and network panel open; find the request that returns HTML | pending |
| HC10 | page_error, Crawljax cjrep2 (2 times) | "Cannot read properties of undefined (reading 'label')" on `/login?back=...password-recovery` (nested back= links) | Open `/login?back=<encoded /password-recovery>` with the console open | pending |

## Clean-shop run, 30 Nov 04:02 (`logs/experiments/handchecks/20261130-040214/`, shop up with no faults, reset)

| Check | Result on the clean shop | Proposed |
|---|---|---|
| HC1 | reproduced ("Current size: undefined.") | `new:` after the author's confirmation |
| HC2 | reproduced (empty name rejected, three spaces accepted, wizard advances) | `new:` after confirmation |
| HC3 | reproduced (46 results for '%', none containing it; source: `Customer.php` LIKE) | `new:` after confirmation |
| HC4 | inconclusive: 3 elements keep a `loading` class with outside origins blocked and allowed (00:31: 3 vs 0), while the screenshot shows every widget rendered and no spinner | stays `fp` (no user-visible defect shown) |
| HC5 | by design: Country first, then State: saved (redirect to /addresses); State before a Country change: State reset to 'Please choose', save refused | stays `fp` (by design) |
| HC6 | reproduced (JS error 'reading data') | `new:` after confirmation |
| HC7 | reproduced (Description keeps aria-selected="true", panel hidden) | `new:` after confirmation |
| HC8 | reproduced (empty name: "The field name is required at least in English"; three spaces: "Successful creation") | `new:` after confirmation |
| HC9 | no console error; `module/blockwishlist/action?action=getAllWishlist` answered HTML to 4 XHRs (guest and buyer) | stays `fp` (not reproduced) |
| HC10 | not reproduced | stays `fp` |

**To apply after confirming:** `python scripts/apply_handchecks.py HC1 HC2 HC3 HC6 HC7 HC8` (only the ids you
reproduced yourself), then re-run the evaluation. If all six are confirmed (20 findings relabelled): faults found
unchanged (0/15); B4 precision per distinct issue 4/32 (12%), gate-confirmed 3/32 (9%); clean false alarms 12.2 per
run (61 in 5); H3 and H4 still missed (`logs/experiments/heldout_eval_d51_if_confirmed.md`).

**Applied 30 Nov (D76).** The author confirmed HC1, HC2, HC3, HC6, HC7 and HC8 from the 04:02 screenshots and
`report.json`, and ran `apply_handchecks.py` with those six ids (20 labels). HC8's evidence covers only the attribute
group form, so the one finding on the attribute value form (`psclean3`, `updateattribute`) went back to `fp` (hand
check pending). Final evaluation (`heldout_eval_d51.md`): faults found 0/15; B4 precision per finding 8/65 (12%), per
distinct issue 4/32 (12%); clean false alarms 12.4 per run (62 in 5), 7.4 gate-confirmed; H1-H4 missed as before.
