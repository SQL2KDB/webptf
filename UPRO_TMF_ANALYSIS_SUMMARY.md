# UPRO and TMF Analysis Summary
## Period: April 3, 2023 to April 3, 2024

## Executive Summary

For the period **April 3, 2023 to April 3, 2024**:
- **UPRO (3x S&P 500)** returned **+77.95%** ($100 → $177.95)
- **TMF (3x 20+ Year Treasuries)** returned **-42.00%** ($100 → $58.00)
- **UPRO outperformed TMF by 119.95 percentage points**

This was a period of strong stock market performance and poor bond market performance.

## Detailed Analysis

### 1. UPRO (ProShares UltraPro S&P500)
- **Start price (Apr 3, 2023):** $37.87
- **End price (Apr 2, 2024):** $67.39
- **Return:** +77.95%
- **Dividends:** $0.4430 per share (4 dividends in period)
- **Splits:** None
- **Comparison to S&P 500 (SPY):** SPY returned +28.08%, UPRO delivered ~2.78x leverage (expected ~3x)

### 2. TMF (Direxion Daily 20+ Year Treasury Bull 3X Shares)
- **Start price (Apr 3, 2023):** $81.22
- **End price (Apr 2, 2024):** $47.11
- **Return:** -42.00%
- **Key Event:** 1-for-10 reverse split on December 4, 2023 (ratio: 0.1)
- **Dividends:** None in this period
- **Note:** The reverse split is automatically accounted for in adjusted prices

### 3. Portfolio Combinations (No Rebalancing)

| Portfolio | Return | $100 → | Gain/Loss |
|-----------|--------|--------|-----------|
| 100% UPRO | +77.95% | $177.95 | +$77.95 |
| 75% UPRO / 25% TMF | +47.96% | $147.96 | +$47.96 |
| **60% UPRO / 40% TMF** | **+29.97%** | **$129.97** | **+$29.97** |
| 55% UPRO / 45% TMF | +23.97% | $123.97 | +$23.97 |
| 50% UPRO / 50% TMF | +17.97% | $117.97 | +$17.97 |
| 40% UPRO / 60% TMF | +5.98% | $105.98 | +$5.98 |
| 25% UPRO / 75% TMF | -12.01% | $87.99 | -$12.01 |
| 100% TMF | -42.00% | $58.00 | -$42.00 |

**Note:** 60% UPRO / 40% TMF is the "Hedgefundie's Excellent Adventure" (HFEA) allocation.

### 4. Correlation Analysis
- **Daily return correlation (UPRO vs TMF):** 0.2044
- **Interpretation:** Low positive correlation (0.20) suggests good diversification benefits
- In this period, diversification reduced returns compared to 100% UPRO, but would reduce risk in other market environments

## Project0 Test Cases

### Test Files Created:
1. `test_portfolio_1.json` - 100% UPRO
2. `test_portfolio_2.json` - 100% TMF  
3. `test_portfolio_3.json` - 60% UPRO / 40% TMF (HFEA)
4. `test_portfolio_4.json` - 50% UPRO / 50% TMF
5. `test_portfolio_5.json` - 40% UPRO / 60% TMF

### How to Test project0:
```bash
# Terminal 1: Start the app
source venv/bin/activate
python src/app.py

# Terminal 2: Test a portfolio
curl -X POST http://localhost:5000/analyze \
  -H 'Content-Type: application/json' \
  -d @test_portfolio_1.json
```

### Expected Results (Tolerance: ±$2.00):
- **100% UPRO:** ~$177.95
- **100% TMF:** ~$58.00  
- **60/40 HFEA:** ~$129.97
- **50/50:** ~$117.97
- **40/60:** ~$105.98

## Market Context

### S&P 500 Performance:
- **SPY return:** +28.08% (Apr 3, 2023 to Apr 2, 2024)
- **UPRO achieved:** 2.78x leverage (77.95% / 28.08%)
- **Expected:** ~3x leverage (slightly less due to volatility decay)

### Bond Market Context:
- 2023-2024 was a challenging period for long-term treasuries
- Rising interest rates negatively impacted bond prices
- TMF's -42% return reflects 3x leveraged exposure to this decline

### Diversification Benefit:
- Despite low correlation (0.20), both assets didn't provide hedging in this period
- In this specific period, diversification reduced returns but would typically reduce risk
- The HFEA strategy underperformed 100% UPRO by 47.98 percentage points

## Files Created for Analysis

### Analysis Scripts:
1. `test_upro_calculation.py` - UPRO performance analysis
2. `test_portfolio_comparison.py` - Portfolio combination analysis
3. `test_project0_portfolios.py` - Project0 test case generator

### Test Files:
1. `test_portfolio_[1-5].json` - Individual test cases
2. `test_portfolio_summary.json` - Combined test summary

### Verification Scripts:
1. `verify_tmf_test.py` - TMF verification (PASSED)
2. `run_tmf_test.sh` - Manual test script

## Conclusion

1. **UPRO performed exceptionally well** (+77.95%) due to strong S&P 500 returns
2. **TMF performed poorly** (-42.00%) due to challenging bond market conditions
3. **The 60/40 HFEA portfolio returned +29.97%**, significantly less than 100% UPRO
4. **project0 should correctly calculate** all these scenarios when tested
5. **The reverse split in TMF** is properly handled by yfinance's data

This analysis provides a comprehensive test suite for project0's portfolio analysis functionality, covering both individual assets and portfolio combinations over the specified period.