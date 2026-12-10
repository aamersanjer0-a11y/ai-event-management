import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestRegressor
exec(open(__file__.replace("rf_robust.py","rf_traffic.py")).read().split("train, test =")[0])
def fit_pred(tr, te, f, seed=42):
    r = RandomForestRegressor(n_estimators=300, min_samples_leaf=5, max_features=0.5, n_jobs=-1, random_state=seed).fit(tr[f], tr[T]); return r.predict(te[f])
def mets(y,p): e=p-y; return np.abs(e).mean(), np.sqrt((e**2).mean())
# 1) validation: train 2022 -> validate 2023
tr, va = df[df.year==2022], df[df.year==2023]
prof = tr.groupby(["district","weekday","hour"])[T].mean().rename("b").reset_index()
vb = va.merge(prof, on=["district","weekday","hour"], how="left")
rows=[("baseline", *mets(vb[T].values, vb.b.values))]
for n,f in SETS.items(): rows.append((n, *mets(va[T].values, fit_pred(tr,va,f))))
val = pd.DataFrame(rows, columns=["model","val_MAE_2023","val_RMSE_2023"]).round(3); print(val.to_string(index=False))
val.to_csv("rf_validation_2023.csv", index=False)
best = val.iloc[1:].sort_values("val_MAE_2023").iloc[0].model; print("BEST on validation:", best)
# 2) final: train 2022-23, test 2024, 5 seeds
train, test = df[df.year<=2023], df[df.year==2024]
f = SETS[best]; res=[]
for s in [1,2,3,4,5]: res.append(mets(test[T].values, fit_pred(train,test,f,s)))
res=np.array(res); print("5 seeds MAE mean/sd", res[:,0].mean().round(3), res[:,0].std().round(4), "RMSE", res[:,1].mean().round(3), res[:,1].std().round(4))
# 3) bootstrap CI of MAE gain by day-blocks (2024)
prof = train.groupby(["district","weekday","hour"])[T].mean().rename("b").reset_index()
t = test.merge(prof, on=["district","weekday","hour"]); t["p"]=fit_pred(train,t,f,42)
t["date"]=t.datetime.dt.date; t["ab"]=(t.b-t[T]).abs(); t["ar"]=(t.p-t[T]).abs()
d = t.groupby("date")[["ab","ar"]].agg(["sum","count"])
rng=np.random.default_rng(0); idx=np.arange(len(d)); g=[]
for _ in range(2000):
    i=rng.choice(idx,len(idx)); b=d[("ab","sum")].values[i].sum(); r=d[("ar","sum")].values[i].sum(); g.append((b-r)/b*100)
print("MAE gain % 95% CI (day bootstrap):", np.percentile(g,[2.5,50,97.5]).round(1))
pd.DataFrame({"metric":["MAE_mean_5seeds","MAE_sd","RMSE_mean_5seeds","RMSE_sd","gain_CI_low","gain_CI_med","gain_CI_high"],
 "value":[res[:,0].mean(),res[:,0].std(),res[:,1].mean(),res[:,1].std(),*np.percentile(g,[2.5,50,97.5])]}).round(4).to_csv("rf_robustness.csv",index=False)
