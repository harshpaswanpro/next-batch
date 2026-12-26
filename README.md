# Next batch

> **In what order should a bakery bake?** A planned order loses 3 hours a night to washing and waiting. Booking order loses 6.

A bakery line makes many products in one night. If a product has egg or nuts and the next one must not, the whole line is washed. If the next one needs a cooler oven, everyone waits. So the baking order decides how much of the night is lost. This project compares four ways to choose that order, and lets you try your own.

**[Open the bakery](https://harshpaswanpro.github.io/next-batch/)**

![The bakery at night: a cream tunnel oven on a long belt, three trucks at the doors, and a rail of paper order tickets below.](assets/bakery.jpg)

You run one night. Pick the next ticket, watch the oven heat, cool or get washed, and see which crates reach their truck. At the end your night is compared with the planner.

![The end of a night at the loading doors: two crates missed the 4 am truck.](assets/dispatch.jpg)

## What it found

One line, 20 products a night out of a list of 150, three trucks. Average of 60 simulated nights:

| Baking order | Time lost between products | Products on the right truck | Full washes |
|---|---|---|---|
| As the orders came in | 6.0 hours | 72% | 7.1 |
| Earliest truck first | 6.1 hours | 92% | 7.3 |
| By oven temperature | 5.3 hours | 75% | 7.2 |
| Planned order | 3.0 hours | 99.8% | 1.9 |

- **The planned order halves the lost time**, mainly because it needs about two full washes instead of seven.
- **Sorting by truck saves trucks, not time.** Sorting by oven temperature saves a little time, but the allergens are still mixed up.
- **The busier the night, the more it matters.** With 24 products, the planned order still gets 97% on the right truck. Sorting by truck gets 70%.
- **If a full wash takes only 10 minutes, sorting by truck is almost enough** (99.7% on time). The planned order then saves 1.5 hours instead of 3.

![Hours lost, by number of products](assets/lost.png)

## How it works

- `src/bake/model.py` adds up the time lost between two products: 4 minutes for trays and labels, plus the longer of cleaning and heating or cooling the oven.
- Egg and nuts are treated as allergens. After a product that has one, a product without it needs a full wash. After cocoa, a light product needs a quick clean.
- The planned order starts from two sensible orders and moves one product at a time to a better place until no single move helps. A missed truck counts as an hour lost. This finds a good order, not always the best one.
- `web/` runs the same model in the browser, in a 3D bakery made in code with three.js (`bakery.js`). A test checks that it gives the same orders as Python.

```
pip install -e ".[dev]"
python -m bake         # writes reports/, assets/lost.png and web/data.json
pytest -q
npm install && npm run build
```

## Limits

Everything is made up (`config.yml`): the products, recipes, oven temperatures, cleaning times and trucks. I had no company data, so the numbers compare ways to choose an order and do not describe any real bakery.

The model has one line, no breakdowns, no proving time for dough and no staff breaks. The washing rule is only a simple example. A real bakery must follow its own checked allergen plan.

A practice project by Harsh Paswan. Not connected to any company.

**[See all my projects](https://harshpaswanpro.github.io/)** in one room.
