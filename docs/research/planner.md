
# FL-027: Cook Interview and Research (Planner)

**Researcher:** Sai Harshitha I
**Status:** Interview answers recorded

## 1. Goal

Find out how a cook decides how much to cook and buy each day, and check this against the planner rules in our design.

## 2. Interview details

| Item | Details |
|---|---|
| Date | 22 December 2026 |
| Cook's role | Cook at a mess |
| Type of kitchen | Mess |
| Meals per day | About 100 |
| Language used | Telugu |

## 3. Questions and answers

**Q1. How do you decide how much of each dish to cook for a day?**

We first estimate how many customers may visit that day, using a survey or estimate. Based on that number and their food preferences, we decide how much of each dish to prepare, then work out the quantities.

Example for 100 expected customers:

| Dish | Expected orders | Quantity to prepare |
|---|---|---|
| Idli | 30 | 30 portions |
| Dosa | 25 | 25 portions |
| Rice meals | 35 | 35 portions |
| Chapati | 10 | 10 portions |
| **Total** | **100** | **100 portions** |

**Q2. Does the quantity change by weekday or weekend? Can you give an example?**

Yes. We expect more customers on weekends, so we prepare extra. For example, 100 expected customers on a weekday may become around 130 on a weekend.

**Q3. How do festivals, holidays, weather or bulk orders change your plan?**

More customers may come on festivals and holidays, so we increase the quantity. For bulk orders we cook for the number of people and dishes ordered. In rainy weather fewer may come, so we adjust.

**Q4. Do you write down or remember how much you sold on earlier days? How far back do you look?**

We usually remember the approximate customers and food sold on earlier days. We mainly consider the previous week's demand.

**Q5. How often does a dish run out, or get left over? What do you do then?**

Popular dishes sometimes run out, and we cook more if ingredients are available. Food is sometimes left when fewer customers come. We try not to overcook and use suitable leftover ingredients safely.

**Q6. How do you decide what to buy, and how much?**

We check the expected customers and planned dishes, then the stock in the kitchen, and buy what is needed.

**Q7. When and how often do you buy vegetables, dairy and dry items? Is there a minimum quantity or pack size?**

Vegetables and dairy are bought frequently because they spoil sooner. Rice, dal and spices are bought in larger quantities and stored. The quantity depends on daily need, storage space and the supplier's minimum pack size.

**Q8. How do you check what is already in stock and what will spoil soon?**

We check storage containers, the refrigerator and the stock area, along with purchase and expiry dates. Items that may spoil soon are used first.

**Q9. Do you measure ingredients per plate, or cook by estimate in batches?**

We generally cook in batches based on expected customers. For some dishes we use an approximate quantity per plate, such as for rice, dal and vegetables.

**Q10. Would you enter daily sales in a phone app? How much time could you spend on it, and what would make it useful?**

Yes, if it is simple and easy. We could spend 5-10 minutes a day entering sales. It would help if it suggested how much to cook, showed stock, gave purchase lists and warned about items near expiry.

## 4. Current plan (from README.md and Schema.md)

- The suggested portions are the average of the same weekday over the last 4 weeks that have sales, rounded up.
- Closed days are skipped. A dish with no sales history gets no suggestion.
- The purchase list is the ingredients needed minus usable stock, never below 0, for 1 to 7 days.
- At closing, leftover (prepared minus sold) is donated, logged as waste or kept.

## 5. Three things that change our plan

| # | What the cook said | What we assumed | Change to make |
|---|---|---|---|
| 1 | The estimate starts from expected customers, including festivals, weather and bulk orders. | The suggestion comes only from past sales on the same weekday. | Let the cook enter expected customers or mark a special day, and scale the suggested portions. |
| 2 | They mainly look at the previous week's demand. | The average of the last 4 same weekdays is the best guide. | Show last week's sales beside the 4-week average. |
| 3 | Buying depends on how fast items spoil, storage space and minimum pack size. | The purchase list only needs required quantity minus usable stock. | Add pack size and buying frequency to ingredients, and round purchases up to the pack size. |
