# Examples

Ten made-up jobs, each a small folder with a record the gate can run. None holds a design value: sizes are "as set out in C2", never a number.

```bash
python scripts/gate.py assets/examples/a-perfect-owner-design/record.json --today 2026-12-29
```

| | Job | Record | What it shows | The gate says |
|---|---|---|---|---|
| A | A complete owner design that is right | [`a-perfect-owner-design/record.json`](../assets/examples/a-perfect-owner-design/record.json) | A made-up job. The owner brought a complete AI-assisted design. The engineer set the basis, checked every proposed item and kept all of them. | Nothing in the way at `issued` |
| B | A design that is mostly right | [`b-partly-correct-design/record.json`](../assets/examples/b-partly-correct-design/record.json) | A made-up job. The owner's plan was sound except for the connections. The engineer kept the rest. | Nothing in the way at `final` |
| C | Purchased stock plans | [`c-purchased-stock-plans/licensed.json`](../assets/examples/c-purchased-stock-plans/licensed.json) | A made-up job. The plan license allows one building on this lot and changes by a licensed engineer. | Nothing in the way at `final` |
| C | Purchased stock plans | [`c-purchased-stock-plans/restricted.json`](../assets/examples/c-purchased-stock-plans/restricted.json) | A made-up job. The plan license was issued for another lot and forbids changes. | Held: `RIGHTS` at `final` |
| D | Florida: adopting another engineer's sealed plans | [`d-florida-successor/record.json`](../assets/examples/d-florida-successor/record.json) | A made-up job. Notice was sent by certified letter before anything was sealed. | Nothing in the way at `final` |
| D | Florida: adopting another engineer's sealed plans | [`d-florida-successor/before-notice.json`](../assets/examples/d-florida-successor/before-notice.json) | The same job before the notice went out. Run --notice S1 for a draft. | Held: `PRIOR-NOTICE` at `final` |
| E | Florida: a sealed soils report and a survey | [`e-florida-supporting-documents/record.json`](../assets/examples/e-florida-supporting-documents/record.json) | A made-up job. The engineer designed from an owner's sketch and relied on a sealed geotechnical report and a survey. | Nothing in the way at `final` |
| F | Texas: finishing work another engineer started | [`f-texas-prior-unsealed-work/record.json`](../assets/examples/f-texas-prior-unsealed-work/record.json) | A made-up job. Written notice went to the first engineer the day the engagement was accepted. | Nothing in the way at `final` |
| F | Texas: finishing work another engineer started | [`f-texas-prior-unsealed-work/before-notice.json`](../assets/examples/f-texas-prior-unsealed-work/before-notice.json) | The same job before the notice went out. The gate stops the engineering step and names the rule. | Held: `PRIOR-NOTICE` at `engineering` |
| G | One decision for forty identical connections | [`g-repeated-standard-connection/record.json`](../assets/examples/g-repeated-standard-connection/record.json) | A made-up job. Forty connections are covered by one decision and one calculation. | Nothing in the way at `final` |
| H | A change that affects gravity loads | [`h-material-design-change/record.json`](../assets/examples/h-material-design-change/record.json) | A made-up job, right after the change. The earlier acceptance no longer covers what rests on the dead load. | Held: `STALE` at `final` |
| H | A change that affects gravity loads | [`h-material-design-change/resolved.json`](../assets/examples/h-material-design-change/resolved.json) | The same job after the calculation was rerun and the engineer accepted the reopened items. The beam grew. The rest did not change. | Nothing in the way at `final` |
| I | A change to how the sheets look | [`i-cosmetic-drawing-revision/record.json`](../assets/examples/i-cosmetic-drawing-revision/record.json) | A made-up job, right after the sheets were restyled. Every decision is still accepted. Only the release needs a new look. | Held: `RELEASE-STALE` at `final` |
| I | A change to how the sheets look | [`i-cosmetic-drawing-revision/resolved.json`](../assets/examples/i-cosmetic-drawing-revision/resolved.json) | The same job after the engineer reviewed the restyled sheets. | Nothing in the way at `final` |
| J | A review that ends in a report | [`j-review-only-engagement/record.json`](../assets/examples/j-review-only-engagement/record.json) | A made-up job. The engineer reviewed a contractor's framing drawings and issued a report with two conclusions. | Nothing in the way at `final` |

The examples are generated in the repository, so their fingerprints are always right. [`index.json`](../assets/examples/index.json) lists what each record is expected to produce, and the tests run them all.
