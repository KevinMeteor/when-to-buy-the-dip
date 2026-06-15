# When to Buy the Dip?

A data-driven framework for identifying drawdown events and evaluating when buying the dip is statistically favorable.

Using historical market drawdowns, this project studies:

* Event detection based on rolling highs.
* Forward return and recovery characteristics after drawdowns.
* Empirical market regimes derived from drawdown severity.
* A score-based recommendation system.
* Strategy comparison under different market conditions.

The goal is not to predict market bottoms, but to determine when buying the dip becomes statistically attractive.


## Table of Contents

- [Table of Contents](#table-of-contents)
- [Project Overview](#project-overview)
- [Research Question](#research-question)
- [Research Framework](#research-framework)
- [Event Detection](#event-detection)
  - [Drawdown Definition](#drawdown-definition)
  - [Event Detection Rule](#event-detection-rule)
- [Forward Return Analysis](#forward-return-analysis)
  - [Interim Findings](#interim-findings)
- [Recovery Analysis](#recovery-analysis)
  - [Recovery Characteristics](#recovery-characteristics)
  - [Motivation for Regime Analysis](#motivation-for-regime-analysis)
  - [Interim Findings](#interim-findings-1)
- [Empirical Regime and Scoring System](#empirical-regime-and-scoring-system)
  - [Score Interpretation](#score-interpretation)
  - [Interim Findings](#interim-findings-2)
- [Recommendation System](#recommendation-system)
  - [Recommendation Logic](#recommendation-logic)
  - [Interim Findings](#interim-findings-3)
- [Strategy Evaluation](#strategy-evaluation)
  - [Key Insights](#key-insights)
- [Key Findings](#key-findings)
  - [1. Deeper drawdowns tend to provide more attractive future returns.](#1-deeper-drawdowns-tend-to-provide-more-attractive-future-returns)
  - [2. Recovery times vary substantially across drawdown events.](#2-recovery-times-vary-substantially-across-drawdown-events)
  - [3. Not all drawdowns are equally attractive.](#3-not-all-drawdowns-are-equally-attractive)
  - [4. Empirical regimes provide additional information beyond drawdown severity.](#4-empirical-regimes-provide-additional-information-beyond-drawdown-severity)
  - [5. Score-based recommendations offer a flexible decision framework.](#5-score-based-recommendations-offer-a-flexible-decision-framework)
  - [6. Strategy performance depends on the market environment.](#6-strategy-performance-depends-on-the-market-environment)
  - [7. Buying the dip should be viewed as a probabilistic decision rather than an attempt to predict market bottoms.](#7-buying-the-dip-should-be-viewed-as-a-probabilistic-decision-rather-than-an-attempt-to-predict-market-bottoms)
- [Repository Structure](#repository-structure)
- [Installation](#installation)
- [Usage](#usage)
- [Future Improvements](#future-improvements)



## Project Overview

Buying the dip is one of the most popular investing ideas, yet there is no clear definition of when a drawdown becomes attractive.

This project aims to answer the question from a statistical perspective by analyzing historical drawdown events and their subsequent performance.

Instead of attempting to predict the exact market bottom, the framework focuses on:

* Detecting drawdown events systematically.
* Measuring forward returns after different levels of decline.
* Studying recovery characteristics.
* Identifying empirical market regimes.
* Generating score-based recommendations.
* Evaluating strategy performance under different market conditions.

The framework is developed using the Taiwan 50 ETF (0050.TW) as an example, but the methodology can be generalized to other equity indices and ETFs.


## Research Question

"Buy the dip" is a widely accepted investing principle, but several important questions remain unclear:

* Does a deeper drawdown necessarily imply better future returns?
* How long does it typically take for the market to recover?
* Are all drawdowns equally attractive?
* Can market conditions be classified into different empirical regimes?
* When should investors buy aggressively, average in gradually, or simply wait?

Rather than attempting to predict market bottoms, this project investigates these questions using historical drawdown events and their subsequent behavior.

The objective is to build a data-driven framework that helps determine when buying the dip becomes statistically favorable.

## Research Framework

The framework is constructed in a sequential manner, where each stage builds upon the previous one:


```mermaid
flowchart TD
    A[Rolling High]
    B[Event Detection]
    C[Forward Return Analysis]
    D[Recovery Analysis]
    E[Empirical Regimes]
    F[Scoring System]
    G[Recommendation System]
    H[Strategy Evaluation]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

<p align="center">
  <img
    src="reports/figures/github_final/research_framework.png"
    width="60%"
  >
</p>

<p align="center">
<i>Figure 1. Research framework.</i>
</p>


Starting from rolling-high drawdown events, the project examines subsequent returns and recovery behavior, identifies empirical market regimes, and ultimately generates score-based recommendations.

The effectiveness of different investment strategies is then evaluated under various market conditions.


<!-- ### Workflow

| Notebook   | Description                       |
| ---------- | --------------------------------- |
| Notebook 1 | Event Detection                   |
| Notebook 2 | Forward Return Analysis           |
| Notebook 3 | Recovery Analysis                 |
| Notebook 4 | Empirical Regime Analysis         |
| Notebook 5 | Score-Based Recommendation System |
| Notebook 6 | Strategy Evaluation               | -->


## Event Detection


<!-- ![Rolling High Event Example](reports/figures/github_final/rolling_high_event_example.png) -->

<p align="center">
  <img src="reports/figures/github_final/rolling_high_event_example.png" alt="Rolling High Event Example" width="80%">
</p>
<p align="center"><em>Figure 2. Rolling-high drawdown event example.</em></p>


A drawdown event is defined relative to a rolling historical high.

Whenever the price falls below its recent peak, the percentage decline from the rolling high is measured and tracked as a drawdown.

Instead of identifying market bottoms retrospectively, the framework detects events in real time based on observable price movements.

This approach provides a systematic and reproducible definition of "buying the dip", avoiding subjective judgments about whether a decline is large enough to justify investment.


### Drawdown Definition

For each day, drawdown is defined as

<div align="center">

**Drawdown<sub>t</sub> = (Price<sub>t</sub> − RollingHigh<sub>t</sub>) / RollingHigh<sub>t</sub>**

</div>

where

- **Price<sub>t</sub>** denotes the market close price at time *t*.
- **RollingHigh<sub>t</sub>** represents the historical rolling maximum up to time *t*.

A larger negative drawdown corresponds to a deeper market decline.



### Event Detection Rule

A drawdown event is triggered when the decline from the rolling high exceeds a predefined threshold.

Once an event is identified, subsequent market behavior is analyzed through:

* Forward return analysis,
* Recovery characteristics,
* Empirical regime classification,
* Score-based recommendation generation,
* Strategy evaluation.


## Forward Return Analysis

<!-- 
![Mean Forward Return Heatmap](reports/figures/github_final/heatmap_mean_forward_return.png) -->

<p align="center">
  <img src="reports/figures/github_final/heatmap_mean_forward_return.png" alt="Mean Forward Return Heatmap" width="75%">
</p>
<p align="center"><em>Figure 3. Mean forward return after drawdown events.</em></p>


To investigate whether deeper drawdowns lead to better investment opportunities, forward returns are measured following each drawdown event.

The heatmap below summarizes the average future returns across different drawdown levels and investment horizons.

In general, larger drawdowns tend to be associated with higher subsequent returns, although the magnitude and timing vary across horizons.


<!-- ![Win Rate Heatmap](reports/figures/github_final/heatmap_win_rate.png) -->

<p align="center">
  <img src="reports/figures/github_final/heatmap_win_rate.png" alt="Win Rate Heatmap" width="75%">
</p>
<p align="center"><em>Figure 4. Win rate after drawdown events.</em></p>



Average returns alone do not provide a complete picture.

Therefore, the probability of achieving positive returns after each drawdown event is also examined.

The win-rate heatmap shows how frequently different drawdown levels are followed by positive performance, providing an additional perspective on the attractiveness of buying the dip.



<!-- ![Average Event Path](reports/figures/github_final/event_vs_baseline_mean_return.png) -->

<p align="center">
  <img src="reports/figures/github_final/event_vs_baseline_mean_return.png" alt="Average Event Path" width="80%">
</p>
<p align="center"><em>Figure 5. Average event path versus baseline market behavior.</em></p>



To better understand the dynamics following a drawdown, the average event path is compared with the unconditional market behavior.

This comparison highlights how prices typically evolve after drawdown events relative to the overall market trend.

The results suggest that drawdown events exhibit distinct recovery patterns, supporting the hypothesis that not all market declines are equivalent.


### Interim Findings

Several observations emerge from the forward return analysis:

* Deeper drawdowns generally provide more attractive future returns.
* Positive return probabilities vary across market conditions.
* Recovery trajectories differ substantially from unconditional market behavior.
* Not every decline represents an equally favorable buying opportunity.

These findings motivate further investigation into recovery characteristics and market regimes.



## Recovery Analysis


<!-- ![Recovery Days ECDF](reports/figures/github_final/recovery_days_ecdf.png) -->

<p align="center">
  <img src="reports/figures/github_final/recovery_days_ecdf.png" alt="Recovery Days ECDF" width="75%">
</p>
<p align="center"><em>Figure 6. Empirical distribution of recovery days.</em></p>


Buying the dip involves not only return potential but also the time required for the market to recover.

To quantify this aspect, the recovery time of each drawdown event is measured.

Recovery is defined as the number of days required for the price to regain its previous rolling high.

The empirical cumulative distribution function (ECDF) below summarizes the distribution of recovery durations across historical events.


### Recovery Characteristics

Recovery times exhibit substantial variation across events.

Some drawdowns recover quickly, while others require considerably longer periods before reaching their previous highs.

This variability suggests that expected returns alone are insufficient for evaluating buying opportunities.

Time-to-recovery should also be considered when assessing the attractiveness of a drawdown.


### Motivation for Regime Analysis

The heterogeneous recovery behavior observed across events indicates that not all drawdowns are created equal.

Although deeper declines may offer higher expected returns, some events recover rapidly whereas others remain underwater for extended periods.

These differences motivate the need for empirical market regimes, which aim to distinguish favorable and unfavorable environments based on historical characteristics.


### Interim Findings

The recovery analysis reveals several important observations:

* Recovery durations vary substantially across drawdown events.
* Return potential and recovery speed are not always aligned.
* Some declines remain underwater for prolonged periods.
* Market conditions appear to differ systematically across events.

These findings motivate the introduction of empirical market regimes and score-based recommendations.



## Empirical Regime and Scoring System


<!-- ![Score Distribution by Empirical Regime](reports/figures/github_final/rolling_high_score_distribution_by_empirical_regime.png) -->

<p align="center">
  <img src="reports/figures/github_final/rolling_high_score_distribution_by_empirical_regime.png" alt="Score Distribution by Empirical Regime" width="75%">
</p>
<p align="center"><em>Figure 7. Score distribution by empirical regime.</em></p>



<!-- ![Score Boxplot by Empirical Regime](reports/figures/github_final/rolling_high_score_boxplot_by_empirical_regime.png) -->

<p align="center">
  <img src="reports/figures/github_final/rolling_high_score_boxplot_by_empirical_regime.png" alt="Score Boxplot by Empirical Regime" width="70%">
</p>
<p align="center"><em>Figure 8. Score boxplot by empirical regime.</em></p>




The previous analyses show that drawdowns differ substantially in terms of both forward returns and recovery characteristics.

To distinguish favorable and unfavorable environments, historical events are grouped into empirical regimes based on their observed characteristics.

A composite score is then constructed to summarize the overall attractiveness of each event.

The score incorporates multiple dimensions, including:

* Drawdown severity,
* Recovery behavior,
* Market stabilization,
* Risk penalties.

Rather than relying solely on the magnitude of a decline, the framework evaluates drawdowns from multiple perspectives to provide a more comprehensive assessment.



### Score Interpretation

Higher scores indicate more favorable conditions for buying the dip, whereas lower scores suggest elevated uncertainty and weaker recovery characteristics.

Instead of predicting market bottoms, the score aims to quantify the relative attractiveness of historical drawdown events and provide a systematic basis for investment decisions.


### Interim Findings

The empirical regimes reveal substantial differences across drawdown events.

The score distribution varies systematically between regimes, suggesting that market conditions can be distinguished beyond drawdown depth alone.

These results provide the foundation for a score-based recommendation system.


## Recommendation System

<!-- ![Recommendation Distribution Across Drawdown States](reports/figures/github_final/score_based_recommendation_distribution_across_drawdown_states.png) -->

<p align="center">
  <img src="reports/figures/github_final/score_based_recommendation_distribution_across_drawdown_states.png" alt="Recommendation Distribution Across Drawdown States" width="80%">
</p>
<p align="center"><em>Figure 9. Recommendation distribution across drawdown states.</em></p>


The empirical score is translated into actionable recommendations to support investment decisions.

Rather than treating all drawdowns equally, the framework classifies events into different recommendation categories according to their overall attractiveness.

Depending on the market conditions, investors may:

* Buy aggressively,
* Scale in gradually,
* Wait for further stabilization.

This approach recognizes that deeper declines do not always imply better opportunities and that investment decisions should depend on a combination of return potential and risk characteristics.


### Recommendation Logic

The recommendation system is designed to transform historical evidence into a practical decision framework.

Instead of relying on subjective judgments, the recommendations are generated systematically from the empirical score.

The framework aims to answer the following question:

> Given the current market state, should investors buy aggressively, average in gradually, or simply wait?

By combining drawdown severity, recovery characteristics, and market stabilization signals, the recommendation system provides a structured approach to buying the dip.

Table 1 summarizes the recommended strategy under each empirical regime according to the utility criterion.


<!-- 
| empirical_regime   | Best by Avg Return    | avg_return_value   | Best by Median Return   | median_return_value   | Best by Win Rate   | win_rate_value   | Best by Avg Utility   | avg_utility_value   |
|:-------------------|:----------------------|:-------------------|:------------------------|:----------------------|:-------------------|:-----------------|:----------------------|:--------------------|
| Q1_low_score       | all_in                | 21.39%             | dca_3x_63d              | 21.01%                | all_in             | 87.50%           | dca_3x_63d            | 13.44%              |
| Q2_mid_low_score   | wait_price_above_ma20 | 19.99%             | all_in                  | 4.57%                 | all_in             | 75.00%           | wait_price_above_ma20 | 12.48%              |
| Q3_mid_high_score  | all_in                | 29.56%             | all_in                  | 23.61%                | all_in             | 100.00%          | all_in                | 23.45%              |
| Q4_high_score      | all_in                | 29.93%             | all_in                  | 25.22%                | all_in             | 87.50%           | all_in                | 24.00%              | -->


<p align="center">
<b>Table 1. Recommended Strategy by Empirical Regime</b>
</p>

| Empirical Regime | Recommended Strategy | Utility Score |
|-----------------|---------------------|--------------:|
| Q1 Low Score    | DCA (3× over 63 days) | 13.44% |
| Q2 Mid-Low Score | Wait above MA20     | 12.48% |
| Q3 Mid-High Score | All-in             | 23.45% |
| Q4 High Score   | All-in                | 24.00% |



### Interim Findings

The recommendation distribution varies significantly across drawdown states.

Table 1 indicates that more favorable market regimes are generally associated with more aggressive investment strategies.

This suggests that market conditions influence the desirability of buying opportunities and that a single fixed rule may not be appropriate for all environments.

The score-based recommendation system provides a flexible framework that adapts to different market conditions.


## Strategy Evaluation


<!-- ![Strategy Return Distribution](reports/figures/github_final/strategy_distribution_boxplot.png) -->

<p align="center">
  <img src="reports/figures/github_final/strategy_distribution_boxplot.png" alt="Strategy Return Distribution" width="70%">
</p>
<p align="center"><em>Figure 10. Strategy return distribution.</em></p>


The ultimate objective of the framework is not merely to classify market conditions, but to improve investment outcomes.

To evaluate the practical usefulness of the recommendation system, multiple investment strategies are compared across historical drawdown events.

The distribution of total returns highlights the variability and risk characteristics associated with each strategy.



<!-- ![Strategy Performance Comparison](reports/figures/github_final/strategy_performance.png) -->

<p align="center">
  <img src="reports/figures/github_final/strategy_performance.png" alt="Strategy Performance Comparison" width="80%">
</p>
<p align="center"><em>Figure 11. Strategy performance comparison.</em></p>



In addition to return distributions, the aggregate performance of different strategies is examined.

The comparison provides insight into the trade-offs between aggressiveness, risk exposure, and timing decisions.

Rather than identifying a universally optimal strategy, the framework aims to evaluate how different approaches behave under varying market environments.


Table 2 summarizes the historically best-performing strategy under different drawdown thresholds.


<p align="center">
<b>Table 2. Best Strategy by Threshold</b>
</p>


| Drawdown Threshold | Best Strategy   | Mean Total Return | Median Post-Entry Drawdown |
| ------------------ | --------------- | ----------------: | -------------------------: |
| 20%                | Wait above MA20 |            33.56% |                     -9.30% |
| 15%                | Wait above MA20 |            38.34% |                     -9.30% |
| 10%                | Wait above MA20 |            23.91% |                    -10.72% |
| 5%                 | All-in          |            20.11% |                    -21.30% |

<!-- 
|   threshold | strategy              |   mean_total_return |   median_post_entry_max_drawdown |
|------------:|:----------------------|--------------------:|---------------------------------:|
|       -0.20  | Wait above MA20 |            0.335526 |                       -0.0930376 |
|       -0.15 | Wait above MA20 |            0.383405 |                       -0.0930376 |
|       -0.10  | Wait above MA20 |            0.239134 |                       -0.1072    |
|       -0.05 | All-in                |            0.201102 |                       -0.213015  | -->





### Key Insights

Several important observations emerge from the strategy evaluation:

* Strategy performance depends strongly on market conditions.
* A single fixed rule may not be optimal across all drawdown events.
* Recommendation-based approaches provide a flexible framework for adapting to different environments.
* Risk and return should be considered jointly when evaluating investment decisions.

Overall, the results suggest that market regimes and score-based recommendations can provide additional information beyond drawdown depth alone.


## Key Findings

Several important insights emerge from the analysis:

### 1. Deeper drawdowns tend to provide more attractive future returns.

Historical evidence suggests that larger declines are generally associated with higher subsequent returns, although considerable variation exists across events.

### 2. Recovery times vary substantially across drawdown events.

Some events recover quickly, while others remain underwater for prolonged periods. Expected returns and recovery speed are not always aligned.

### 3. Not all drawdowns are equally attractive.

Market conditions differ significantly across events. Drawdown depth alone is insufficient for evaluating buying opportunities.

### 4. Empirical regimes provide additional information beyond drawdown severity.

Different regimes exhibit distinct return and recovery characteristics, suggesting that market states matter.

### 5. Score-based recommendations offer a flexible decision framework.

Rather than relying on a fixed threshold, the framework adapts recommendations according to historical evidence and market conditions.

### 6. Strategy performance depends on the market environment.

No single strategy dominates under all circumstances. Adaptive approaches may provide advantages over static rules.

### 7. Buying the dip should be viewed as a probabilistic decision rather than an attempt to predict market bottoms.

The objective of the framework is not to forecast exact turning points, but to identify situations in which buying the dip becomes statistically favorable.


---

## Repository Structure

```text
when-to-buy-the-dip
│
├── notebooks/
│     01_rolling_high_event_detection.ipynb
│     02_event_study_analysis.ipynb
│     03_recovery_analysis.ipynb
│     04_strategy_evaluation.ipynb
│     05_strategy_decision_framework.ipynb
│     06_empirical_regime_mapping.ipynb
│
├── src/
│     data/
│     event_detection/
│     recovery/
│     scoring/
│     strategy/
│     visualization/
│
├── reports/
│     figures/
│          github_final/
│
├── data/
│     raw/
│     external/
│     processed/
│
├── README.md
└── requirements.txt
```



## Installation

Clone the repository:

```bash
git clone https://github.com/KevinMeteor/when-to-buy-the-dip.git

cd when-to-buy-the-dip
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

The notebooks are designed to be executed sequentially:

1. Event Detection
2. Forward Return Analysis
3. Recovery Analysis
4. Empirical Regime Analysis
5. Recommendation System
6. Strategy Evaluation

Price data are downloaded from Yahoo Finance and cached locally under:

```text
data/raw/cache/
```


## Future Improvements

Possible extensions of this framework include:

* Applying the methodology to other equity indices and ETFs.
* Incorporating macroeconomic variables and volatility indicators.
* Exploring machine learning approaches for regime classification.
* Evaluating dynamic asset allocation strategies.
* Performing out-of-sample and cross-market validation.

The current framework focuses on historical drawdown behavior and provides a foundation for more advanced research.
