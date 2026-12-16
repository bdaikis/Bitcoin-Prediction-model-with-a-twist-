# Do quants and big players consistently make money trading Bitcoin?

<!-- markdownlint-disable MD052 -->
<!-- Numbers in square brackets such as [1][2] are citations to the source list at the end, not links. -->

*Research review for the SIX1022 group and Dr. Raif. Prepared 13 Dec 2026.*

## Summary

- **Yes, some players make money fairly steadily, but mostly not by predicting where the price goes.** The steady earners are firms that are *paid for a service* or *paid to carry risk*: market makers (paid the bid–ask spread and exchange rebates), arbitrageurs and basis traders (paid when futures trade above spot), and ETF dealers. Their edge is structural: speed, scale, cheap funding, exchange access and licences [1][2][4][9][12].
- **Those structural profits shrink as more capital competes for them.** The Bitcoin futures basis was above 20–25% a year at times in 2024. By August 2026 it was about 3%, below US Treasury yields [4][6].
- **Steady does not mean safe.** Leverage, hacks, exchange failures and fraud wiped out several big names: FTX/Alameda, Three Arrows Capital, Terra-linked trades. Even the market makers took hits [13][16][53][55].
- **Crypto hedge funds as a group have usually not beaten simply holding Bitcoin** in strong years. They did lose less than Bitcoin in 2022 [45][46].
- **For direction-predicting on daily data, the evidence is mixed.** Simple trend rules (moving averages, breakouts) have the best record in peer-reviewed work, mainly because they cut losses in crashes [37][38][39]. Machine-learning edges are usually small and often vanish after trading costs [25][27][28].
- **The group's own finding fits this.** A 50-day moving-average rule beat both their Random Forest and buy-and-hold. That is what the trend-following literature would predict for 2020–2024.

**How this review was done.** Web searches only. The tool that opens web pages was blocked in this session (for example bis.org, arxiv.org and springer.com). So most facts below come from search-engine summaries of the primary sources, not from reading the full papers. **Check any number against the original before putting it in the report or slides.** Single-source or non-primary numbers are marked.

---

## 1. Market making and liquidity provision

**(a) The edge.** A market maker posts a price to buy (the *bid*) and a slightly higher price to sell (the *ask*). When other traders hit both sides, the maker earns the gap, the *spread*. Exchanges also pay *maker rebates*: a small fee paid *to* whoever adds resting orders. Binance launched negative maker fees for futures market makers in February 2020. Published tiers include −0.010% per trade (2022, 13 pairs) and −0.005% (an undated tier table) [12]. So the money comes mostly from impatient traders who pay the spread, and from exchanges buying liquidity.

**(b) Who.** Jump Crypto, Wintermute, GSR, Jane Street, Cumberland (DRW) and Flow Traders are all active. Jane Street, Virtu, JPMorgan and Macquarie were the first *authorized participants* (dealers allowed to create and redeem shares) for BlackRock's spot Bitcoin ETF. Goldman Sachs, Citadel Securities, Citigroup, UBS and ABN AMRO joined in April 2024 [9].

**(c) How consistent.** Firm-level crypto profit is almost never disclosed. Jane Street's net trading revenue was about US$20.5 billion in 2024, but its bond documents give no crypto breakdown [19]. Flow Traders, a listed firm, reported €485.8 million net trading income for 2025, with no separate crypto figure [20]. **Could not verify:** any audited, crypto-only profit series for a major market maker.

**(d) What it needs.** Colocated servers, low-latency code, large balance sheets spread across many exchanges, risk systems that run 24/7, and volume high enough to reach rebate tiers. Binance's first program required over 1,000 BTC of 30-day volume [12].

**(e) Risks and blow-ups.**

- *Hacks:* Wintermute lost about US$160 million from its DeFi operations on 20 Sep 2022. A weak "vanity address" key generator was the likely cause [16].
- *Bailouts:* Jump Crypto replaced about US$320 million stolen from the Wormhole bridge in Feb 2022 [63]. By Nov 2023 its crypto staff had halved from the 2022 peak, and it spun off Wormhole [15].
- *Regulation:* An SEC order says Jump's subsidiary Tai Mo Shan secretly bought about US$20 million of TerraUSD in May 2021 to restore its peg, which misled investors. It paid about US$123 million on 20 Dec 2024 (US$73.5 m disgorgement, US$12.9 m interest, US$36.7 m penalty), without admitting or denying the findings [13]. Earlier SEC filings alleged far larger profits, reported as about US$1.28 billion [14].
- *Crashes:* On 10 Oct 2025, Wintermute said it saw "unusual liquidations" but survived. It did not disclose the size of its losses [17].
- *Legal limbo:* The SEC sued Cumberland DRW in Oct 2024 as an unregistered dealer. It dropped the case with prejudice in March 2025 [18].

**(f) Student team?** No. This needs speed, capital and exchange agreements. A daily-data model cannot compete here.

## 2. Arbitrage and basis trades

**(a) The edge.**

- *Cash-and-carry (basis) trade:* buy Bitcoin spot (or a spot ETF) and sell a futures contract at a higher price. At expiry, the two prices meet. The gap, the *basis*, is the profit. Price direction does not matter.
- *Perpetual funding:* "Perpetual" futures never expire. Instead, longs pay shorts a *funding rate* every 8 hours when the perp trades above spot. Holding spot and shorting the perp collects it.

The money comes mostly from leveraged speculators, often retail, who pay to be long. A BIS study finds this "crypto carry" sometimes exceeded 40% a year, peaking near 60%. Interest rates explain little of it. The best explanation is demand for leverage from trend-chasing retail traders, plus scarce arbitrage capital. High carry also predicted later crashes [1].

**(b) Who.** Hedge funds on CME, ETF authorized participants, crypto-native funds. Ethena runs a product built on the perp-funding trade [35]. Alameda Research began with a regional-gap trade (see below) [61].

**(c) How consistent, and how it shrank.**

- He, Manela, Ross & von Wachter (arXiv 2212.06888) find large gaps between perp and spot prices. For Bitcoin, a funding-arbitrage strategy has a Sharpe ratio of about 1.8 at retail trading costs and up to 3.5 for fee-free market makers (version 5, June 2024). The gaps shrink by about 11% a year as arbitrage capital grows [2]. (*Sharpe ratio* = average excess return ÷ its standard deviation, per year. Above 1 is considered good.)
- BitMEX (an exchange, not peer-reviewed) reports funding often above 0.2% per 8 hours in early bull markets (over 200% a year). In 2024–2025 it sat near 0.01% per 8 hours [3]. By my arithmetic, 0.01% × 3 × 365 ≈ 11% a year.
- The CME basis was near 25% a year in Feb 2024 and above 20% in Nov 2024 (CF Benchmarks, a vendor) [4]. By early 2026 it was about 5% [4]. By August 2026 the three-month basis was about 3%, below the roughly 3.8% two-year US Treasury yield. Leveraged funds flipped from net short to net long (secondary source) [6]. Net shorts had been a record of almost 18,000 CME contracts in June 2024 [7], and the unwind was well under way by Dec 2025 [5].
- *Regional gaps (the "Kimchi premium"):* Makarov & Schoar (JFE 2020) found Korean Bitcoin prices up to 40% above US prices on several days in Dec 2017–Feb 2018. They estimate at least US$1 billion of arbitrage profit in that window (US$2 billion in an earlier draft). Gaps were much larger *across* countries than *within* them, which points to capital controls as the barrier [10]. The premium reached 10.88% on 16 Mar 2024. Only Korean residents can open the needed bank accounts [11].
- *ETF arbitrage:* Since 29 Jul 2025, the SEC lets authorized participants create and redeem Bitcoin ETF shares with Bitcoin itself ("in kind"), not just cash [8]. This is a licensed-dealer business.

**(d) What it needs.** Cheap funding, margin at several venues, a prime broker, fast transfers. For Korea it also needs legal local banking, which foreigners cannot get [11].

**(e) Risks.** The trade looks riskless but carries counterparty, liquidation and exchange risk. After the 10 Oct 2025 crash, Ethena's staked-USDe yield fell from about 8% to about 3.5%. Its deposits fell from US$14.8 billion to US$7.6 billion within weeks [35]. Funds that held their "hedged" collateral on FTX lost it in Nov 2022 (see section 9).

**(f) Student team?** In principle anyone can do a small cash-and-carry. But the yield is now near the risk-free rate [6], and the real risks are operational. It is a good topic to *study*, not a realistic edge.

## 3. Trend following and managed futures

**(a) The edge.** Buy what has been rising, step aside (or short) what has been falling. The profit comes from slow-moving investor reactions: attention and herding make trends persist.

**(b) Who.** CTAs (commodity trading advisors) and managed-futures funds trade CME Bitcoin futures. Many crypto funds run quant directional books. **Could not verify:** named CTA Bitcoin-only track records.

**(c) Evidence.**

- Liu & Tsyvinski (*Review of Financial Studies*, 2021) find strong time-series momentum in Bitcoin, Ethereum and XRP at daily and weekly horizons. Investor-attention measures also forecast returns. Traditional stock, currency and commodity factors explain little [21].
- Liu, Tsyvinski & Wu find cross-sectional momentum (buy recent winners among coins) works best among larger coins [22].
- Zarattini, Pagani & Barbon (*Catching Crypto Trends*, Swiss Finance Institute working paper 25-80, 2025) blend Donchian breakout rules over 9 lookbacks from 5 to 360 days. On up to 20 liquid coins, they report a net-of-fees Sharpe ratio of about 1.57 and an alpha of 10.8% a year against Bitcoin. They test fees of 0.10–0.50% per trade. Secondary summaries give the sample as 2015 to March 2025 and the maximum drawdown as 11% [23]. This is a working paper, not peer-reviewed.
- Costs matter. A study using real fees, tick sizes and slippage finds momentum returns "drop significantly" after costs, especially for short holding periods [24].

**(d) What it needs.** Little: daily data, discipline and low turnover. This is the one professional style a student team can copy closely.

**(e) Risks.** Trend rules lose in sideways, choppy markets through repeated small losses ("whipsaw"). They also miss the first part of every rebound. **Could not verify:** a peer-reviewed paper on Bitcoin "momentum crashes" like those documented in stocks.

**(f) Student team?** Yes, as a benchmark and as a test bed. See the bottom line.

## 4. Statistical arbitrage and short-horizon prediction

**(a) The edge.** Very short-term patterns in the order book. For example, more buy than sell orders (*order-flow imbalance*) slightly predicts the next price move.

**(b) Who.** High-frequency trading arms of market makers and quant funds. Individual strategies are not disclosed.

**(c) Evidence.**

- Order-flow imbalance does carry information about the next seconds-to-minutes of returns [29].
- Jaquart, Dann & Weinhardt (2021) predicted Bitcoin 1–60 minutes ahead. All their machine-learning models beat a random guess. But their long-short strategy "yields returns that are not able to compensate for associated transaction costs." A conference version reports up to 31% a month before costs and negative returns after costs [25].
- Bysik & Ślepaczuk (arXiv, 2026) find hourly Bitcoin forecasts fail once a 0.10% cost is charged. Only a cost-aware filter that cuts trading restores profit, and only in some settings [27].

**(d) What it needs.** Tick data, very low fees (or rebates) and fast execution. The prediction is the easy part; cheap execution is the edge.

**(e) Risks.** Costs, crowding and outages. One fund said a Deribit outage on 20 Nov 2026 stopped it from hedging, causing about 13 of its 16.5 percentage-point November loss. This is the manager's own unaudited estimate [33].

**(f) Student team?** No. The lesson carries over, though: accuracy above 50% is not profit.

## 5. Volatility and options strategies

**(a) The edge.** Option buyers pay for insurance. Implied volatility (the volatility priced into options) tends to be above the volatility that actually happens. The gap is the *variance risk premium*. Sellers of options collect it, like an insurer collects premiums.

**(b) Who.** Option market makers and funds on Deribit (the largest crypto options exchange), plus "covered call" funds and DeFi option vaults.

**(c) Evidence.**

- Almeida et al. (arXiv 2410.15195), using Deribit data, find Bitcoin's variance risk premium is larger than the S&P 500's and changes with market regime [30].
- Alexander & Imeraj built a "Bitcoin VIX" from Deribit prices for Mar 2019–Mar 2020 and compared it with realized variance [31].
- Anchorage Digital (a vendor) tested selling 20-delta, 30-day Bitcoin calls. It earned 5.5% net in the last 12 months of the study. But over Oct 2021–Apr 2026 the net yield was *negative*, even though most trades were profitable [32].

**(d) What it needs.** Options pricing skill, margin and constant hedging.

**(e) Risks.** "Picking up coins in front of a steamroller": many small gains, rare large losses. Venue outages make it worse [33].

**(f) Student team?** No. But it is a useful example of why win rate (how often a trade wins) can mislead.

## 6. On-chain, MEV and DeFi (brief)

*MEV* (maximal extractable value) is profit from reordering, inserting or front-running transactions inside a block, for example "sandwich" trades around a user's swap. It is mostly an Ethereum activity. Bitcoin has much less of it. A 2022 study found over 85% of Ethereum MEV went through private channels, with miners taking about two-thirds of profits [34]. A later study puts pre-Sept-2022 MEV at about US$675 million [34]. On-chain liquidity vaults can be manipulated: in March 2025 a trader pushed Hyperliquid's HLP vault into about US$10–12 million of unrealized loss on the JELLY token. Validators then delisted the token and settled at a price that turned the loss into a gain [36]. That shows the "rules" can be changed by insiders. **Not for a student team.**

## 7. Technical analysis and ML direction prediction on daily data

**Evidence that simple rules work (mostly trend rules):**

- Detzel, Liu, Strauss, Zhou & Zhu (*Financial Management*, 2021): ratios of price to moving averages forecast daily Bitcoin returns in and out of sample. Strategies based on them earn alpha and a higher Sharpe ratio than buy-and-hold. They also give a model in which rational investors learning about a hard-to-value asset produce this pattern [38]. Their 2018 working paper tested 5-, 10-, 20-, 50- and 100-day averages. It reported results *before* costs, with break-even costs of 1.1–4.5% per trade [38].
- Hudson & Urquhart (*Annals of Operations Research*, 2021): tested about 15,000 rules on daily Bitcoin, Litecoin, Ethereum and Ripple. After correcting for data snooping, the rules kept significant predictive power. They beat buy-and-hold on a risk-adjusted basis and "significantly" reduced drawdowns [37].
- Corbet, Eraslan, Lucey & Sensoy (*Finance Research Letters*, 2019): strong support for moving-average rules on high-frequency Bitcoin data. Variable-length moving averages worked best [39].
- Gerritsen et al. (*FRL*, 2020): breakout rules forecast Bitcoin over July 2010–Jan 2019. A secondary summary says costs were not included [41].
- Resta, Pagnottoni & De Giuli (*Risks*, 2020): on daily data simple moving averages did best. On 5-minute data, buy-and-hold beat every rule [42].

**Reasons for caution:**

- Grobys, Ahmed & Sapkota (*FRL*, 2020) report an 8.76% a year excess return for a moving-average rule *on a sample that excludes Bitcoin* [40]. My inference, not theirs: the biggest, most-watched coin may be the hardest to beat.
- Many papers report returns *before* costs [38][41].
- Jaquart, Köpke & Weinhardt (2022) report an after-cost Sharpe of about 3.2 for a daily long-short neural-network portfolio across many coins, against 1.33 for buy-and-hold [26]. Numbers this high have rarely been matched by live funds (section 8). Treat them as an upper bound.
- A 2026 review of peer-reviewed Bitcoin prediction work (Baquero, arXiv 2606.00071) concludes: daily predictability is real, but it does not extend to hourly or monthly horizons and "may not survive transaction costs." It adds that no peer-reviewed study has shown robust superiority over a naive baseline across several market regimes. Its main recommendation is "not more models but better evaluation" [28].
- **Publication bias and data snooping.** Papers that find an edge are more likely to be published. If enough rules are tried, some will look good by luck. Harvey, Liu & Zhu (*RFS*, 2016) argue a new finding should clear a t-statistic of about 3.0, not the usual 2.0 [43]. **Could not verify:** a formal meta-analysis or replication study of crypto technical analysis.

**(f) Student team?** Yes. This is exactly the group's setting. The literature says to expect at most a small edge, mostly from trend-following behaviour and from avoiding crashes, and to test carefully for costs and luck.

## 8. Crypto hedge funds as a group versus holding Bitcoin

| Year | Galaxy VisionTrack Composite (crypto hedge funds) | Bitcoin | Source |
| --- | --- | --- | --- |
| 2022 | −36.20% | −64.23% | [45] |
| 2024 | about +40% | about +120% | [46] |
| 2025 | −12.76% | −6.40% | [45] |

- **By strategy.** In 2025 (to November), market-neutral funds made about 14%. Directional funds lost about 2.5%. Altcoin and fundamental funds lost about 23% (Crypto Insights Group via Bloomberg) [47]. One newsletter reports market-neutral funds at about 19% a year over the three years to May 2026 (single secondary source) [52]. Market-neutral funds were also the *weakest* group in the 2021 bull year, with an average of about 37% against about 420% for discretionary long-only funds [49]. Galaxy reports market-neutral funds at −3.57% in aggregate for 2022 [50].
- **Skill.** Bianchi & Babiak (*Journal of Banking & Finance*, 2022) find a minority of crypto funds earn large alphas. But evidence of real skill is weak once funds' shared exposures are accounted for [48].
- **Survivorship bias.** Indexes only include funds that still report. Losers stop reporting or close. About 97 of more than 700 tracked crypto funds (about 13%) shut in the first seven months of 2023 alone [51]. So published averages flatter the industry.

**Take-away.** Directional crypto funds mostly track the market with less upside and somewhat less downside. Market-neutral funds earn modest, steadier returns, which come from the structural trades in sections 1–2.

## 9. Big failures and what they teach

- **FTX / Alameda Research (Nov 2022).** FTX's co-founder testified that Alameda alone could hold a negative balance, had a credit line of about US$65 billion, and was exempt from auto-liquidation [54]. Sam Bankman-Fried was sentenced to 25 years on 28 Mar 2024. Prosecutors said customers lost US$8 billion [53]. *Lesson:* some of the "edge" was privileged access and customer money, i.e. fraud, not skill.
- **Three Arrows Capital (June 2022).** A leveraged directional fund that bet heavily on LUNA, among others [56]. Deribit applied to liquidate it on 24 June 2022. A BVI court ordered liquidation on 27 June [62]. Creditors had lent about US$3.5 billion, with Genesis owed about US$2.3 billion [55]. Liquidators estimated in Dec 2023 that creditors would recover about 46% [55]. *Lesson:* leverage plus concentrated bets plus borrowed money.
- **Terra/LUNA (May 2022).** About US$40 billion in value collapsed. Do Kwon pleaded guilty and was sentenced to 15 years on 11 Dec 2025 [57]. Jump's subsidiary paid the SEC about US$123 million over its role [13].
- **10 Oct 2025 liquidation cascade.** CoinGlass counted about US$19.1 billion of forced liquidations in 24 hours across about 1.6 million traders, the largest on record. About US$10.3 billion was on Hyperliquid [58]. US–China tariff news hit an over-leveraged market during thin trading hours [17][58]. Estimates of *actual* trader losses vary widely, and CoinGlass says its count is likely understated [58]. Crypto hedge funds had their worst year since 2022, and arbitrage gains vanished as liquidity dried up [47].
- **Hacks:** Wintermute (US$160 m, 2022) [16]; Wormhole (US$320 m, 2022, covered by Jump) [63].

**Common thread:** The big losses came from *leverage, counterparty and exchange failure, and fraud*, not from slightly wrong price forecasts.

## 10. Long-term holders and treasury companies

Strategy (formerly MicroStrategy) has bought Bitcoin since 2020, funded by issuing shares and debt. As of 7 Dec 2026 it reportedly held about 853,000 BTC, bought for about US$64.3 billion at an average of about US$75,409 per coin. At then-current prices that was a paper loss of about US$24.4 billion (The Block, single source; check the 8-K filing) [59]. Bitcoin peaked near US$126,000 on about 6 Oct 2025 [60]. Press reports put it around US$41,000–51,000 in early December 2026 (single source) [60].

This is **holding, not trading skill**. It made large paper gains in 2020–2025 and is now under water. It shows that even the biggest holder does not "consistently make money" over every window.

---

## Bottom line

**Do quants and big players consistently make money trading Bitcoin?** Some do, but the steady money is mostly *structural*, not *predictive*:

1. **Market makers** are paid the spread and exchange rebates for providing liquidity [12]. This needs speed, scale and venue deals.
2. **Basis and funding traders** are paid by leveraged speculators who want to be long [1][2]. That yield has fallen from 20–60% a year at peaks to about 3–5% by 2026, roughly the risk-free rate [1][4][6].
3. **ETF authorized participants and regional arbitrageurs** profit from licences and access that others lack [8][9][10][11].
4. **Trend followers** have the best evidence for a *directional* edge on daily data [21][23][37][38]. Their gains come mostly from avoiding deep crashes, and they suffer in sideways markets.

Pure price *prediction* with machine learning has weak, fragile evidence after costs [25][27][28]. Hedge funds as a group lagged Bitcoin in bull years [45][46]. The largest failures came from leverage, fraud and counterparty risk [53][55][57].

**What this means for the group.** The group ran walk-forward tests inside its training years (19 Oct 2020 – 29 Jul 2024, 0.1% fee, 5 seeds). Its best Random Forest so far turned $1 into a median of about $6.02 and beat most random traders. Buy-and-hold made $5.69. A one-line trend rule ("own Bitcoin the day after a close above its 50-day moving average") made $9.56. Notes in the project's results file say the models already act largely as trend followers.

**This fits the literature well.** Moving-average ratios, including the 50-day, forecast daily Bitcoin returns [38]. Trend rules beat buy-and-hold on a risk-adjusted basis mainly by cutting drawdowns [37]. 2020–2024 included the 2022 crash, so a trend rule that sat in cash for much of 2022 would be expected to win.

**Two cautions:**

- It is one market path with one chosen window. Another window or period could rank differently.
- Trend rules lose to buy-and-hold in choppy markets.

So the honest framing is: "Our model learned a noisy version of a known trend effect; the simple rule captures it more cleanly." That is a legitimate and useful scientific finding.

## Suggestions from how professionals operate (all labelled suggestions)

1. **Make the trend rule an official benchmark, alongside buy-and-hold and random traders.** Professionals judge a strategy against the cheapest alternative that does the same job. Fix it before the test period is opened: same 50-day rule, same fee. Test whether 20-, 100- and 200-day versions agree. If only 50 works, it may be luck [23][43].
2. **Report risk, not just final dollars.** Add maximum drawdown (the worst peak-to-trough fall), Sharpe ratio, time in the market and a year-by-year table (2022 especially). Funds are judged on drawdowns, and drawdown cutting is where trend rules earn their keep [37].
3. **Treat costs as a physics-style error budget.** Find the break-even fee: the cost per trade at which each strategy's edge disappears. Also count trades a year. Many published edges die at 0.1% per trade [25][27][38].
4. **Count every variant you try, and use the test period once.** The group already sets a "keep rule" before each run, which is good practice. Also record how many versions were tried, and be wary of gains smaller than the seed-to-seed spread. A t-statistic near 3, not 2, is the bar suggested for finance research [43].
5. **Put risk management ahead of prediction.** No leverage, a cap on position size, and a plan for exchange or data failure. Section 9 shows that professionals rarely fail because a forecast was a bit wrong. They fail through leverage and counterparty risk [53][55][58].

---

## Sources

*Most sources were seen through search summaries, not opened in full (see "How this review was done").*

1. Schmeling, M., Schrimpf, A. & Todorov, K. "Crypto carry." BIS Working Paper 1087 (2023, rev. 2025). <https://www.bis.org/publ/work1087.htm>
2. He, S., Manela, A., Ross, O. & von Wachter, V. "Fundamentals of Perpetual Futures." arXiv 2212.06888. <https://arxiv.org/abs/2212.06888>
3. BitMEX. "The Anchor and the Ceiling: Understanding the Structure of Funding Rates" (Q3 2025 derivatives report). <https://blog.bitmex.com/2025q3-derivatives-report>
4. CF Benchmarks. "Revisiting the Bitcoin Basis." <https://www.cfbenchmarks.com/blog/revisiting-the-bitcoin-basis-how-momentum-sentiment-impact-the-structural-drivers-of-basis-activity>
5. CoinDesk, 22 Dec 2025. "CME loses top spot to Binance in bitcoin futures open interest." <https://www.coindesk.com/markets/2025/12/22/cme-loses-top-spot-to-binance-in-bitcoin-futures-open-interest-as-institutional-demand-wanes>
6. CoinDesk, 10 Aug 2026. "A rare CME shift: hedge funds abandon structural shorts." <https://www.coindesk.com/markets/2026/08/10/a-rare-cme-shift-hedge-funds-abandon-structural-shorts-to-bet-on-a-bitcoin-rally>
7. Bloomberg via BNN, 11 Jun 2024. "Popular hedge fund trade pushes bitcoin futures shorts to record." <https://ampvideo.bnnbloomberg.ca/popular-hedge-fund-trade-pushes-bitcoin-futures-shorts-to-record-1.2083718>
8. SEC press release 2025-101 (29 Jul 2025). In-kind creations and redemptions for crypto ETPs. <https://www.sec.gov/newsroom/press-releases/2025-101-sec-permits-kind-creations-redemptions-crypto-etps>
9. The Block, 5 Apr 2024. "BlackRock names Citi, Citadel Securities, Goldman Sachs as APs." <https://www.theblock.co/post/286737/blackrock-bitcoin-etf-citi-citadel-goldman-sachs-ap>
10. Makarov, I. & Schoar, A. "Trading and Arbitrage in Cryptocurrency Markets." *Journal of Financial Economics* 135(2), 2020. <https://personal.lse.ac.uk/makarov1/index_files/CryptocurrencyMarkets.pdf>
11. CNBC, 3 Apr 2024. "South Korea's kimchi premium in the spotlight." <https://www.cnbc.com/2024/04/03/south-koreas-kimchi-premium-in-the-spotlight-after-btcs-record-highs.html>
12. Binance. "Binance Futures Market Maker Program – Negative Maker Fees." <https://www.binance.com/en/support/articles/360039449551> ; 2022 upgrade: <https://www.binance.com/en/support/announcement/9ad4e7c30713433f9ebd355567f0d60c>
13. SEC press release 2024-212 (20 Dec 2024). Tai Mo Shan (Jump Crypto). <https://www.sec.gov/newsroom/press-releases/2024-212>
14. The Block, 21 Dec 2024. "SEC fines Jump Trading subsidiary $123 million." <https://theblock.co/news/regulation/2024-12-21-sec-fines-jump-trading-subsidiary-123-million-for-propping-up-terrausd-stablecoin-during-depeg-332096>
15. Bloomberg, 17 Nov 2023. "Jump spins off Wormhole project, shrinking its crypto business." <https://www.bloomberg.com/news/articles/2023-11-17/jump-spins-off-wormhole-project-shrinking-its-crypto-business>
16. The Block, 20 Sep 2022. "Experts blame a 'vanity address' bug for Wintermute's $160 million hack." <https://www.theblock.co/post/171192/experts-blame-a-vanity-address-bug-for-wintermutes-160-million-hack>
17. The Block, 3 Nov 2025. "Wintermute's Evgeny Gaevoy says the market maker isn't suing Binance." <https://www.theblock.co/news/business/2025-11-03-wintermutes-evgeny-gaevoy-says-the-market-maker-isnt-suing-binance-and-never-had-plans-to-377377>
18. SEC press release 2024-169 (Cumberland DRW complaint) <https://sec.gov/newsroom/press-releases/2024-169> ; SEC Litigation Release LR-26276 (dismissal, Mar 2025) <https://www.sec.gov/enforcement-litigation/litigation-releases/lr-26276>
19. Fi-Desk. "Jane Street issues US$1.35 billion bond." <https://www.fi-desk.com/jane-street-issues-us1-35-billion-bond-as-market-makers-bulk-up-balance-sheets/>
20. Flow Traders, 12 Feb 2026. "4Q and FY 2025 results." <https://live.euronext.com/en/products/equities/company-news/2026-02-12-flow-traders-4q-and-fy-2025-results>
21. Liu, Y. & Tsyvinski, A. "Risks and Returns of Cryptocurrency." *Review of Financial Studies* 34(6), 2021. <https://www.nber.org/papers/w24877>
22. Liu, Y., Tsyvinski, A. & Wu, X. "Common Risk Factors in Cryptocurrency." <https://cowles.yale.edu/sites/default/files/2022-10/LiuTsyvinskiWu2019%20COMMON%20RISK%20FACTORS.pdf>
23. Zarattini, C., Pagani, A. & Barbon, A. "Catching Crypto Trends." SFI Research Paper 25-80 (2025). <https://econpapers.repec.org/RePEc:chf:rpseri:rp2580> ; summary: <https://concretumgroup.com/catching-crypto-trends-a-tactical-approach-for-bitcoin-and-altcoins/>
24. "Time-Series and Cross-Sectional Momentum in the Cryptocurrency Market" (AUT working paper). <https://acfr.aut.ac.nz/__data/assets/pdf_file/0009/918729/Time_Series_and_Cross_Sectional_Momentum_in_the_Cryptocurrency_Market_with_IA.pdf>
25. Jaquart, P., Dann, D. & Weinhardt, C. "Short-term bitcoin market prediction via machine learning." *Journal of Finance and Data Science*, 2021. <https://www.econbiz.de/Record/short-term-bitcoin-market-prediction-via-machine-learning-jaquart-patrick/10013162705>
26. Jaquart, P., Köpke, S. & Weinhardt, C. "Machine learning for cryptocurrency market prediction and trading." *Journal of Finance and Data Science*, 2022. <https://doaj.org/article/cfc09801314441198e3e1c92a3914e54>
27. Bysik & Ślepaczuk. "Machine Learning-Based Bitcoin Trading Under Transaction Costs." arXiv 2606.00060 (2026). <https://ideas.repec.org/p/arx/papers/2606.00060.html>
28. Baquero. "Bitcoin Price Prediction: Peer-Reviewed Evidence and Social Media Discourse." arXiv 2606.00071 (2026). <https://arxiv.org/abs/2606.00071>
29. "Explainable Patterns in Cryptocurrency Microstructure." arXiv 2602.00776 (2026). <https://arxiv.org/abs/2602.00776>
30. Almeida, Grith, Miftachov & Wang. "Risk Premia in the Bitcoin Market." arXiv 2410.15195. <https://arxiv.org/html/2410.15195v2>
31. Alexander, C. & Imeraj, A. "The Bitcoin VIX and its Variance Risk Premium." *Journal of Alternative Investments*, 2020. <https://sro.sussex.ac.uk/id/eprint/91094/>
32. Anchorage Digital. "Synthetic Yield on Bitcoin: … Systematic Covered Call Writing." <https://www.anchorage.com/research/synthetic-yield-on-bitcoin-implementation-discipline-and-performance-boundaries-of-systematic-covered-call-writing>
33. CryptoSlate, Nov/Dec 2026. "Bitcoin fund loses 16.5% in November after Deribit outage leaves it unable to hedge." <https://cryptoslate.com/bitcoin-fund-loses-16-5-in-november-after-deribit-outage-leaves-it-unable-to-hedge/>
34. MEV studies: arXiv 2203.15930 <https://arxiv.org/pdf/2203.15930> ; arXiv 2405.17944 <https://arxiv.org/html/2405.17944> (attribution of each figure to each paper is from search summaries; check before quoting)
35. The Block, 25 Nov 2025. "Yield compression triggers 50% TVL drop in USDe." <https://www.theblock.co/news/markets/2025-11-25-yield-compression-triggers-50-tvl-drop-in-usde-despite-rising-onchain-usage-380210>
36. The Block, 26 Mar 2025. "Hyperliquid delists JELLYJELLY memecoin." <https://www.theblock.co/news/defi/2025-03-26-hyperliquid-delists-jellyjelly-memecoin-amid-whale-manipulation-fiasco-348314>
37. Hudson, R. & Urquhart, A. "Technical trading and cryptocurrencies." *Annals of Operations Research* 297, 2021. <https://centaur.reading.ac.uk/85715>
38. Detzel, A., Liu, H., Strauss, J., Zhou, G. & Zhu, Y. "Learning and predictability via technical analysis: Evidence from bitcoin and stocks with hard-to-value fundamentals." *Financial Management* 50(1), 2021. <https://econpapers.repec.org/RePEc:bla:finmgt:v:50:y:2021:i:1:p:107-137> ; working-paper summary: <https://www.cxoadvisory.com/currency-trading/timing-bitcoin-with-smas/>
39. Corbet, S., Eraslan, V., Lucey, B. & Sensoy, A. "The effectiveness of technical trading rules in cryptocurrency markets." *Finance Research Letters* 31, 2019. <https://doras.dcu.ie/25053>
40. Grobys, K., Ahmed, S. & Sapkota, N. "Technical trading rules in the cryptocurrency market." *Finance Research Letters* 32, 2020. <https://osuva.uwasa.fi/items/e19ff59f-880b-41c1-ba8d-1b3b1c88bbad/full>
41. Gerritsen, D., Bouri, E., Ramezanifar, E. & Roubaud, D. "The profitability of technical trading rules in the Bitcoin market." *Finance Research Letters* 34, 2020. <https://research-portal.uu.nl/en/publications/the-profitability-of-technical-trading-rules-in-the-bitcoin-marke/>
42. Resta, M., Pagnottoni, P. & De Giuli, M. E. "Technical Analysis on the Bitcoin Market: Trading Opportunities or Investors' Pitfall?" *Risks* 8(2), 2020. <https://mdpi.com/2227-9091/8/2/44>
43. Harvey, C., Liu, Y. & Zhu, H. "… and the Cross-Section of Expected Returns." *Review of Financial Studies* 29(1), 2016. <https://www.nber.org/papers/w20592>
44. (Not used in text.)
45. Galaxy VisionTrack indices page. <https://visiontrack.galaxy.com/indices>
46. Bloomberg, 15 Jan 2025. "Crypto hedge funds had a great 2024 but failed to beat bitcoin." <https://www.bloomberg.com/news/articles/2025-01-15/crypto-hedge-funds-had-a-great-2024-but-failed-to-beat-bitcoin> ; summary: <https://news.bitcoin.com/bitcoin-outperformed-crypto-hedge-funds-in-2024>
47. Bloomberg, 19 Dec 2025. "Crypto chaos jolts hedge funds in worst year since 2022 crash." <https://news.bgov.com/crypto/crypto-chaos-jolts-hedge-funds-in-worst-year-since-2022-crash>
48. Bianchi, D. & Babiak, M. "On the performance of cryptocurrency funds." *Journal of Banking & Finance* 138, 2022. <https://eprints.lancs.ac.uk/id/eprint/169953>
49. PwC/AIMA Global Crypto Hedge Fund Report 2022. <https://pwc.com/gx/en/news-room/press-releases/2022/pwc-global-crypto-hedge-fund-report-2022.html> ; summary: <https://uk.investing.com/news/cryptocurrency-news/market-neutral-was-the-favorite-strategy-among-crypto-hedge-funds-but-it-did-the-worst-2701220>
50. Galaxy. 2023 Institutional Crypto Hedge Fund & Venture Report (VisionTrack). <https://glxy.galaxy.com/hubfs/VisionTrack/GLXY_2023_Whitepaper_VisionTrack.pdf>
51. The Block, 4 Aug 2023. "Almost 100 crypto funds have closed this year." <https://www.theblock.co/post/243303/almost-100-crypto-funds-have-closed-this-year-report>
52. The Block, 31 May 2026. "The Funding: How crypto hedge funds are navigating weak markets." <https://www.theblock.co/newsletters/the-funding/2026-05-31-the-funding-how-crypto-hedge-funds-are-navigating-weak-markets-403128>
53. US Department of Justice (SDNY), 28 Mar 2024. "Samuel Bankman-Fried sentenced to 25 years in prison." <https://www.justice.gov/usao-sdny/pr/samuel-bankman-fried-sentenced-25-years-prison>
54. Fortune, 6 Oct 2023 (Gary Wang testimony) <https://fortune.com/crypto/2023/10/06/sam-bankman-fried-alameda-research-gary-wang-ftx-criminal-trial> ; Blockworks <https://blockworks.co/news/sbf-trial-gary-wang-alameda>
55. The Block, 18 Jul 2022. "Three Arrows Capital creditors lent bankrupt fund $3.5 billion." <https://www.theblock.co/news/regulation/2022-07-18-three-arrows-capital-3ac-creditors-list-3-5-billion-crypto-affidavits-158169> ; recovery estimate: <https://www.theblock.co/post/268781/3ac-liquidators-estimate-46-per-cent-recovery-rate-for-creditors-teneo-report>
56. Bloomberg, 29 Jun 2022. "Crypto hedge fund Three Arrows gets liquidation order." <https://www.bloomberg.com/news/articles/2022-06-29/crypto-hedge-fund-three-arrows-said-to-get-liquidation-order>
57. Bloomberg, 11 Dec 2025. "Do Kwon gets 15 years for $40 billion Terraform fraud." <https://www.bloomberg.com/news/articles/2025-12-11/do-kwon-gets-15-years-in-prison-for-40-billion-terraform-fraud>
58. Decrypt (Oct 2025), record US$19 billion liquidations: <https://decrypt.co/343941/bitcoin-ethereum-dogecoin-down-record-19-billion-crypto-liquidations> ; FTI Consulting: <https://www.fticonsulting.com/insights/articles/crypto-crash-october-2025-leverage-met-liquidity> ; CoinGecko explainer: <https://www.coingecko.com/learn/october-10-crypto-crash-explained>
59. The Block, 7 Dec 2026. "Michael Saylor's Strategy buys another 500 BTC despite $24 billion in unrealized bitcoin losses." <https://theblock.co/news/business/2026-12-07-michael-saylor-strategy-buys-more-bitcoin-despite-billions-in-unrealized-losses-ai-fears-450894>
60. Crypto Briefing. "Bitcoin sits 32% below its $126,000 record one year later" https://cryptobriefing.com/bitcoin-down-32-percent-year-after-record/ ; "Bitcoin climbs back above $51,000" (Dec 2026) <https://cryptobriefing.com/bitcoin-climbs-back-above-51000/>
61. Bloomberg via Yahoo. "Bitcoin trade that gave Bankman-Fried his millions returns in South Korea." <https://malaysia.news.yahoo.com/bitcoin-trade-gave-bankman-fried-071815312.html>
62. The Block, 2022. "Deribit initiated Three Arrows Capital's liquidation application in BVI court." <https://www.theblock.co/amp/post/155380/deribit-3ac-liquidation-application-bvi-court>
63. Fortune, 4 Feb 2022. "$320 million crypto hack… Jump Trading refunds Wormhole losses." <https://fortune.com/2022/02/04/320-million-crypto-hack-blockchain-ether-jump-trading-wormhole-refund-customer-losses>
