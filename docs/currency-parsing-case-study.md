# Debugging a currency extraction error

## Failure

Given `Amount: $1,250.00`, the original expression matched the leading `1` and returned $1 instead of $1,250.00. An apparently valid schema could therefore contain a wrong amount.

## Cause and correction

The parser accepted only digits and decimal places after the dollar sign; a comma ended the match. The revised parser captures the currency token, validates grouping and decimal precision, removes grouping commas, and creates a Decimal. Malformed groupings such as `$12,50.00` return no amount rather than a truncated amount.

## Regression tests

`backend/tests/test_extraction_regressions.py` checks grouped/ungrouped amounts, multiple thousands groups, zero, malformed grouping, excess decimal places, negative values, and absent amounts. A workflow test uploads a grouped amount and verifies the result after reloading the case.

## Limitations

This remains a first-dollar-amount heuristic. It does not infer whether the first amount is a subtotal, tax, or disputed amount, and it does not support every currency convention. Those cases need explicit product requirements and separate evaluation.
