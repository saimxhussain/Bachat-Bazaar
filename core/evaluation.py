"""Model evaluation for the churn task: ML models vs. a neural network, on the same data split.

Task: predict whether a customer buys nothing in the next `horizon` days (churn = 1).
Split: 70% train / 15% validation / 15% test, stratified, fixed seed.
- ML models (Logistic Regression, Random Forest) are fit on train and scored on test.
- The neural network (MLP) is trained epoch by epoch on train; after every epoch we record training loss,
  validation loss and validation scores. It trains at least 5 epochs (max 8); early stopping then keeps the epoch with the lowest validation loss.
Every model is scored on the same untouched test set: accuracy, log loss, precision, recall, F1, AUC, confusion matrix.
"""
import copy
import warnings

import numpy as np
import pandas as pd
import streamlit as st
from sklearn.ensemble import RandomForestClassifier
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, log_loss, precision_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

from core.models import _cust_feats, customers_only

SEED = 42
FEATURE_INFO = {
    "recency": "Days since the customer's last order",
    "tenure": "Days since the customer's first order",
    "frequency": "Number of orders",
    "monetary": "Total spend (Rs)",
    "n_products": "Number of different products bought",
    "aov": "Average order value (Rs)",
    "avg_gap": "Average days between orders",
    "orders_90d": "Orders in the last 90 days",
}

# Spend and counts are very skewed, so log-transform then standardise before linear / neural models.
_prep = lambda: [FunctionTransformer(np.log1p), StandardScaler()]


def build_dataset(_df, horizon=90):
    c = customers_only(_df)
    end = c.InvoiceDate.max().normalize() + pd.Timedelta(days=1)
    cut = end - pd.Timedelta(days=horizon)
    X = _cust_feats(c, cut)
    bought = c[c.InvoiceDate >= cut].groupby("CustomerID").InvoiceNo.nunique()
    y = (bought.reindex(X.index).fillna(0) == 0).astype(int).rename("churn")
    return X, y, cut


def split(X, y):
    Xtr, Xtmp, ytr, ytmp = train_test_split(X, y, test_size=0.30, random_state=SEED, stratify=y)
    Xva, Xte, yva, yte = train_test_split(Xtmp, ytmp, test_size=0.50, random_state=SEED, stratify=ytmp)
    return Xtr, Xva, Xte, ytr, yva, yte


def scores(y, p, thr=0.5):
    pred = (p >= thr).astype(int)
    return dict(accuracy=accuracy_score(y, pred), loss=log_loss(y, p, labels=[0, 1]),
                precision=precision_score(y, pred, zero_division=0), recall=recall_score(y, pred),
                f1=f1_score(y, pred), auc=roc_auc_score(y, p),
                confusion=confusion_matrix(y, pred, labels=[0, 1]))


def train_neural_net(Xtr, ytr, Xva, yva, max_epochs=8, patience=2, min_epochs=5, lr=1e-4):
    """Train an MLP one epoch at a time and keep the weights from the best validation-loss epoch.
    Always trains at least `min_epochs`; after that, stops early if validation loss has not improved for `patience` epochs."""
    pre = make_pipeline(*_prep()).fit(Xtr)
    A, B = pre.transform(Xtr), pre.transform(Xva)
    net = MLPClassifier(hidden_layer_sizes=(64, 32), activation="relu", solver="adam", alpha=1e-3,
                        learning_rate_init=lr, random_state=SEED)
    rng = np.random.default_rng(SEED)
    history, best, best_loss, bad = [], None, np.inf, 0
    for epoch in range(1, max_epochs + 1):
        order = rng.permutation(len(A))
        for i in range(0, len(A), 32):                       # one pass over the training data = one epoch
            idx = order[i:i + 32]
            net.partial_fit(A[idx], ytr.values[idx], classes=[0, 1])
        ptr, pva = net.predict_proba(A)[:, 1], net.predict_proba(B)[:, 1]
        history.append(dict(epoch=epoch, train_loss=log_loss(ytr, ptr), val_loss=log_loss(yva, pva),
                            train_acc=accuracy_score(ytr, ptr >= .5), val_acc=accuracy_score(yva, pva >= .5),
                            val_f1=f1_score(yva, pva >= .5), val_auc=roc_auc_score(yva, pva)))
        if history[-1]["val_loss"] < best_loss - 1e-4:
            best_loss, best, bad = history[-1]["val_loss"], copy.deepcopy(net), 0
        else:
            bad += 1
            if bad >= patience and epoch >= min_epochs:       # early stopping
                break
    hist = pd.DataFrame(history).set_index("epoch")
    best_epoch = int(hist.val_loss.idxmin())
    return (lambda X: best.predict_proba(pre.transform(X))[:, 1]), hist, best_epoch


@st.cache_data(show_spinner="Training and evaluating all models (about 30 seconds)...")
def model_report(_df, horizon=90, max_epochs=8):
    X, y, cut = build_dataset(_df, horizon)
    Xtr, Xva, Xte, ytr, yva, yte = split(X, y)

    ml = {
        "Logistic Regression": make_pipeline(*_prep(), LogisticRegression(max_iter=1000)),
        "Random Forest": RandomForestClassifier(n_estimators=300, min_samples_leaf=5, random_state=SEED, n_jobs=-1),
    }
    results, train_scores = {}, {}
    for name, m in ml.items():
        m.fit(Xtr, ytr)
        results[name] = scores(yte, m.predict_proba(Xte)[:, 1])
        train_scores[name] = scores(ytr, m.predict_proba(Xtr)[:, 1])

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        predict_nn, history, best_epoch = train_neural_net(Xtr, ytr, Xva, yva, max_epochs)
    results["Neural Network (MLP)"] = scores(yte, predict_nn(Xte))
    train_scores["Neural Network (MLP)"] = scores(ytr, predict_nn(Xtr))

    table = pd.DataFrame({k: {m: v for m, v in r.items() if m != "confusion"} for k, r in results.items()}).T
    return dict(X=X, y=y, cutoff=cut, sizes=dict(train=len(Xtr), validation=len(Xva), test=len(Xte)),
                results=results, train_scores=train_scores, table=table, history=history,
                best_epoch=best_epoch, majority_acc=max(yte.mean(), 1 - yte.mean()))
