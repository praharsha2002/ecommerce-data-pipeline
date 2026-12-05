# Business questions (from Daniel Costa, Head of Marketplace Operations)

| # | Question | Metric | Grain needed |
|---|----------|--------|--------------|
| Q1 | How are sales trending? | Monthly revenue, orders, average order value (AOV) | order, by month |
| Q2 | Which categories sell most? | Revenue and items by category (English) | order item |
| Q3 | Which sellers perform best and worst? | Revenue, late-delivery rate, avg review score per seller | order item + seller |
| Q4 | Where are deliveries late? | % delivered after estimated date, avg days late, by customer state | order |
| Q5 | Do customers come back? | Repeat purchase rate (people with 2+ orders) | customer_unique_id |
| Q6 | Do late deliveries hurt reviews? | Avg review score: on-time vs late | order + review |

**Revenue definition:** price + freight_value from order_items, for orders not canceled or unavailable.

**Reporting window:** Jan 2017 – Aug 2018 (earlier and later months are partial).