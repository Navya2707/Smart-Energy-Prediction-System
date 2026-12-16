from src.analytics import (
    get_daily_demand,
    get_monthly_demand,
    get_peak_demand,
    get_minimum_demand,
    get_weekday_weekend_demand,
    get_monthly_anomalies,
    get_database_summary
)

print("\n========== DATABASE SUMMARY ==========")
print(get_database_summary().to_string(index=False))

print("\n========== DAILY DEMAND ==========")
print(get_daily_demand().head(5).to_string(index=False))

print("\n========== MONTHLY DEMAND ==========")
print(get_monthly_demand().head(5).to_string(index=False))

print("\n========== PEAK DEMAND ==========")
print(get_peak_demand().to_string(index=False))

print("\n========== MINIMUM DEMAND ==========")
print(get_minimum_demand().to_string(index=False))

print("\n========== WEEKDAY VS WEEKEND ==========")
print(get_weekday_weekend_demand().to_string(index=False))

print("\n========== MONTHLY ANOMALIES ==========")
print(get_monthly_anomalies().head(5).to_string(index=False))