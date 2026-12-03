import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from core import theme
from core.data import load_data
from core.evaluation import FEATURE_INFO, model_report
from core.llm import chat_panel

df = load_data()
theme.header("report", "Model Report",
             "How the churn models were built and tested: data analysis, models and experimental results.")

c = st.columns(2)
horizon = c[0].radio("Churn = no purchase in the next…", [60, 90], index=1, horizontal=True,
                     format_func=lambda d: f"{d} days", key="rep_horizon")
max_epochs = c[1].select_slider("Neural network: maximum epochs", [5, 6, 7, 8], 8, key="rep_epochs")
r = model_report(df, horizon, max_epochs)
X, y, table, hist = r["X"], r["y"], r["table"], r["history"]
pct = lambda v: f"{v:.1%}"
NO_BAR = {"displayModeBar": False}


def show_chart(fig, legend_below=True, **kw):
    """Phone-friendly chart: room for axis numbers, legend under the plot, no toolbar over the title."""
    fig.update_layout(margin=dict(l=55, r=10, t=50, b=55), title_x=0, **kw)
    if legend_below:
        fig.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.22, x=0, title_text=""))
    st.plotly_chart(fig, width="stretch", config=NO_BAR)

tab1, tab2, tab3 = st.tabs(["1. Data Analysis", "2. Model", "3. Experimental Results"])

# ── 1. DATA ANALYSIS ─────────────────────────────────────────────────────
with tab1:
    st.subheader("Dataset")
    k = st.columns(4)
    k[0].metric("Sales lines", f"{len(df):,}")
    k[1].metric("Orders", f"{df.InvoiceNo.nunique():,}")
    k[2].metric("Customers", f"{df.CustomerID.nunique():,}")
    k[3].metric("Products", f"{df.StockCode.nunique():,}")
    st.caption(f"UCI Online Retail, {df.Date.min():%d %b %Y} to {df.Date.max():%d %b %Y}, {df.Country.nunique()} countries. "
               "Cleaning: cancelled orders, zero/negative quantities or prices, non-product codes (postage, fees) "
               "and the partial last day were removed.")

    monthly = df.groupby(pd.Grouper(key="Date", freq="MS")).Revenue.sum()
    show_chart(px.bar(monthly, title="Monthly revenue (Rs)", labels={"value": "Rs", "Date": ""}).update_layout(showlegend=False))

    st.subheader("Churn label")
    st.write(f"For every customer we look only at what was known on **{r['cutoff'] - pd.Timedelta(days=1):%d %b %Y}**. "
             f"A customer is labelled **churned (1)** if they placed no order in the following **{horizon} days**, "
             f"otherwise **active (0)**. This gives **{len(X):,} customers**.")
    bal = y.map({0: "Active (0)", 1: "Churned (1)"}).value_counts()
    a, b = st.columns(2)
    with a:
        show_chart(px.pie(values=bal.values, names=bal.index, title="Class balance", hole=.45,
                          color=bal.index, color_discrete_map={"Active (0)": "#0B4F4C", "Churned (1)": "#D9645A"}))
    b.markdown(f"- Churned: **{y.sum():,}** ({pct(y.mean())})\n- Active: **{(1 - y).sum():,}** ({pct(1 - y.mean())})\n"
               f"- Classes are reasonably balanced, so accuracy is meaningful, but we also report F1, precision and recall.\n"
               f"- A model that always guesses the most common class would score **{pct(max(y.mean(), 1 - y.mean()))}** accuracy. "
               "That is the baseline to beat.")

    st.subheader("Features (inputs to every model)")
    feats = pd.DataFrame({"Meaning": FEATURE_INFO,
                          "Median (active)": X[y == 0].median(), "Median (churned)": X[y == 1].median()}).round(1)
    st.dataframe(feats, width="stretch")
    show_chart(px.box(X.assign(Label=y.map({0: "Active", 1: "Churned"})), x="Label", y="recency", color="Label",
                           points=False, title="Days since last order", labels={"Label": "", "recency": "days"},
                           color_discrete_map={"Active": "#0B4F4C", "Churned": "#D9645A"}), showlegend=False)
    corr = X.corrwith(y, method="spearman").sort_values()
    show_chart(px.bar(corr, orientation="h", title="Correlation with churn (Spearman)",
                      labels={"value": "correlation", "index": ""}), showlegend=False, margin_l=95)

# ── 2. MODEL ─────────────────────────────────────────────────────────────
with tab2:
    s = r["sizes"]
    st.subheader("Data split")
    k = st.columns(3)
    k[0].metric("Training", f"{s['train']:,}", "70%", delta_color="off")
    k[1].metric("Validation", f"{s['validation']:,}", "15%", delta_color="off")
    k[2].metric("Test", f"{s['test']:,}", "15%", delta_color="off")
    st.caption("Stratified random split (seed 42), so each part has the same churn rate. The test set is used only once, "
               "for the final scores. The validation set is used to monitor the neural network after each epoch.")

    st.subheader("Machine learning models")
    st.markdown(
        "- **Logistic Regression**: a linear model. Features are log-transformed and standardised first.\n"
        "- **Random Forest**: 300 decision trees, at least 5 customers per leaf, no scaling needed.")
    st.subheader("Deep learning model: neural network (MLP)")
    st.markdown(
        f"| Setting | Value |\n|---|---|\n"
        f"| Architecture | 8 inputs → 64 (ReLU) → 32 (ReLU) → 1 (sigmoid) |\n"
        f"| Optimiser | Adam, learning rate 0.0001, L2 penalty 0.001 |\n"
        f"| Batch size | 32 |\n"
        f"| Loss | Binary cross-entropy (log loss) |\n"
        f"| Epochs | 5 minimum, {max_epochs} maximum; early stopping after epoch 5 (patience 2 on validation loss) |\n"
        f"| Preprocessing | log(1+x), then standardise (fitted on training data only) |")
    st.caption("After every epoch the training loss, validation loss and validation accuracy / F1 / AUC are recorded. "
               "The weights from the epoch with the lowest validation loss are kept.")

# ── 3. EXPERIMENTAL RESULTS ──────────────────────────────────────────────
with tab3:
    st.subheader("Test set scores (unseen customers)")
    show = table.rename(columns={"accuracy": "Accuracy", "loss": "Loss (log loss)", "precision": "Precision",
                                 "recall": "Recall", "f1": "F1-score", "auc": "AUC"})
    st.dataframe(show.style.format("{:.3f}").highlight_max(subset=["Accuracy", "Precision", "Recall", "F1-score", "AUC"],
                                                          color="#BFE3DE")
                 .highlight_min(subset=["Loss (log loss)"], color="#BFE3DE"), width="stretch")
    st.caption(f"Green = best in column. Baseline (always guess the most common class): accuracy {pct(r['majority_acc'])}.")
    long = table[["accuracy", "precision", "recall", "f1", "auc"]].reset_index(names="Model").melt("Model")
    show_chart(px.bar(long, x="variable", y="value", color="Model", barmode="group", title="Model comparison",
                      labels={"variable": "", "value": "score"}, range_y=[0, 1]))

    st.subheader("Confusion matrices")
    cols = st.columns(len(r["results"]))
    for col, (name, res) in zip(cols, r["results"].items()):
        cm = res["confusion"]
        fig = go.Figure(go.Heatmap(z=cm, x=["Pred. active", "Pred. churn"], y=["Actual active", "Actual churn"],
                                   text=cm, texttemplate="%{text}", colorscale=[[0, "#EEF4F3"], [1, "#0B4F4C"]], showscale=False))
        fig.update_xaxes(showticklabels=True, side="bottom")
        fig.update_yaxes(showticklabels=True, autorange="reversed")
        with col:
            show_chart(fig, legend_below=False, title=name, height=320, margin_l=95)
    st.caption("Top-left = active customers correctly left alone. Bottom-right = churners caught. "
               "Top-right = false alarms. Bottom-left = churners missed.")

    st.subheader("Neural network training (per epoch)")
    best = r["best_epoch"]
    stopped = len(hist) < max_epochs
    st.write(f"Trained for **{len(hist)} epochs**"
             + (f" (early stopping: validation loss did not improve after epoch {best})" if stopped else "")
             + f". Best epoch: **{best}** (validation loss {hist.val_loss[best]:.3f}).")
    loss = go.Figure()
    loss.add_scatter(x=hist.index, y=hist.train_loss, name="Training loss", mode="lines+markers")
    loss.add_scatter(x=hist.index, y=hist.val_loss, name="Validation loss", mode="lines+markers")
    loss.add_vline(x=best, line_dash="dot", annotation_text="best")
    loss.update_layout(title="Training vs validation loss", xaxis_title="Epoch", yaxis_title="Log loss",
                       xaxis_dtick=1)
    show_chart(loss)
    sc = go.Figure()
    for col_, label in [("train_acc", "Training accuracy"), ("val_acc", "Validation accuracy"),
                        ("val_f1", "Validation F1"), ("val_auc", "Validation AUC")]:
        sc.add_scatter(x=hist.index, y=hist[col_], name=label, mode="lines+markers")
    sc.update_layout(title="Scores per epoch", xaxis_title="Epoch", xaxis_dtick=1)
    show_chart(sc)
    st.dataframe(hist.rename(columns={"train_loss": "Train loss", "val_loss": "Val loss", "train_acc": "Train acc",
                                      "val_acc": "Val acc", "val_f1": "Val F1", "val_auc": "Val AUC"})
                 .style.format("{:.3f}"), width="stretch")

    st.subheader("Overfitting check (training vs test accuracy)")
    gap = pd.DataFrame({"Training": {k: v["accuracy"] for k, v in r["train_scores"].items()},
                        "Test": table.accuracy})
    gap["Gap"] = gap.Training - gap.Test
    st.dataframe(gap.style.format("{:.3f}"), width="stretch")

    st.subheader("Conclusion")
    best_f1, best_loss = table.f1.idxmax(), table.loss.idxmin()
    big_gap = gap.Gap.idxmax()
    nn = "Neural Network (MLP)"
    nn_gap = hist.val_loss[best] - hist.train_loss[best]
    beat = table.accuracy > r["majority_acc"]
    lines = [
        f"**Best F1-score:** {best_f1} ({table.f1[best_f1]:.3f}). **Lowest loss:** {best_loss} ({table.loss[best_loss]:.3f}).",
        (f"All models beat the {pct(r['majority_acc'])} baseline accuracy" if beat.all() else
         f"{', '.join(beat[~beat].index)} did not beat the {pct(r['majority_acc'])} baseline accuracy")
        + f", with average AUC {table.auc.mean():.2f}. Churn is only partly predictable from purchase history alone.",
        f"Test accuracy ranges from {table.accuracy.min():.1%} to {table.accuracy.max():.1%} across the three models.",
        f"{big_gap} has the largest train-test accuracy gap ({gap.Gap[big_gap]:.1%})"
        + (", a sign of overfitting." if gap.Gap[big_gap] > 0.05 else "; no model overfits strongly."),
        f"At its best epoch the neural network's validation loss is {nn_gap:+.3f} vs training loss, "
        + ("so it generalises well." if nn_gap < 0.05 else "a sign it starts to overfit."),
        f"Validation loss was lowest at epoch {best} of {len(hist)}"
        + (f"; training stopped early because it did not improve after that." if len(hist) < max_epochs else "."),
    ]
    st.markdown("\n".join(f"- {t}" for t in lines))

chat_panel("Model report for churn prediction (" + str(horizon) + "-day window).\nTest scores:\n"
           + table.round(3).to_string() + "\nNeural network per-epoch history:\n" + hist.round(3).to_string()
           + f"\nBest epoch {r['best_epoch']}. Split sizes {r['sizes']}. Churn rate {y.mean():.1%}.")
