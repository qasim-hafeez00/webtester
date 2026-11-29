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
