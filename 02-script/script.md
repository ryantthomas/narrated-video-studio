# Script: Dimensional Modeling in 15 Minutes

Conventions (enforced by `02-script/lint.py`):
- Narration lines start with `> `. Each ends with tag(s): `⟦c06⟧` graph claim · `⟦m01⟧` modern claim · `⟦c⟧` connective · `⟦q⟧` question to viewer · `⟦g⟧` fact derived from the teaching graph.
- Every number must exist in `03-demo/evidence.json` (or be a graph count or small count). `{{company}}` comes from `world.ts`.
- `[V]` = visual cue, `[CODE]` = typed query (code mode), `[PAUSE n s]` = held beat for predicting.
- Write for the ear: short sentences, contractions, "you".

---

## Beat 1 · Hook (0:00–0:30 · target 75)
[V] Nine raw tables, knotted together with threads.
> Your boss asks a simple question: what was revenue by store region and product category in March? ⟦c02⟧
[CODE] OLTP query, 8 JOINs, typed fast and still.
> In {{company}}'s raw tables, that takes 8 joins. ⟦c02⟧
> Now watch the same tables, reshaped. ⟦c⟧
[V] The threads pull taut; the tables fold into a star.
[CODE] Star query, 3 joins. Both result sets match.
> Same question, 3 joins, and the exact same answer. ⟦c02⟧
> That reshaping is called dimensional modeling. ⟦c01⟧
> In the next 15 minutes, you'll learn to do it yourself, the way Ralph Kimball laid it out. ⟦c⟧

## Beat 2 · What you'll be able to do (0:30–0:55 · target 60)
[V] The four steps fold out as a paper path along the top edge.
> By the end, you'll be able to design a model with Kimball's 4 steps, ⟦c03⟧
> write a grain in one sentence, pick the right kind of fact table, handle change over time, ⟦c⟧
> and combine two fact tables without getting the wrong totals. ⟦c⟧
> Every claim in this video is backed by a query you can run yourself. ⟦c⟧

## Beat 3 · Our tools (0:55–1:25 · target 75)
[V] Three small cards drop in: DuckDB, SQL, dbt.
> A quick word on tools. ⟦c⟧
> We'll use DuckDB. It's free, it's a single file, and it runs on your laptop, so you can follow along in a couple of minutes. ⟦c⟧
> We'll write plain SQL, so the ideas stay visible. ⟦c⟧
> In production, you might build these same tables with dbt, and I'll point out where. ⟦c⟧
> The data, the model, and every proof are in the repo linked below. ⟦c⟧
[V] The DuckDB card unfolds into the terminal.

## Beat 4 · Facts and dimensions (1:25–2:05 · target 100)
> Dimensional modeling splits your data into two kinds of tables. ⟦c01⟧
> Fact tables hold the numbers about events: what got measured when something happened. ⟦c20⟧
> Dimension tables hold the descriptions you slice those numbers by: who, what, where, when. ⟦c09⟧
[V] A register tape prints; each beep becomes a fact row.
> Picture a register tape. Every beep is a fact row. ⟦c⟧
> The dimensions are the catalog that tells you what each beep actually was. ⟦c09⟧
[V] The star assembles (motion test).
> Put the facts in the middle, connect each dimension by a key, and you get this shape. That's why it's called a star schema. ⟦c01⟧
> And every key in the fact table points to a real row in a dimension. ⟦c01⟧

## Beat 5 · Step 1: Business process (2:05–2:35 · target 75)
[V] The path marker lights step 1.
> Kimball's design process is 4 decisions, made in this order. ⟦c03⟧
> Step 1: pick a business process. ⟦c05⟧
> Model verbs, not nouns: taking an order, shipping a box, handling a return. ⟦c05⟧
> Each process produces measurements, and most fact tables cover exactly one process. ⟦c05⟧
> You make this call with the people who run the business, not alone at your desk. ⟦c04⟧
> For {{company}}, we'll start with taking an order. ⟦c⟧

## Beat 6 · Step 2: Grain (2:35–3:35 · target 150)
> Step 2 is the one people rush, and Kimball calls it the pivotal step. ⟦c06⟧
> Declare the grain: say, in one sentence, exactly what one row means. ⟦c06⟧
> For us, it's one row per order line. You decide that before you choose a single column. ⟦c06⟧
> Go as detailed as the data allows. That's called atomic grain. ⟦c07⟧
[V] A paper map zooms from street level out to country level.
> Think of map zoom: from street level you can always zoom out, but if you only saved the country view, the streets are gone. ⟦c07⟧
> Here's why it matters. ⟦c⟧
[CODE] Monthly totals appended to fact_sales; SUM(net_amount).
> Someone helpfully appends monthly totals to our order-line table. Same table, two grains. ⟦c08⟧
> Total revenue should be $116,081. The query says $232,162. Exactly double. ⟦c08⟧
> So never mix grains in one table. ⟦c08⟧
> And keep the atomic rows: every monthly summary can be rebuilt from them, but not the other way around. ⟦c07⟧

## Beat 7 · Step 3: Dimensions (3:35–5:35 · target 300)
[V] The path marker lights step 3.
> Step 3: dimensions. ⟦c09⟧
> A dimension table is wide and flat: one row per thing, with lots of readable columns. ⟦c11⟧
> And each fact row should point to exactly one of each: one customer, one product, one store. ⟦c10⟧
[V] The product card splits into three linked cards (snowflake), then folds back flat.
> Your normalization instincts will say: split product, subcategory and category into three tables. Resist that. ⟦c12⟧
> That's called a snowflake. It holds exactly the same information. ⟦c12⟧
> Same answer here, but 3 joins instead of 1, and it's harder for everyone downstream to use. So flatten it. ⟦c12⟧
> Next, keys. ⟦c⟧
> The ID from the source system, the natural key, isn't safe as your primary key. ⟦c13⟧
> It can change, two systems can disagree about it, and once you track history, one customer needs several rows. ⟦c13⟧
> So the warehouse assigns its own meaningless number: a surrogate key. ⟦c13⟧
[V] Maya's card: two surrogate-key tags, one durable-key tag.
> Here's the payoff. Maya Chen has 2 surrogate keys, one for each version of her profile, but just 1 durable key, the warehouse's lifetime ID for her. ⟦c14⟧
> Hold that thought. It matters when she moves. ⟦c⟧
[V] The date card: one row per day, holidays already filled in.
> Dates get their own dimension: one row per day, with fiscal periods and holidays already filled in, so you look them up instead of computing them. ⟦c16⟧
> It's the one dimension that's allowed a readable key, like 20260315. Just filter on its columns, not on the key. ⟦c15⟧
> And one date table can play several roles. Order date and ship date are two views of the same table, each with its own column names. ⟦c17⟧
[CODE] order_month <> ship_month via the role-playing views.
> That's how we find the 41 orders that shipped the month after they were ordered. ⟦c17⟧
> Last, the leftovers: payment type, gift order, coupon used. ⟦c18⟧
> Don't make 3 tiny dimensions. Bundle them into one junk dimension, ⟦c18⟧
> written in words people can read, not Y and N. ⟦c19⟧
> 12 combinations are possible, and only the 9 that actually happen get a row. ⟦c18⟧

## Beat 8 · Step 4: Facts (5:35–7:35 · target 300)
[V] The path marker lights step 4. The fact card comes into focus.
> Step 4: facts. A fact row is just keys pointing at the dimensions, plus the numbers. ⟦c21⟧
> Only numbers true to the grain belong here. The quantity and price on this order line, yes. The store manager's salary, no. ⟦c20⟧
> Notice the order number sitting in the fact table with no dimension of its own. ⟦c22⟧
> That's a degenerate dimension. It groups the lines, but there's nothing else to look up. ⟦c22⟧
> Now, not every number adds up. ⟦c23⟧
> Sales add up any way you slice them. Balances don't. ⟦c23⟧
[CODE] Maya's monthly loyalty balances, then SUM across months.
> Maya's loyalty balance at the end of June is 225 points. ⟦c23⟧
> Add up her balance across 6 months and you get 939. That number isn't anything real. ⟦c23⟧
> Balances add up across customers, but never across time. ⟦c23⟧
> Ratios are worse. ⟦c24⟧
[CODE] AVG(discount / gross) vs SUM(discount) / SUM(gross).
> Average each line's discount rate and you get 0.97 percent. The real rate, total discount over total sales before discount, is 0.57 percent. ⟦c24⟧
> So store the parts, sum them, and divide last. ⟦c24⟧
> One more trap: guest checkouts. They have no customer. ⟦c25⟧
[CODE] Inner join with NULL customer keys vs with the Unknown row.
> Leave that key NULL, and an ordinary inner join quietly drops them. Revenue comes out $100,462 instead of $116,081. ⟦c25⟧
> No error, just missing money. ⟦c25⟧
> Instead, point those rows at a special row in the dimension: "Guest checkout" here, or "Unknown" when you truly don't know. ⟦c25⟧
> Same idea for blank descriptions: write Unknown or Not applicable, never leave a blank. ⟦c26⟧
> Now every dollar is accounted for. ⟦c25⟧

## Beat 9 · Three kinds of fact tables (7:35–8:55 · target 200)
[V] Three cards side by side: card swipe, bank statement, tracking page.
> Fact tables come in three main shapes. ⟦c27⟧
> A transaction fact table gets a row every time something happens, like every card swipe. That's our order lines. ⟦c27⟧
> A periodic snapshot gets one row per thing per period, like a monthly bank statement, even in a quiet month. That's Maya's loyalty balance. ⟦c28⟧
> An accumulating snapshot gets one row per item moving through a process, like a package-tracking page. ⟦c29⟧
[CODE] Fulfillment row for SO-10623 as of June 25, then June 30.
> Watch this one order. On June 25th, it hasn't been delivered yet. ⟦c29⟧
> By June 30th, the same row, not a new one, has its delivery date filled in. ⟦c29⟧
> It's the only one of the three whose rows get updated. ⟦c29⟧
> And sometimes the event itself is the fact. That's a factless fact table, like an attendance sheet. ⟦c30⟧
[CODE] Promotion coverage EXCEPT sales.
> Put every promoted product-day next to what actually sold, and you find 39 promoted product-days where it didn't sell at all. ⟦c30⟧

## Beat 10 · Change over time (8:55–10:55 · target 300)
[V] Maya's customer card, with Austin on it.
> Now the part that trips up almost everyone: change. ⟦c⟧
> Maya moves from Austin to Denver. ⟦c33⟧
> Pause and predict: with Type 1, where does her first-quarter revenue show up? ⟦q⟧
[PAUSE 5 s] On screen: "Pause and predict."
[V] An eraser rubs out Austin and writes Denver.
> Type 1 overwrites the old value, like an eraser. ⟦c32⟧
[CODE] Q1 revenue by city, before and after the overwrite.
> So her $169 of first-quarter revenue, every dollar she spent while living in Austin, now shows up under Denver. ⟦c32⟧
> History got rewritten, and nobody was told. ⟦c32⟧
> Type 1 is fine when only the current value matters. It's dangerous when history matters. ⟦c32⟧
[V] A new row slides in; the old row greys to Expired.
> Type 2 adds a new row instead. ⟦c33⟧
> Maya's Austin row gets an end date and is marked expired, and a new Denver row starts, with its own surrogate key. ⟦c33⟧
> That's why she has 2 keys. Old sales keep pointing at the Austin version, and new sales point at Denver. ⟦c33⟧
[CODE] Q1 and Q2 revenue by city with Type 2.
> Now the first quarter shows $169 in Austin, and the second quarter shows $56 in Denver. That's what actually happened. ⟦c33⟧
> If you use git, think of each change as a new commit, with old facts pointing at the version that was true at the time. ⟦c33⟧
> The difference is that you choose which columns get versioned. ⟦c33⟧
> And Type 0? That value never changes at all, like an original credit score. ⟦c31⟧
> In dbt, snapshots give you Type 2 out of the box, with valid-from and valid-to columns. ⟦m01⟧
> One honest note: dbt's utils package generates hashed surrogate keys, not Kimball's sequential integers. ⟦m02⟧
> You get the same key on every rebuild, at the cost of wider keys. That's a deviation, and now you'll recognize it. ⟦m02⟧

## Beat 11 · Scaling out (10:55–12:45 · target 280)
[V] A second process card appears: returns. The bus matrix grid draws itself.
> So far, we've modeled one process. But {{company}} also handles returns. ⟦c34⟧
> That's a second fact table, built on the same customer, product and date dimensions. ⟦c34⟧
> Those are conformed dimensions: same names, same values, so the two fact tables line up row for row. ⟦c34⟧
> You plan this with a bus matrix: business processes down the side, shared dimensions across the top. ⟦c35⟧
> And you build it one row at a time. ⟦c35⟧
> Now, a classic mistake. You want sales and returns side by side, so you join the two fact tables on customer and product. ⟦c37⟧
> Pause and predict: Maya bought $114 of Ethiopian coffee on 2 order lines, and returned some of it 3 times. What does the join say she bought? ⟦q⟧
[PAUSE 5 s] On screen: "Pause and predict."
[CODE] fact_sales JOIN fact_returns USING (customer_key, product_key).
[V] Rows visibly multiply: 2 × 3 = 6.
> $342. Triple. ⟦c37⟧
> Each of her 2 sales rows matched each of her 3 return rows. That's 6 rows, and every number got multiplied. ⟦c37⟧
> Her refunds doubled too: $57 became $114. ⟦c37⟧
> No error message. It's just wrong. Never join two fact tables directly. ⟦c37⟧
> Instead, drill across. ⟦c36⟧
> Total each fact table separately, grouped by the same conformed columns, then line the results up. ⟦c36⟧
[CODE] Two aggregates, FULL OUTER JOIN on product_name.
> For Maya, that gives $114 sold and $57 refunded. Exactly right. ⟦c36⟧
> And across the whole company, sales and refunds both match the source, to the cent. ⟦c36⟧

## Beat 12 · Quiz (12:45–13:45 · target 110)
[V] Three question cards. Each one flips after a pause.
> Quick quiz. Pause after each one. ⟦c⟧
> One: {{company}} wants to analyze clicks on its website. What's the business process, and what's the grain? ⟦q⟧
[PAUSE 4 s]
> The process is visitors clicking around the site, and the grain is one row per click. That's atomic. ⟦c05⟧ ⟦c06⟧ ⟦c07⟧
> Two: inventory on hand, per product, per day. Which kind of fact table, and can you add it up across days? ⟦q⟧
[PAUSE 4 s]
> It's a periodic snapshot, and no. Inventory is a balance, so it's semi-additive. ⟦c28⟧ ⟦c23⟧
> Three: sales wants revenue by the region a customer lived in when they bought. Type 1 or Type 2? ⟦q⟧
[PAUSE 4 s]
> Type 2. ⟦c33⟧

## Beat 13 · Recap (13:45–14:30 · target 110)
[V] The roadmap replays; each step gets a ✓ stamp.
> Let's walk the path one more time. ⟦c⟧
> Pick a business process. Declare the grain, atomic, in one sentence. ⟦c03⟧ ⟦c06⟧
> Add flat, readable dimensions with surrogate keys. Add facts that match the grain. ⟦c12⟧ ⟦c13⟧ ⟦c20⟧
> Then dodge the five classic traps: mixing grains, NULL keys, adding balances across time, overwriting history by accident, and joining fact tables. ⟦c08⟧ ⟦c25⟧ ⟦c23⟧ ⟦c32⟧ ⟦c37⟧
> You've now watched every one of them go wrong, with real numbers. ⟦c⟧
> Kimball's full list has 81 techniques. Today covered the 33 core ones. ⟦g⟧

## Beat 14 · Next (14:30–14:50 · target 45)
[V] End card. The series map folds closed.
> Next episode: every kind of slowly changing dimension, Types 0 through 7, with Maya along for the ride. ⟦g⟧
> Kimball's full technique list and the repo are linked below. ⟦c⟧
> Thanks for watching StatsOnStatsOnStats. ⟦c⟧
