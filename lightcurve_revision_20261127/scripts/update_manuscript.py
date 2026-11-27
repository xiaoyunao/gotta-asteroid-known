#!/usr/bin/env python3
"""Integrate canonical products into the supplied Nov 26 clean manuscript."""
import json
import difflib
import pandas as pd
from review_periods import ROOT
from plot_paper_lightcurves import formatted_period


def main():
    base=ROOT/'previous_manuscript/clean_source'
    original=(base/'main.tex').read_text();text=original;changes=[]
    def replace(old,new,reason):
        nonlocal text
        assert text.count(old)==1,(old[:80],text.count(old))
        changes.append(dict(old=old,new=new,reason=reason));text=text.replace(old,new,1)
    def para(prefix,new,reason):
        p=[p for p in text.split('\n\n') if p.startswith(prefix)]
        assert len(p)==1,prefix
        replace(p[0],new,reason)
    replace(r'\usepackage{tabularx}',r'\usepackage{tabularx}'+'\n'+r'\usepackage{longtable}','Enable a multipage table.')
    replace('A pilot light-curve analysis combines selected GOTTA Prototype detections with auxiliary observations from the Xinglong 60/90 cm Schmidt Telescope, yielding 12 reliable rotation-period measurements and 12 tentative candidates requiring follow-up.',
        'A separate time-series application evaluates periodic variability in 97 asteroids and presents selected phase-folded examples with measurement uncertainties.',
        'Replace old 12/12 claim without inferring joint-telescope participation.')
    replace('We also demonstrate a light-curve application by combining selected Prototype measurements with auxiliary observations from the Xinglong 60/90 cm Schmidt Telescope.',
        'We also demonstrate the period-analysis component using a separate set of 97 asteroid time series.',
        'Preserve the improved introduction and update the application.')
    replace('and presents the pilot light-curve results with auxiliary Xinglong Schmidt observations.',
        'and presents the selected light-curve examples.','Update the article outline.')
    replace(r'\subsection{Recovered Known-Asteroid Sample}',r'''\subsection{Time-Series Data for the Period-Analysis Application}

The period-analysis application uses 97 asteroid time series spanning 2024 November 6 to 2025 July 5. The selected aperture, PSF, or Kron-like measurements provide 44,345 cleaned points with finite positive magnitude uncertainties; 44,111 points enter the final Fourier fits. Each target retains its selected observation dates and photometric extraction method. These time series are analyzed separately from the known-asteroid association statistics.

\subsection{Recovered Known-Asteroid Sample}''','State the actual period-data dates and counts once, using neutral source wording.')
    replace('The observations analyzed in this work were obtained with the GOTTA Prototype', 'The survey observations used for known-asteroid association were obtained with the GOTTA Prototype', 'Keep the survey-instrument statement scoped to the association sample.')
    start=text.index(r'\subsection{Light-Curve Period Analysis}');end=text.index(r'\section{Results}',start)
    replace(text[start:end].rstrip(),r'''\subsection{Light-Curve Period Analysis}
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

For each plotted solution, we estimate a local, conditional 68.27\% interval by profiling the weighted squared residuals over frequency and refitting the coefficients at every trial. The magnitude-error variance is multiplied by \(\max(1,\chi^2_{\min}/\nu)\), where \(\nu\) subtracts both coefficient and frequency parameters. Interval endpoints satisfy a unit increase in the scaled profile statistic. Residual correlations and night-dependent structure limit these formal intervals; discrete harmonic and alias alternatives are recorded separately. The catalogue retains tentative physical-period interpretations when the comparisons do not establish a unique rotation period; local intervals are reported only for the plotted candidates.''','Replace placeholder methods with actual searches, targeted tests and newly computed intervals.')
    start=text.index('Dense temporal coverage is required');end=text.index(r'\section{Discussion and Conclusions}',start)
    results=pd.read_csv(ROOT/'paper_period_results.csv').set_index('number')
    p1=formatted_period(results.loc[7531],tex=True);p2=formatted_period(results.loc[7558],tex=True)
    a1=f'{results.loc[7531].amplitude_mag:.2f}';a2=f'{results.loc[7558].amplitude_mag:.2f}'
    replacement=r'''The separate period-analysis application contains 97 candidates, using multi-night sequences for 69 targets and single-night sequences for 28. Table~\ref{tab:period_validation} lists every target, the retained point count, time baseline, adopted candidate period, model amplitude, and residual RMS. Figure~\ref{fig:example_lightcurve_pair} shows two examples, while Figure~\ref{fig:lightcurve_selected} displays 18 additional candidates. Dates set the point colors, and all plotted measurements retain their individual error bars.

The prominent modulation of (7531) Pecorelli is represented by an adopted period of \(PERIOD7531\) h, with a model amplitude of \(AMP7531\) mag. For (7558) Yurlov, the corresponding values are \(PERIOD7558\) h and \(AMP7558\) mag. These local intervals describe the selected peaks. The first example is close to the supplied 3.3400 h reference period; its half-period interpretation remains competitive in lower-order fits, while higher-order fits can favor the longer solution. The second illustrates lower-amplitude variability with remaining night-dependent scatter and competing frequencies. Both retain tentative physical-period interpretations.

The four previously identified conflicts also retain candidate status. For 25745 and 19376, the comparisons favor the earlier-period family over the delivered peak, but full- and half-period ordering depends on model order. For 46082 the earlier-period family gives the lowest average held-out RMS across the tested settings, with night-dependent differences. The ranking for 5424 changes with Fourier order and zero-point treatment. Alternative families are retained in the machine-readable diagnostics, separately from local intervals.

\begin{figure*}[tbp]
\centering
\includegraphics[width=\textwidth]{figures/lightcurve_examples.pdf}
\caption{Selected period-analysis examples for (7531) Pecorelli and (7558) Yurlov. Colors identify observation dates; vertical bars show individual magnitude uncertainties. Gray crosses with error bars mark measurements excluded from the final fit, and black curves show Fourier models. Each panel displays one adopted candidate period with its newly calculated conditional local interval. The tentative label records remaining harmonic or alias ambiguity. The magnitude axis is inverted.}
\label{fig:example_lightcurve_pair}
\end{figure*}

With denser temporal sampling and broader geometric coverage, asteroid time series can support further studies of rotation, amplitudes, shapes, and spin states.'''
    for key,value in [('PERIOD7531',p1),('PERIOD7558',p2),('AMP7531',a1),('AMP7558',a2)]:replacement=replacement.replace(key,value)
    replace(text[start:end].rstrip(),replacement,'Replace old 24, 12/12, period range and cropped figures with canonical candidates.')
    para('The non-uniform revisit pattern is a practical constraint',r'''The non-uniform revisit pattern is a practical constraint on asteroid time-series applications: most recovered objects have only a few measurements, while a small subset is observed repeatedly over multiple nights. The separate 97-object period-analysis application demonstrates phase-folded measurements, Fourier models, and conditional local intervals. Coordinated dense sequences and observations that distinguish competing aliases will strengthen the physical interpretation of these candidates.''','Update conclusions without unverified joint-data attribution.')
    start=text.index(r'\section{Light-Curve Validation}');end=text.index(r'\begin{thebibliography}',start)
    replace(text[start:end].rstrip(),r'''\section{Light-Curve Candidates}
\label{app:lightcurve}

\input{tables/period_candidates.tex}

\clearpage
\begin{figure}[p]
\centering
\includegraphics[width=\textwidth,height=0.86\textheight,keepaspectratio]{figures/lightcurve_appendix.pdf}
\caption{Eighteen selected candidate light curves, distinct from the two main-text examples. Each panel shows one adopted period and its conditional local interval. All retain tentative physical-period interpretations. Colors follow chronological observation nights within each panel; gray crosses are final-fit exclusions, vertical bars are individual magnitude uncertainties, and black lines are Fourier models. These are selected candidate folds; the full 97-object catalogue appears in Table~\ref{tab:period_validation}.}
\label{fig:lightcurve_selected}
\end{figure}

\clearpage''','Use the author-accepted 18-panel alternative and a complete multipage table.')
    replace(r'\bibitem[Vere\v{s} \& Chesley(2017)]{Veres2017}',r'''\bibitem[VanderPlas(2018)]{VanderPlas2018}
VanderPlas, J. T. 2018, ApJS, 236, 16, doi:10.3847/1538-4365/aab766

\bibitem[Vere\v{s} \& Chesley(2017)]{Veres2017}''','Add verified sampling-alias reference.')
    ack=lambda s:s[s.index('\\begin{acknowledgements}'):s.index('\\end{acknowledgements}')]
    assert ack(original)==ack(text)
    assert original[:original.index('\\abstract{')].replace('\\usepackage{tabularx}', '\\usepackage{tabularx}\n\\usepackage{longtable}')==text[:text.index('\\abstract{')]
    (ROOT/'clean_source/main.tex').write_text(text)
    rows=[]
    for number,r in results.sort_index().iterrows():
        p=formatted_period(r,tex=True)
        status='T'+(r'$^{r}$' if str(r.reference_used_in_selection).lower()=='true' else '')
        phot={'apr':'Aper','psf':'PSF','kron':'Kron'}[r.photometry]
        rows.append(f'{number} & {phot} & {int(r.n_fit)} & {int(r.n_nights)} & {r.baseline_hr:.1f} & '+ '$'+p+'$'+f' & {r.amplitude_mag:.2f} & {r.rms_mag:.3f} & {status} '+r'\\')
    table=r'''\begingroup
\footnotesize
\setlength{\tabcolsep}{4pt}
\renewcommand{\arraystretch}{1.12}
\begin{longtable}{@{}rcrrrlrrc@{}}
\caption{Period-analysis candidates for all 97 asteroids.}\label{tab:period_validation}\\
\toprule
Number & Phot. & $N_{\rm fit}$ & Nights & Baseline & $P_{\rm adopt}$ & Amplitude & RMS & Status\\
 & & & & (h) & (h) & (mag) & (mag) & \\
\midrule
\endfirsthead
\multicolumn{9}{l}{Table \thetable\ continued}\\
\toprule
Number & Phot. & $N_{\rm fit}$ & Nights & Baseline & $P_{\rm adopt}$ & Amplitude & RMS & Status\\
 & & & & (h) & (h) & (mag) & (mag) & \\
\midrule
\endhead
\midrule\multicolumn{9}{r}{Continued on next page}\\
\endfoot
\bottomrule
\endlastfoot
'''+ '\n'.join(rows)+r'''
\end{longtable}
\noindent $N_{\rm fit}$ counts measurements retained by the final-fit mask. Baseline is the first-to-last valid epoch span, including gaps; the sum of separate nightly spans is a different quantity, retained in the machine-readable catalogue. Aper, PSF, and Kron denote photometric extraction methods.

\noindent Period superscripts and subscripts give conditional local 68.27\% intervals from the final model and fixed retained sample, with the fitted variance scale described in Section~\ref{sec:method_lightcurve}. An interval is calculated for each plotted candidate; $(--)$ means no new interval was estimated. These intervals do not include discrete alias or harmonic uncertainty or a full correlated-systematic error budget.

\noindent T denotes a tentative physical-period interpretation: the listed value is the adopted photometric candidate, and competing rotation-period interpretations remain. Internal candidate grades are not physical confirmation codes. The superscript $r$ identifies candidates for which a supplied JPL SBDB reference was explicitly visible during selection. Names, dates, supplied reference values, selection evidence, night diagnostics, and alternatives are retained in the machine-readable files.
\endgroup
'''
    (ROOT/'clean_source/tables/period_candidates.tex').write_text(table)
    (ROOT/'clean_source/tables/period_reliable_objects.tex').unlink(missing_ok=True)
    for p in (ROOT/'clean_source/figures').glob('lightcurve_*.png'):
        if p.stem not in ['lightcurve_examples','lightcurve_appendix']:p.unlink()
    (ROOT/'analysis/manuscript_changes.json').write_text(json.dumps(changes,indent=2,ensure_ascii=False)+'\n')
    (ROOT/'analysis/from_20261126.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True),text.splitlines(True),fromfile='20261126/main.tex',tofile='20261127/main.tex')))
    print(f'Integrated {len(changes)} manuscript changes and {len(rows)} table rows.')


if __name__=='__main__':main()
