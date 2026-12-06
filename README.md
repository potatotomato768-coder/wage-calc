# 알바 급여 계산기 (Part-time Wage Calculator)

아르바이트 근무 시간을 입력하면 **기본급, 야간수당, 주휴수당, 3.3% 세금**까지 자동으로 계산해 주는 Python 데스크톱 프로그램입니다.

- 과목: 오픈소스소프트웨어 (Open Source Software) Term Project
- 작성자: 몽흐자르갈 싱치르 (25101157)

## 만든 이유

식당에서 아르바이트를 하면서 매달 받을 급여가 맞는지 확인하기 어려웠습니다. 특히 밤 10시 이후 근무의 야간수당과 주 15시간 이상 근무 시 받는 주휴수당은 직접 계산하기 번거롭습니다. 그래서 근무 기록만 입력하면 급여를 바로 확인할 수 있는 프로그램을 만들었습니다.

## 주요 기능

| 기능 | 설명 |
|---|---|
| 근무 기록 추가/삭제 | 날짜, 시작 시간, 종료 시간, 휴게 시간 입력 |
| 자정 넘는 근무 | 예: 20:00 ~ 02:00 근무도 자동 계산 |
| 야간수당 | 22:00 ~ 06:00 근무 시간에 시급의 50% 가산 (5인 이상 사업장) |
| 주휴수당 | 주(월~일) 15시간 이상 근무 시 `min(주 근무시간, 40) / 40 × 8 × 시급` |
| 세금 | 3.3% 원천징수 적용 여부 선택 |
| CSV 저장/불러오기 | 근무 기록을 파일로 저장하고 다시 불러오기 |
| 시급 설정 | 기본값: 2026년 최저시급 10,320원 |

## 스크린샷

<img width="760" height="585" alt="wagecalulator" src="https://github.com/user-attachments/assets/d656a49e-e630-4224-9ad8-3909d992efe9" />


## 실행 방법

Python 3.8 이상이 필요합니다. 외부 라이브러리는 사용하지 않습니다 (표준 라이브러리 `tkinter`, `csv`, `datetime`만 사용).

```bash
git clone <this repository URL>
cd wage-calc
python app.py
```

`sample_shifts.csv` 파일을 **Load CSV** 버튼으로 불러오면 예시 데이터를 바로 볼 수 있습니다.

테스트 실행:

```bash
python -m unittest -v
```

## 파일 구조

```
wage-calc/
├── app.py             # Tkinter GUI
├── wage.py            # 급여 계산 로직 (근무시간, 야간, 주휴수당, CSV)
├── test_wage.py       # unittest 테스트
├── sample_shifts.csv  # 예시 근무 기록
├── LICENSE            # MIT License
└── README.md
```

## 계산 예시

시급 10,320원, 20:00 ~ 02:00 근무 (휴게 0분):

- 근무 6시간 → 기본급 61,920원
- 야간 4시간 (22:00 ~ 02:00) → 야간수당 4 × 10,320 × 0.5 = 20,640원
- 합계 82,560원

## 한계 및 향후 계획

- 연장근로(하루 8시간 초과) 가산은 아직 지원하지 않습니다.
- 휴게 시간은 주간 근무 시간에서 먼저 차감한다고 가정합니다.
- 실제 급여는 근로계약서와 사업장 규모에 따라 다를 수 있습니다.

## References

- 근로기준법 제56조 (야간근로 가산), 제55조 (주휴일)
- 최저임금위원회: 2026년 최저임금 10,320원
- Python 공식 문서: [tkinter](https://docs.python.org/3/library/tkinter.html), [csv](https://docs.python.org/3/library/csv.html)
- 코드 작성 시 AI 도구(Claude)의 도움을 받았습니다.

## License

This project is licensed under the [MIT License](LICENSE).
