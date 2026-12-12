// Archived aggregate values from BDAPP_FINAL_RESEARCH_REPORT_20261201.md and BDAPP_MASTER_PLAN_STATUS_20261208.md.
export const comparisons=Object.freeze([
  {
    "id": "thermal-10",
    "label": "Thermal A · +10 s",
    "unit": "°C",
    "model": 0.286,
    "baseline": 0.292,
    "baselineName": "Persistence",
    "drift": null,
    "note": "Below the 5% improvement criterion. Coverage 89.29%."
  },
  {
    "id": "thermal-30",
    "label": "Thermal B · +30 s",
    "unit": "°C",
    "model": 0.366,
    "baseline": 0.442,
    "baselineName": "Persistence",
    "drift": null,
    "note": "Coverage 89.12%; temperature forecasting, not cooling-fault diagnosis."
  },
  {
    "id": "thermal-60",
    "label": "Thermal B · +60 s",
    "unit": "°C",
    "model": 0.454,
    "baseline": 0.614,
    "baselineName": "Persistence",
    "drift": null,
    "note": "Coverage 89.34%; conditional on observed outcomes."
  },
  {
    "id": "thermal-120",
    "label": "Thermal B · +120 s",
    "unit": "°C",
    "model": 0.602,
    "baseline": 0.914,
    "baselineName": "Persistence",
    "drift": null,
    "note": "Coverage 91.88%; only 56.20% of complete origins at this horizon had the required future outcome. Not cooling-fault diagnosis."
  },
  {
    "id": "nasa-1",
    "label": "NASA SOH · +1 recorded cycle",
    "unit": "pp",
    "model": 0.468695,
    "baseline": 0.565964,
    "baselineName": "Persistence",
    "drift": 0.468695,
    "note": "Ties drift. Coverage 87.75%; laboratory cells, not live EV pack SOH."
  },
  {
    "id": "nasa-5",
    "label": "NASA SOH · +5 recorded cycles",
    "unit": "pp",
    "model": 1.259158,
    "baseline": 1.561513,
    "baselineName": "Persistence",
    "drift": 1.14359,
    "note": "Drift has lower MAE. Coverage 80.20%; laboratory evidence."
  },
  {
    "id": "nasa-10",
    "label": "NASA SOH · +10 recorded cycles",
    "unit": "pp",
    "model": 1.646448,
    "baseline": 2.287225,
    "baselineName": "Persistence",
    "drift": 1.566252,
    "note": "Drift has lower MAE. Coverage 80.21%; laboratory evidence."
  },
  {
    "id": "inl",
    "label": "INL reference capacity",
    "unit": "Ah",
    "model": 2.304,
    "baseline": 4.2,
    "baselineName": "Persistence",
    "drift": null,
    "note": "Four VINs; three improved and one worsened. No population-level coverage claim."
  },
  {
    "id": "bmw",
    "label": "BMW voltage",
    "unit": "V",
    "model": 1.42,
    "baseline": 1.143,
    "baselineName": "Electrical Ridge",
    "drift": null,
    "note": "Negative comparison: candidate loses to the electrical Ridge reference."
  },
  {
    "id": "motor",
    "label": "PRONOSTIA · +300 s",
    "unit": "source vibration units",
    "model": 0.04732,
    "baseline": 0.04069,
    "baselineName": "Baseline",
    "drift": null,
    "note": "Negative comparison. Laboratory bearings, not validated traction motors or RUL."
  }
]);
export function compare(id){const row=comparisons.find(r=>r.id===id);if(!row)throw new RangeError('Unknown archived comparison');return {...row,relative:(row.baseline-row.model)/row.baseline*100};}
