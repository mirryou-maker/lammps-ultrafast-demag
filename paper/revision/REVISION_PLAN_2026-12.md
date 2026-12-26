# JMMM MAGMA-D-26-01968 Major Revision 계획 (2026-12-08 작성)

- 판정: major revision (편집자 Xichao Zhang, 2026-12-07 메일). **재투고 마감 2027-02-07.**
- 재심 시 **최소 2명의 심사위원**이 본다(기존 1명 + 새 심사위원). 새 심사위원은 원고 전체를 처음부터 보므로 지적받지 않은 약점도 함께 고친다.
- 리뷰어 의견 원문: `paper/MAGMA-D-26-01968-reviews.pdf`
- 문헌 대조 결과: `paper/revision/lit_check_2026-12-08.md` (서브에이전트 작성 중)

## 0. 리뷰 요지

| # | 지적 | 대응 |
|---|---|---|
| 1 | GdFeCo가 격자 고정이라 ASD 재현일 뿐이고, 스핀–격자·국소 온도가 왜 필요한지 보이지 않았다. | E1·E2·E3 신규 계산, 신규성 서술 재정립 |
| 2 | VAMPIRE/UppASD에도 SLD 기능이 있고 in-house SLD 코드와 2D/vdW 문헌이 빠졌다. 유일하다는 단정 표현을 고쳐라. | 문헌 대조 후 단정 표현 수정, 참고문헌 보강 |

## 0.1 자체 점검에서 새로 발견한 원고–코드 불일치 (사용자 보고 완료, 수정 필요)

- Supplementary S8과 main.tex:151은 LA phonon pulse를 "EAM + spin/exchange overlay", "`fix ttm` 전자 온도로 가열, 별도의 기계적 여기가 아님", "격자가 움직이는 상태에서 총에너지 보존"이라고 쓴다.
- 그러나 실제로 그림을 만든 `paper/phase1_phonon.py`는 다르다:
  - `atom_style atomic`, 순수 EAM이고 스핀이 없다.
  - 가열은 `velocity hot create 2500.0`로 준 순간 속도 충격이며, `fix ttm`을 쓰지 않는다.
  - 에너지 보존을 검사하는 부분도 없다.
- main.tex:151의 "exercises the complete electron→lattice and electron→spin couplings simultaneously" 역시 사실이 아니다.
- → 아래 E1으로 S8을 실제 스핀–격자 + `fix ttm` 계산으로 대체하고, 대체 전까지는 서술을 실제 코드에 맞춘다.

## 1. 신규 계산

공통 원칙:
- 모든 run은 원장(ledger) 기반으로 재개 가능하게 만든다(기존 `phase2_campaign.py` 구조 재사용).
- walltime은 넉넉히 잡고, 5시간 이상 잡이 timeout으로 죽으면 남은 항목만 자동 재제출한다.
- 그림은 CSV에서만 생성하고, 확률에는 Wilson 95% CI를 붙인다.
- 각 계산마다 반증 조건을 먼저 적는다.

### E1. 국소 레이저 가열을 받은 Fe 박막: 깊이별 감자 + strain pulse + magnetoelastic 신호

**목적:** 국소(공간 변화) 전자 온도와 움직이는 격자가 함께 있어야만 나오는 관측량을 보인다(리뷰어 #1 정면 대응). S8 불일치도 함께 해소한다.

**계 설정**
- 계: bcc-Fe 슬래브. 단면 6×6~10×10 cell, 두께 80~200 cell(23~57 nm), z 방향 자유 표면.
- 상호작용: EAM(Mishin 2006) + `spin/exchange`(Tranchida 2018 파라미터, $r_1$에서 $dJ/dr\neq0$). `hybrid/overlay`로 결합.
- 가열: `fix ttm/mod`의 source term으로 표면에서 지수 흡수(흡수 깊이 약 15 nm, 문헌 값은 원문 확인 후 사용). 펄스 폭 약 50–100 fs.
- 스핀 열욕: `fix langevin/spin/ttm`이 국소 $T_e(z,t)$를 읽는다.

**비교군 (차이가 곧 결과)**
- (a) 격자 움직임 + 실제 $J(r)$: 완전 SLD.
- (b) 격자 움직임 + $r_1$에서 평탄한 $J(r)$: magnetoelastic 결합을 끈 대조군. $T_e$와 격자 동역학은 (a)와 같다.
- (c) 격자 고정 + (a)에서 기록한 $T_e(z,t)$를 재생: rigid-lattice ASD와 같은 조건.
  - 재생 기능은 코드 추가가 필요하다. `langevin/spin/ttm`에 $T_e(z,t)$ 표를 읽는 옵션을 넣는다.

**관측량**
- 깊이별 $|m|(z,t)$, $m_z(z,t)$
- $\varepsilon_{zz}(z,t)$, $\langle v_z\rangle(z,t)$
- 뒷면 도착 시각 $t\approx L/v_\mathrm{LA}$에서 $|m|$ 변조("magnetoelastic echo")
- 두께 L을 2–3개로 바꿔 도착 시각이 $L$에 비례하는지 확인한다. 열 확산과 구별하는 지문이다.

**추가 검증:** 같은 계에서 열욕을 끈 NVE 에너지 보존(스핀+격자). S8 서술을 실제 결과로 뒷받침한다.

**통계:** 비교군마다 독립 시드 10–20개로 앙상블 평균을 낸다.

**반증 조건:** (a)−(b)의 echo 진폭이 앙상블 잡음(±2σ) 안이면 "strain이 자화를 측정 가능하게 바꾼다"는 주장은 쓰지 않는다. 대신 상한값으로 보고한다. 그 경우 신호를 주장하는 근거는 (a)−(c)의 깊이별 감자 차이(격자 열 흡수와 열팽창 효과)로 한정한다.

**자원:** 원자 수 1만~4만 개, CPU. 우선 ubuntu94/98, 부족하면 iREMB workq.

### E2. GdFeCo 격자 고정 vs 격자 움직임 비교

**목적:** 리뷰어가 요구한 "GdFeCo 자체에서 스핀–격자 결합이 결과를 바꾸는가"에 직접 답한다.

**격자 포텐셜**
- 검증된 Fe–Gd 포텐셜이 없다(원고 Limitation (i)).
- → 모델 pair potential(Morse)을 fcc $a=3.6$ Å 평형과 대표 체적탄성률에 맞추고, "model lattice"임을 명시한다.
- 질량은 실제 값(Fe 55.85, Gd 157.25)을 쓴다.
- 문헌 대조 결과 Fe–Gd EAM/MEAM이 있으면 그것을 우선한다.

**magnetoelastic 강도:** $\eta=-d\ln J/d\ln r|_{r_1}$를 {0(현재의 평탄 $J$), 중간, 큼} 3단계로 스캔한다. Fe의 Bethe–Slater 기울기 등 문헌 범위로 상한을 정한다.

**조건 격자 (subset)**
- $T_e^0\in\{800,1100,1400,1700,2000\}$ K × $d\in\{4,6,8\}$, α=0.01
- 비교군: {격자 고정(기존 원장 재사용), 격자 움직임 η=0, η=중간, η=큼}
- realization 20개 → 신규 약 900 run

**관측량**
- P(switch)와 Wilson CI
- 격자 온도 $T_l(t)$, 열팽창에 의한 유효 $J$ 변화
- $d_c(T_e^0)$ 경계의 이동

**반증 조건:** 모든 η에서 격자 움직임과 격자 고정의 P 차이가 CI 안이면 결론은 "GdFeCo AOS는 이 범위에서 rigid-lattice로 충분하다"이다. 이것도 정량적 결과로 보고한다(스핀–격자가 필요 없는 영역을 경계 짓는 것 자체가 기여). 스핀–격자 결합의 필요성 주장은 E1이 맡는다.

**자원:** iREMB workq (CPU 40코어 × 2노드), 원장 재개 방식. 비용은 pilot에서 실측한다(격자 움직임은 고정 대비 약 1.5–3배로 예상).

### E3. GdFeCo 펄스를 step profile 대신 `fix ttm` source term으로 (완전 3TM)

**목적:** 원고 Limitation (ii)를 해소한다. 전자 온도가 레이저 source → $T_e$ → (격자, 스핀)으로 자기무모순적으로 변하는 실제 3TM을 GdFeCo에서 보인다.

**E2와의 의존 관계:** 격자를 고정하면 전자–포논 열 방출이 없어 $T_e$가 식지 않는다. 그래서 E3는 본질적으로 움직이는 격자가 필요하고, E2의 모델 격자를 재사용한다. 이 점 자체가 "3TM에는 격자가 필요하다"는 논거가 된다.

**파라미터**
- Ostler 2012(Nat. Commun.) Methods의 2TM 값($C_e=\gamma T_e$, $C_l$, $G_{ep}$, 펄스 폭)을 원문에서 확인해 쓴다(체크리스트 10).
- 온도 의존 $C_e$는 `fix ttm/mod`로 넣는다.
- $\gamma_p$ ↔ $G_{ep}$ 대응은 $T_e/T_l$ 완화 시간을 맞추는 보정 run으로 정한다. 단위 변환만으로 대응시키지 않는다(원고 Sec. III A의 이유와 같다).

**스캔:** fluence 6–8점 × realization 20개, α=0.01 → 약 150 run.

**관측량**
- P(fluence)와 switching 문턱
- $T_e(t)$, $T_l(t)$
- 과도 강자성 상태가 다시 나타나는지

**반증 조건:** step profile에서 얻은 결론(문턱 존재, 과도 FM 상태)이 source-term에서 재현되지 않으면, step profile 결과의 해석 범위를 원고에서 축소한다.

## 2. 문헌·서술 수정

1. 문헌 대조 결과(`lit_check_2026-12-08.md`)로 아래를 처리한다.
   - 3TM-SLD 선행연구(특히 Ma, Dudarev, Woo PRB 85, 184301 (2012))와 신규성 범위를 확정한다.
   - VAMPIRE/UppASD SLD와 in-house 코드, 2D/vdW SLD 문헌을 반영한다.
   - Strungaru 2021 인용이 맞는지 확인한다.
2. 단정 표현을 수정한다: 초록, main.tex:63, :72(Fig. 1 캡션), :151, :248 등.
3. 신규성 계층을 재정립한다. 기존 메모리의 "FDT 위반 진단이 주 신규성" 전략은 리뷰로 약해졌다. 1/√μ는 ASD 표준임을 인정하고, 아래 순서로 다시 쓴다.
   - (i) 표준 MD 코드(LAMMPS)에서 다종(multi-species) SLD와 국소 3TM을 공개 구현하고 검증했다.
   - (ii) E1과 E2로 스핀–격자 결합이 결과를 바꾸는 영역과 바꾸지 않는 영역을 정량화했다.
   - (iii) $d_c(T_e^0)$ 비단조성.
4. Response to Reviewers를 작성한다. 편집자가 요구한 summary of changes를 포함하고, 정중하게 쓰며, 동의하지 않는 지점은 근거를 단다.

## 3. 일정 (마감 2027-02-07, 1주 버퍼)

| 기간 | 작업 |
|---|---|
| 12/08–12/14 | 문헌 대조 완료 · E1 소형 pilot(재생 옵션 구현 포함) · E2 포텐셜 fit과 timing pilot · E3 파라미터 원문 확인과 $\gamma_p$ 보정 · S8 불일치 처리 방침 결정 |
| 12/15–01/04 | E1·E2·E3 본 계산 (ubuntu94/98 + iREMB 병행) |
| 01/05–01/11 | 분석, 그림(CSV 기반), 수치 표 |
| 01/12–01/18 | main/supplementary 수정, Response to Reviewers 초안 |
| 01/19–01/25 | 독립 Opus 검토(결론 비공개, 코드+원고만 제공), 체크리스트 1–11 표, 원고 수치 ↔ CSV 기계 대조 |
| 01/26–02/01 | 공동저자(D.-H. Kim, J. Kim) 검토 반영, arXiv v2 패키지 |
| 02/01–02/07 | 투고(버퍼) |

## 4. 결정 대기 / 위험

- E2 모델 포텐셜의 임의성: 새 심사위원이 지적할 가능성이 크다 → η 스캔과 "model lattice" 명시로 대응한다.
- E1 재생 옵션 구현(코드 변경)은 upstream PR #5097 계열과 같은 fix를 건드린다. 공개 저장소에도 반영해야 한다.
- 계산량이 pilot 추정보다 크면 E2 조건 격자를 줄인다($d$ 1점, η 2점 등). 줄이는 결정은 사용자에게 먼저 묻는다.
