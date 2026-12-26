# 투고 전 체크리스트 (2026-12-26, JMMM MAGMA-D-26-01968 재투고, 압축본 기준)

기준: 전역 CLAUDE.md "AI와 연구·논문 작성 시 체크리스트" 1–11.
대상: main_short, supplementary_short, response_to_reviewers_JMMM_short, cover_letter_JMMM_short, list_of_changes_JMMM, highlights.

| # | 항목 | 판정 | 근거 / 남은 일 |
|---|---|---|---|
| 1 | 반증 조건을 먼저 적었나 | 통과 | 재심사용 시험은 모두 결과 전에 규칙을 커밋: E1 계획, CTRL_PLAN_2026-12-21.md(커밋 584ee3d, "written before results"), FIELD2_PLAN_2026-12-22.md. 원고가 규칙 A1–A5, F0–F5를 그대로 싣고, 규칙에 따라 0.5 T 주장을 철회(S17). 첫 투고 당시 캠페인은 사전 규칙 없음 → 원고가 그렇게 밝힘 |
| 2 | 대표성 (닫힌식 벤치마크는 검증용만) | 통과 | 세차·Curie 온도 벤치마크(3.1, S9)는 검증으로만 쓰고, 주장은 닫힌식 없는 GdFeCo·Fe 슬랩 결과로 함 |
| 3 | 실험이 반대 결과를 낼 수 있었나 | 통과(단서 명시) | E1·움직이는 격자·자기장·대조 시험은 실패 가능했고 실제로 일부 기준 미충족을 보고. 실패할 수 없던 점검(기울어진 시작 상태 제외)은 S16이 "could hardly have failed"라고 밝힘 |
| 4 | 최적 대 최적 비교 | 해당 없음 | 다른 코드와 속도·정확도 우열 주장 없음. Ostler/Radu 문헌값과는 정성 비교만 |
| 5 | 독립 검토 | **진행 중** | 12-18, 12-21b, 12-22, 12-23 검토 반영 완료. 압축본·새 답변서 대상 최종 검토(12-26) 진행 중 → `paper/revision/review/independent_review_2026-12-26.md` |
| 6 | 수치 출처 대조 | 부분 통과 | 압축·정의·가독성·SA 병합 각 단계에서 수치 multiset 대조(추가·삭제 0). 답변서·커버레터·List of changes의 모든 수치가 압축본에 있음(스크립트 검사). 수치→CSV/로그 추적은 최종 검토에서 40건 이상 진행 중 |
| 7 | 속도 조절 | 통과 | 마감 2027-02-07, 약 6주 남음. 압축본 확정 후 검토 단계를 따로 둠 |
| 8 | 부정 신호 대응 | 통과 | 메이저 리비전에 대해 핵심 주장부터 재시험(움직이는 격자, 300 K 시작, 펄스 없는 대조, 짝 설계 자기장). 판정 시점 문제로 비단조 d_c 주장이 뒤집힌 것을 원고에 반영 |
| 9 | 선행연구 원문 대조 | 통과 (12-26 15:30) | Ostler 2012(paper/Refs/ncomms1666.pdf) 대조 완료: 0 K 시작, Fe 초기 방향 자기장, 40 T로도 반전을 못 막음(Fig. 2b), 10 ps 판독 시 약 8 T(Fig. 5) 모두 확인. Hellsvik 2019(UppASD), Ma 2012(SPILADY), Radu 2011(nature09901)도 Refs에 있음. 이들에 대한 서술 대조는 최종 검토 항목 5에서 확인 중. 12-26: Ma 2016, Pankratova 2022·2025 본문 대조 완료, 원고 서술과 일치(lit_check_2026-12-26.md). Pankratova 2024(bcc Fe·fcc Co, UppASD, 균일한 T_e)도 15:20 본문 대조 결과 일치 |
| 10 | 비교 대상 코드 서술의 소스 대조 | 부분 통과 | LAMMPS 쪽 서술(fix langevin/spin 패치, fix ttm 결합)은 `src/`의 실제 패치 코드 기준. SPILADY·UppASD는 소스가 아니라 논문(Refs) 기준 → 원고 표현이 논문 범위를 넘지 않는지 최종 검토에서 확인 |
| 11 | 사용자 입장 테스트 | 통과 (12-26 15:05) | 새로 clone → install.sh → README 빌드 → lt_eq test → 대표 조건 rep 0 실행. 시작 상태는 원장과 4자리까지 일치, 두 전환 기준 모두 일치(user_test_2026-12-26.md). 공개 main 병합과 README·예제 정비 완료(PR #1) |

## 형식 점검

| 항목 | 상태 |
|---|---|
| 컴파일 (pdflatex 3회, 오류 0, 미해결 참조 0) | 6개 파일 모두 통과: main_short 44쪽, SI 30쪽, 답변서 9쪽, 커버레터 3쪽, List of changes 5쪽, 하이라이트 1쪽 |
| 하이라이트 | 5개, 모두 85자 이하 |
| 저자·소속·NRF 번호(RS-2026-25502724)·GenAI 선언 | 커버레터와 원고 유지 확인 |
| arXiv v2 패키지 | 미작성 |

## 이번에 발견한 원고 문제

- SI S5 "(27 of the 1120 phase-diagram runs repeated on iREMB, S6)": 압축 과정에서 뜻이 바뀜. 원본은 "of the 1120 phase-diagram runs repeated on iREMB with the production seeds, 27 are bit-identical". 근거: `paper/revision/longtail/results/lt_summary.txt` 64행 "bit-identical final (m_Fe, m_Gd) at t_end (|diff| < 1.5e-4): 27 / 1120; seed mismatches: 0". 즉 1120건을 모두 다시 돌렸고, 그중 최종 부격자 자화가 1.5×10⁻⁴ 이내로 같은 것이 27건. 엄밀히는 비트 단위 비교가 아님.
