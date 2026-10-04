# GOTTA revise1 详细修改对照

2026-10-04；底稿commit d6c9ca4。

本轮完成可执行的非光变返修：英文与术语、引言、讨论、1 arcsec一致选择、8张非光变图和3张统计表。正式送审ZIP与系统proof同版，修改基线为Git d6c9ca4。全部改动限定在revise1；原始数据与旧工作区保留。

关键修复：剔除463条超过1 arcsec的关联；样本变为55,767次探测/15,957个目标。太阳距角原点错误已修正，90.16°改为141.81°。径向RMS由旧数据精确0.354827变为0.341771 arcsec，修订稿显示0.34；送审正文原显示0.36，不能把它当作旧精确计算值。

交付状态：当前稿是“非光变部分已修改，光变科学内容待合作者回传”的工作稿。周期选择、误差、质量分类、Fig.10/A.1/A.2及Table A.1未重新判定或重画；不能称审稿意见3–4已完成。外部周期数据库原句保持。

作者已确认继续使用当前星表，方法表述以论文为准；来源标签不作为待办。本轮太阳距角重新本地计算，其余已存几何列按同一mask重统计。24个LC候选仅6个出现在此统计表，共23条且均通过1 arcsec；其余18个需完整联合光变输入，不能据本表判定。

## 新旧统计

| 指标 | 原始表精确统计 | 筛选后 |
| --- | --- | --- |
| 探测数 | 56,230 | 55,767 |
| 唯一目标数 | 16,053 | 15,957 |
| 夜数 | 73 | 73 |
| 天区数 | 588 | 588 |
| 至少一次接受关联的曝光数 | 13,253 | 13,202 |
| 残差中位数 / arcsec | 0.220032037 | 0.218111678 |
| 残差p16 / arcsec | 0.087973839 | 0.087427586 |
| 残差p84 / arcsec | 0.483608165 | 0.474152925 |
| 径向RMS / arcsec | 0.354827007 | 0.341770607 |
| RA cosDec RMS / arcsec | 0.249937831 | 0.241676113 |
| Dec RMS / arcsec | 0.251859654 | 0.241660512 |
| 太阳距角中位数 / deg | 90.164449557 | 141.813349821 |
| 角速度中位数 / arcsec h⁻¹ | 29.276037641 | 29.275926572 |
| 日心距离中位数 / AU | 2.580710566 | 2.580949395 |
| 站心距离中位数 / AU | 1.839519012 | 1.839968898 |
| 已存相位角中位数 / deg | 13.245100000 | 13.247500000 |
| 孔径星等中位数 | 18.111040115 | 18.110410690 |
| 孔径误差中位数 / mag | 0.123913299 | 0.123626828 |
| 孔径S/N中位数 | 8.762063503 | 8.782366753 |
| 每个目标平均次数 | 3.502772068 | 3.494829855 |
| 每个目标次数中位数 | 2.000000000 | 2.000000000 |
| 每个目标次数p84 | 6.000000000 | 6.000000000 |
| 单目标最多次数 | 317 | 315 |
| NEO 探测数 | 259 | 256 |
| NEO 目标数 | 77 | 75 |
| NEO 孔径星等中位数 | 17.524572372 | 17.514454842 |
| NEO 角速度中位数 | 111.642772709 | 111.357297902 |
| NEO 残差中位数 | 0.231991026 | 0.229722828 |
| PHA 探测数 | 53 | 51 |
| PHA 目标数 | 19 | 17 |
| PHA 孔径星等中位数 | 17.659795761 | 17.614984512 |
| PHA 角速度中位数 | 132.424341343 | 131.504006743 |
| PHA 残差中位数 | 0.211372710 | 0.207526767 |


## 语句与段落

以下为编辑操作日志；完整最终差异见analysis/manuscript.diff。


### 01 · 摘要：修正Prototype定位；更新筛选后总数、NEO/PHA、太阳距角及径向RMS；保留光变数值。

位置：main.tex:94

**原文**

The GOTTA Prototype is a pathfinder for the full Global Open Transient Telescope Array (GOTTA). Its repeated survey naturally contains numerous detections of Solar System small bodies and provides an opportunity to validate moving-object processing before the full array is deployed. We present a known-asteroid recovery workflow for GOTTA Prototype photometric catalogs and use cataloged minor planets as a controlled sample to evaluate the Prototype performance. Applying this workflow to the 2025 January--June observed data yields 56,230 detections of 16,053 unique known asteroids over 73 nights, including 77 near-Earth objects (NEOs) and 19 potentially hazardous asteroids (PHAs). The recovered sample is dominated by main-belt asteroids (MBAs) with a median solar elongation of 90.16 deg and a median sky-plane rate of 29.28 arcsec h\(^{-1}\). The positional residual has an RMS of 0.36 arcsec, demonstrating that the calibrated catalogs support sub-arcsecond known-object association. As a pilot light-curve analysis, selected GOTTA Prototype detections are combined with auxiliary observations from the Xinglong 60/90 cm Schmidt Telescope, yielding 12 reliable rotation-period measurements and 12 additional tentative candidates requiring follow-up. These results validate the basic moving-object workflow of the GOTTA Prototype and provide a reference for future known-object recovery, astrometric reporting, NEO follow-up, and asteroid light-curve analysis with the full GOTTA array.

**新文**

The GOTTA Prototype is a 1 m-class wide-field telescope developed for the Global Open Transient Telescope Array (GOTTA). Its repeated survey observations provide asteroid detections for testing known-object association and producing time-series photometry. We present a known-asteroid recovery workflow for GOTTA Prototype photometric catalogs and evaluate its performance using accepted source--ephemeris associations. Applying a 1 arcsec matching radius to the 2025 January--June data yields 55,767 detections of 15,957 unique known asteroids over 73 nights, including 75 near-Earth objects (NEOs) and 17 potentially hazardous asteroids (PHAs). The recovered sample is dominated by main-belt asteroids (MBAs), with a median solar elongation of 141.81 deg and a median sky-plane rate of 29.28 arcsec h$^{-1}$. The radial observed-minus-predicted residual has an RMS of 0.34 arcsec, characterizing the positional agreement of the accepted associations. A pilot light-curve analysis combines selected GOTTA Prototype detections with auxiliary observations from the Xinglong 60/90 cm Schmidt Telescope, yielding 12 reliable rotation-period measurements and 12 tentative candidates requiring follow-up. These results provide a basis for asteroid data products, monitoring, follow-up, and time-series analysis with the full GOTTA array.


### 02 · 引言开头：新增行星科学动机及三篇核实文献，衔接Spaceguard与既有巡天；不声称本文检验形成模型。

位置：main.tex:106

**原文**

Near-Earth objects (NEOs) and potentially hazardous asteroids (PHAs) have long motivated systematic searches for small bodies in the Solar System. The Spaceguard Survey emphasized that the first step toward mitigating impact hazards is a comprehensive search for Earth-crossing asteroids and comets, followed by reliable orbit determination and long-term tracking \citep{Morrison1992}. During the past three decades, wide-field imaging surveys have transformed this task from targeted searches into survey-scale operations. Programs such as Spacewatch, LINEAR, the Catalina Sky Survey, Pan-STARRS, and ATLAS have greatly expanded the inventory of cataloged minor planets and have established the basic observing and processing framework for modern moving-object surveys \citep[e.g.][]{Stokes2000,Larsen2007,Drake2009,Denneau2013,Tonry2018}.

**新文**

Asteroids preserve evidence of the formation and subsequent evolution of the Solar System. The compositional diversity of the asteroid belt records the redistribution and mixing of material during its history \citep{DeMeoCarry2014}, while its orbital structure constrains scenarios for planet formation and later dynamical evolution \citep{RaymondNesvorny2022}. Analyses of samples returned from Bennu have revealed evaporite minerals that record ancient aqueous processing within its parent body \citep{McCoy2025Bennu}. Such detailed compositional studies can be complemented by repeated astrometry and photometry of large asteroid samples, which support orbital studies and measurements of rotation periods \citep{Kaasalainen2001a,Kaasalainen2001b,Warner2009}. Time-domain surveys provide these repeated measurements across a range of observing geometries. They also support the detection and continued monitoring of near-Earth objects (NEOs) and potentially hazardous asteroids (PHAs), connecting asteroid science with planetary defense.

The Spaceguard Survey emphasized comprehensive searches for Earth-crossing asteroids and comets, followed by reliable orbit determination and long-term tracking, as essential steps toward mitigating impact hazards \citep{Morrison1992}. Over the past three decades, programs such as Spacewatch, LINEAR, the Catalina Sky Survey, Pan-STARRS, and ATLAS have greatly expanded the inventory of cataloged asteroids and established the observing and processing framework for modern moving-object surveys \citep[e.g.][]{Stokes2000,Larsen2007,Drake2009,Denneau2013,Tonry2018}.


### 03 · 引言流程背景：精简重复，明确联合误差。

位置：main.tex:110

**原文**

Moving-object science in time-domain surveys depends not only on single-exposure depth, but also on cadence, sky coverage, astrometric precision, and the ability to associate detections across time. A discovery-oriented pipeline generally starts from transient or non-stationary detections, forms same-night tracklets, and links tracklets obtained on different nights to determine preliminary orbits \citep{Kubica2007,Denneau2013,Veres2017}. The same data stream also supports attribution and precovery of known objects, which are essential for orbit refinement, survey validation, and physical characterization. For a Prototype survey, known-object recovery is a necessary step before a full discovery pipeline is deployed. Because the positions of cataloged asteroids can be predicted independently, their recovery provides a direct test of the astrometric solution, timing accuracy, source extraction, photometric behavior, and catalog association procedure under real observing conditions.

**新文**

Moving-object science in time-domain surveys depends on depth, cadence, sky coverage, astrometric precision, and the association of detections across time. Discovery pipelines generally identify transient or non-stationary detections, form same-night tracklets, and link tracklets from different nights to determine preliminary orbits \citep{Kubica2007,Denneau2013,Veres2017}. The same data streams support attribution and precovery of known objects for orbit refinement, survey validation, and physical characterization. Independently predicted asteroid positions provide a reference for testing the combined behavior of source extraction, astrometric calibration, timing, and catalog association under routine observing conditions.


### 04 · 已有巡天段：改为设计目标，避免易过时的未来时。

位置：main.tex:112

**原文**

will deliver much deeper multi-epoch optical imaging

**新文**

is designed to deliver deep multi-epoch optical imaging


### 05 · pathfinder仅用于Mini-SiTian，减少含混简称。

位置：main.tex:114

**原文**

high-cadence pathfinder data

**新文**

Mini-SiTian observations


### 06 · 保留Liu2025的22/14结果，删去与后两段重复的过渡。

位置：main.tex:114

**原文**

These results motivate the development of a corresponding known-object association and validation workflow for the GOTTA Prototype.

**新文**

These results demonstrate the value of dense temporal sampling for asteroid photometry.


### 07 · 引言末两段之一：具体说明从曝光星表到按目标汇集的多台站数据需求，删除连续完备性免责声明。

位置：main.tex:116

**原文**

The GOTTA Prototype extends this pathfinder context to a larger-aperture wide-field system. It provides a testbed for applying known-object recovery to real survey catalogs, for linking calibrated source detections with external small-body ephemerides, and for evaluating the observing constraints that affect small-body work in routine Prototype operations. The performance evaluation in this paper is therefore a catalog-level assessment of known-object association in the GOTTA Prototype data set. It is not a measurement of discovery completeness, population completeness, or the final detection efficiency of the full GOTTA array. Instead, it focuses on accepted known-object associations and on the practical observing lessons from the Prototype stage, including sky-position coverage, solar-elongation distribution, angular-rate coverage, repeated visits, and the limitations imposed by sparse survey sampling.

**新文**

The 1 m-class GOTTA Prototype enables asteroid processing to be tested under routine wide-field survey conditions. The basic reduction pipeline produces exposure-level source catalogs. For the full GOTTA array, measurements from different exposures, telescopes, and observing sites will need to be associated with consistent asteroid identifiers before they can be assembled into object-based astrometric and photometric records. This requires ephemerides evaluated at the appropriate exposure midpoints and observing locations, together with footprint filtering and catalog association. Applying these steps to the Prototype data provides a practical basis for developing asteroid data products for the full array.


### 08 · 引言末两段之二：正面说明输入、处理、统计与用途。

位置：main.tex:118

**原文**

In this paper we present a known-object association workflow for GOTTA Prototype photometric catalogs. We use cataloged minor planets as a controlled sample to validate the end-to-end association between survey catalogs and known-object ephemerides. This approach allows us to evaluate astrometric residuals, photometric measurement behavior, angular-rate coverage, orbital-class distribution, and repeated-observation statistics for accepted associations in the Prototype data set. We also include a pilot light-curve analysis using auxiliary Xinglong 60/90 cm Schmidt observations to demonstrate how the recovered known-object catalog can feed into an asteroid period-search workflow. The light-curve component is treated as a downstream validation example rather than a complete rotational-period survey.

**新文**

In this paper, we develop and apply a known-asteroid association workflow to GOTTA Prototype photometric catalogs obtained from January to June 2025. We characterize the recovered sample through its orbital populations, observing geometry, photometric properties, astrometric residuals, and repeated detections. We also demonstrate a light-curve application by combining selected Prototype measurements with auxiliary observations from the Xinglong 60/90 cm Schmidt Telescope. These results connect routine survey catalogs to asteroid-specific data products and inform their use in monitoring, follow-up, and time-series studies.


### 09 · 修正叙述性引用。

位置：main.tex:127

**原文**

by \cite{LiZhengyangInPrep}. 

**新文**

by \citet{LiZhengyangInPrep}.


### 10 · 修正叙述性引用。

位置：main.tex:129

**原文**

by \cite{LiNiuInPrep}

**新文**

by \citet{LiNiuInPrep}


### 11 · 测光方法：保留流水线定义的最优孔径及校正，压缩重复解释，不重定孔径。

位置：main.tex:131

**原文**

For the photometric analysis we use the aperture magnitude corresponding to the optimal aperture defined by the basic GOTTA photometric pipeline. In that pipeline, aperture photometry is measured in a series of circular apertures, and the optimal aperture is determined from the signal-to-noise ratio of stellar sources as a function of aperture radius. A larger reference aperture is used for aperture correction so that the cataloged aperture magnitudes are placed on a consistent photometric scale. We therefore do not re-derive an asteroid-specific optimal aperture in this work. Instead, we use the pipeline-defined optimal aperture as a homogeneous measurement for the recovered asteroid sample and denote the corresponding magnitude as \(g_{\rm aper}\). This choice provides a more homogeneous statistic than Kron-like photometry for the population-level analysis presented here. Kron apertures are adaptive and can respond differently to background noise, faint-source segmentation, and possible source elongation, whereas the adopted aperture magnitude provides a uniform measurement across the sample. Kron photometry is retained in the catalog for comparison, but it is not used as the primary quantity in the magnitude, uncertainty, and astrometric-residual diagnostics below.

**新文**

For the statistical analysis, we use the aperture magnitude corresponding to the optimal aperture defined by the basic photometric pipeline and denote it as \(g_{\rm aper}\). The pipeline measures fluxes in a series of circular apertures, selects the optimal aperture from the signal-to-noise ratios of stellar sources, and applies a correction based on a larger reference aperture. We adopt this measurement consistently for the asteroid sample. Kron-like photometry is retained for comparison; its adaptive apertures can respond to background noise, faint-source segmentation, and source elongation.


### 12 · 图1正文：按1 arcsec条件重筛，31改27；保留四个原放大目标。

位置：main.tex:139

**原文**

Figure~\ref{fig:example_image} illustrates the wide-field nature of the GOTTA Prototype asteroid recovery. In a single exposure obtained on the night of 2025 February 4, the pipeline recovers 31 cataloged asteroids within the field. The full-frame view shows the spatial distribution of the recovered objects, while the cutouts show several individual detections used by the catalog-association procedure. This figure is intended as an illustration of the single-exposure recovery capability; all statistical results below are derived from the full recovered sample.

**新文**

Figure~\ref{fig:example_image} illustrates known-asteroid recovery in a single exposure obtained on the night of 2025 February 4. The sample contains 27 cataloged asteroids in this exposure that satisfy the 1 arcsec association criterion. The full-frame view shows their positions, and the cutouts show four representative detections. The statistical analysis below uses the full recovered sample.


### 13 · 图1图注：更新数量，准确说明彩色标记。

位置：main.tex:144

**原文**

with all 31 recovered cataloged asteroids marked by cyan crosses and four representative detections highlighted with colored markers and object names.

**新文**

with the 27 accepted associations marked by crosses; four representative detections are highlighted with distinct colors and object names.


### 14 · 方法总述：保留2.5 mag预筛、曝光中点、足迹和Gaia步骤；修正FITS及普通术语。

位置：main.tex:153

**原文**

The known-object association step identifies detections of cataloged asteroids in the calibrated GOTTA Prototype source catalogs. For each exposure, the pipeline reads the calibrated photometric catalog and the corresponding fits header. The WCS solution is used to determine the sky footprint of the CMOS, while the exposure midpoint is computed from the start time and exposure duration. Known-asteroid candidates are predicted for the corresponding epoch and for the Xinglong observer location. Objects outside the CMOS footprint are removed before cross-matching. To keep the nightly candidate list computationally efficient without making a sharp detection claim, predictions fainter than the stellar single-exposure limiting magnitude by more than 2.5 mag are discarded at this stage. The ephemeris magnitude is then retained as a brightness diagnostic. The remaining predictions are associated with catalog detections using an angular nearest-neighbor criterion. Likely stationary-source contaminants are rejected with a Gaia DR3 cross-check. The recovered detections are then merged with source photometry and augmented with orbit and observing-geometry quantities from the local ephemeris calculation and small-body catalog metadata.

**新文**

The known-object association step identifies cataloged asteroids in the calibrated GOTTA Prototype source catalogs. For each exposure, the pipeline reads the source catalog and its FITS header, determines the CMOS footprint from the WCS solution, and computes the exposure midpoint from the start time and duration. Asteroid positions are predicted for this epoch and the Xinglong observer location. Predictions outside the footprint, or more than 2.5 mag fainter than the stellar single-exposure limiting magnitude, are removed from the candidate list. This brightness preselection reduces the number of candidates, while the retained ephemeris magnitudes provide a brightness diagnostic. The remaining predictions are associated with catalog sources using an angular nearest-neighbor criterion. A Gaia DR3 cross-check rejects likely stationary-source contaminants, after which the accepted associations are merged with source photometry and augmented with orbital metadata and observing geometry.


### 15 · 统一术语。

位置：main.tex:155

**原文**

and small-body augmentation---

**新文**

and asteroid metadata augmentation---


### 16 · 统一普通术语。

位置：main.tex:166

**原文**

a minor-planet orbital-element catalog

**新文**

an asteroid orbital-element catalog


### 17 · 保留Minor Planet Center正式名称。

位置：main.tex:166

**原文**

(MPC) small-body orbit records

**新文**

(MPC) orbit records


### 18 · 星历方法：删去未经独立验证的准确度预判，保留联合残差定义。

位置：main.tex:170

**原文**

For cataloged asteroids over the time span considered here, the ephemeris accuracy is expected to be sufficient for arcsecond-level association with the calibrated GOTTA Prototype source catalogs. The observed-minus-predicted residuals in Section~\ref{sec:results} provide an empirical end-to-end check for the recovered sample. These residuals, however, include not only ephemeris error but also WCS, centroiding, timing, and matching contributions, so they should be interpreted as association-level diagnostics rather than as an independent ephemeris-accuracy test.

**新文**

The observed-minus-predicted residuals in Section~\ref{sec:results} provide an empirical check of the association procedure. They combine contributions from the ephemerides, WCS solutions, centroiding, exposure timing, and source matching.


### 19 · 统一小节标题。

位置：main.tex:172

**原文**

Catalog Matching and Small-Body Augmentation

**新文**

Catalog Matching and Asteroid Metadata Augmentation


### 20 · 明确球面距离1 arcsec样本mask；不改变Gaia反向排除；删未经独立验证的误差支配性判断。

位置：main.tex:174

**原文**

The filtered predictions are then associated with the GOTTA Prototype source catalog. For each predicted position, the nearest catalog source is identified within a matching radius of 1 arcsec. The effect of ephemeris precision on this step depends on the orbit quality of the cataloged object. For the well-observed MBAs that dominate the sample, MPCORB- or astorb-style ephemerides are sufficiently accurate that the match success is usually limited by source detection, centroiding, WCS quality, and the 1 arcsec catalog-association radius rather than by orbit prediction. For objects with shorter arcs, larger sky-plane rates, or poorer orbital constraints, the ephemeris uncertainty can be a non-negligible part of the error budget.

**新文**

For each filtered prediction, the nearest catalog source is identified within a matching radius of 1 arcsec. The statistical sample retains associations with finite angular separations satisfying \(0\leq s\leq1\) arcsec, after the existing source-quality and Gaia-rejection steps. The separation \(s\) is the great-circle distance between the predicted and measured positions. The coordinate residuals are \(\Delta\alpha\cos\delta\) and \(\Delta\delta\), where the declination is evaluated at the predicted position. Ephemeris uncertainty remains part of the error budget, especially for objects with shorter arcs or poorly constrained orbits. The statistics characterize accepted source--ephemeris associations selected with these criteria.


### 21 · 保留作者本地增补方法，数据对应关系另列待确认。

位置：main.tex:178

**原文**

MPCORB- and astorb-style small-body catalogs

**新文**

MPCORB- and astorb-style asteroid catalogs


### 22 · 补充正确距角定义和观测者原点计算；按作者确认继续使用现表及送审方法描述。

位置：main.tex:178

**原文**

In the single-night operational workflow, objects recovered at least three times in one night are selected for ADES PSV generation and MPC submission.

**新文**

Solar elongation is the Sun--observer--asteroid angle, distinct from the Sun--asteroid--observer phase angle. We evaluate the solar direction from the Sun's position relative to the Xinglong observer at the exposure midpoint and compare it with the predicted asteroid direction in the same equatorial axes. In the single-night operational workflow, objects recovered at least three times in one night are selected for ADES PSV generation and MPC submission.


### 23 · 删除FFT开发历史理由，保留方法与权重含义。

位置：main.tex:188

**原文**

for consistency with earlier outputs, but this diagnostic is assigned low weight

**新文**

with low weight


### 24 · 标记合作者接入点，不渲染内部TODO或改科学结果。

位置：main.tex:181

**原文**

\label{sec:method_lightcurve}

**新文**

\label{sec:method_lightcurve}
% TODO(LC_COLLAB): Confirm physical P/2P choice, fitting and uncertainty rules; synchronize Table A.1 and all folded curves after the collaborator returns results.


### 25 · 结果总述：同步Case B完整筛选结果。

位置：main.tex:197

**原文**

The overall recovered-sample statistics are summarized in Table~\ref{tab:summary}. The sample contains more than \(5\times10^4\) accepted associations and is large enough to characterize the dominant orbital populations recovered by the survey and to examine how the association residuals depend on brightness and apparent motion.

**新文**

The recovered sample contains 55,767 accepted detections of 15,957 known asteroids across 73 nights and 588 fields (Table~\ref{tab:summary}). It provides a basis for characterizing the recovered orbital populations and examining how association residuals vary with brightness and apparent motion.


### 26 · 轨道类别：同步计数与比例，删无证据的近冲日成因解释。

位置：main.tex:201

**原文**

The orbit-class composition and fractions are shown in Table~\ref{tab:orbit_class}. MBAs account for 51,058 detections and 14,674 unique objects. Outer MBAs, Jupiter Trojans, inner MBAs, and Mars-crossing asteroids make up most of the remaining sample. Classes with only a few detections are grouped as Other/unclassified. The NEO classes are represented by Amor, Apollo, and Aten objects. The dominance of MBAs is expected because the survey footprint and limiting depth preferentially sample objects near ordinary main-belt opposition geometries. The smaller NEO subsets should therefore be viewed as validation samples for the recovery path rather than as indicators of discovery performance.

**新文**

The orbit-class composition and fractions are shown in Table~\ref{tab:orbit_class}. MBAs account for 50,625 detections (90.78\%) and 14,590 unique objects (91.43\%). Outer MBAs, Jupiter Trojans, inner MBAs, and Mars-crossing asteroids contribute most of the remaining detections. Classes with only a few detections are grouped as Other/unclassified, and the NEO classes are represented by Amor, Apollo, and Aten objects. This composition describes the objects recovered within the survey footprint and observing schedule.


### 27 · 统一术语。

位置：main.tex:205

**原文**

instantaneous distribution of known minor planets

**新文**

instantaneous distribution of known asteroids


### 28 · 图3：明确计数为探测记录。

位置：main.tex:210

**原文**

Sky distribution of recovered known asteroids at the observed time in ecliptic coordinates.

**新文**

Sky distribution of accepted detections in ecliptic coordinates, evaluated at their observing epochs.


### 29 · 几何：修正太阳距角；更新NEO/PHA所有依赖量，删除由中位数推出窄速度分布的因果解释。

位置：main.tex:221

**原文**

The corresponding observing geometry is summarized in Figure~\ref{fig:geometry_distribution}. The median heliocentric distance is 2.58 AU, the median topocentric distance is 1.84 AU, and the median solar elongation is 90.16 deg. These values are consistent with a sample dominated by ordinary MBA observing geometries and explain why the main angular-rate distribution is relatively narrow. Although the sample is dominated by MBAs, the recovered NEO/PHA subset provides a useful stress test because these objects tend to have higher apparent rates and more variable observing geometry. The NEO subset contains 259 detections of 77 unique objects, with median \(g_{\rm aper}=17.53\) magnitude, median angular rate \(111.64\) arcsec h$^{-1}$, and median residual separation 0.23 arcsec. The PHA subset contains 53 detections of 19 unique objects, with median \(g_{\rm aper}=17.66\) magnitude, median angular rate \(132.42\) arcsec h$^{-1}$, and median residual separation 0.21 arcsec. These small subsets are not large enough for a formal population-level performance assessment, but they show that the current association procedure can still recover a small number of higher angular rate Solar System targets under the present survey strategy.

**新文**

Figure~\ref{fig:geometry_distribution} summarizes the observing geometry. The median heliocentric and topocentric distances are 2.58 and 1.84 AU, respectively, and the median solar elongation is 141.81 deg. The distributions span a range of geometries sampled by the survey. The NEO subset contains 256 detections of 75 objects, with median \(g_{\rm aper}=17.51\) mag, angular rate 111.36 arcsec h$^{-1}$, and residual separation 0.23 arcsec. The PHA subset contains 51 detections of 17 objects, with corresponding medians of 17.61 mag, 131.50 arcsec h$^{-1}$, and 0.21 arcsec. These subsets extend the association diagnostics to higher apparent rates, although their small numbers limit conclusions about rate-dependent performance.


### 30 · 图5：明确各面板有效样本不同。

位置：main.tex:226

**原文**

Observing-geometry diagnostics for recovered known asteroids with successful geometry augmentation.

**新文**

Observing-geometry diagnostics for accepted associations. Each panel uses the finite values of the corresponding quantity; solar elongation is available for all 55,767 detections, and the other quantities for 55,661 detections.


### 31 · 测光：区分测光误差和星历亮度差，删含混centered within one magnitude表述。

位置：main.tex:232

**原文**

Figure~\ref{fig:phot} summarizes the aperture-photometry diagnostics. Most recovered asteroids are concentrated near the faint end of the single-exposure catalog. The lower-right panel compares the measured GOTTA Prototype aperture magnitude with the predicted ephemeris magnitude through \(\Delta m = g_{\rm aper}-m_{\rm eph}\). The distribution is centered within about one magnitude for the bulk of the sample, indicating that the ephemeris magnitude is a useful brightness diagnostic. The remaining scatter is expected because \(m_{\rm eph}\) is not a calibrated GOTTA Prototype \(g\)-band reference and can be affected by asteroid color, phase behavior, rotational modulation, activity, and uncertainties in the absolute magnitude.

**新文**

Figure~\ref{fig:phot} summarizes the aperture-photometry diagnostics. Recovered asteroids are concentrated toward the faint end of the source catalog, with a median \(g_{\rm aper}=18.11\) mag and a median reported uncertainty of 0.12 mag. The lower-right panel shows \(\Delta m=g_{\rm aper}-m_{\rm eph}\), the difference between the measured aperture magnitude and predicted ephemeris magnitude. The ephemeris magnitude provides a brightness diagnostic, but is not a calibrated GOTTA Prototype \(g\)-band reference. Asteroid colors, phase behavior, rotational modulation, and uncertainties in absolute magnitude can all contribute to the scatter.


### 32 · 天测：更新median/p84/RMS/偏置/分箱，弱化未经独立验证的误差支配性。

位置：main.tex:241

**原文**

Figure~\ref{fig:astro} summarizes the astrometric residual distributions and their dependence on \(g_{\rm aper}\). The astrometric residual distribution is strongly concentrated below the adopted matching scale, with a median separation of 0.22 arcsec. The two-dimensional RMS is 0.36 arcsec, and the RMS values of $\Delta\alpha\cos\delta$ and $\Delta\delta$ are 0.25 arcsec and 0.25 arcsec, respectively. The coordinate residuals are centered close to zero, indicating that the accepted associations do not show a large global offset between the predicted ephemerides and the calibrated source positions. When the residuals are grouped by adopted aperture magnitude, the median separation increases from about 0.09--0.11 arcsec for relatively bright detections to about 0.27 arcsec near $g_{\rm aper}\simeq\ $18--19 mag. This faint-end rise occurs before the nominal stellar 5$\sigma$ limiting magnitude of the Prototype single-exposure catalogs, which is typically of order $g\sim20$--21 mag. This trend indicates that source centroiding and signal-to-noise ratio dominate the residual budget for most recovered asteroids.

**新文**

Figure~\ref{fig:astro} shows the residual distributions for associations satisfying the 1 arcsec criterion. The median separation is 0.22 arcsec and the 84th percentile is 0.47 arcsec. The radial RMS, \(\sqrt{\langle s^2\rangle}\), is 0.34 arcsec; the RMS values of \(\Delta\alpha\cos\delta\) and \(\Delta\delta\) are both 0.24 arcsec. Their medians are $-0.011$ and $-0.006$ arcsec, respectively, indicating little global displacement of the accepted sample. The median separation rises from about 0.09--0.11 arcsec at \(12\leq g_{\rm aper}<16\) mag to 0.27 arcsec at \(18\leq g_{\rm aper}<19\) mag. This trend is consistent with increasing centroiding uncertainty at lower signal-to-noise ratio, but does not isolate centroiding from the other contributions to the residuals.


### 33 · 图7：明确共享mask、密度、红线及分箱规则。

位置：main.tex:246

**原文**

In the lower-right panel, the solid curve and shaded region indicate the binned median and 16th--84th percentile range in magnitude bins.

**新文**

All panels use the same 1 arcsec selection. In the lower-right panel, point colors encode local density, and the solid curve and shaded region show the median and 16th--84th percentiles in 0.5 mag bins containing at least 40 detections.


### 34 · 速度：删除近冲日类比及未经验证的高速度尾部更散结论。

位置：main.tex:250

**原文**

The dependence on apparent angular rate is shown in Figure~\ref{fig:sep_rate}. The binned median varies only weakly over the main rate range, suggesting that the present residuals are dominated primarily by source brightness and centroiding precision rather than by apparent motion. Most recovered objects have moderate rates, with a median of 29.28 arcsec h$^{-1}$, essentially the same scale as the commonly quoted apparent motion of a typical MBA near opposition: 30 arcsec h$^{-1}$ \citep{Denneau2009MOPS}. In this regime, the median separation remains close to the full-sample value. The sparsely populated high-rate tail shows larger scatter and should be interpreted with caution because it contains few detections and may be more affected by trailing, centroiding biases, or matching ambiguity. 

**新文**

Figure~\ref{fig:sep_rate} shows the residuals as a function of apparent angular rate. The median rate is 29.28 arcsec h$^{-1}$, and the binned median separation varies only weakly over the most densely sampled rate range. The sparse tails provide less stable estimates. Rate and brightness both vary across the recovered sample, so this one-dimensional comparison does not separate the effects of motion, centroiding, and sample selection. The higher-rate detections motivate further study of trailing and elongated-source measurements.


### 35 · 图8：展示裁剪与样本筛选分开，明确两端未显示数及最低分箱数。

位置：main.tex:255

**原文**

The density map shows the dominant range of the recovered sample, while the red curve and shaded region show the binned median and the 16th--84th percentile range in logarithmic rate bins. A small number of higher-rate detections are outside the displayed range for clarity; they are included in the full-sample summary statistics quoted in the text.

**新文**

The points use the same 1 arcsec selection as Figure~\ref{fig:astro}, with finite positive angular rates. Point colors encode local density; the red curve and shaded region show medians and 16th--84th percentiles in logarithmic bins containing at least 20 detections. The displayed range is 0.7--150 arcsec h$^{-1}$; 48 slower and 92 faster detections are included in the full-sample statistics but lie outside this view.


### 36 · 天测解释：明确截断样本残差并非独立位置精度。

位置：main.tex:259

**原文**

For most well-observed MBAs, the predicted ephemeris uncertainty is expected to be smaller than the centroiding uncertainty of the faint GOTTA Prototype detections, so the observed-minus-predicted residual mainly traces the positional precision of the recovered source. The results therefore show that the Prototype catalogs can provide sub-arcsecond asteroid positions suitable for known-object association and for future orbit-refinement experiments.

**新文**

These residuals quantify positional agreement within the selected associations. The matching threshold truncates the separation distribution, and the residuals combine source-measurement and ephemeris errors. An independent positional-accuracy estimate would require these contributions and selection effects to be evaluated separately.


### 37 · 图9：正确说明a-e平面散点，更新平均和最大次数。

位置：main.tex:265

**原文**

The scientific value of a high-cadence survey for asteroids depends not only on the number of recovered objects but also on how often individual objects are revisited. Figure~\ref{fig:detections_per_object} shows the number of detections distribution of unique asteroids. These repeated detections are useful for constructing sparse asteroid time series and for checking the internal consistency of the photometry. However, in the current sample the revisit statistics are highly non-uniform. The median number of detections per object is two, the mean is 3.50, and the 84th percentile is six. A small subset of objects has much denser sampling; the most frequently recovered object has 317 detections over nine distinct nights. The five most frequently recovered objects are listed in Table~\ref{tab:most_observed_objects}.

**新文**

Repeated detections support asteroid time series and checks of photometric consistency. Figure~\ref{fig:detections_per_object} shows how the number of detections per asteroid is distributed across semimajor-axis--eccentricity space; each point represents one unique object. The median number of detections per object is two, the mean is 3.49, and the 84th percentile is six. The most frequently recovered object has 315 detections over nine nights. Table~\ref{tab:most_observed_objects} lists the five objects with the largest numbers of detections.


### 38 · 集中说明光变密集采样来源，删重复辩护。

位置：main.tex:276

**原文**

The Prototype-only sampling is therefore not sufficient for robust period determination for most objects. This is a limitation for stand-alone period fitting, but the GOTTA Prototype remains valuable for small-body work because it identifies known objects over a wide field, supplies calibrated survey-time photometry, and can trigger or augment targeted follow-up. This sampling limitation motivates the auxiliary light-curve experiment: the GOTTA Prototype detections provide object identities and part of the photometric time series, while the Xinglong Schmidt telescope supplies most of the dense temporal coverage for selected targets.

**新文**

Dense temporal coverage is required to constrain rotation periods for the selected targets. In the pilot analysis, the Xinglong Schmidt telescope supplies most of this coverage, while the GOTTA Prototype contributes object identities, calibrated survey photometry, and additional epochs.


### 39 · 光变：仅润色去重，保留原数值，标明待合作者同步。

位置：main.tex:280

**原文**

The reliable solutions are MBAs with adopted periods of 2.84--6.14 hr and a median period of 4.71 hr, consistent with ordinary MBA rotation periods. The pilot sample therefore provides a physically plausible check on the period-search workflow, although the present data do not yet support a population-level interpretation of amplitudes, shapes, or spin-state distributions. The tentative subset includes cases with weaker phase coverage, stronger alias ambiguity, or less secure folded-light-curve morphology, and should be treated as follow-up candidates.

**新文**

The reliable solutions are MBAs with adopted periods of 2.84--6.14 hr and a median period of 4.71 hr. The tentative candidates have weaker phase coverage, stronger alias ambiguity, or less secure folded-light-curve morphology, and remain targets for follow-up.
% TODO(LC_COLLAB): The 24 candidates, 12/12 classification, period range, median, and external-database statement are preserved from submission. Reconcile analysis/lightcurve_filter_impact.csv before final light-curve revision.


### 40 · 光变用途压为一句，不重复未开展事项。

位置：main.tex:298

**原文**

In addition to rotation periods, asteroid light curves can in principle constrain amplitudes, shape elongation, spin-state properties, and phase-angle-dependent scattering behavior when sufficient temporal and geometric coverage is available. The present validation data are not yet sufficient for such physical modeling, but they demonstrate the first step toward these applications for future GOTTA observations.

**新文**

With denser temporal sampling and broader geometric coverage, these time series could also support studies of amplitudes, shapes, and spin states.


### 41 · 讨论7段合并4段：更新结果、保留联合误差/Gaia/采样条件，删未验证晨昏/冲日解释及重复免责声明。

位置：main.tex:303

**原文**

The recovered known-asteroid sample demonstrates that calibrated GOTTA Prototype catalogs can support systematic association with cataloged Solar System objects. The complete known-object association chain can be applied to the Prototype survey catalogs: calibrated source catalogs are combined with CMOS footprint filtering and mid-exposure timing, known-object ephemerides are matched to catalog sources, and the accepted associations are augmented with locally computed small-body geometry. This workflow is a prerequisite for future moving-object products, including candidate-level bookkeeping, tracklet construction, and the identification of moving objects in transient-search pipelines.

Known-object recovery is a useful validation mode because the predicted positions of cataloged asteroids are obtained independently of the GOTTA Prototype source extraction. The observed-minus-predicted residuals therefore test the combined effects of WCS quality, timing accuracy, centroiding, ephemeris uncertainty, and matching behavior. The median separation of 0.22 arcsec and the two-dimensional RMS of 0.36 arcsec show that the accepted associations are well localized on the scale required for known-object recovery. The increase of residual with fainter aperture magnitude indicates that centroiding precision and signal-to-noise ratio dominate the residual distribution for most of the sample. The weak dependence on angular rate over the main rate range suggests that trailing is not the primary limitation for the bulk of recovered objects, although the sparsely populated high-rate tail still requires dedicated analysis. The results indicate that the Prototype can deliver sub-arcsecond asteroid positions that are suitable for future astrometric reporting and orbit-refinement experiments, particularly for NEOs, PHAs, and objects with shorter observational arcs.

The pilot rotation-period analysis in Section~\ref{sec:period_results} illustrates how the recovered known-object catalog can be used as the input layer for asteroid time-series work. The GOTTA-only sampling is generally too sparse for period determination, but the addition of Xinglong Schmidt observations allows the period-search method described in Section~\ref{sec:method_lightcurve} to be tested on selected targets. The reliable periods obtained from the combined data should therefore be interpreted as a pipeline validation sample rather than as a complete rotational census.

The limitations of the present analysis have been kept explicit. The sample contains accepted associations rather than all predicted-in-footprint asteroids. The Gaia cross-check is deliberately strict and improves purity at the possible cost of rejecting asteroid detections blended with cataloged stars. Fast-moving NEOs can also produce trailed or elongated images that are not optimally described by the point-source measurements used in the present catalog-level analysis. These issues will motivate future candidate-level bookkeeping and trailed-source analysis.

The Prototype observations also provide practical observing lessons for small-body use. First, preserving accurate mid-exposure times, WCS solutions, source catalogs, and per-source photometric uncertainties is enough to turn a transient-survey data stream into a useful known-asteroid validation set with little additional observing overhead. Second, the recovered sample follows the survey pointing strategy: moderate-elongation evening and morning fields and deeper-night fields closer to opposition contribute different parts of the asteroid sample. Deliberate scheduling of opposition fields, stationary-region fields, and short repeated sequences would increase both the number of recoveries and the fraction of objects useful for light-curve follow-up. Third, sparse survey visits are adequate for association-performance evaluation but not for robust rotation periods; dense same-night sequences or coordinated 60/90 cm follow-up remain necessary for the present Prototype phase. Finally, the small number of recovered high-rate NEO/PHA detections highlights the need for future observing and photometry modes that explicitly account for trailing and elongated moving sources.

For the full GOTTA array, the main advantage will be the combination of large sky coverage and frequent temporal sampling. Denser revisit patterns and multi-site coverage should increase the number of objects with sufficient phase coverage for period recovery, reducing the need for auxiliary observations for many targets. With candidate-level bookkeeping, repeated field visits, multi-band observations, and survey scheduling optimized for moving-object recovery, the same framework can be extended toward NEO monitoring and asteroid light-curve studies.

In summary, we have developed and tested a known-asteroid recovery workflow for GOTTA Prototype photometric catalogs and used it to evaluate the present catalog-level moving-object performance of the Prototype survey. The recovered sample contains 56,230 detections of 16,053 unique known asteroids over 73 nights, including small subsets of NEOs and PHAs. The sample is dominated by MBAs and provides statistically useful distributions in sky position, orbital class, aperture magnitude, angular rate, observing geometry, astrometric residual, and repeated temporal sampling. The sub-arcsecond observed-minus-predicted residuals demonstrate that the current catalog products are suitable for known-object association. The pilot light-curve analysis identifies 12 reliable rotation-period measurements from the combined GOTTA Prototype and Xinglong Schmidt validation sample, together with 12 tentative candidates requiring follow-up. Together, these results provide the first moving-object validation data set for the GOTTA Prototype and define the next steps toward candidate-level detection, tracklet construction, and asteroid light-curve analysis.

**新文**

The GOTTA Prototype observations demonstrate a route from calibrated exposure-level catalogs to asteroid-specific records. The workflow combines exposure footprints and mid-exposure timing with known-object ephemerides, source association, stationary-source rejection, and metadata augmentation. Applied to the 2025 January--June data with a 1 arcsec association criterion, it yields 55,767 detections of 15,957 known asteroids over 73 nights. MBAs dominate the recovered sample, while 75 NEOs and 17 PHAs extend it to objects with higher apparent rates.

The median observed-minus-predicted separation is 0.22 arcsec, the 84th percentile is 0.47 arcsec, and the radial RMS is 0.34 arcsec. These values characterize the accepted associations and include contributions from source measurement, calibration, timing, and ephemerides. Residuals increase toward fainter magnitudes, consistent with a contribution from centroiding uncertainty. Their weak variation across the main angular-rate range provides a useful reference for subsequent tests of trailed-source photometry and centroiding. The strict Gaia mask also affects detections close to cataloged stars and should be considered when designing such tests.

The non-uniform revisit pattern is a practical constraint on asteroid time-series applications: most recovered objects have only a few measurements, while a small subset is observed repeatedly over multiple nights. The combined GOTTA Prototype and Xinglong Schmidt pilot sample yields 12 reliable period measurements and 12 tentative candidates for follow-up. Coordinated dense sequences can build on the object identities and survey epochs supplied by the association workflow.

Future observations can improve time-series coverage through repeated visits, dense same-night sequences, and coordinated follow-up. High-rate targets motivate measurements that account for trailing and source elongation. For the full GOTTA array, consistent object identifiers, observing times, locations, and photometric metadata will be needed to combine observations across telescopes and sites. The workflow and diagnostics presented here provide a basis for these data products and for subsequent asteroid monitoring, astrometric reporting, and light-curve studies.


### 42 · 图A.1仅删开发阶段措辞。

位置：main.tex:332

**原文**

in the updated combined GOTTA Prototype and Xinglong Schmidt validation sample

**新文**

in the combined GOTTA Prototype and Xinglong Schmidt validation sample


### 43 · 图A.1仅删版本历史措辞。

位置：main.tex:332

**原文**

Each panel gives the object identifier and the adopted period information used in the current period analysis.

**新文**

Each panel gives the object identifier and adopted period information.


### 44 · 文献：删随近冲日类比取消且无引用的Denneau2009，新增DeMeo/Carry综述。

位置：main.tex:361

**原文**

\bibitem[Denneau et al.(2009)]{Denneau2009MOPS}
Denneau, L., Jedicke, R., Grav, T., et al. 2009, in Proc. Advanced Maui Optical and Space Surveillance Technologies Conference, Asteroid Detection with the Pan-STARRS Moving Object Processing System

**新文**

\bibitem[DeMeo \& Carry(2014)]{DeMeoCarry2014}
DeMeo, F. E., \& Carry, B. 2014, Nature, 505, 629, doi:10.1038/nature12908


### 45 · 新增2025 Bennu原始研究，核实作者/年/卷页/DOI。

位置：main.tex（片段随后参与合并或排序，见最终diff）

**原文**

\bibitem[Morrison(1992)]{Morrison1992}

**新文**

\bibitem[McCoy et al.(2025)]{McCoy2025Bennu}
McCoy, T. J., Russell, S. S., Zega, T. J., et al. 2025, Nature, 637, 1072, doi:10.1038/s41586-024-08495-6

\bibitem[Morrison(1992)]{Morrison1992}


### 46 · 新增正式出版年2022的综述章节。

位置：main.tex:442

**原文**

\bibitem[Scargle(1982)]{Scargle1982}

**新文**

\bibitem[Raymond \& Nesvorn\'y(2022)]{RaymondNesvorny2022}
Raymond, S. N., \& Nesvorn\'y, D. 2022, in Vesta and Ceres: Insights from the Dawn Mission for the Origin of the Solar System, ed. S. Marchi, C. A. Raymond, \& C. T. Russell (Cambridge: Cambridge University Press), 227--249, doi:10.1017/9781108856324.019

\bibitem[Scargle(1982)]{Scargle1982}


### 47 · 参考文献按作者姓氏排序，同作者按年份；保留原手写bibitem系统和既有条目。

位置：main.tex:349

**原文**

\bibitem[Astropy Collaboration et al.(2013)]{Astropy2013}
Astropy Collaboration, Robitaille, T. P., Tollerud, E. J., et al. 2013, A\&A, 558, A33, doi:10.1051/0004-6361/201322068

\bibitem[Astropy Collaboration et al.(2018)]{Astropy2018}
Astropy Collaboration, Price-Whelan, A. M., Sipocz, B. M., et al. 2018, AJ, 156, 123, doi:10.3847/1538-3881/aabc4f

\bibitem[Astropy Collaboration et al.(2022)]{Astropy2022}
Astropy Collaboration, Price-Whelan, A. M., Lim, P. L., et al. 2022, ApJ, 935, 167, doi:10.3847/1538-4357/ac7c74

\bibitem[Bellm et al.(2019)]{Bellm2019}
Bellm, E. C., Kulkarni, S. R., Graham, M. J., et al. 2019, PASP, 131, 018002, doi:10.1088/1538-3873/aaecbe

\bibitem[DeMeo \& Carry(2014)]{DeMeoCarry2014}
DeMeo, F. E., \& Carry, B. 2014, Nature, 505, 629, doi:10.1038/nature12908

\bibitem[Denneau et al.(2013)]{Denneau2013}
Denneau, L., Jedicke, R., Grav, T., et al. 2013, PASP, 125, 357, doi:10.1086/670337

\bibitem[Drake et al.(2009)]{Drake2009}
Drake, A. J., Djorgovski, S. G., Mahabal, A., et al. 2009, ApJ, 696, 870, doi:10.1088/0004-637X/696/1/870

\bibitem[Gaia Collaboration et al.(2023)]{Gaia2023}
Gaia Collaboration, Vallenari, A., Brown, A. G. A., et al. 2023, A\&A, 674, A1, doi:10.1051/0004-6361/202243940

\bibitem[Ginsburg et al.(2019)]{Ginsburg2019}
Ginsburg, A., Sipocz, B. M., Brasseur, C. E., et al. 2019, AJ, 157, 98, doi:10.3847/1538-3881/aafc33

\bibitem[G\'orski et al.(2005)]{Gorski2005}
G\'orski, K. M., Hivon, E., Banday, A. J., et al. 2005, ApJ, 622, 759, doi:10.1086/427976

\bibitem[Han et al.(2025)]{Han2025MiniSitianWhitePaper}
Han, H., Huang, Y., Wang, B., et al. 2025, Research in Astronomy and Astrophysics, 25, 044009, doi:10.1088/1674-4527/adc791

\bibitem[Harris et al.(2020)]{Harris2020}
Harris, C. R., Millman, K. J., van der Walt, S. J., et al. 2020, Nature, 585, 357, doi:10.1038/s41586-020-2649-2

\bibitem[Huang et al.(2025)]{Huang2025MiniSitian}
Huang, Y., Liu, J., Wu, H., et al. 2025, Research in Astronomy and Astrophysics, 25, 044001, doi:10.1088/1674-4527/adc795

\bibitem[Hunter(2007)]{Hunter2007}
Hunter, J. D. 2007, Computing in Science \& Engineering, 9, 90, doi:10.1109/MCSE.2007.55

\bibitem[Ivezi\'c et al.(2019)]{Ivezic2019}
Ivezi\'c, Z., Kahn, S. M., Tyson, J. A., et al. 2019, ApJ, 873, 111, doi:10.3847/1538-4357/ab042c

\bibitem[Jones et al.(2018)]{Jones2018}
Jones, R. L., Slater, C. T., Moeyens, J., et al. 2018, Icarus, 303, 181, doi:10.1016/j.icarus.2017.11.033

\bibitem[Kaasalainen \& Torppa(2001)]{Kaasalainen2001a}
Kaasalainen, M., \& Torppa, J. 2001, Icarus, 153, 24, doi:10.1006/icar.2001.6673

\bibitem[Kaasalainen et al.(2001)]{Kaasalainen2001b}
Kaasalainen, M., Torppa, J., \& Muinonen, K. 2001, Icarus, 153, 37, doi:10.1006/icar.2001.6674

\bibitem[Kubica et al.(2007)]{Kubica2007}
Kubica, J., Denneau, L., Grav, T., et al. 2007, Icarus, 189, 151, doi:10.1016/j.icarus.2007.01.008

\bibitem[Lomb(1976)]{Lomb1976}
Lomb, N. R. 1976, Ap\&SS, 39, 447, doi:10.1007/BF00648343

\bibitem[Larsen et al.(2007)]{Larsen2007}
Larsen, J. A., Roe, E. S., Albert, C. E., et al. 2007, AJ, 133, 1247, doi:10.1086/511155

\bibitem[Liu et al.(2021)]{Liu2021}
Liu, J., Soria, R., Wu, X.-F., Wu, H., \& Shang, Z. 2021, Anais da Academia Brasileira de Ciencias, 93, 20200628, doi:10.1590/0001-3765202120200628

\bibitem[Liu et al.(2025)]{LiuZhaoxing2025AsteroidLC}
Liu, Z., Gao, J., Gu, H., et al. 2025, Research in Astronomy and Astrophysics, 25, 044010, doi:10.1088/1674-4527/adc793

\bibitem[Zhengyang Li et al.(in preparation)]{LiZhengyangInPrep}
Li, Z., et al. in preparation

\bibitem[Niu Li et al.(in preparation)]{LiNiuInPrep}
Li, N., et al. in preparation

\bibitem[Mainzer et al.(2023)]{Mainzer2023}
Mainzer, A. K., Masiero, J. R., Abell, P. A., et al. 2023, PSJ, 4, 224, doi:10.3847/PSJ/ad0468

\bibitem[McCoy et al.(2025)]{McCoy2025Bennu}
McCoy, T. J., Russell, S. S., Zega, T. J., et al. 2025, Nature, 637, 1072, doi:10.1038/s41586-024-08495-6

\bibitem[Morrison(1992)]{Morrison1992}
Morrison, D. 1992, The Spaceguard Survey: Report of the NASA International Near-Earth-Object Detection Workshop, NASA Technical Memorandum 107979, NASA NTRS:19920025001, \url{https://ntrs.nasa.gov/search.jsp?R=19920025001}

\bibitem[Muinonen et al.(2010)]{Muinonen2010}
Muinonen, K., Belskaya, I. N., Cellino, A., et al. 2010, Icarus, 209, 542, doi:10.1016/j.icarus.2010.04.003

\bibitem[McKinney(2010)]{McKinney2010}
McKinney, W. 2010, in Proceedings of the 9th Python in Science Conference, 56, doi:10.25080/Majora-92bf1922-00a

\bibitem[Patterson et al.(2019)]{Patterson2019}
Patterson, M. T., Bellm, E. C., Rusholme, B., et al. 2019, PASP, 131, 018001, doi:10.1088/1538-3873/aae904

\bibitem[Raymond \& Nesvorn\'y(2022)]{RaymondNesvorny2022}
Raymond, S. N., \& Nesvorn\'y, D. 2022, in Vesta and Ceres: Insights from the Dawn Mission for the Origin of the Solar System, ed. S. Marchi, C. A. Raymond, \& C. T. Russell (Cambridge: Cambridge University Press), 227--249, doi:10.1017/9781108856324.019

\bibitem[Scargle(1982)]{Scargle1982}
Scargle, J. D. 1982, ApJ, 263, 835, doi:10.1086/160554

\bibitem[Schwarz(1978)]{Schwarz1978}
Schwarz, G. 1978, Annals of Statistics, 6, 461, doi:10.1214/aos/1176344136

\bibitem[Schwamb et al.(2023)]{Schwamb2023}
Schwamb, M. E., Jones, R. L., Yoachim, P., et al. 2023, ApJS, 266, 22, doi:10.3847/1538-4365/acc173

\bibitem[Stellingwerf(1978)]{Stellingwerf1978}
Stellingwerf, R. F. 1978, ApJ, 224, 953, doi:10.1086/156444

\bibitem[Stokes et al.(2000)]{Stokes2000}
Stokes, G. H., Evans, J. B., Viggh, H. E. M., Shelly, F. C., \& Pearce, E. C. 2000, Icarus, 148, 21, doi:10.1006/icar.2000.6493

\bibitem[Tonry et al.(2018)]{Tonry2018}
Tonry, J. L., Denneau, L., Heinze, A. N., et al. 2018, PASP, 130, 064505, doi:10.1088/1538-3873/aabadf

\bibitem[Vere\v{s} \& Chesley(2017)]{Veres2017}
Vere\v{s}, P., \& Chesley, S. R. 2017, AJ, 154, 13, doi:10.3847/1538-3881/aa73d0

\bibitem[Virtanen et al.(2020)]{Virtanen2020}
Virtanen, P., Gommers, R., Oliphant, T. E., et al. 2020, Nature Methods, 17, 261, doi:10.1038/s41592-019-0686-2

\bibitem[Warner et al.(2009)]{Warner2009}
Warner, B. D., Harris, A. W., \& Pravec, P. 2009, Icarus, 202, 134, doi:10.1016/j.icarus.2009.02.003

\bibitem[Xiao et al.(2025)]{Xiao2025}
Xiao, K., Li, Z., Huang, Y., et al. 2025, Research in Astronomy and Astrophysics, 25, 044006, doi:10.1088/1674-4527/adc78d

**新文**

\bibitem[Astropy Collaboration et al.(2013)]{Astropy2013}
Astropy Collaboration, Robitaille, T. P., Tollerud, E. J., et al. 2013, A\&A, 558, A33, doi:10.1051/0004-6361/201322068

\bibitem[Astropy Collaboration et al.(2018)]{Astropy2018}
Astropy Collaboration, Price-Whelan, A. M., Sipocz, B. M., et al. 2018, AJ, 156, 123, doi:10.3847/1538-3881/aabc4f

\bibitem[Astropy Collaboration et al.(2022)]{Astropy2022}
Astropy Collaboration, Price-Whelan, A. M., Lim, P. L., et al. 2022, ApJ, 935, 167, doi:10.3847/1538-4357/ac7c74

\bibitem[Bellm et al.(2019)]{Bellm2019}
Bellm, E. C., Kulkarni, S. R., Graham, M. J., et al. 2019, PASP, 131, 018002, doi:10.1088/1538-3873/aaecbe

\bibitem[DeMeo \& Carry(2014)]{DeMeoCarry2014}
DeMeo, F. E., \& Carry, B. 2014, Nature, 505, 629, doi:10.1038/nature12908

\bibitem[Denneau et al.(2013)]{Denneau2013}
Denneau, L., Jedicke, R., Grav, T., et al. 2013, PASP, 125, 357, doi:10.1086/670337

\bibitem[Drake et al.(2009)]{Drake2009}
Drake, A. J., Djorgovski, S. G., Mahabal, A., et al. 2009, ApJ, 696, 870, doi:10.1088/0004-637X/696/1/870

\bibitem[Gaia Collaboration et al.(2023)]{Gaia2023}
Gaia Collaboration, Vallenari, A., Brown, A. G. A., et al. 2023, A\&A, 674, A1, doi:10.1051/0004-6361/202243940

\bibitem[Ginsburg et al.(2019)]{Ginsburg2019}
Ginsburg, A., Sipocz, B. M., Brasseur, C. E., et al. 2019, AJ, 157, 98, doi:10.3847/1538-3881/aafc33

\bibitem[G\'orski et al.(2005)]{Gorski2005}
G\'orski, K. M., Hivon, E., Banday, A. J., et al. 2005, ApJ, 622, 759, doi:10.1086/427976

\bibitem[Han et al.(2025)]{Han2025MiniSitianWhitePaper}
Han, H., Huang, Y., Wang, B., et al. 2025, Research in Astronomy and Astrophysics, 25, 044009, doi:10.1088/1674-4527/adc791

\bibitem[Harris et al.(2020)]{Harris2020}
Harris, C. R., Millman, K. J., van der Walt, S. J., et al. 2020, Nature, 585, 357, doi:10.1038/s41586-020-2649-2

\bibitem[Huang et al.(2025)]{Huang2025MiniSitian}
Huang, Y., Liu, J., Wu, H., et al. 2025, Research in Astronomy and Astrophysics, 25, 044001, doi:10.1088/1674-4527/adc795

\bibitem[Hunter(2007)]{Hunter2007}
Hunter, J. D. 2007, Computing in Science \& Engineering, 9, 90, doi:10.1109/MCSE.2007.55

\bibitem[Ivezi\'c et al.(2019)]{Ivezic2019}
Ivezi\'c, Z., Kahn, S. M., Tyson, J. A., et al. 2019, ApJ, 873, 111, doi:10.3847/1538-4357/ab042c

\bibitem[Jones et al.(2018)]{Jones2018}
Jones, R. L., Slater, C. T., Moeyens, J., et al. 2018, Icarus, 303, 181, doi:10.1016/j.icarus.2017.11.033

\bibitem[Kaasalainen \& Torppa(2001)]{Kaasalainen2001a}
Kaasalainen, M., \& Torppa, J. 2001, Icarus, 153, 24, doi:10.1006/icar.2001.6673

\bibitem[Kaasalainen et al.(2001)]{Kaasalainen2001b}
Kaasalainen, M., Torppa, J., \& Muinonen, K. 2001, Icarus, 153, 37, doi:10.1006/icar.2001.6674

\bibitem[Kubica et al.(2007)]{Kubica2007}
Kubica, J., Denneau, L., Grav, T., et al. 2007, Icarus, 189, 151, doi:10.1016/j.icarus.2007.01.008

\bibitem[Larsen et al.(2007)]{Larsen2007}
Larsen, J. A., Roe, E. S., Albert, C. E., et al. 2007, AJ, 133, 1247, doi:10.1086/511155

\bibitem[Niu Li et al.(in preparation)]{LiNiuInPrep}
Li, N., et al. in preparation

\bibitem[Zhengyang Li et al.(in preparation)]{LiZhengyangInPrep}
Li, Z., et al. in preparation

\bibitem[Liu et al.(2021)]{Liu2021}
Liu, J., Soria, R., Wu, X.-F., Wu, H., \& Shang, Z. 2021, Anais da Academia Brasileira de Ciencias, 93, 20200628, doi:10.1590/0001-3765202120200628

\bibitem[Liu et al.(2025)]{LiuZhaoxing2025AsteroidLC}
Liu, Z., Gao, J., Gu, H., et al. 2025, Research in Astronomy and Astrophysics, 25, 044010, doi:10.1088/1674-4527/adc793

\bibitem[Lomb(1976)]{Lomb1976}
Lomb, N. R. 1976, Ap\&SS, 39, 447, doi:10.1007/BF00648343

\bibitem[Mainzer et al.(2023)]{Mainzer2023}
Mainzer, A. K., Masiero, J. R., Abell, P. A., et al. 2023, PSJ, 4, 224, doi:10.3847/PSJ/ad0468

\bibitem[McCoy et al.(2025)]{McCoy2025Bennu}
McCoy, T. J., Russell, S. S., Zega, T. J., et al. 2025, Nature, 637, 1072, doi:10.1038/s41586-024-08495-6

\bibitem[McKinney(2010)]{McKinney2010}
McKinney, W. 2010, in Proceedings of the 9th Python in Science Conference, 56, doi:10.25080/Majora-92bf1922-00a

\bibitem[Morrison(1992)]{Morrison1992}
Morrison, D. 1992, The Spaceguard Survey: Report of the NASA International Near-Earth-Object Detection Workshop, NASA Technical Memorandum 107979, NASA NTRS:19920025001, \url{https://ntrs.nasa.gov/search.jsp?R=19920025001}

\bibitem[Muinonen et al.(2010)]{Muinonen2010}
Muinonen, K., Belskaya, I. N., Cellino, A., et al. 2010, Icarus, 209, 542, doi:10.1016/j.icarus.2010.04.003

\bibitem[Patterson et al.(2019)]{Patterson2019}
Patterson, M. T., Bellm, E. C., Rusholme, B., et al. 2019, PASP, 131, 018001, doi:10.1088/1538-3873/aae904

\bibitem[Raymond \& Nesvorn\'y(2022)]{RaymondNesvorny2022}
Raymond, S. N., \& Nesvorn\'y, D. 2022, in Vesta and Ceres: Insights from the Dawn Mission for the Origin of the Solar System, ed. S. Marchi, C. A. Raymond, \& C. T. Russell (Cambridge: Cambridge University Press), 227--249, doi:10.1017/9781108856324.019

\bibitem[Scargle(1982)]{Scargle1982}
Scargle, J. D. 1982, ApJ, 263, 835, doi:10.1086/160554

\bibitem[Schwamb et al.(2023)]{Schwamb2023}
Schwamb, M. E., Jones, R. L., Yoachim, P., et al. 2023, ApJS, 266, 22, doi:10.3847/1538-4365/acc173

\bibitem[Schwarz(1978)]{Schwarz1978}
Schwarz, G. 1978, Annals of Statistics, 6, 461, doi:10.1214/aos/1176344136

\bibitem[Stellingwerf(1978)]{Stellingwerf1978}
Stellingwerf, R. F. 1978, ApJ, 224, 953, doi:10.1086/156444

\bibitem[Stokes et al.(2000)]{Stokes2000}
Stokes, G. H., Evans, J. B., Viggh, H. E. M., Shelly, F. C., \& Pearce, E. C. 2000, Icarus, 148, 21, doi:10.1006/icar.2000.6493

\bibitem[Tonry et al.(2018)]{Tonry2018}
Tonry, J. L., Denneau, L., Heinze, A. N., et al. 2018, PASP, 130, 064505, doi:10.1088/1538-3873/aabadf

\bibitem[Vere\v{s} \& Chesley(2017)]{Veres2017}
Vere\v{s}, P., \& Chesley, S. R. 2017, AJ, 154, 13, doi:10.3847/1538-3881/aa73d0

\bibitem[Virtanen et al.(2020)]{Virtanen2020}
Virtanen, P., Gommers, R., Oliphant, T. E., et al. 2020, Nature Methods, 17, 261, doi:10.1038/s41592-019-0686-2

\bibitem[Warner et al.(2009)]{Warner2009}
Warner, B. D., Harris, A. W., \& Pravec, P. 2009, Icarus, 202, 134, doi:10.1016/j.icarus.2009.02.003

\bibitem[Xiao et al.(2025)]{Xiao2025}
Xiao, K., Li, Z., Huang, Y., et al. 2025, Research in Astronomy and Astrophysics, 25, 044006, doi:10.1088/1674-4527/adc78d


## 图件


### Fig. 1

31→27个关联，移除4个越界十字，保留原4个放大目标和显示方式。原主统计表已经不含这4条，未重复扣除。

文件：figures/sitian_pilot_asteroid_statistics.pdf；原图与新图并排预览见REVISION_DETAILS.html。


### Fig. 3

按55,767条接受探测重算黄道HEALPix计数，保留NSIDE=64、赤道曲线和原展示。

文件：figures/gotta_ecliptic_healpix_nside64.pdf；原图与新图并排预览见REVISION_DETAILS.html。


### Fig. 4

按筛选后的目标重新提取轨道元素和分类，保留MBA青色及q=1.3 AU边界。

文件：figures/asteroid_orbits.pdf；原图与新图并排预览见REVISION_DETAILS.html。


### Fig. 5

太阳距角按正确观测者原点全部重算，其他几何量按新样本重统计；四个中位线同步。

文件：figures/motion_geometry.pdf；原图与新图并排预览见REVISION_DETAILS.html。


### Fig. 6

按新母样本重算四面板、密度颜色、测光差及统计线；仍使用Mag_Aper4。

文件：figures/photometric_statistics.pdf；原图与新图并排预览见REVISION_DETAILS.html。


### Fig. 7

四面板使用相同1 arcsec选择；median=0.218、q84=0.474；全部直方图、密度、分箱线与16–84区间重算。

文件：figures/astrometric_residuals.pdf；原图与新图并排预览见REVISION_DETAILS.html。


### Fig. 8

共享1 arcsec选择，额外有限正速度；重新生成密度、对数分箱和区间；显示外48+92条仍进入总体统计。

文件：figures/separation_vs_rate.pdf；原图与新图并排预览见REVISION_DETAILS.html。


### Fig. 9

保持唯一目标a-e散点图；按新每目标次数修改点大小/颜色，最大次数317→315；正文不再称次数直方图。

文件：figures/temporal_sampling.pdf；原图与新图并排预览见REVISION_DETAILS.html。


Fig.2、Fig.10、Fig.A.1/A.2图片保持逐字节一致。Fig.A.1只润色图注。


## 表格


### Table 1

更新总数、NEO/PHA、S/N、残差、太阳距角；q84名称纠正，增加径向RMS定义。

**原表源码**

```latex
\begin{table*}
\centering
\caption{Statistics for the recovered GOTTA Prototype known-asteroid sample.}
\label{tab:summary}
\footnotesize
\setlength{\tabcolsep}{5pt}
\renewcommand{\arraystretch}{1.12}
\begin{tabularx}{0.96\textwidth}{@{}>{\raggedright\arraybackslash}p{0.42\textwidth}>{\raggedleft\arraybackslash}p{0.22\textwidth}>{\raggedright\arraybackslash}X@{}}
\toprule
Quantity & Value & Note \\
\midrule
Accepted source--ephemeris matches & 56,230 & Recovered detections \\
Distinct known asteroids & 16,053 & Unique minor-planet identifiers \\
Effective observing nights & 73 & Recovered sample date coverage \\
Total fields & 588 & Grouped by pointing metadata \\
NEO-class objects & 77 & Identified from small-body metadata \\
PHA-class objects & 19 & Identified from small-body metadata \\
Median ephemeris magnitude & 18.22 & Predicted brightness \\
Median $g_{\rm aper}$ & 18.11 & Adopted aperture magnitude \\
Median $\sigma_{g_{\rm aper}}$ & 0.12 mag & Adopted aperture uncertainty \\
Median aperture S/N proxy & 8.76 & Flux/error in adopted aperture \\
Median observed-minus-predicted separation & 0.22 arcsec & Recovered detections \\
68\% upper separation quantile & 0.48 arcsec & Recovered detections \\
RMS in $\Delta\alpha\cos\delta$ & 0.25 arcsec & Coordinate residual \\
RMS in $\Delta\delta$ & 0.25 arcsec & Coordinate residual \\
Median angular rate & \mbox{29.28 arcsec h$^{-1}$} & Derived from augmented geometry \\
Median solar elongation & 90.16 deg & Derived from augmented geometry \\
\bottomrule
\end{tabularx}
\end{table*}
```

**新表源码**

```latex
\begin{table*}
\centering
\caption{Statistics for the recovered GOTTA Prototype known-asteroid sample.}
\label{tab:summary}
\footnotesize
\setlength{\tabcolsep}{5pt}
\renewcommand{\arraystretch}{1.12}
\begin{tabularx}{0.96\textwidth}{@{}>{\raggedright\arraybackslash}p{0.42\textwidth}>{\raggedleft\arraybackslash}p{0.22\textwidth}>{\raggedright\arraybackslash}X@{}}
\toprule
Quantity & Value & Note \\
\midrule
Accepted source--ephemeris matches & 55,767 & Recovered detections \\
Distinct known asteroids & 15,957 & Unique asteroid identifiers \\
Effective observing nights & 73 & Recovered sample date coverage \\
Total fields & 588 & Grouped by pointing metadata \\
NEO-class objects & 75 & Asteroid metadata \\
PHA-class objects & 17 & Asteroid metadata \\
Median ephemeris magnitude & 18.22 & Predicted brightness \\
Median $g_{\rm aper}$ & 18.11 & Adopted aperture magnitude \\
Median $\sigma_{g_{\rm aper}}$ & 0.12 mag & Aperture uncertainty \\
Median aperture S/N proxy & 8.78 & Flux/error in adopted aperture \\
Median observed-minus-predicted separation & 0.22 arcsec & Accepted associations \\
84th-percentile observed-minus-predicted separation & 0.47 arcsec & Accepted associations \\
Radial residual RMS & 0.34 arcsec & $\sqrt{\langle s^2\rangle}$ \\
RMS in $\Delta\alpha\cos\delta$ & 0.24 arcsec & Coordinate residual \\
RMS in $\Delta\delta$ & 0.24 arcsec & Coordinate residual \\
Median angular rate & \mbox{29.28 arcsec h$^{-1}$} & 55,661 finite values \\
Median solar elongation & 141.81 deg & Local topocentric calculation \\
\bottomrule
\end{tabularx}
\end{table*}
```


### Table 2

重算每类检测/对象数、百分比、中位星等与残差。

**原表源码**

```latex
\begin{table*}
\centering
\caption{Orbit-class composition of the recovered known-asteroid sample. Classes with only a few detections are grouped into ``Other/unclassified''.}
\label{tab:orbit_class}
\scriptsize
\setlength{\tabcolsep}{3pt}
\renewcommand{\arraystretch}{1.12}
\makebox[\textwidth][c]{%
\begin{tabular*}{1.0\textwidth}{@{}ll@{\hspace{10pt}}r@{\extracolsep{\fill}}rrrrr@{}}
\toprule
Abbr. & Orbit class & Detections & \begin{tabular}[c]{@{}c@{}}Detection fraction\\(\%)\end{tabular} & Unique objects & \begin{tabular}[c]{@{}c@{}}Object fraction\\(\%)\end{tabular} & \begin{tabular}[c]{@{}r@{}}Median $g_{\rm aper}$\\(mag)\end{tabular} & \begin{tabular}[c]{@{}r@{}}Median separation\\(arcsec)\end{tabular} \\
\midrule
MBA & Main-belt Asteroid & 51,058 & 90.80 & 14,674 & 91.41 & 18.12 & 0.22 \\
OMB & Outer Main-belt Asteroid & 1,970 & 3.50 & 522 & 3.25 & 17.89 & 0.19 \\
TJN & Jupiter Trojan & 1,362 & 2.42 & 317 & 1.97 & 18.01 & 0.21 \\
IMB & Inner Main-belt Asteroid & 897 & 1.60 & 290 & 1.81 & 18.32 & 0.26 \\
MCA & Mars-crossing Asteroid & 656 & 1.17 & 166 & 1.03 & 17.85 & 0.23 \\
AMO & Amor & 139 & 0.25 & 31 & 0.19 & 17.14 & 0.23 \\
APO & Apollo & 101 & 0.18 & 38 & 0.24 & 17.75 & 0.25 \\
TNO & TransNeptunian Object & 20 & 0.04 & 3 & 0.02 & 17.59 & 0.24 \\
ATE & Aten & 19 & 0.03 & 8 & 0.05 & 17.67 & 0.29 \\
Other & Other / unclassified & 8 & 0.01 & 4 & 0.02 & 18.22 & 0.22 \\
\bottomrule
\end{tabular*}%
}
\end{table*}
```

**新表源码**

```latex
\begin{table*}
\centering
\caption{Orbit-class composition of the recovered known-asteroid sample. Classes with only a few detections are grouped into ``Other/unclassified''.}
\label{tab:orbit_class}
\scriptsize
\setlength{\tabcolsep}{3pt}
\renewcommand{\arraystretch}{1.12}
\makebox[\textwidth][c]{%
\begin{tabular*}{1.0\textwidth}{@{}ll@{\hspace{10pt}}r@{\extracolsep{\fill}}rrrrr@{}}
\toprule
Abbr. & Orbit class & Detections & \begin{tabular}[c]{@{}c@{}}Detection fraction\\(\%)\end{tabular} & Unique objects & \begin{tabular}[c]{@{}c@{}}Object fraction\\(\%)\end{tabular} & \begin{tabular}[c]{@{}r@{}}Median $g_{\rm aper}$\\(mag)\end{tabular} & \begin{tabular}[c]{@{}r@{}}Median separation\\(arcsec)\end{tabular} \\
\midrule
MBA & Main-belt Asteroid & 50,625 & 90.78 & 14,590 & 91.43 & 18.12 & 0.22 \\
OMB & Outer Main-belt Asteroid & 1,956 & 3.51 & 517 & 3.24 & 17.89 & 0.19 \\
TJN & Jupiter Trojan & 1,355 & 2.43 & 314 & 1.97 & 17.99 & 0.21 \\
IMB & Inner Main-belt Asteroid & 893 & 1.60 & 288 & 1.80 & 18.31 & 0.25 \\
MCA & Mars-crossing Asteroid & 655 & 1.17 & 166 & 1.04 & 17.85 & 0.23 \\
AMO & Amor & 138 & 0.25 & 30 & 0.19 & 17.13 & 0.22 \\
APO & Apollo & 99 & 0.18 & 37 & 0.23 & 17.75 & 0.25 \\
TNO & TransNeptunian Object & 20 & 0.04 & 3 & 0.02 & 17.59 & 0.24 \\
ATE & Aten & 19 & 0.03 & 8 & 0.05 & 17.67 & 0.29 \\
Other & Other / unclassified & 7 & 0.01 & 4 & 0.03 & 18.28 & 0.20 \\
\bottomrule
\end{tabular*}%
}
\end{table*}
```


### Table 3

重算排序、次数和测光中位数；前五目标身份不变，214386为315次，33629为39次。76719旧表18.60改为18.59：原数据及新数据中位数均18.59465，此处是原显示值校正，并非样本变化。

**原表源码**

```latex
\begin{table*}
\centering
\caption{Five most frequently recovered known asteroids in the GOTTA Prototype sample.}
\label{tab:most_observed_objects}
\scriptsize
\setlength{\tabcolsep}{3.5pt}
\renewcommand{\arraystretch}{1.12}
\begin{tabular}{llrrrrrrl}
\toprule
Object ID & Name & Detections & Nights & First MJD & Last MJD & Baseline (days) & Median $g_{\rm aper}$ & Class \\
\midrule
214386 & 2005 MU1 & 317 & 9 & 60739.9 & 60818.7 & 78.8 & 18.14 & MBA \\
76719 & 2000 JJ18 & 256 & 3 & 60738.8 & 60798.8 & 60.0 & 18.60 & MBA \\
293 & Brasilia & 67 & 14 & 60709.9 & 60809.6 & 99.7 & 15.23 & MBA \\
15751 & 1991 VN4 & 47 & 9 & 60714.8 & 60809.6 & 94.8 & 17.68 & MBA \\
33629 & 1999 JK76 & 40 & 13 & 60709.9 & 60818.7 & 108.7 & 17.86 & MBA \\
\bottomrule
\end{tabular}
\end{table*}
```

**新表源码**

```latex
\begin{table*}
\centering
\caption{Five most frequently recovered known asteroids in the GOTTA Prototype sample.}
\label{tab:most_observed_objects}
\scriptsize
\setlength{\tabcolsep}{3.5pt}
\renewcommand{\arraystretch}{1.12}
\begin{tabular}{llrrrrrrl}
\toprule
Object ID & Name & Detections & Nights & First MJD & Last MJD & Baseline (days) & Median $g_{\rm aper}$ & Class \\
\midrule
214386 & 2005 MU1 & 315 & 9 & 60739.9 & 60818.7 & 78.8 & 18.14 & MBA \\
76719 & 2000 JJ18 & 256 & 3 & 60738.8 & 60798.8 & 60.0 & 18.59 & MBA \\
293 & Brasilia & 67 & 14 & 60709.9 & 60809.6 & 99.7 & 15.23 & MBA \\
15751 & 1991 VN4 & 47 & 9 & 60714.8 & 60809.6 & 94.8 & 17.68 & MBA \\
33629 & 1999 JK76 & 39 & 13 & 60709.9 & 60818.7 & 108.7 & 17.87 & MBA \\
\bottomrule
\end{tabular}
\end{table*}
```


## 新增文献

- [DeMeo & Carry 2014](https://www.nature.com/articles/nature12908)：经典综述；小行星带成分多样性与混合。
- [Raymond & Nesvorný 2022](https://doi.org/10.1017/9781108856324.019)：正式出版章节，227–249页；多种起源与动力学演化情景。
- [McCoy et al. 2025](https://www.nature.com/articles/s41586-024-08495-6)：Bennu蒸发盐矿物与古老含水处理；没有生命或全部地球水来源主张。


## 验证与待办

已实际运行：Python语法检查、重绘两条脚本、数据/不可改区域审计、Tectonic多遍编译、Poppler渲染和人工视觉检查。最终PDF 21页，无未定义引用/文献、重复label、缺失图件或overfull；保留模板的underfull和lineno编码警告。作者、单位、致谢、模板、四个光变图片及Table A.1均逐字节一致。原始FITS SHA不变。

待合作者：物理P_rot、P/2P选择、拟合误差及判据、最终分类和光变图表；本轮不将全部P乘2，不查询LCDB/ALCDEF，不宣称正式审稿意见3–4完成。

作者已确认使用当前星表及送审方法描述。未提供LIGHTCURVE_COLLABORATOR_BRIEF.md及最终光变结果；其余非光变修改已完成。

详细计算方法、列、mask、图外范围和来源限制见analysis/DATA_AUDIT.md；精确分箱见CSV；校验结果见analysis/validation.json。
