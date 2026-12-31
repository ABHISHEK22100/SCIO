# Methods

SCIO is an operations desk built on the public Olist Brazilian e-commerce extract. The snapshot ends with the last complete week in that extract, 26 August 2018.

## Business question

An operations lead needs three answers from one marketplace history:

1. Which categories need a replenishment review?
2. Which recent orders were most likely to miss the promised date?
3. Which weeks or categories broke from their recent pattern?

## Demand

Weekly delivered units are aggregated for the twelve largest categories plus Other. Models are fit on history before 2 July 2018 and scored on the next eight complete weeks. The operational forecast is the model with the lowest holdout WAPE. Holt linear trend won that comparison. XGBoost, seasonal naive, and moving averages are reported beside it.

## Delivery delay

The target is a delivered order whose customer-delivery date is after the estimated date. Features use only information available at purchase: the promised window, lane distance, parcel size, freight, and each seller, category, and destination state's late rate from deliveries completed before the order was placed.

Purchases through April 2018 train the candidates. May 2018 selects the model and threshold. June through August 2018 is the holdout. The selected model is a promise-constrained XGBoost classifier. Ranking weakened in August, when the median promise shortened sharply. That drift is reported on the Methods page.

## Watchlist

Late-rate weeks and category demand breaks are flagged with a trailing robust baseline. Isolation Forest scores weekly marketplace patterns. There are no confirmed anomaly labels, so the watchlist is a review queue.

## Restock

Olist does not publish warehouse stock. The restock page replays observed holdout demand under a reorder-point policy with a stated lead time and service level, and compares fill rate and average stock with a naive rule that orders last week's demand.

## Copilot

The default copilot retrieves notes from the measured snapshot. Set `SCIO_LLM_API_KEY` or `OPENAI_API_KEY` to let an OpenAI-compatible model rewrite the same notes. Without a key, answers stay extractive.
