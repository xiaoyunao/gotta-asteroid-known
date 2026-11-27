# 2026-11-27 本轮逐段修改

起点为交接包内11月26日清稿；累计对照正式送审稿见analysis/from_submission.diff。

## 1. Enable a multipage table.

原文：

\usepackage{tabularx}

新文：

\usepackage{tabularx}
\usepackage{longtable}

## 2. Replace old 12/12 claim without inferring joint-telescope participation.

原文：

A pilot light-curve analysis combines selected GOTTA Prototype detections with auxiliary observations from the Xinglong 60/90 cm Schmidt Telescope, yielding 12 reliable rotation-period measurements and 12 tentative candidates requiring follow-up.

新文：

A separate time-series application evaluates periodic variability in 97 asteroids and presents selected phase-folded examples with measurement uncertainties.

## 3. Preserve the improved introduction and update the application.

原文：

We also demonstrate a light-curve application by combining selected Prototype measurements with auxiliary observations from the Xinglong 60/90 cm Schmidt Telescope.

新文：

We also demonstrate the period-analysis component using a separate set of 97 asteroid time series.

## 4. Update the article outline.

原文：

and presents the pilot light-curve results with auxiliary Xinglong Schmidt observations.

新文：

and presents the selected light-curve examples.

## 5. State the actual period-data dates and counts once, using neutral source wording.

原文：

\subsection{Recovered Known-Asteroid Sample}

新文：

\subsection{Time-Series Data for the Period-Analysis Application}

The period-analysis application uses 97 asteroid time series spanning 2024 November 6 to 2025 July 5. The selected aperture, PSF, or Kron-like measurements provide 44,345 cleaned points with finite positive magnitude uncertainties; 44,111 points enter the final Fourier fits. Each target retains its selected observation dates and photometric extraction method. These time series are analyzed separately from the known-asteroid association statistics.

\subsection{Recovered Known-Asteroid Sample}

## 6. Keep the survey-instrument statement scoped to the association sample.

原文：

The observations analyzed in this work were obtained with the GOTTA Prototype

新文：

The survey observations used for known-asteroid association were obtained with the GOTTA Prototype

## 7. Replace placeholder methods with actual searches, targeted tests and newly computed intervals.

原文：

\subsection{Light-Curve Period Analysis}
\label{sec:method_lightcurve}
% TODO(LC_COLLAB, 2026-11-26): The new 97-object export is archived under collaborator_20261126. Several P_refined values are close to half the supplied reference rotation periods, and frequency comparisons suggest possible daily aliases. Do not promote grade A to confirmed rotation periods or replace the old scientific results until physical-period selection, actual input data, and fitting definitions are supplied. Confirm the new code's search methods, count threshold, and fitting on original measurements before finalizing this section. See LIGHTCURVE_RECHECK_20261126.md.

Asteroid light curves are an important downstream product of moving-object survey processing because they constrain rotation periods, amplitudes, and basic shape and spin-state information. The known-object recovery workflow provides the object identities, observing epochs, and calibrated photometry required to construct asteroid time series. However, the GOTTA Prototype sampling alone is too sparse for robust period determination for most recovered objects. We therefore use a selected set of auxiliary observations from the Xinglong 60/90 cm Schmidt Telescope to test the period-search component of the pipeline. The Schmidt images are reduced with the same basic photometric pipeline framework as the GOTTA Prototype \citep{LiNiuInPrep}, so the two data sets provide compatible source catalogs for this pilot validation.

For each selected target, light curves are constructed from the available GOTTA Prototype and Xinglong Schmidt measurements. The auxiliary Schmidt data provide most of the dense temporal sampling for the selected targets, while the GOTTA Prototype detections supply object identities, survey-time photometry, and additional epochs from the wide-field catalog. Aperture, PSF, and Kron-like photometry are processed separately to check consistency among photometric extraction methods. Measurements with missing values or obvious outliers are removed. Targets with at least 60 valid photometric measurements are retained for the initial period search. Period reliability is assessed from the fit diagnostics and the temporal sampling.

Candidate periodicities are identified using the Lomb--Scargle periodogram (LS) for unevenly sampled time series \citep{Lomb1976,Scargle1982} and Phase Dispersion Minimization (PDM) as a check that is less dependent on a sinusoidal light-curve shape \citep{Stellingwerf1978}. A fast Fourier transform (FFT) of an interpolated light curve provides an auxiliary diagnostic. The final period selection relies on fits to the original measurements because interpolation can alter the sampling-window and alias structure.

For shape-dominated variability, an asteroid light curve usually shows two maxima and two minima during one full rotation. Consequently, the dominant photometric periodicity can correspond to half of the physical rotation period \citep{Warner2009}. We denote the adopted physical rotation period by \(P_{\rm rot}\). Candidate solutions and their harmonics are assessed through refined fits, fit residuals, and the coherence and coverage of the phase-folded light curve. A reliable solution must identify one full rotation and account for the expected morphology; repeatability of a periodogram peak alone does not distinguish harmonics or sampling aliases. When the data do not select a unique physical period, the solution is classified as tentative.

新文：

\subsection{Light-Curve Period Analysis}
\label{sec:method_lightcurve}

The period-analysis component operates on measured magnitudes and their individual uncertainties. The initial search requires at least 60 valid measurements per night. Aperture, PSF, and Kron-like extractions are examined as consistency checks on the same exposures; the final catalogue retains one selected extraction and date set per target. Times are expressed in days relative to each time series' zero point, and a trial period in hours is converted to phase as \(\phi=(24t/P)\bmod1\).

The initial wide search combines Lomb--Scargle periodograms \citep{Lomb1976,Scargle1982} and phase dispersion minimization \citep{Stellingwerf1978}, from 1 h to the sequence's first-to-last time baseline. Peaks within a relative period difference of 5\% are grouped. Up to three candidates are retained, with an additional long-period candidate when required. An FFT of interpolated measurements supplies an auxiliary diagnostic. A subsequent review searches within 5\% of the initial candidate and its doubled period, merges nearby peaks within \(0.5/T\) in frequency, and locally refines the selected peaks, where \(T\) is the baseline in days. The final selected slot is an input to the following review.

At a specified period, the magnitude model is
\begin{equation}
m(\phi)=c+\sum_{k=1}^{K}\left[a_k\cos(2\pi k\phi)+b_k\sin(2\pi k\phi)\right].
\end{equation}
Coefficients are fitted by weighted least squares with weights \(1/\sigma_m^2\). The delivered final-fit mask follows up to five iterations of standardized-residual rejection at three times a robust scatter estimate. We preserve this mask when refitting each final displayed curve and calculating its local interval. The amplitude is the model's peak-to-peak range, and RMS denotes the unweighted RMS of retained residuals.

Targeted comparisons cover four previously identified conflicts and the proposed display candidates. They include supplied earlier periods, half- and double-period interpretations, and daily sampling aliases constructed around the photometric frequency \(f=24/P\), in cycles per day \citep{VanderPlas2018}. Comparisons use the same cleaned points and magnitude-error weights, without candidate-dependent clipping. For each feasible leave-one-night-out fold, only training nights determine the refined frequency and Fourier coefficients. The frequency half-window is bounded by \(0.35/T\), 24\% of the nearest distinct candidate-frequency separation, and 4\% of the seed frequency. We compare \(K=2,3,4\), a common zero point, and separate night zero points. In the latter case, estimating a constant from the held-out night gives a conditional test of shape prediction. Folds with fewer than two training nights, rank-deficient fits, or a training phase gap exceeding half a cycle are left unscored.

To examine half-period symmetry at a candidate full period, we compare an even-harmonic model with \(k=2,4\) against the nested model with \(k=1,2,3,4\), using identical measurements, weights, and zero-point treatment. This tests differences between the two halves at a fixed period; sampling aliases are assessed separately. Supplied JPL SBDB reference periods are recorded where available. Reference values visible during selection provide contextual agreement for the adopted candidate.

For each plotted solution, we estimate a local, conditional 68.27\% interval by profiling the weighted squared residuals over frequency and refitting the coefficients at every trial. The magnitude-error variance is multiplied by \(\max(1,\chi^2_{\min}/\nu)\), where \(\nu\) subtracts both coefficient and frequency parameters. Interval endpoints satisfy a unit increase in the scaled profile statistic. Residual correlations and night-dependent structure limit these formal intervals; discrete harmonic and alias alternatives are recorded separately. The catalogue retains tentative physical-period interpretations when the comparisons do not establish a unique rotation period; local intervals are reported only for the plotted candidates.

## 8. Replace old 24, 12/12, period range and cropped figures with canonical candidates.

原文：

Dense temporal coverage is required to constrain rotation periods for the selected targets. In the pilot analysis, the Xinglong Schmidt telescope supplies most of this coverage, while the GOTTA Prototype contributes object identities, calibrated survey photometry, and additional epochs.

Applying the period-analysis procedure in Section~\ref{sec:method_lightcurve} to the combined GOTTA Prototype and Xinglong Schmidt data yields 24 retained period-analysis candidates. Twelve objects satisfy the adopted high-confidence criteria, while the remaining twelve are classified as tentative candidates requiring additional observations. Figure~\ref{fig:example_lightcurve_pair} illustrates the distinction between reliable and tentative period solutions. The reliable example shows a stable folded morphology and phase coverage sufficient to constrain the adopted period, whereas the tentative example shows a plausible modulation but weaker phase coverage or stronger alias ambiguity. The full set of folded light curves is provided in Appendix Figures~\ref{fig:lightcurve_reliable} and \ref{fig:lightcurve_questionable}. Appendix Table~\ref{tab:period_validation} lists the full validation sample, including the reliable and tentative candidates.
% The unqualified external-period non-match claim has been removed: the collaborator's new export contains an MPC_period column with non-empty reference values, including objects in the original sample. No additional external period-database query was performed.

The reliable solutions are MBAs with adopted periods of 2.84--6.14 hr and a median period of 4.71 hr. The tentative candidates have weaker phase coverage, stronger alias ambiguity, or less secure folded-light-curve morphology, and remain targets for follow-up.
% TODO(LC_COLLAB): The 24 candidates, 12/12 classification, period range, median and old figures remain as working-draft placeholders for the submitted analysis. Replace them together only after the collaborator supplies a consistent physical-period result and the actual per-instrument input list. They are not validation of the newly supplied 97-object export.

\begin{figure*}
\centering
\begin{minipage}{0.48\textwidth}
\centering
\includegraphics[width=\textwidth]{figures/lightcurve_25745_reliable_crop.png}
\end{minipage}
\hfill
\begin{minipage}{0.48\textwidth}
\centering
\includegraphics[width=\textwidth]{figures/lightcurve_51965_questionable_crop.png}
\end{minipage}
\caption{Representative folded light curves from the pilot period analysis. The left panel shows asteroid 25745, a reliable solution with a coherent double-peaked light curve and good phase coverage. The right panel shows asteroid 51965, a tentative candidate whose folded light curve suggests periodic modulation but requires additional observations for confirmation. Colored points denote retained measurements from different observation nights, gray points denote measurements excluded or down-weighted by the final fitting procedure where applicable, and black curves show the adopted Fourier models.}
\label{fig:example_lightcurve_pair}
\end{figure*}

With denser temporal sampling and broader geometric coverage, these time series could also support studies of amplitudes, shapes, and spin states.

新文：

The separate period-analysis application contains 97 candidates, using multi-night sequences for 69 targets and single-night sequences for 28. Table~\ref{tab:period_validation} lists every target, the retained point count, time baseline, adopted candidate period, model amplitude, and residual RMS. Figure~\ref{fig:example_lightcurve_pair} shows two examples, while Figure~\ref{fig:lightcurve_selected} displays 18 additional candidates. Dates set the point colors, and all plotted measurements retain their individual error bars.

The prominent modulation of (7531) Pecorelli is represented by an adopted period of \(3.33720^{+0.00068}_{-0.00068}\) h, with a model amplitude of \(0.78\) mag. For (7558) Yurlov, the corresponding values are \(4.1192^{+0.0033}_{-0.0033}\) h and \(0.13\) mag. These local intervals describe the selected peaks. The first example is close to the supplied 3.3400 h reference period; its half-period interpretation remains competitive in lower-order fits, while higher-order fits can favor the longer solution. The second illustrates lower-amplitude variability with remaining night-dependent scatter and competing frequencies. Both retain tentative physical-period interpretations.

The four previously identified conflicts also retain candidate status. For 25745 and 19376, the comparisons favor the earlier-period family over the delivered peak, but full- and half-period ordering depends on model order. For 46082 the earlier-period family gives the lowest average held-out RMS across the tested settings, with night-dependent differences. The ranking for 5424 changes with Fourier order and zero-point treatment. Alternative families are retained in the machine-readable diagnostics, separately from local intervals.

\begin{figure*}[tbp]
\centering
\includegraphics[width=\textwidth]{figures/lightcurve_examples.pdf}
\caption{Selected period-analysis examples for (7531) Pecorelli and (7558) Yurlov. Colors identify observation dates; vertical bars show individual magnitude uncertainties. Gray crosses with error bars mark measurements excluded from the final fit, and black curves show Fourier models. Each panel displays one adopted candidate period with its newly calculated conditional local interval. The tentative label records remaining harmonic or alias ambiguity. The magnitude axis is inverted.}
\label{fig:example_lightcurve_pair}
\end{figure*}

With denser temporal sampling and broader geometric coverage, asteroid time series can support further studies of rotation, amplitudes, shapes, and spin states.

## 9. Update conclusions without unverified joint-data attribution.

原文：

The non-uniform revisit pattern is a practical constraint on asteroid time-series applications: most recovered objects have only a few measurements, while a small subset is observed repeatedly over multiple nights. The combined GOTTA Prototype and Xinglong Schmidt pilot sample yields 12 reliable period measurements and 12 tentative candidates for follow-up. Coordinated dense sequences can build on the object identities and survey epochs supplied by the association workflow.

新文：

The non-uniform revisit pattern is a practical constraint on asteroid time-series applications: most recovered objects have only a few measurements, while a small subset is observed repeatedly over multiple nights. The separate 97-object period-analysis application demonstrates phase-folded measurements, Fourier models, and conditional local intervals. Coordinated dense sequences and observations that distinguish competing aliases will strengthen the physical interpretation of these candidates.

## 10. Use the author-accepted 18-panel alternative and a complete multipage table.

原文：

\section{Light-Curve Validation}
\label{app:lightcurve}

\input{tables/period_reliable_objects.tex}

\begin{figure}[!htbp]
\centering
\includegraphics[width=\textwidth,height=0.72\textheight,keepaspectratio]{figures/lightcurve_reliable.png}
\caption{Phase-folded light curves for the 12 objects assigned reliable final quality flags in the combined GOTTA Prototype and Xinglong Schmidt validation sample. Colored points denote retained measurements from different data subsets, gray points denote measurements excluded or down-weighted by the final fitting procedure, where applicable, and black curves show the adopted Fourier models. Each panel gives the object identifier and adopted period information.}
\label{fig:lightcurve_reliable}
\end{figure}

\clearpage

\begin{figure}[p]
\centering
\includegraphics[width=\textwidth,height=0.86\textheight,keepaspectratio]{figures/lightcurve_questionable.png}
\caption{Same as Figure~\ref{fig:lightcurve_reliable}, but for the 12 objects assigned tentative final quality flags. These solutions are retained in the validation sample but require additional observations for confirmation.}
\label{fig:lightcurve_questionable}
\end{figure}

\clearpage

新文：

\section{Light-Curve Candidates}
\label{app:lightcurve}

\input{tables/period_candidates.tex}

\clearpage
\begin{figure}[p]
\centering
\includegraphics[width=\textwidth,height=0.86\textheight,keepaspectratio]{figures/lightcurve_appendix.pdf}
\caption{Eighteen selected candidate light curves, distinct from the two main-text examples. Each panel shows one adopted period and its conditional local interval. All retain tentative physical-period interpretations. Colors follow chronological observation nights within each panel; gray crosses are final-fit exclusions, vertical bars are individual magnitude uncertainties, and black lines are Fourier models. These are selected candidate folds; the full 97-object catalogue appears in Table~\ref{tab:period_validation}.}
\label{fig:lightcurve_selected}
\end{figure}

\clearpage

## 11. Add verified sampling-alias reference.

原文：

\bibitem[Vere\v{s} \& Chesley(2017)]{Veres2017}

新文：

\bibitem[VanderPlas(2018)]{VanderPlas2018}
VanderPlas, J. T. 2018, ApJS, 236, 16, doi:10.3847/1538-4365/aab766

\bibitem[Vere\v{s} \& Chesley(2017)]{Veres2017}

## 图表

- Fig.10：替换旧25745/51965裁图，改为7531/7558，从CSV重绘真实误差棒、日期颜色、最终排除点及黑色模型。
- Fig.A.1：18个不同目标，3列×6行，均显式Tentative；与正文不重复；旧Fig.A.2删除。
- Table A.1：原24行、P/2P及旧分类列替换为97行续页表，统一P_adopt、新局部区间、N_fit、夜数、基线、幅度、RMS与状态。
- 表1–3、非光变图1–9、1arcsec主统计保持已有版本，不重新提取。
- 新参考文献VanderPlas2018和全部新改正文、图注、表格内容累计蓝色粗体；科学图颜色维持日期含义。
