# Second rater guide: labelling 50 test findings

Thank you for helping. This takes about 1–2 hours, and you can stop and continue later.

## What this is
We ran automated web testers on PrestaShop, an online shop, with 16 bugs deliberately injected. Each tester reports **findings**, places where it thinks the shop misbehaves. We labelled every finding. To check how reliable those labels are, two people label the same 50 findings independently, and we measure agreement (Cohen's kappa). You are one of those two people.

## Files
- **Label this file:** `logs/experiments/label_check_heldout_rater2.toml`
- **Use as reference:** `apps/prestashop/faults/faults.toml`. It lists the injected bugs PS01–PS16. Each one has a `trigger` (what you must do to make it appear) and an `effect` (what goes wrong on the page).
- **Do not open:** anything else under `logs/`, especially `finding_labels.toml` and `label_check_heldout.toml`; `docs/heldout_handchecks.md`; the `paper/` folder. These contain the other labels, and seeing them would spoil the check.

## What each entry shows
```
["<run id>"."<finding signature>"]
# <tester and shop> | shop: faulty (all 16 faults on) or clean (no faults on) | gate: confirmed / unverified / ...
# page: the address where it happened
# message: what the tester reported
# step N: the tester's last actions before the finding (navigate, click, type)
label = ""
```
- On a **clean** shop no injected bug is switched on, so a fault label (PS01–PS16) is impossible there.
- **gate: confirmed** means the finding happened again when the steps were replayed. That shows it is reproducible, not that it is a real bug.

## Labels
Write exactly one label per entry. Decide in this order and use the first that fits:

1. **`PS01` … `PS16`**: the finding is the effect of that injected bug. Use this only if the finding would **not** have happened without that bug. The page and steps must match the bug's trigger, and the message must match its effect.
2. **`new: <short description>`**: a real bug of PrestaShop itself, not one we injected. For example: a server error (500) for an ordinary action, a JavaScript error on a normal page, or a form that accepts a name made only of spaces.
3. **`env: <short description>`**: caused by the machine or deployment the shop ran on, not by PrestaShop or by our tool. For example: a missing mail server, a network drop, or a brief outage of the whole server.
4. **`harness: <short description>`**: caused by our testing tool. For example: it misread the page (took the wrong text as an item's name), or it blocked the request. The tool blocks every request to outside websites, so an error from a failed outside request is `harness`, not `env`.
5. **`fp`** (false positive): the shop behaves as designed, and the tester's expectation was wrong. For example: a search that shows similar products for a made-up word, a sale price shown beside the old price, or demo text in Lorem ipsum.

**The key test is: would this check also fail on a correctly working shop?** If yes, it is not a bug. Choose `fp`, or `harness` if the tool misread the page.

The text after `new:`, `env:` or `harness:` is for your own notes. Only the part before the colon is compared. If you can't decide, write your best guess and add a comment line starting with `#` above `label =`.

## Example of a filled entry
```
["20261127-...".  "http_5xx|GET /some/page|500"]
# ...
# I think this is the shop's own error: an ordinary page view answers 500.
label = "new: /some/page answers 500"
```

## When you finish
Send the file back, or save it in place if you work in the repository. The author then runs:
```
python scripts/blind_sample_heldout.py --kappa
```
This prints agreement between the author and you, and between each of you and the tool-assisted labels.
