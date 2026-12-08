# 2TM parameters used by atomistic spin-dynamics GdFeCo AOS papers (primary-text check, 2026-12-08)

Status key: VERIFIED = text/source read directly (PDF via pdftotext, or source file cloned). NOT VERIFIED = not found in text read.
Quotes from pdftotext may have garbled symbols (gamma, mu, x, minus); garbling is noted where it matters.

## 1. Jakobs & Atxitia, arXiv:2206.13593 (Sec. II.C "Two Temperature Model") -- VERIFIED
(F. Jakobs and U. Atxitia, "Bridging atomistic spin dynamics methods and phenomenological models of single pulse ultrafast switching in ferrimagnets", arXiv v1 27 Jun 2022; PRB version not checked.)
Equations (7),(8): Cel dTel/dt = -gep (Tel - Tph) + Pl(t);  Cph dTph/dt = +gep (Tel - Tph).
Quote: "Cel = gamma_el Tel where gamma_el = 6 x 10^2 J/m3K2, and Cph = 3.8 x 10^6 J/m3K represent the specific heat of the electron- and phonon system. The electron-phonon coupling is taken temperature independent, Gep = 7 x 10^17 J/m3K. Here, P(t) is a Gaussian shaped pulse with a duration of 55 fs. The exact values of the parameters entering the TTM in GdFeCo are still unknown. The values we use here are close to the commonly used, e.g. Refs. [4, 8, 34]."
(Refs: [4] = Ostler 2012, [8] = Barker 2013, [34] = Jakobs & Atxitia atomistic spin model of single pulse.)
- C_e = gamma_e*T_e, gamma_e = 600 J m^-3 K^-2; C_l = 3.8e6 J m^-3 K^-1; G_ep = 7e17 J m^-3 K^-1 (as printed; dimensionally W m^-3 K^-1).
- Pulse: Gaussian, 55 fs; power in units "P0" and "2P0" (absolute P0 value NOT given in text read). Switching shown for P0 (no switching text: "no switching" label in Fig. 2a; relaxation for P0, switching for 2P0 per Sec. II.D discussion).
- Initial T: "temperature are kept constant, T = 300K, for t < 0"; spin system coupled to a heat bath at T = 300 K (Sec. II.D / later sections). Heat-sink coupling for the 2TM: not stated.
- Note: the paper itself says exact GdFeCo values "are still unknown".

## 2. Jakobs et al., PRB 103, 104422 (2021) "Unifying femtosecond and picosecond single-pulse magnetic switching in GdFeCo" -- VERIFIED (shura.shu.ac.uk/28363, VoR)
Eqs. (4),(5) same 2TM form. Table I (right, "TTM"), pdftotext layout: Cph = 3 x 10^6 (J/Km^3); Cel = gamma_el Te (J/Km^3); gamma_el = 700 (J/sKm^3 [sic, as printed]); gep = 6 x 10^17 (units column garbled).
Quote: "All of the material parameters used in this study are listed in Table I and are taken from Ref. [27]." Table caption: "Values are taken from Ref. [27]." Ref. [27] = J. Barker, U. Atxitia, T. A. Ostler, O. Hovorka, R. W. Chantrell, ... (Barker 2013 Sci. Rep.).
Pulse/fluence: "We estimate the absorbed fluence to be around 1.5 mJ/cm2 (assuming a 30% absorption [16]), which corresponds to about 5 x 10^8 J/m3 for our 30-nm-thick metallic film." Pulse durations 1 ps and 100 fs (Fig. 2) with the same total energy; critical fluence vs pulse length in Fig. 4 (350 fs). Initial T 300 K ("at 300 K" for sample). Pulse shape (Gaussian) not stated in the text read.
- WARNING: they attribute the values to Barker 2013, but Barker 2013 (arXiv 1308.1314 incl. its Supplementary) gives NO such numbers (see item 5). Attribution is not traceable.
- Values differ between Jakobs 2021 (700, 3e6, 6e17) and Jakobs 2022 (600, 3.8e6, 7e17) -- same group, different sets.

## 3. VAMPIRE source (richard-evans/vampire, cloned master commit 525bc27ee44c525aee229570f30f3d4c61d54f66, 2025-06-05) -- VERIFIED
src/simulate/sim.cpp lines 143-152 (defaults):
```
double pump_power=20.0; // mJ/cm^2;            (l.143)
double pump_time=50.0e-15;                       (l.144)
double HeatSinkCouplingConstant=0.0; ///1.1e12 ~ sensible value   (l.149)
double TTCe = 222.0; ///electron specific heat (gamma)             (l.150)
double TTCl = 2.3E06; ///phonon specific heat                      (l.151)
double TTG = 6.6E17 ;///electron coupling constant                (l.152)
```
Teq = 300.0 (sim.cpp l.92); TTTe, TTTp initialised to Teq in src/program/temperature_pulse.cpp (temperature_pulse(), ~l.252-256).
src/program/temperature_pulse.cpp:
- l.85-89 header: "Uses the free electron approximation in calculating the electron temperature where C_e = gamma_e T_e (ref Unai Atxitia PhD thesis pp 53). gamma_e ~ 3e3 J/m^-3/K^-2"  (this comment (3e3) disagrees with the default TTCe = 222).
- l.93-111 comments: laser intensity "I(t) = 2/(tp delta sqrt(pi/ln 2)) exp[-(4 ln 2)(t/tp)**2] W/m^3", "Assuming a nominal penetration depth of 10 nm and conversion from J/m^2 -> mJ/cm^2", citing Jiang & Tsai, J. Heat Transfer 127, 1167 (2005).
- l.113-143 two_temperature_function: pump = pump_power*9394372.787*exp(-4ln2*((t-3*tp)/tp)^2)/tp  (Gaussian centred at 3*tp; constant = 2/(delta sqrt(pi/ln2))*0.1, delta = 10 nm, l.118-119);
  `if(Te>1.0) TTTe = (-G*(Te-Tp)+pump)*dt/(Ce*Te) + Te; else ... /Ce` (l.131-132);
  `TTTp = (G*(Te-Tp))*dt/Cl + Tp - (Tp-Teq)*HeatSinkCouplingConstant*dt` (l.133).
- Input keywords: match.cpp "two-temperature-electron-heat-capacity", "...-phonon-heat-capacity", "...-electron-phonon-coupling", "...-heat-sink-coupling".
- Units: TTCe in code is multiplied by Te, so C_e = TTCe*Te: 222 J m^-3 K^-2; TTCl 2.3e6 J m^-3 K^-1; TTG 6.6e17 W m^-3 K^-1; heat sink 0 by default (1.1e12 s^-1 "sensible value" comment); pulse 50 fs FWHM-type Gaussian; power in mJ/cm^2 (default 20, penetration depth fixed 10 nm).
- These are code defaults, not a paper claim. Whether the 2013 papers used exactly these: NOT VERIFIED.

## 4. Other candidates checked
- Ostler et al., PRB 84, 024407 (2011) (shura.shu.ac.uk/15286 PDF): only generic text ("two-temperature approach (ref 44) ... phenomenological coupling constant"; step in T from 0 to 300 K used for Fig. 10). No C_e, C_l, G_ep numbers. NOT FOUND.
- Atxitia et al., PRB 87, 224417 (arXiv:1207.4092): uses "a step-like temperature pulse of duration 500 fs" (LLB + atomistic); no 2TM parameters. NOT FOUND (no 2TM).
- Evans et al., J. Phys.: Condens. Matter 26, 103202 (arXiv:1310.6143): text search for two-temperature/TTM/heat capacity found nothing relevant; no 2TM parameters in the arXiv version read. NOT FOUND (arXiv v1 only; published OA version not checked).
- Jakobs & Atxitia, arXiv:2201.09067 (universal criteria): no 2TM parameter text found by keyword search (text mentions pulse only generically). NOT FOUND.
- Atxitia & Ostler APL (refubium PDF): download was not a valid PDF; NOT CHECKED.
- Wienholdt/Hinzke/Nowak PRB 2013: NOT CHECKED. Ostler/Evans/Chantrell later GdFeCo papers: NOT CHECKED. Atxitia PhD thesis pp. 53 (cited by VAMPIRE): NOT CHECKED.
- arXiv:1310.5170 (Ostler/Barker et al., synthetic ferrimagnets): says "The parameters for the two temperature model are the same as those in Ref. 10 and further details are provided in the Supplementary Information"; 20 fs pulse, T = 300 K start. Ref. 10 not resolved and SI not read -> NOT VERIFIED.

## 5. Barker et al., Sci. Rep. 3, 3262 (2013) = arXiv:1308.1314 -- VERIFIED that it does NOT state values
Methods: "The laser heating is modelled using a two-temperature model representing the coupled phonon and electron heat baths. The spin degrees of freedom are coupled to the electronic temperature." Supplementary: "The thermal effect of the laser is included by use of the two temperature model[1] where the spin system is coupled to the electron temperature." Ref. [1] Ostler 2012; Ref. 'Chen, Tzou, Beraun IJHMT 49, 307 (2006)'. Integration time step dt = 0.1 fs; lattice 128^3; Gd damping 0.02. No C_e, C_l, G_ep, pulse width or fluence numbers. Only the arXiv v1 (with Supplementary) was read; the published SI file was not separately read.

## Recommendation
Single best source for a *numerically stated* parameter set with Gaussian pulse and 300 K start: Jakobs & Atxitia arXiv:2206.13593 Sec. II.C: gamma_e = 6e2 J m^-3 K^-2, C_ph = 3.8e6 J m^-3 K^-1, G_ep = 7e17 W m^-3 K^-1, 55 fs Gaussian, T0 = 300 K (it states these are "close to the commonly used" values and that the exact GdFeCo values are unknown). Heat-sink: none stated (equivalently none). Laser strength is only in relative P0 there; for an absolute fluence tie to Jakobs 2021 (about 1.5 mJ/cm^2 absorbed, 5e8 J/m^3, 30 nm film).
Alternative for traceable code defaults: VAMPIRE sim.cpp l.143-152 (gamma_e = 222, C_l = 2.3e6, G = 6.6e17, 50 fs, 20 mJ/cm^2 incident-as-absorbed, 10 nm penetration, heat sink 0). The ~3x spread in gamma_e (222-700) across sources should be reported as parameter uncertainty; no primary source found that fixes these from measurement.
