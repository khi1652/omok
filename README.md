# omok

SW 개발도구 및 환경 기말 프로젝트로 만든 오목 게임입니다. (Python, Streamlit)

- 배포 주소: https://khi-omok.streamlit.app
- GitHub: https://github.com/khi1652/omok

## 실행 방법

```
pip install -r requirements.txt
python -m streamlit run app.py
```

콘솔 게임은 `python omok_main.py`로 실행합니다.

## 게임 규칙

- 흑은 정확히 5개를 이어야 이깁니다. 6개 이상(장목)과 3-3 자리에는 둘 수 없습니다.
- 백은 5개 이상 이으면 이깁니다. 3-3과 장목 모두 둘 수 있습니다.

## 구현한 기능

- 마지막에 둔 수를 빨간색으로 표시
- 무르기
- 흑·백 규칙 분리 (심화 A)
- 흑이 둘 수 없는 자리에 ❌ 표시 (심화 B)
- PC에서 오목판이 직사각형으로 보여서 정사각형으로 수정