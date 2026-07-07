def calculate_emi(principal, annual_rate, months):
    if months <= 0:
        return 0
    monthly_rate = annual_rate / (12 * 100)
    if monthly_rate == 0:
        return round(principal / months)
    emi = principal * monthly_rate * ((1 + monthly_rate) ** months) / (((1 + monthly_rate) ** months) - 1)
    return round(emi)


def insurance_estimate(price, engine_cc):
    base = price * 0.025
    cc_factor = 1800 if engine_cc > 500 else 950
    return round(base + cc_factor)


def trade_in_estimate(original_price, age_years, condition_score):
    depreciation = min(0.72, 0.12 * age_years)
    condition_multiplier = max(0.45, min(condition_score, 10) / 10)
    return round(original_price * (1 - depreciation) * condition_multiplier)


def loan_eligibility(monthly_income, existing_emi, requested_emi):
    disposable = max(monthly_income * 0.45 - existing_emi, 0)
    eligible = requested_emi <= disposable
    return {
        "eligible": eligible,
        "max_affordable_emi": round(disposable),
        "debt_to_income": round((existing_emi + requested_emi) / max(monthly_income, 1), 2),
    }


def down_payment(price, percent):
    return round(price * percent / 100)


def total_ownership_cost(price, years, annual_service, annual_insurance, annual_fuel):
    return round(price + years * (annual_service + annual_insurance + annual_fuel))


def fuel_cost(monthly_km, mileage, fuel_price):
    if mileage <= 0:
        return 0
    return round((monthly_km / mileage) * fuel_price)


def exchange_value(original_price, age_years, condition_score, market_multiplier=1.0):
    return round(trade_in_estimate(original_price, age_years, condition_score) * market_multiplier)
