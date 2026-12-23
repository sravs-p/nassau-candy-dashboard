import streamlit as st
import pandas as pd

def load_data(path):
    df = pd.read_csv(path, parse_dates=["Order Date", "Ship Date"])
    return df

def product_metrics(df):
    g = df.groupby(["Product Name", "Division", "Factory"], as_index=False).agg(
        Sales=("Sales", "sum"), Units=("Units", "sum"),
        Cost=("Cost", "sum"), Profit=("Gross Profit", "sum"))
    g["Margin"] = g["Profit"] / g["Sales"]
    g["Profit_per_Unit"] = g["Profit"] / g["Units"]
    g["Revenue_Share"] = g["Sales"] / g["Sales"].sum()
    g["Profit_Share"] = g["Profit"] / g["Profit"].sum()
    g["Cost_Ratio"] = g["Cost"] / g["Sales"]
    return g

def add_flags(g, threshold):
    med = g["Sales"].median()
    def seg(r):
        if r.Sales >= med and r.Margin >= threshold: return "Star"
        if r.Sales >= med: return "Volume Trap - Reprice"
        if r.Margin >= threshold: return "Niche/Growth"
        return "Discontinuation Review"
    g["Segment"] = g.apply(seg, axis=1)
    return g

def pareto(g, col):
    p = g.sort_values(col, ascending=False).reset_index(drop=True)
    p["Cum_Pct"] = p[col].cumsum() / p[col].sum()
    return p
