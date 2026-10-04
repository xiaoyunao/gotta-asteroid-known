#!/usr/bin/env python3
"""Apply documented editorial changes to the immutable submitted ZIP."""
import json
import re
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / 'reference/GOTTA_Prototype__Known_Asteroid_Extraction_and_Statistical_Performance_Evaluation.zip'
with zipfile.ZipFile(ARCHIVE) as z:
    baseline = z.read('main.tex').decode()
text = baseline
changes = []


def replace(old, new, reason):
    global text
    assert text.count(old) == 1, (old[:80], text.count(old))
    changes.append(dict(old=old, new=new, reason=reason))
    text = text.replace(old, new, 1)


def paragraph(prefix, new, reason):
    matches = [p for p in text.split('\n\n') if p.startswith(prefix)]
    assert len(matches) == 1, (prefix, len(matches))
    replace(matches[0], new, reason)


abstract = text[text.index('The GOTTA Prototype is a pathfinder'):text.index('\n\\keywords')]
replace(abstract, r'''The GOTTA Prototype is a 1 m-class wide-field telescope developed for the Global Open Transient Telescope Array (GOTTA). Its repeated survey observations provide asteroid detections for testing known-object association and producing time-series photometry. We present a known-asteroid recovery workflow for GOTTA Prototype photometric catalogs and evaluate its performance using accepted source--ephemeris associations. Applying a 1 arcsec matching radius to the 2025 January--June data yields 55,767 detections of 15,957 unique known asteroids over 73 nights, including 75 near-Earth objects (NEOs) and 17 potentially hazardous asteroids (PHAs). The recovered sample is dominated by main-belt asteroids (MBAs), with a median solar elongation of 141.81 deg and a median sky-plane rate of 29.28 arcsec h$^{-1}$. The radial observed-minus-predicted residual has an RMS of 0.34 arcsec, characterizing the positional agreement of the accepted associations. A pilot light-curve analysis combines selected GOTTA Prototype detections with auxiliary observations from the Xinglong 60/90 cm Schmidt Telescope, yielding 12 reliable rotation-period measurements and 12 tentative candidates requiring follow-up. These results provide a basis for asteroid data products, monitoring, follow-up, and time-series analysis with the full GOTTA array.''',
'摘要：修正Prototype定位；更新筛选后总数、NEO/PHA、太阳距角及径向RMS；保留光变数值。')

paragraph('Near-Earth objects (NEOs)', r'''Asteroids preserve evidence of the formation and subsequent evolution of the Solar System. The compositional diversity of the asteroid belt records the redistribution and mixing of material during its history \citep{DeMeoCarry2014}, while its orbital structure constrains scenarios for planet formation and later dynamical evolution \citep{RaymondNesvorny2022}. Analyses of samples returned from Bennu have revealed evaporite minerals that record ancient aqueous processing within its parent body \citep{McCoy2025Bennu}. Such detailed compositional studies can be complemented by repeated astrometry and photometry of large asteroid samples, which support orbital studies and measurements of rotation periods \citep{Kaasalainen2001a,Kaasalainen2001b,Warner2009}. Time-domain surveys provide these repeated measurements across a range of observing geometries. They also support the detection and continued monitoring of near-Earth objects (NEOs) and potentially hazardous asteroids (PHAs), connecting asteroid science with planetary defense.

The Spaceguard Survey emphasized comprehensive searches for Earth-crossing asteroids and comets, followed by reliable orbit determination and long-term tracking, as essential steps toward mitigating impact hazards \citep{Morrison1992}. Over the past three decades, programs such as Spacewatch, LINEAR, the Catalina Sky Survey, Pan-STARRS, and ATLAS have greatly expanded the inventory of cataloged asteroids and established the observing and processing framework for modern moving-object surveys \citep[e.g.][]{Stokes2000,Larsen2007,Drake2009,Denneau2013,Tonry2018}.''',
'引言开头：新增行星科学动机及三篇核实文献，衔接Spaceguard与既有巡天；不声称本文检验形成模型。')

paragraph('Moving-object science in time-domain surveys', r'''Moving-object science in time-domain surveys depends on depth, cadence, sky coverage, astrometric precision, and the association of detections across time. Discovery pipelines generally identify transient or non-stationary detections, form same-night tracklets, and link tracklets from different nights to determine preliminary orbits \citep{Kubica2007,Denneau2013,Veres2017}. The same data streams support attribution and precovery of known objects for orbit refinement, survey validation, and physical characterization. Independently predicted asteroid positions provide a reference for testing the combined behavior of source extraction, astrometric calibration, timing, and catalog association under routine observing conditions.''',
'引言流程背景：精简重复，明确联合误差。')
replace('will deliver much deeper multi-epoch optical imaging', 'is designed to deliver deep multi-epoch optical imaging', '已有巡天段：改为设计目标，避免易过时的未来时。')
replace('high-cadence pathfinder data', 'Mini-SiTian observations', 'pathfinder仅用于Mini-SiTian，减少含混简称。')
replace('These results motivate the development of a corresponding known-object association and validation workflow for the GOTTA Prototype.', 'These results demonstrate the value of dense temporal sampling for asteroid photometry.', '保留Liu2025的22/14结果，删去与后两段重复的过渡。')
paragraph('The GOTTA Prototype extends this pathfinder context', r'''The 1 m-class GOTTA Prototype enables asteroid processing to be tested under routine wide-field survey conditions. The basic reduction pipeline produces exposure-level source catalogs. For the full GOTTA array, measurements from different exposures, telescopes, and observing sites will need to be associated with consistent asteroid identifiers before they can be assembled into object-based astrometric and photometric records. This requires ephemerides evaluated at the appropriate exposure midpoints and observing locations, together with footprint filtering and catalog association. Applying these steps to the Prototype data provides a practical basis for developing asteroid data products for the full array.''',
'引言末两段之一：具体说明从曝光星表到按目标汇集的多台站数据需求，删除连续完备性免责声明。')
paragraph('In this paper we present a known-object association', r'''In this paper, we develop and apply a known-asteroid association workflow to GOTTA Prototype photometric catalogs obtained from January to June 2025. We characterize the recovered sample through its orbital populations, observing geometry, photometric properties, astrometric residuals, and repeated detections. We also demonstrate a light-curve application by combining selected Prototype measurements with auxiliary observations from the Xinglong 60/90 cm Schmidt Telescope. These results connect routine survey catalogs to asteroid-specific data products and inform their use in monitoring, follow-up, and time-series studies.''',
'引言末两段之二：正面说明输入、处理、统计与用途。')
replace(r'by \cite{LiZhengyangInPrep}. ', r'by \citet{LiZhengyangInPrep}.', '修正叙述性引用。')
replace(r'by \cite{LiNiuInPrep}', r'by \citet{LiNiuInPrep}', '修正叙述性引用。')
paragraph('For the photometric analysis we use', r'''For the statistical analysis, we use the aperture magnitude corresponding to the optimal aperture defined by the basic photometric pipeline and denote it as \(g_{\rm aper}\). The pipeline measures fluxes in a series of circular apertures, selects the optimal aperture from the signal-to-noise ratios of stellar sources, and applies a correction based on a larger reference aperture. We adopt this measurement consistently for the asteroid sample. Kron-like photometry is retained for comparison; its adaptive apertures can respond to background noise, faint-source segmentation, and source elongation.''',
'测光方法：保留流水线定义的最优孔径及校正，压缩重复解释，不重定孔径。')
paragraph('Figure~\\ref{fig:example_image} illustrates', r'''Figure~\ref{fig:example_image} illustrates known-asteroid recovery in a single exposure obtained on the night of 2025 February 4. The sample contains 27 cataloged asteroids in this exposure that satisfy the 1 arcsec association criterion. The full-frame view shows their positions, and the cutouts show four representative detections. The statistical analysis below uses the full recovered sample.''',
'图1正文：按1 arcsec条件重筛，31改27；保留四个原放大目标。')
replace('with all 31 recovered cataloged asteroids marked by cyan crosses and four representative detections highlighted with colored markers and object names.', 'with the 27 accepted associations marked by crosses; four representative detections are highlighted with distinct colors and object names.', '图1图注：更新数量，准确说明彩色标记。')
paragraph('The known-object association step identifies', r'''The known-object association step identifies cataloged asteroids in the calibrated GOTTA Prototype source catalogs. For each exposure, the pipeline reads the source catalog and its FITS header, determines the CMOS footprint from the WCS solution, and computes the exposure midpoint from the start time and duration. Asteroid positions are predicted for this epoch and the Xinglong observer location. Predictions outside the footprint, or more than 2.5 mag fainter than the stellar single-exposure limiting magnitude, are removed from the candidate list. This brightness preselection reduces the number of candidates, while the retained ephemeris magnitudes provide a brightness diagnostic. The remaining predictions are associated with catalog sources using an angular nearest-neighbor criterion. A Gaia DR3 cross-check rejects likely stationary-source contaminants, after which the accepted associations are merged with source photometry and augmented with orbital metadata and observing geometry.''',
'方法总述：保留2.5 mag预筛、曝光中点、足迹和Gaia步骤；修正FITS及普通术语。')
replace('and small-body augmentation---', 'and asteroid metadata augmentation---', '统一术语。')
replace('a minor-planet orbital-element catalog', 'an asteroid orbital-element catalog', '统一普通术语。')
replace('(MPC) small-body orbit records', '(MPC) orbit records', '保留Minor Planet Center正式名称。')
paragraph('For cataloged asteroids over the time span', r'''The observed-minus-predicted residuals in Section~\ref{sec:results} provide an empirical check of the association procedure. They combine contributions from the ephemerides, WCS solutions, centroiding, exposure timing, and source matching.''',
'星历方法：删去未经独立验证的准确度预判，保留联合残差定义。')
replace('Catalog Matching and Small-Body Augmentation', 'Catalog Matching and Asteroid Metadata Augmentation', '统一小节标题。')
paragraph('The filtered predictions are then associated', r'''For each filtered prediction, the nearest catalog source is identified within a matching radius of 1 arcsec. The statistical sample retains associations with finite angular separations satisfying \(0\leq s\leq1\) arcsec, after the existing source-quality and Gaia-rejection steps. The separation \(s\) is the great-circle distance between the predicted and measured positions. The coordinate residuals are \(\Delta\alpha\cos\delta\) and \(\Delta\delta\), where the declination is evaluated at the predicted position. Ephemeris uncertainty remains part of the error budget, especially for objects with shorter arcs or poorly constrained orbits. The statistics characterize accepted source--ephemeris associations selected with these criteria.''',
'明确球面距离1 arcsec样本mask；不改变Gaia反向排除；删未经独立验证的误差支配性判断。')
replace('MPCORB- and astorb-style small-body catalogs', 'MPCORB- and astorb-style asteroid catalogs', '保留作者本地增补方法，数据对应关系另列待确认。')
replace('In the single-night operational workflow, objects recovered at least three times in one night are selected for ADES PSV generation and MPC submission.',
r'''Solar elongation is the Sun--observer--asteroid angle, distinct from the Sun--asteroid--observer phase angle. We evaluate the solar direction from the Sun's position relative to the Xinglong observer at the exposure midpoint and compare it with the predicted asteroid direction in the same equatorial axes. In the single-night operational workflow, objects recovered at least three times in one night are selected for ADES PSV generation and MPC submission.''',
'补充正确距角定义和观测者原点计算；按作者确认继续使用现表及送审方法描述。')
replace('for consistency with earlier outputs, but this diagnostic is assigned low weight', 'with low weight', '删除FFT开发历史理由，保留方法与权重含义。')
replace(r'\label{sec:method_lightcurve}', r'''\label{sec:method_lightcurve}
% TODO(LC_COLLAB): Confirm physical P/2P choice, fitting and uncertainty rules; synchronize Table A.1 and all folded curves after the collaborator returns results.''', '标记合作者接入点，不渲染内部TODO或改科学结果。')
paragraph('The overall recovered-sample statistics', r'''The recovered sample contains 55,767 accepted detections of 15,957 known asteroids across 73 nights and 588 fields (Table~\ref{tab:summary}). It provides a basis for characterizing the recovered orbital populations and examining how association residuals vary with brightness and apparent motion.''', '结果总述：同步Case B完整筛选结果。')
paragraph('The orbit-class composition and fractions', r'''The orbit-class composition and fractions are shown in Table~\ref{tab:orbit_class}. MBAs account for 50,625 detections (90.78\%) and 14,590 unique objects (91.43\%). Outer MBAs, Jupiter Trojans, inner MBAs, and Mars-crossing asteroids contribute most of the remaining detections. Classes with only a few detections are grouped as Other/unclassified, and the NEO classes are represented by Amor, Apollo, and Aten objects. This composition describes the objects recovered within the survey footprint and observing schedule.''',
'轨道类别：同步计数与比例，删无证据的近冲日成因解释。')
replace('instantaneous distribution of known minor planets', 'instantaneous distribution of known asteroids', '统一术语。')
replace('Sky distribution of recovered known asteroids at the observed time in ecliptic coordinates.', 'Sky distribution of accepted detections in ecliptic coordinates, evaluated at their observing epochs.', '图3：明确计数为探测记录。')
paragraph('The corresponding observing geometry', r'''Figure~\ref{fig:geometry_distribution} summarizes the observing geometry. The median heliocentric and topocentric distances are 2.58 and 1.84 AU, respectively, and the median solar elongation is 141.81 deg. The distributions span a range of geometries sampled by the survey. The NEO subset contains 256 detections of 75 objects, with median \(g_{\rm aper}=17.51\) mag, angular rate 111.36 arcsec h$^{-1}$, and residual separation 0.23 arcsec. The PHA subset contains 51 detections of 17 objects, with corresponding medians of 17.61 mag, 131.50 arcsec h$^{-1}$, and 0.21 arcsec. These subsets extend the association diagnostics to higher apparent rates, although their small numbers limit conclusions about rate-dependent performance.''',
'几何：修正太阳距角；更新NEO/PHA所有依赖量，删除由中位数推出窄速度分布的因果解释。')
replace('Observing-geometry diagnostics for recovered known asteroids with successful geometry augmentation.', 'Observing-geometry diagnostics for accepted associations. Each panel uses the finite values of the corresponding quantity; solar elongation is available for all 55,767 detections, and the other quantities for 55,661 detections.', '图5：明确各面板有效样本不同。')
paragraph('Figure~\\ref{fig:phot} summarizes', r'''Figure~\ref{fig:phot} summarizes the aperture-photometry diagnostics. Recovered asteroids are concentrated toward the faint end of the source catalog, with a median \(g_{\rm aper}=18.11\) mag and a median reported uncertainty of 0.12 mag. The lower-right panel shows \(\Delta m=g_{\rm aper}-m_{\rm eph}\), the difference between the measured aperture magnitude and predicted ephemeris magnitude. The ephemeris magnitude provides a brightness diagnostic, but is not a calibrated GOTTA Prototype \(g\)-band reference. Asteroid colors, phase behavior, rotational modulation, and uncertainties in absolute magnitude can all contribute to the scatter.''',
'测光：区分测光误差和星历亮度差，删含混centered within one magnitude表述。')
paragraph('Figure~\\ref{fig:astro} summarizes', r'''Figure~\ref{fig:astro} shows the residual distributions for associations satisfying the 1 arcsec criterion. The median separation is 0.22 arcsec and the 84th percentile is 0.47 arcsec. The radial RMS, \(\sqrt{\langle s^2\rangle}\), is 0.34 arcsec; the RMS values of \(\Delta\alpha\cos\delta\) and \(\Delta\delta\) are both 0.24 arcsec. Their medians are $-0.011$ and $-0.006$ arcsec, respectively, indicating little global displacement of the accepted sample. The median separation rises from about 0.09--0.11 arcsec at \(12\leq g_{\rm aper}<16\) mag to 0.27 arcsec at \(18\leq g_{\rm aper}<19\) mag. This trend is consistent with increasing centroiding uncertainty at lower signal-to-noise ratio, but does not isolate centroiding from the other contributions to the residuals.''',
'天测：更新median/p84/RMS/偏置/分箱，弱化未经独立验证的误差支配性。')
replace('In the lower-right panel, the solid curve and shaded region indicate the binned median and 16th--84th percentile range in magnitude bins.', 'All panels use the same 1 arcsec selection. In the lower-right panel, point colors encode local density, and the solid curve and shaded region show the median and 16th--84th percentiles in 0.5 mag bins containing at least 40 detections.', '图7：明确共享mask、密度、红线及分箱规则。')
paragraph('The dependence on apparent angular rate', r'''Figure~\ref{fig:sep_rate} shows the residuals as a function of apparent angular rate. The median rate is 29.28 arcsec h$^{-1}$, and the binned median separation varies only weakly over the most densely sampled rate range. The sparse tails provide less stable estimates. Rate and brightness both vary across the recovered sample, so this one-dimensional comparison does not separate the effects of motion, centroiding, and sample selection. The higher-rate detections motivate further study of trailing and elongated-source measurements.''',
'速度：删除近冲日类比及未经验证的高速度尾部更散结论。')
replace('The density map shows the dominant range of the recovered sample, while the red curve and shaded region show the binned median and the 16th--84th percentile range in logarithmic rate bins. A small number of higher-rate detections are outside the displayed range for clarity; they are included in the full-sample summary statistics quoted in the text.',
r'''The points use the same 1 arcsec selection as Figure~\ref{fig:astro}, with finite positive angular rates. Point colors encode local density; the red curve and shaded region show medians and 16th--84th percentiles in logarithmic bins containing at least 20 detections. The displayed range is 0.7--150 arcsec h$^{-1}$; 48 slower and 92 faster detections are included in the full-sample statistics but lie outside this view.''',
'图8：展示裁剪与样本筛选分开，明确两端未显示数及最低分箱数。')
paragraph('For most well-observed MBAs,', r'''These residuals quantify positional agreement within the selected associations. The matching threshold truncates the separation distribution, and the residuals combine source-measurement and ephemeris errors. An independent positional-accuracy estimate would require these contributions and selection effects to be evaluated separately.''',
'天测解释：明确截断样本残差并非独立位置精度。')
paragraph('The scientific value of a high-cadence survey', r'''Repeated detections support asteroid time series and checks of photometric consistency. Figure~\ref{fig:detections_per_object} shows how the number of detections per asteroid is distributed across semimajor-axis--eccentricity space; each point represents one unique object. The median number of detections per object is two, the mean is 3.49, and the 84th percentile is six. The most frequently recovered object has 315 detections over nine nights. Table~\ref{tab:most_observed_objects} lists the five objects with the largest numbers of detections.''',
'图9：正确说明a-e平面散点，更新平均和最大次数。')
paragraph('The Prototype-only sampling is therefore', r'''Dense temporal coverage is required to constrain rotation periods for the selected targets. In the pilot analysis, the Xinglong Schmidt telescope supplies most of this coverage, while the GOTTA Prototype contributes object identities, calibrated survey photometry, and additional epochs.''', '集中说明光变密集采样来源，删重复辩护。')
paragraph('The reliable solutions are MBAs', r'''The reliable solutions are MBAs with adopted periods of 2.84--6.14 hr and a median period of 4.71 hr. The tentative candidates have weaker phase coverage, stronger alias ambiguity, or less secure folded-light-curve morphology, and remain targets for follow-up.
% TODO(LC_COLLAB): The 24 candidates, 12/12 classification, period range, median, and external-database statement are preserved from submission. Reconcile analysis/lightcurve_filter_impact.csv before final light-curve revision.''',
'光变：仅润色去重，保留原数值，标明待合作者同步。')
paragraph('In addition to rotation periods, asteroid light curves', 'With denser temporal sampling and broader geometric coverage, these time series could also support studies of amplitudes, shapes, and spin states.', '光变用途压为一句，不重复未开展事项。')

start = text.index('The recovered known-asteroid sample demonstrates')
end = text.index('\\begin{acknowledgements}', start)
replace(text[start:end].rstrip(), r'''The GOTTA Prototype observations demonstrate a route from calibrated exposure-level catalogs to asteroid-specific records. The workflow combines exposure footprints and mid-exposure timing with known-object ephemerides, source association, stationary-source rejection, and metadata augmentation. Applied to the 2025 January--June data with a 1 arcsec association criterion, it yields 55,767 detections of 15,957 known asteroids over 73 nights. MBAs dominate the recovered sample, while 75 NEOs and 17 PHAs extend it to objects with higher apparent rates.

The median observed-minus-predicted separation is 0.22 arcsec, the 84th percentile is 0.47 arcsec, and the radial RMS is 0.34 arcsec. These values characterize the accepted associations and include contributions from source measurement, calibration, timing, and ephemerides. Residuals increase toward fainter magnitudes, consistent with a contribution from centroiding uncertainty. Their weak variation across the main angular-rate range provides a useful reference for subsequent tests of trailed-source photometry and centroiding. The strict Gaia mask also affects detections close to cataloged stars and should be considered when designing such tests.

The non-uniform revisit pattern is a practical constraint on asteroid time-series applications: most recovered objects have only a few measurements, while a small subset is observed repeatedly over multiple nights. The combined GOTTA Prototype and Xinglong Schmidt pilot sample yields 12 reliable period measurements and 12 tentative candidates for follow-up. Coordinated dense sequences can build on the object identities and survey epochs supplied by the association workflow.

Future observations can improve time-series coverage through repeated visits, dense same-night sequences, and coordinated follow-up. High-rate targets motivate measurements that account for trailing and source elongation. For the full GOTTA array, consistent object identifiers, observing times, locations, and photometric metadata will be needed to combine observations across telescopes and sites. The workflow and diagnostics presented here provide a basis for these data products and for subsequent asteroid monitoring, astrometric reporting, and light-curve studies.''',
'讨论7段合并4段：更新结果、保留联合误差/Gaia/采样条件，删未验证晨昏/冲日解释及重复免责声明。')
replace('in the updated combined GOTTA Prototype and Xinglong Schmidt validation sample', 'in the combined GOTTA Prototype and Xinglong Schmidt validation sample', '图A.1仅删开发阶段措辞。')
replace('Each panel gives the object identifier and the adopted period information used in the current period analysis.', 'Each panel gives the object identifier and adopted period information.', '图A.1仅删版本历史措辞。')
replace(r'''\bibitem[Denneau et al.(2009)]{Denneau2009MOPS}
Denneau, L., Jedicke, R., Grav, T., et al. 2009, in Proc. Advanced Maui Optical and Space Surveillance Technologies Conference, Asteroid Detection with the Pan-STARRS Moving Object Processing System''',
r'''\bibitem[DeMeo \& Carry(2014)]{DeMeoCarry2014}
DeMeo, F. E., \& Carry, B. 2014, Nature, 505, 629, doi:10.1038/nature12908''',
'文献：删随近冲日类比取消且无引用的Denneau2009，新增DeMeo/Carry综述。')
replace(r'\bibitem[Morrison(1992)]{Morrison1992}', r'''\bibitem[McCoy et al.(2025)]{McCoy2025Bennu}
McCoy, T. J., Russell, S. S., Zega, T. J., et al. 2025, Nature, 637, 1072, doi:10.1038/s41586-024-08495-6

\bibitem[Morrison(1992)]{Morrison1992}''', '新增2025 Bennu原始研究，核实作者/年/卷页/DOI。')
replace(r'\bibitem[Scargle(1982)]{Scargle1982}', r'''\bibitem[Raymond \& Nesvorn\'y(2022)]{RaymondNesvorny2022}
Raymond, S. N., \& Nesvorn\'y, D. 2022, in Vesta and Ceres: Insights from the Dawn Mission for the Origin of the Solar System, ed. S. Marchi, C. A. Raymond, \& C. T. Russell (Cambridge: Cambridge University Press), 227--249, doi:10.1017/9781108856324.019

\bibitem[Scargle(1982)]{Scargle1982}''', '新增正式出版年2022的综述章节。')

bib_start = text.index('\\bibitem')
bib_end = text.index('\\end{thebibliography}')
old_bib = text[bib_start:bib_end].strip()
blocks = re.split(r'\n\n(?=\\bibitem)', old_bib)
order = ['Astropy2013','Astropy2018','Astropy2022','Bellm2019','DeMeoCarry2014',
         'Denneau2013','Drake2009','Gaia2023','Ginsburg2019','Gorski2005',
         'Han2025MiniSitianWhitePaper','Harris2020','Huang2025MiniSitian','Hunter2007',
         'Ivezic2019','Jones2018','Kaasalainen2001a','Kaasalainen2001b','Kubica2007',
         'Larsen2007','LiNiuInPrep','LiZhengyangInPrep','Liu2021','LiuZhaoxing2025AsteroidLC',
         'Lomb1976','Mainzer2023','McCoy2025Bennu','McKinney2010','Morrison1992',
         'Muinonen2010','Patterson2019','RaymondNesvorny2022','Scargle1982','Schwamb2023',
         'Schwarz1978','Stellingwerf1978','Stokes2000','Tonry2018','Veres2017',
         'Virtanen2020','Warner2009','Xiao2025']
by_key = {re.search(r'\\bibitem\[[^\]]+\]\{([^}]+)\}', b).group(1): b for b in blocks}
assert set(order) == set(by_key)
replace(old_bib, '\n\n'.join(by_key[k] for k in order), '参考文献按作者姓氏排序，同作者按年份；保留原手写bibitem系统和既有条目。')

assert baseline[:baseline.index('\\abstract{')] == text[:text.index('\\abstract{')]
ack = lambda s: s[s.index('\\begin{acknowledgements}'):s.index('\\end{acknowledgements}')]
assert ack(baseline) == ack(text)
assert 'No matched rotation period is found for these objects in the external period database queried in this work.' in text
assert text.count('\\begin{document}') == text.count('\\end{document}') == 1
(ROOT / 'main.tex').write_text(text)
(ROOT / 'analysis/editorial_changes.json').write_text(json.dumps(changes, ensure_ascii=False, indent=2) + '\n')
print(f'Applied {len(changes)} documented editorial operations.')
