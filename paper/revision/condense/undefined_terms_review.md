# 정의 없이 쓰인 기호·약어·용어 검토 (2026-12-26)

**대상:** `paper/main_short.tex`, `paper/supplementary_short.tex`, `paper/supplementary_addition.tex`. 읽기만 하고 고치지 않았다.

**방법:** Opus 검토 에이전트 두 개(본문 1개, SI·SA 1개)가 전체를 읽었다. 메인 세션이 핵심 항목을 grep으로 다시 확인했다.

**원인:** 아래 문제는 거의 모두 원본 `main.tex`·`supplementary.tex`에도 있다. 압축 때문에 생긴 것은 SI의 F2 규칙 언급이 빠진 것 하나뿐이다.

## 우선순위 A: 투고 전에 꼭 고칠 것

| # | 위치 | 문제 | 고치는 방법 (새 수치 없음) |
|---|---|---|---|
| A1 | 본문 초록 l.48 | 초록이 자체로 읽히지 않는다. P, d, t_end(2회), μ_i가 정의 없이 쓰인다. "critical cooling duration"과 "the one condition scanned"도 설명이 없다 | "switching probability P"로 쓴다. "t_end=0.8d ps"는 "an early read-out shortly after the pulse"로 바꾼다. μ_i는 "atomic moment μ_i"로 쓴다 |
| A2 | 본문 전체 | 기호 P가 어디에서도 정의되지 않는다. 첫 사용은 l.111이고 2.7절(l.125)에는 "probabilities"만 나온다 | 2.7절에 "switching probability P"를 쓴다 |
| A3 | 본문 l.125 → l.164 이후 | "production criterion"이라는 이름이 정의되지 않는다. l.125는 "the criterion of the submitted version"이라고만 쓴다 | l.125에서 이름을 붙인다: "…(production criterion; used in earlier versions of this work)" |
| A4 | 본문 l.63, 65 등 | LLG, EAM, SNAP을 풀어 쓴 곳이 없다 | 첫 사용에서 Landau–Lifshitz–Gilbert, embedded-atom method, spectral neighbor analysis potential로 풀어 쓴다 |
| A5 | 본문 l.84–92 | 식 (1)의 α가 Gilbert damping이라는 말이 없다. α_t가 l.90에서 뜻(l.111)보다 먼저 나온다. α(평형화 0.1)와 α_t의 차이도 설명이 없다 | 식 아래에 "α the Gilbert damping"을 쓰고, 생산 계산에서 α=α_t라고 한 줄 쓴다 |
| A6 | 본문 l.164, 169 등 | "set R"은 Table 1 캡션에만 정의된다. "headline condition"(캡션, l.201, 212)과 "representative condition"(l.164)이 섞여 쓰인다 | 2.4절에 "set R (Table 1)"을 쓴다. 용어는 하나로 통일한다 |
| A7 | SI S0 l.50 | S0에 d, T_e⁰, 계단형 펄스, t_end, 두 판정 기준이 없다. S6(l.126, 128)에서야 정의되는데 S1–S5와 SA1–SA4가 먼저 쓴다 | 본문 l.111과 l.125의 문장을 S0에 옮긴다 |
| A8 | SI l.68 | "sign criterion at 20 ps (S13)"의 참조가 틀렸다. 정의는 S6에 있다 | "(S0)" 또는 "(S6)"으로 고친다 |
| A9 | SI | 캠페인 이름이 설명 없이 쓰인다: E1(l.187), E3(l.244), R8(l.334, 336, 412), CTRL(l.497), "campaign A of S6"(l.432) | 각각 절 번호로 바꾸거나 한 번 정의한다 |
| A10 | SI S16, S17 | 사전 규칙 A1–A5와 F0–F5의 목록이 없다. A4와 F2는 아예 나오지 않고, A3·A5·F3은 내용이 없다 | 규칙 목록을 한 문장으로 넣거나, 이름을 빼고 풀어 쓴 문장만 둔다 |
| A11 | SI S10 l.183–191 | 감자 깊이 A의 식과 p_A의 정의가 없다 | A의 식을 쓰고 "p_A: permutation p for A"를 넣는다 |
| A12 | 본문과 SI | "submitted version", "first version", "independent review"가 무엇을 가리키는지 없다. 출판되면 독자가 알 수 없다 | "an earlier version of this work"로 바꾼다. review는 누구의 검토인지 밝힌다 |

## 우선순위 B: 정의가 늦거나 빠진 기호 (고치면 좋음)

- **본문**
  - N_s (l.164)
  - C_e = γ_e T_e (l.190)
  - θ, T_C (l.131)
  - G, T_l (l.133)
  - γ, Δt (l.107)
  - D_i (l.92)
  - H (l.105)
  - g (l.105)
- **본문 l.111의 J_Fe–Fe 괄호:** n, t_end, d_c, P, McNemar가 정의(2.7, 3.3)보다 먼저 나온다. 앞쪽 참조를 넣거나 괄호를 SA1로 옮긴다.
- **통계 검정:** Fisher, McNemar, Holm, Newcombe, Welch 구간이 2.7절에서 소개되지 않는다. 2.7절에 한 문장으로 넣는다.
- **기호 x가 세 가지로 쓰인다:** J(r) 변수(l.115), Gd 비율(l.201), 깊이(l.153).
- **본문 약어:** AFM, AF (Table 1), OVITO, iREMB
- **본문 명령어:** fix ttm/mod, fix nve/spin, fix setforce/spin
- **SI 기호·용어**
  - N_side (l.96)
  - I_0 τ (l.179)
  - E_abs (l.220)
  - T_l (l.228)
  - η (l.261, 정의는 l.263)
  - "three-shell" (l.203)
  - "unsaturated cells" (l.491)
  - "longest dwell" (l.130)
- **SI에서 풀어 쓰지 않은 약어:** ASD, AOS, SLD
- **d_c 정의 두 가지 (S6 l.126과 l.128):** 격자값과 보간값을 구분해 쓴다.
- **SA**
  - SA3: N_s와 σ를 정의한다.
  - SA3: "depth"와 "0.02 threshold"에 Table S7을 가리키는 참조를 넣는다.
  - SA5: "opposing field"는 S17이 문제 삼은 표현이다. "along the initial Fe direction"으로 바꾼다.
  - SA1: J_1(Fe–Fe)와 J_Fe–Fe 표기를 통일한다.

## 우선순위 C: 표기 통일

- m_z^{Fe}와 m_{z,Fe}
- τ_{Gd}와 τ_Gd
- SI l.108의 P_k가 기호 P와 겹친다.

## 참고: 범위 밖에서 함께 발견한 것

- SI S0(l.50)은 T=0 시작 연구를 S2, S3, S6, S12, S13으로 적는데, S1(l.56)도 "T=0 start"라고 쓴다.
- SA4의 "2.2 ps"는 원문 그대로다. 그 시점이 무엇을 뜻하는지 설명이 없다(T_e⁰/2 단계의 끝은 2.4 ps).

## 반영 결과 (2026-12-26 10:00)

다섯 파일 모두에 반영했다: `main_short`, `main`, `supplementary_short`, `supplementary`, `supplementary_addition`. 수정 전 백업은 `paper/old/*_backup_2026-12-26_predefs.tex`.

- **수치 대조:** 수정 전 백업과 비교해 새 수치 0건, 지운 수치 0건. 예외는 SA3의 6591(Fe 원자 수, main.tex에 있는 값)이다.
- **컴파일:** pdflatex 3회, 오류 0건, 미해결 참조 0건.

| 파일 | 쪽수 |
|---|---|
| main_short | 42 → 43 |
| main | 56 → 56 |
| supplementary_short | 28 → 30 |
| supplementary | 40 → 41 |
| SA | 3 → 3 |

- **용어 통일**
  - "submitted version", "first version", "independent review", "representative condition"이 다섯 파일 어디에도 남아 있지 않다.
  - 대신 "an earlier version of this work", "internal review", "headline condition"으로 쓴다.
- **사실 정정:** E1 slope arm의 교환 모델을 "three-shell"에서 "first- and second-neighbour"로 고쳤다. 근거는 `e1_slab.py`다. cutoff 3.4 Å이므로 bcc Fe에서 2.48 Å와 2.87 Å 두 껍질만 결합한다(3번째 껍질은 4.05 Å).
- **정의를 새로 넣은 곳**
  - A와 p_A: `e1_ens_decide.py`의 36–48행과 124–135행
  - 규칙 A1–A5: `CTRL_PLAN_2026-12-21.md`의 26–42행
  - 규칙 F0–F5: `FIELD2_PLAN_2026-12-22.md`의 39–62행
  - R8: `R8_PLAN_2026-12-19.md`
- **고치지 않은 것**
  - SA4의 "2.2 ps": 원문에서도 스냅숏 시각일 뿐이고, 설명할 근거가 없다.
  - S16의 "an earlier draft": 사전 계획을 잘못 적용한 초안을 가리키는 말이라 그대로 두었다.
