"""Review the precomputed SiTian harmonic verification candidates."""
import csv
import io
import json
from math import isclose
from pathlib import Path
from uuid import uuid4

import streamlit as st

from core import sitian_review as review, sitian_summary as summary
from core.data_loader import numeric, version
from ui.components import enable_review_shortcuts


@st.cache_data(show_spinner=False)
def _index(path, signature):
    return json.loads(path.read_text(encoding="utf-8"))


def _identity(obj):
    return json.dumps([obj["p0"], obj["photometry"], obj["date"], int(obj["rank"])])


def _schema(db):
    db.execute("""
        CREATE TABLE IF NOT EXISTS sitian_verification (
            batch TEXT NOT NULL, reviewer TEXT NOT NULL, number TEXT NOT NULL,
            original TEXT NOT NULL, slot INTEGER NOT NULL CHECK(slot BETWEEN 0 AND 6),
            period_h REAL, note TEXT NOT NULL, updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY(batch, reviewer, number)
        )
    """)


def _choices(database, batch, reviewer):
    with review.review_connection(database) as db:
        _schema(db)
        return {number: (original, slot, period, note)
                for number, original, slot, period, note in db.execute("""
                    SELECT number, original, slot, period_h, note FROM sitian_verification
                    WHERE batch = ? AND reviewer = ?
                """, (batch, reviewer))}


def _matches(obj, decision):
    if not decision or decision[1] != obj["selection_scope"] or decision[-1] is None:
        return False
    return (decision[2:5] == (obj["photometry"], obj["date"].replace("-", ""), int(obj["rank"]))
            and isclose(decision[-1], obj["p0"], rel_tol=1e-12))


def _save(database, batch, reviewer, obj, slot, period, note_key):
    current = summary.final_decisions(database, batch, reviewer).get(obj["number"])
    if not _matches(obj, current):
        st.session_state.sitian_verify_feedback = "原最终周期已改变，请重算这颗小行星的验证候选。"
        return
    with review.review_connection(database) as db:
        _schema(db)
        db.execute("""
            INSERT INTO sitian_verification(batch, reviewer, number, original, slot, period_h, note)
            VALUES(?,?,?,?,?,?,?)
            ON CONFLICT(batch, reviewer, number) DO UPDATE SET original=excluded.original,
                slot=excluded.slot, period_h=excluded.period_h, note=excluded.note,
                updated_at=CURRENT_TIMESTAMP
        """, (batch, reviewer, obj["number"], _identity(obj), slot, period,
              st.session_state[note_key].strip()))
    label = f"候选 {slot} · {period:.5f} h" if slot else "待定"
    st.session_state.sitian_verify_feedback = f"已保存 · {obj['number']} · {label}"
    st.session_state.sitian_verify_advance = obj["number"]


def _ratio(period, reference):
    if not reference:
        return "无参考周期"
    value = period / reference
    for expected, label in ((1., "1:1"), (.5, "1:2"), (2., "2:1")):
        if abs(value / expected - 1) <= .05:
            return f"比值 {value:.4f}，接近 {label}"
    return f"比值 {value:.4f}"


def _download(objects, choices, decisions):
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(("number","name","original_period_h","verified_period_h","slot",
                     "verification_status","grade","photometry","observation_dates","original_scope",
                     "original_candidate_rank","seed_period_h","spectrum_sources",
                     "reference_period_h","verified_reference_ratio","verification_reason"))
    for obj in objects:
        n = obj["number"]
        if n not in choices:
            continue
        _, slot, period, note = choices[n]
        ref = numeric(obj["MPC_period"])
        candidate = next((c for group in obj["groups"] for c in group["candidates"]
                          if c["slot"] == slot and c["period"] == period), None)
        writer.writerow((n,obj["name"],obj["p0"],period,slot,"selected" if slot else "uncertain",
                         decisions[n][0] or obj["grade"],obj["photometry"],obj["observation_dates"],
                         obj["selection_scope"],obj["rank"],candidate["seed"] if candidate else None,
                         "+".join(key for key, value in candidate["spectra"].items() if value) if candidate else "",
                         ref,period / ref if period and ref else None,note))
    st.download_button("导出已验证周期", output.getvalue().encode("utf-8-sig"),
                       "sitian_verified_periods.csv", mime="text/csv")


def show_verification(root, database, batch, reviewer):
    st.subheader("SiTian 周期验证")
    path = root / "_summary/period_verification/index.json"
    if not path.is_file():
        st.info("频谱候选和折叠图正在生成。")
        return
    records = _index(path, version(path))
    decisions = summary.final_decisions(database, batch, reviewer)
    objects = {obj["number"]: obj for obj in records if _matches(obj, decisions.get(obj["number"]))}
    if not objects:
        st.info("当前批次没有可用的周期验证结果。")
        return
    choices = {n: saved for n, saved in _choices(database, batch, reviewer).items()
               if n in objects and saved[0] == _identity(objects[n])}
    stale = sum(d[1] in {"single", "multi"} and n not in objects for n,d in decisions.items())
    if stale:
        st.caption(f"{stale} 颗对象的原采用周期缺少对应预计算结果，须重算后加入。")
    st.caption(f"已验证 {len(choices)}/{len(objects)} 颗")
    _download(objects.values(), choices, decisions)
    numbers = list(objects)
    key = "sitian_verify_asteroid"
    previous = st.session_state.pop("sitian_verify_advance", None)
    target = None
    if previous in objects:
        remaining = numbers[numbers.index(previous)+1:] + numbers[:numbers.index(previous)]
        if target := next((n for n in remaining if n not in choices), None):
            st.session_state[key] = target
    if st.session_state.get(key) not in objects:
        st.session_state[key] = next((n for n in numbers if n not in choices), numbers[0])
    if message := st.session_state.pop("sitian_verify_feedback", None):
        st.toast(message)
    token = uuid4().hex
    index = numbers.index(st.session_state[key])
    left, middle, right = st.columns([1, 5, 1], vertical_alignment="bottom")
    left.button("上一颗", key=f"hot_left_{token}", disabled=index == 0,
                on_click=st.session_state.__setitem__, args=(key,numbers[max(0,index-1)]))
    number = middle.selectbox("定位小行星", numbers, key=key,
                              format_func=lambda n: f"{objects[n]['name']}（{n}）")
    right.button("下一颗", key=f"hot_right_{token}", disabled=index == len(numbers)-1,
                 on_click=st.session_state.__setitem__, args=(key,numbers[min(len(numbers)-1,index+1)]))
    obj = objects[number]
    grade = decisions[number][0] or obj["grade"]
    ref = numeric(obj["MPC_period"])
    reference_text = (f"参考周期 {ref:.5g} h · JPL SBDB · 质量标记 {obj['MPC_U'] or '缺失'} · "
                      f"原周期/参考周期 {_ratio(obj['p0'], ref)}" if ref else "无参考周期")
    with st.container(key="sitian_verify_heading"):
        st.markdown(f"### {obj['name']}（{number}） · {grade or '未分级'}")
    st.caption(f"原周期 {obj['p0']:.5f} h · {obj['photometry'].upper()} · "
               f"{'多夜' if obj['selection_scope']=='multi' else '单夜'} · 原候选 {obj['rank']}")
    st.caption(obj["observation_dates"].replace("|", "、"))
    st.info(reference_text)
    saved = choices.get(number)
    if saved:
        st.success(f"已保存 · 候选 {saved[1]} · {saved[2]:.5f} h" if saved[1] else "已保存 · 待定")
    note_key = f"sitian_verify_note_{number}"
    st.text_input("选择理由", value=saved[3] if saved else "", key=note_key)
    st.caption("按 1–6 保存对应候选，0 标记待定。填写理由后先离开输入框。")
    st.button("0 · 待定", key=f"hot_0_{token}", type="primary" if saved and not saved[1] else "secondary",
              on_click=_save, args=(database,batch,reviewer,obj,0,None,note_key))
    enable_review_shortcuts(token)
    source = Path(obj["candidate_csv"])
    with st.expander("查看原周期分析的初始候选"):
        st.dataframe([{"候选": r["rank"], "初始谱周期（h）": r["initial_period"], "来源": r["source"],
                       "原细化周期（h）": r["P_refined"]}
                      for r in review.read_table(source)
                      if r["date"] == obj["date"].replace("-", "") and r["mode"] == "cleaned"],
                     hide_index=True)
    st.caption("排序先看 LS 与 PDM 是否共同支持，再看归一化突出度。参考值仅提示。留夜 RMS 固定使用该候选周期并消除夜均值，用于对照折叠形态。")
    for group_number, group in enumerate(obj["groups"], 1):
        st.markdown(f"#### {'近原周期' if group_number == 1 else '近双倍周期'}")
        low, high = group["bounds"]
        st.caption(f"搜索范围 {low:.5f}–{high:.5f} h")
        by_slot = {c["slot"]: c for c in group["candidates"]}
        for slot in range(3*group_number-2, 3*group_number+1):
            candidate = by_slot.get(slot)
            if not candidate:
                st.button(f"{slot} · 无合格谱候选", key=f"hot_{slot}_{token}", disabled=True)
                continue
            period = candidate["period"]
            st.markdown(f"**{slot} · {period:.5f} h**")
            spectra = []
            for method, feature in candidate["spectra"].items():
                if feature:
                    spectra.append(f"{method} {feature['period']:.5f} h · "
                                   f"{'功率' if method=='LS' else 'θ'} {feature['value']:.4f} · "
                                   f"突出度/门槛 {feature['relative']:.2f}")
            st.caption("；".join(spectra))
            cv = candidate["holdout_rms"]
            st.caption(f"初始谱周期 {candidate['seed']:.5f} h · RMS {candidate['rms']:.4f} mag"
                       + (f" · 最大相位缺口 {candidate['max_gap']:.3f}" if candidate["max_gap"] is not None else "")
                       + (f" · 留夜 RMS {cv:.4f} mag" if cv is not None else "")
                       + (f" · 对参考 {_ratio(period, ref)}" if ref else ""))
            if candidate["halves"]:
                st.caption(" · ".join(
                    f"{label} {stats['points']} 点/{stats['nights']} 晚"
                    + (f"，半周期最大相位缺口 {stats['gap']:.3f}" if stats["gap"] is not None else "")
                    for label, stats in zip(("前半","后半"),candidate["halves"].values())
                ))
            st.image(str(path.parent / candidate["image"]), width="stretch")
            st.button(f"{slot} · 采用 {period:.5f} h", key=f"hot_{slot}_{token}",
                      type="primary" if saved and saved[1]==slot else "secondary",
                      on_click=_save, args=(database,batch,reviewer,obj,slot,period,note_key))
    if target:
        st.html('<script>requestAnimationFrame(() => document.querySelector('
                '".st-key-sitian_verify_heading")?.scrollIntoView({block:"start"}));</script>',
                unsafe_allow_javascript=True)
