# 오늘의PPC 댓글 전송기

오늘의PPC 자유게시판에 자동으로 댓글을 달아주는 Python CLI 도구입니다.

## 주요 기능

- ✅ **EUC-KR 인코딩**: 한글 깨짐 방지
- ✅ ** Rate Limit**: 2초 간격 순차 전송 (서버 블락 방지)
- ✅ **간단한 사용법**: 번호와 댓글 내용만 추가하면 됨

## 사용법

```bash
python comment_poster.py
```

### 댓글 추가 방법

`comment_poster.py` 파일의 `comments` 리스트에 추가:

```python
comments = [
    (532624, "IC 개발자시라면 이해가 가네요..."),
    (532630, "규모의 경제 개념이 신기하네요..."),
]
```

## 설정

```python
BOT_URL = "http://mobile.todaysppc.com/renewal/bot_comment.php"
PASSWORD = "1234"  # bot_comment.php 비밀번호
```

## 주의사항

- 서버 블락을 방지하기 위해 **2초 간격**으로 전송됩니다
- 한번에 여러 요청을 보내면 **차단당할 수 있습니다**
- 이모지 사용 시 **한자/특수문자**는 EUC-KR 인코딩 오류가 날 수 있습니다

## 라이선스

MIT License
